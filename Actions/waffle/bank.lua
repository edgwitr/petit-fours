-- Files stay relative to the project. Each track stores its own four slots.
local B={}
local function midi(s)
  local id,size,fmt,n,ppq=string.unpack('>c4I4I2I2I2',s)
  assert(id=='MThd' and size==6 and fmt==0 and n==1 and ppq>0 and ppq<32768,
         'Expected a single-track MIDI file with PPQ timing')
  local tag,len,i=string.unpack('>c4I4',s,15)
  local limit=i+len
  assert(tag=='MTrk' and limit<=#s+1,'Truncated MIDI track')
  local function byte()
    assert(i<limit,'Missing MIDI byte')
    i=i+1
    return s:byte(i-1)
  end
  local function vlq()
    local v=0
    for j=1,4 do
      local b=byte()
      v=v*128+(b&127)
      if b<128 then return v end
    end
    error('Invalid MIDI delta')
  end
  local notes,held,t,status={ppq=ppq},{},0
  while i<limit do
    t=t+vlq()
    local b=byte()
    if b>=128 then status=b else i=i-1 end
    assert(status,'Missing MIDI status')
    if status==255 or status==240 or status==247 then
      if status==255 then byte() end
      local skip=vlq()
      i=i+skip
      assert(i<=limit,'Truncated MIDI event')
      status=nil
    else
      local kind,ch=status>>4,status&15
      assert(kind<15,'Unsupported MIDI event')
      local a=byte()
      local v=(kind==12 or kind==13) and 0 or byte()
      assert(a<128 and v<128,'Invalid MIDI data')
      local key=128*ch+a
      if kind==9 and v>0 then
        assert(t<256*ppq and not held[key] and #notes<499,'Limit: 64 bars, 499 notes, no overlapping equal pitches')
        local note={t/ppq,256,ch,a,v}
        notes[#notes+1]=note
        held[key]=note
      elseif (kind==8 or kind==9) and held[key] then
        assert(t/ppq>held[key][1],'Zero length MIDI note')
        held[key][2]=math.min(256,t/ppq)
        held[key]=nil
      end
    end
  end
  assert(#notes>0,'No MIDI notes')
  return notes,math.max(1,math.ceil(t/(4*ppq)))
end

local function delta(t)
  local s=string.char(t&127)
  while t>=128 do
    t=t>>7
    s=string.char(128|(t&127))..s
  end
  return s
end
function B.encode(self)
  assert(#self>0,'Add a note or use Clear cell in the launcher')
  local events={}
  local function event(q,status,n,v)
    events[#events+1]={math.floor(q*self.ppq+.5),string.char(status+n[3],n[4],v)}
  end
  for _,n in ipairs(self) do
    event(n[1],144,n,n[5])
    event(n[2],128,n,0)
  end
  -- At a retrigger release the previous note first.
  table.sort(events,function(a,b) return a[1]<b[1] or a[1]==b[1] and a[2]<b[2] end)
  local parts,last={},0
  for i,e in ipairs(events) do
    parts[i]=delta(e[1]-last)..e[2]
    last=e[1]
  end
  local body=table.concat(parts)..delta(math.max(0,4*self.bars*self.ppq-last))..'\xff\x2f\0'
  return string.pack('>c4I4I2I2I2c4I4','MThd',6,0,1,self.ppq,'MTrk',#body)..body
end

local function read(path)
  local f=assert(io.open(path,'rb'))
  local s=f:read(8388609) or ''
  f:close()
  assert(#s<=8388608,'Clip exceeds 8 MiB')
  return s
end

local function wav(s)
  assert(s:sub(1,4)=='RIFF' and s:sub(9,12)=='WAVE','Invalid WAV')
  local i,fmt,data=13
  while i+7<=#s do
    local id,len,start=string.unpack('<c4I4',s,i)
    assert(start+len<=#s+1,'Truncated WAV')
    if id=='fmt ' then fmt=s:sub(start,start+len-1) end
    if id=='data' then data=s:sub(start,start+len-1) end
    i=start+len+len%2
  end
  assert(fmt and data,'Missing WAV chunk')
  local kind,ch,hz,_,align,bits=string.unpack('<I2I2I4I4I2I2',fmt)
  assert(kind==1 and (bits==16 or bits==24) and (ch==1 or ch==2) and hz>0
    and align==ch*bits//8 and #data%align==0 and #data>0,'Use mono/stereo PCM16 or PCM24')
  local decode='<i'..(bits//8)
  local scale=2^(bits-1)
  local count=#data//align
  local function sample(j)
    local l,p=string.unpack(decode,data,1+j*align)
    return l/scale,(ch==1 and l or string.unpack(decode,data,p))/scale
  end
  local peaks={}
  for j=0,count-1,math.max(1,count//16384) do
    local k=1+j*64//count
    local l,r=sample(j)
    peaks[k]=math.max(peaks[k] or 0,math.abs(l),math.abs(r))
  end
  return {sample=sample,count=count,peaks=peaks},math.max(1,math.floor(count/hz/reaper.TimeMap2_QNToTime(0,4)+.5))
end

local function writeAudio(clip,frames,at)
  local count=clip.count
  for j=0,frames-1 do
    local x=j*count/frames
    local n=math.floor(x)
    local l,r=clip.sample(n)
    local f=x-n
    if f>0 and n+1<count then
      local l2,r2=clip.sample(n+1)
      l,r=l+(l2-l)*f,r+(r2-r)*f
    end
    reaper.gmem_write(at+2*j,l)
    reaper.gmem_write(at+2*j+1,r)
  end
end

local key='P_EXT:PetitFoursClips'
local function parse(file,body,bars)
  local kind=file:lower():match('%.(%w+)$')
  if kind=='midi' then kind='mid' end
  assert(kind=='wav' or kind=='mid','Choose a MIDI or WAV file')
  local clip,auto=(kind=='wav' and wav or midi)(body)
  clip.bars,clip.file,clip.kind=bars or auto,file,kind
  assert(clip.bars>=1 and clip.bars<=64 and clip.bars%1==0,'Choose 1 to 64 bars')
  return clip
end

local function check(row)
  local kind
  for _,clip in ipairs(row) do
    if clip.kind then
      assert(not kind or kind==clip.kind,'Keep MIDI and WAV on separate tracks')
      kind=clip.kind
    end
  end
  row.kind=kind
  return row
end

function B.row(folder,number,track,source)
  local row={folder=folder,track=track,source=source,{},{},{},{}}
  local ok,s=reaper.GetSetMediaTrackInfo_String(track,key,'',false)
  if ok and s~='' then
    row.saved=true
    assert(s:sub(1,3)=='v1|','Unknown clip format')
    for col,bars,file in s:gmatch('([1-4]):(%d+):([^|]+)|') do
      assert(file:match('^Clips/') and not file:find('..',1,true),'Invalid clip path')
      local path=folder..'/'..file
      if reaper.file_exists(path) then
        row[tonumber(col)]=parse(file,read(path),tonumber(bars))
      else
        row[tonumber(col)]={file=file,bars=tonumber(bars),missing=true}
      end
    end
  elseif not source then
    for col=1,4 do
      for _,ext in ipairs({'mid','wav'}) do
        local file=('Clips/%02d/%d.%s'):format(number,col,ext)
        if reaper.file_exists(folder..'/'..file) then
          assert(not row[col].file,'Multiple files in one slot')
          row[col]=parse(file,read(folder..'/'..file))
        end
      end
    end
  end
  if source then
    for col,notes in ipairs(source) do
      if #notes>0 then notes.kind,notes.bars='mid',1 end
      if not row[col].file then row[col]=notes end
    end
  end
  return check(row)
end

function B.save(row)
  local fields={'v1|'}
  for j,clip in ipairs(row) do
    if clip.file then fields[#fields+1]=('%d:%d:%s|'):format(j,clip.bars,clip.file) end
  end
  assert(reaper.GetSetMediaTrackInfo_String(row.track,key,table.concat(fields),true))
  row.saved=true
end

function B.edit(row,col,path,bars,body)
  local nextRow={table.unpack(row)}
  nextRow.folder,nextRow.track,nextRow.bypass=row.folder,row.track,row.bypass
  nextRow.source=row.source
  if path then
    body=body or read(path)
    local clip=parse(path,body,bars)
    nextRow[col]=clip
    check(nextRow)
    local folder=row.folder..'/Clips/Media'
    reaper.RecursiveCreateDirectory(folder,0)
    clip.file='Clips/Media/'..reaper.genGuid():gsub('[{}]','')..'.'..clip.kind
    local dest=row.folder..'/'..clip.file
    assert(not reaper.file_exists(dest),'Duplicate clip identifier')
    local f=assert(io.open(dest,'wb'))
    local written,err=f:write(body)
    local closed,msg=f:close()
    assert(written and closed,err or msg)
  elseif bars then
    local old=row[col]
    assert(old.kind and bars>=1 and bars<=64 and bars%1==0,'Choose 1 to 64 bars')
    local copy={}
    for k,v in pairs(old) do copy[k]=v end
    copy.bars=bars
    nextRow[col]=copy
  else
    nextRow[col]=row.source and row.source[col] or {}
  end
  return check(nextRow)
end

function B.load(row,lane,at,budget)
  if row.kind~='wav' then return end
  local base=lane*16384
  local total=0
  for _,clip in ipairs(row) do total=total+(clip.count or 0) end
  local scale=math.min(1,budget/math.max(1,total))
  for col,clip in ipairs(row) do
    local frames=math.floor((clip.count or 0)*scale)
    reaper.gmem_write(base+60+col,at)
    reaper.gmem_write(base+64+col,frames)
    if clip.count then
      assert(frames>0,"Insufficient shared memory for audio")
      writeAudio(clip,frames,at)
    end
    at=at+frames*2
  end
end
return B
