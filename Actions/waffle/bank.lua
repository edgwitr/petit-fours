-- Files stay relative to the project. Each track stores its own slots.
local meter=dofile(debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'meter.lua')
local B={stride=80,capacity=8388608,maxBytes=8*1024*1024,maxBars=2048,maxCols=65536}
B.printFrames=(B.maxBytes-44)//8 -- stereo float WAV, including its header
-- Main ReaScript thread only. Consumers read interleaved L/R in order.
-- With chunkFrames, consume a Lua array and its zero-based sample offset.
function B.readTake(take,hz,n,consume,chunkFrames)
  local r=reaper
  local size=2*(chunkFrames or 4096)
  local buf=r.new_array(size)
  local acc=assert(r.CreateTakeAudioAccessor(take))
  local ok,result=pcall(function()
    local base=r.GetAudioAccessorStartTime(acc)
    local function fetch(i)
      local count=math.min(size//2,n-i//2)
      assert(r.GetAudioAccessorSamples(acc,hz,2,base+i/(2*hz),count,buf)==1,'Missing audio')
      return count*2
    end
    if chunkFrames then
      for i=0,2*n-1,size do
        local samples=fetch(i)
        consume(buf.table(1,samples),i)
      end
      return
    end
    return consume(function(i)
      if i%size==0 then fetch(i) end
      return buf[1+i%size]
    end)
  end)
  r.DestroyAudioAccessor(acc)
  assert(ok,result)
  return result
end

local function checkBars(n)
  assert(n>=1/64 and n<=B.maxBars,'Choose a loop between 1/16 and 8192 quarter notes')
  return n
end

local function track(s,offset,notes)
  local ppq=notes.ppq
  local tag,len,i=string.unpack('>c4I4',s,offset)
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
  local held,t,status={},0
  while i<limit do
    t=t+vlq()
    local b=byte()
    if b>=128 then status=b else i=i-1 end
    assert(status,'Missing MIDI status')
    if status==255 or status==240 or status==247 then
      local meta=status==255 and byte()
      local skip=vlq()
      if meta==88 and skip==4 and t==0 then
        local num,power=s:byte(i,i+1)
        if num>0 and power<=6 then notes.signature=num..'/'..(1<<power) end
      end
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
        assert(not held[key],'Overlapping notes on the same channel and pitch')
        local note={t/ppq,nil,ch,a,v}
        notes[#notes+1]=note
        held[key]=note
      elseif (kind==8 or kind==9) and held[key] then
        assert(t/ppq>held[key][1],'Zero length MIDI note')
        held[key][2]=t/ppq
        held[key]=nil
      end
    end
  end
  for _,note in pairs(held) do note[2]=math.max(note[1]+1/ppq,t/ppq) end
  return limit,t
end

local function midi(s)
  local id,size,fmt,n,ppq=string.unpack('>c4I4I2I2I2',s)
  assert(id=='MThd' and size==6 and ((fmt==0 and n==1) or (fmt==1 and n>0))
    and ppq>0 and ppq<32768,'Expected MIDI format 0 or 1 with PPQ timing')
  local notes,offset,last={ppq=ppq},15,0
  for i=1,n do
    local nextOffset,t=track(s,offset,notes)
    offset,last=nextOffset,math.max(last,t)
  end
  assert(#notes>0,'No MIDI notes')
  if n>1 then
    table.sort(notes,function(a,b) return a[1]<b[1] end)
    local ends={}
    for _,v in ipairs(notes) do
      local key=v[3]*128+v[4]
      assert((ends[key] or 0)<=v[1],'Overlapping notes across MIDI tracks')
      ends[key]=v[2]
    end
  end
  return notes,checkBars(math.max(1/64,last/(4*ppq)))
end

-- Preserve original tick positions. On one key a new attack ends the previous note.
function B.overdub(clip,take)
  local ppq=clip.ppq or take.ppq
  if ppq<take.ppq then ppq=ppq*math.ceil(take.ppq/ppq) end
  local out={bars=clip.bars,ppq=ppq,signature=clip.signature}
  local function tick(q) return math.floor(q*ppq+.5) end
  local function append(notes,layer)
    for _,n in ipairs(notes) do
      local a,b=tick(n[1]),tick(n[2])
      if layer==0 or a<clip.bars*4*ppq then
        out[#out+1]={a/ppq,math.max(a+1,b)/ppq,n[3],n[4],n[5],layer}
      end
    end
  end
  append(clip,0)
  append(take,1)
  table.sort(out,function(a,b)
    if a[1]~=b[1] then return a[1]<b[1] end
    return a[6]<b[6]
  end)
  local last,count={},0
  for _,n in ipairs(out) do
    local key=n[3]*128+n[4]
    local index=last[key]
    local old=out[index]
    n[6]=nil
    if old and old[1]==n[1] then
      out[index]=n
    else
      if old then old[2]=math.min(old[2],n[1]) end
      count=count+1
      last[key],out[count]=count,n
    end
  end
  for i=#out,count+1,-1 do out[i]=nil end
  return out
end

-- PPQ conversion already includes the take offset and playback rate.
function B.notes(item,take,first,last,emit)
  local r=reaper
  local ok,count,cc,text=r.MIDI_CountEvts(take)
  if not ok or cc~=0 or text~=0 then return false,'Use a notes-only MIDI item' end
  local period,total=0,0
  if r.GetMediaItemInfo_Value(item,'B_LOOPSRC')~=0 then
    local size,qn=r.GetMediaSourceLength(r.GetMediaItemTake_Source(take))
    local rate=r.GetMediaItemTakeInfo_Value(take,'D_PLAYRATE')
    if not qn or rate<=0 or size<=0 then return false,'Invalid MIDI loop length' end
    period=size/rate
  end
  for i=0,count-1 do
    local found,_,muted,a,b,ch,p,v=r.MIDI_GetNote(take,i)
    if found and not muted then
      a,b=r.MIDI_GetProjQNFromPPQPos(take,a),r.MIDI_GetProjQNFromPPQPos(take,b)
      local lo,hi=0,0
      if period>0 then
        -- Only iterations intersecting the half-open item range.
        lo=math.floor((first-b)/period)+1
        hi=math.ceil((last-a)/period)-1
      end
      total=total+math.max(0,hi-lo+1)
      if total*8>B.maxBytes then return false,'Clip exceeds 8 MiB' end
      for pass=lo,hi do
        local x,y=math.max(first,a+pass*period),math.min(last,b+pass*period)
        if y>x+1e-8 then emit(x,y,ch,p,v) end
      end
    end
  end
  return true
end

-- File export and playback share release-before-attack ordering.
function B.events(notes,scale)
  local out={}
  local function add(q,key,v)
    out[#out+1]={scale and math.floor(q*scale+.5) or q,key,v}
  end
  for _,v in ipairs(notes) do
    local key=v[3]*128+v[4]
    add(v[1],key,v[5])
    add(v[2],key,0)
  end
  table.sort(out,function(a,b)
    if a[1]~=b[1] then return a[1]<b[1] end
    if a[3]~=b[3] then return a[3]<b[3] end
    return a[2]<b[2]
  end)
  return out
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
  local parts,last={},0
  for i,e in ipairs(B.events(self,self.ppq)) do
    local status=e[3]==0 and 128 or 144
    parts[i]=delta(e[1]-last)..string.char(status+(e[2]>>7),e[2]&127,e[3])
    last=e[1]
  end
  local n,d=(self.signature or '4/4'):match('^(%d+)/(%d+)$')
  local signature=string.char(0,255,88,4,tonumber(n),math.floor(math.log(tonumber(d),2)+.5),24,8)
  local body=signature..table.concat(parts)..delta(math.max(0,math.floor(4*self.bars*self.ppq+.5)-last))..'\xff\x2f\0'
  return string.pack('>c4I4I2I2I2c4I4','MThd',6,0,1,self.ppq,'MTrk',#body)..body
end

-- Long WAVs keep a file location and a bounded read window, never a full PCM string.
local function wav(s,disk)
  local length=disk and disk.bytes or #s
  local probe=disk and assert(io.open(disk.path,'rb'))
  local function bytes(offset,n)
    if not disk then return s:sub(offset+1,offset+n) end
    local f=probe or assert(io.open(disk.path,'rb'))
    local data=f:seek('set',offset) and f:read(n)
    if not probe then f:close() end
    assert(data and #data==n,'Short WAV read')
    return data
  end
  local header=bytes(0,12)
  assert(header:sub(1,4)=='RIFF' and header:sub(9,12)=='WAVE','Invalid WAV')
  local i,fmt,offset,size=12
  while i+8<=length do
    local id,len=string.unpack('<c4I4',bytes(i,8))
    i=i+8
    assert(i+len<=length,'Truncated WAV')
    if id=='fmt ' then assert(len<=65536,'Invalid WAV format'); fmt=bytes(i,len) end
    if id=='data' then offset,size=i,len end
    i=i+len+len%2
  end
  assert(fmt and offset,'Missing WAV chunk')
  local kind,ch,hz,_,align,bits=string.unpack('<I2I2I4I4I2I2',fmt)
  local float=kind==3 and bits==32
  assert((float or kind==1 and (bits==16 or bits==24 or bits==32)) and (ch==1 or ch==2) and hz>0
    and align==ch*bits//8 and size%align==0 and size>0,'Use mono/stereo PCM16/24/32 or float32')
  local decode=float and '<f' or '<i'..(bits//8)
  local scale=float and 1 or 2^(bits-1)
  local count=size//align
  local data=not disk and bytes(offset,size)
  local function decodeFrame(data,j,raw)
    local l,p=string.unpack(decode,data,1+j*align)
    local r=ch==1 and l or string.unpack(decode,data,p)
    if float then
      assert(math.abs(l)<math.huge and math.abs(r)<math.huge,'Invalid float sample')
      if not raw then l,r=math.max(-1,math.min(1,l)),math.max(-1,math.min(1,r)) end
    end
    return l/scale,r/scale
  end
  local function sample(j)
    return decodeFrame(data or bytes(offset+j*align,align),data and j or 0)
  end
  local peaks={}
  for j=0,count-1,math.max(1,count//(disk and 128 or 16384)) do
    local k=1+j*64//count
    local n=disk and math.min(128,count-j) or 1
    local window=disk and bytes(offset+j*align,n*align)
    for t=0,n-1 do
      local l,r=decodeFrame(window or data,window and t or j)
      peaks[k]=math.max(peaks[k] or 0,math.abs(l),math.abs(r))
    end
  end
  if probe then probe:close() probe=nil end
  local function trim(first,last)
    local a,b=math.floor(first*hz/1000+.5),math.floor(last*hz/1000+.5)
    assert(first>=0 and a<b and b<=count,'Choose a range inside the WAV')
    local function chunk(id,bytes)
      return id..string.pack('<I4',#bytes)..bytes..(#bytes%2==1 and '\0' or '')
    end
    local size=(b-a)*align
    assert(size+size%2+#fmt+#fmt%2+28<=B.maxBytes,'Trim to a shorter section (8 MiB maximum)')
    local body='WAVE'..chunk('fmt ',fmt)..chunk('data',bytes(offset+a*align,(b-a)*align))
    return 'RIFF'..string.pack('<I4',#body)..body
  end
  local function page(phase,bars,at,width)
    local first=math.floor(phase*count/bars)%count
    local frames=math.min(count,math.ceil((width or 1)*count/bars))
    local tail=math.min(frames,count-first)
    local block=bytes(offset+first*align,tail*align)
    if tail<frames then block=block..bytes(offset,(frames-tail)*align) end
    local write=reaper.gmem_write
    for j=0,frames-1 do
      local l,r=decodeFrame(block,j)
      write(at+2*j,l)
      write(at+2*j+1,r)
    end
    return frames
  end
  local function mono()
    local block,parts=data or bytes(offset,size),{}
    for j=0,count-1 do
      local l,r=decodeFrame(block,j,true)
      parts[j+1]=string.pack('<f',(l+r)*.5)
    end
    return table.concat(parts)
  end
  local _,unit=meter.signature()
  local bars=count/hz/meter.time(4)
  return {sample=sample,mono=mono,count=count,peaks=peaks,hz=hz,trim=trim,disk=disk,page=disk and page},math.max(1,math.floor(bars+.5))*unit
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

B.key='P_EXT:PetitFoursClips'
-- Metadata-only edits keep the same event buffer and playback position.
function B.identity(clip)
  return clip.sample or clip.eventsKey or clip
end

local function withBars(clip,bars)
  local copy={}
  for k,v in pairs(clip) do copy[k]=v end
  copy.bars=checkBars(bars)
  if clip.kind=="mid" then copy.eventsKey=B.identity(clip) end
  return copy
end

local function parse(file,body,bars,path)
  local disk
  if not body then
    local f=assert(io.open(path,'rb'))
    local n=f.seek and f:seek('end')
    if n and n>B.maxBytes and file:lower():match('%.wav$') then
      disk={path=path,bytes=n}
    else
      if n then f:seek('set',0) end
      body=f:read(B.maxBytes+1) or ''
    end
    f:close()
  end
  assert(disk or #body<=B.maxBytes,'Clip exceeds 8 MiB')
  local kind=file:lower():match('%.(%w+)$')
  if kind=='midi' then kind='mid' end
  assert(kind=='wav' or kind=='mid','Choose a MIDI or WAV file')
  local clip,auto=(kind=='wav' and wav or midi)(body,disk)
  clip.signature=clip.signature or meter.signature()
  clip.bars,clip.file,clip.kind=checkBars(bars or auto),file,kind
  return clip,body
end

local function extend(row,col)
  assert(col>=1 and col<=B.maxCols and col%1==0,'Invalid scene number')
  for j=#row+1,col do row[j]={} end
end

function B.row(folder,number,track,samples)
  local row={folder=folder,track=track,{},{},{},{}}
  local ok,s=reaper.GetSetMediaTrackInfo_String(track,B.key,'',false)
  row.assignment=ok and s or ''
  if ok and s~='' then
    row.saved=true
    assert(s:match('^v[123]|'),'Unknown clip format')
    for numberText,bars,file in s:gmatch('(%d+):([%d.]+):([^|]+)|') do
      local signature,preserve
      if s:match('^v3|') then
        signature,file=file:match('^(%d+/%d+):(.+)$')
        meter.ratio(assert(signature,'Invalid clip meter'))
        if file:sub(1,2)=='P:' then preserve=true file=file:sub(3) end
      end
      local col=tonumber(numberText)
      extend(row,col)
      assert(file:match('^Clips/') and not file:find('..',1,true),'Invalid clip path')
      local path=folder..'/'..file
      if reaper.file_exists(path) then
        local shared=samples and samples[file]
        if shared then
          row[col]=withBars(shared,tonumber(bars))
        else
          row[col]=parse(file,nil,tonumber(bars),path)
          if samples and row[col].sample then samples[file]=row[col] end
        end
      else
        row[col]={file=file,bars=tonumber(bars),missing=true}
      end
      if signature then row[col].signature=signature end
      row[col].preserve=preserve
    end
  else
    local dir=('Clips/%02d/'):format(number)
    local function load(name,col)
      extend(row,col)
      assert(not row[col].file,'Multiple files in one slot')
      row[col]=parse(dir..name,nil,nil,folder..'/'..dir..name)
    end
    local i=0
    while true do
      local name=reaper.EnumerateFiles(folder..'/'..dir,i)
      if not name then break end
      local col,ext=name:lower():match('^([1-9]%d*)%.(%w+)$')
      if ext=='mid' or ext=='midi' or ext=='wav' then load(name,tonumber(col)) end
      i=i+1
    end
  end
  return row
end

function B.save(row)
  local fields={'v3|'}
  for j,clip in ipairs(row) do
    if clip.file then fields[#fields+1]=('%d:%.15g:%s:%s|'):format(j,clip.bars,clip.signature or '4/4',(clip.preserve and 'P:' or '')..clip.file) end
  end
  local data=table.concat(fields)
  assert(reaper.GetSetMediaTrackInfo_String(row.track,B.key,data,true))
  row.assignment=data
  row.saved=true
end

function B.edit(row,col,path,bars,body)
  local nextRow=table.move(row,1,#row,1,{})
  extend(nextRow,col)
  nextRow.folder,nextRow.track,nextRow.bypass=row.folder,row.track,row.bypass
  if type(path)=='table' then
    nextRow[col]=path
  elseif path then
    local clip
    clip,body=parse(path,body,bars,path)
    nextRow[col]=clip
    local folder=row.folder..'/Clips/Media'
    reaper.RecursiveCreateDirectory(folder,0)
    clip.file='Clips/Media/'..reaper.genGuid():gsub('[{}]','')..'.'..clip.kind
    local dest=row.folder..'/'..clip.file
    assert(not reaper.file_exists(dest),'Duplicate clip identifier')
    local f=assert(io.open(dest,'wb'))
    local ok,err=pcall(function()
      if body then assert(f:write(body)) return end
      local src=assert(io.open(path,'rb'))
      local left=clip.disk.bytes
      while left>0 do
        local chunk=src:read(math.min(left,1048576))
        if not chunk or not f:write(chunk) then break end
        left=left-#chunk
      end
      src:close()
      assert(left==0,'WAV copy failed')
      clip.disk.path=dest
    end)
    local closed,msg=f:close()
    if not ok or not closed then os.remove(dest) error(err or msg) end
  elseif bars then
    local old=row[col]
    assert(old.kind,'Empty clip')
    nextRow[col]=withBars(old,bars)
  else
    nextRow[col]={}
  end
  return nextRow
end

-- One directory per lane. Each cell stores bars, address and signed count (negative for audio).
function B.directory(lane,at,row)
  local n=#row
  if lane then
    reaper.gmem_write(lane*B.stride+15,at)
    reaper.gmem_write(lane*B.stride+16,n)
  end
  for j=1,n do
    local span=row[j].bars or 1
    checkBars(span)
    reaper.gmem_write(at+3*(j-1),span)
  end
  return at+3*n
end

-- Page header: phase, frames, signed period, tempo slope, sample rate.
B.pageTail=384
function B.pageWidth(clip)
  if clip.preserve then
    return B.pageTail+math.ceil(96000*math.min(clip.bars,B.maxMeasure or 1))
  end
  return math.min(clip.count,math.ceil(clip.count*(B.maxMeasure or 1)/clip.bars))
end
function B.layout(rows,ordinary,reserved)
  local lanes,slots,frames,seen={},0,0,{}
  for i,row in ipairs(rows) do
    local midi,audio,width=false,false,0
    if not row.bypass then
      for _,clip in ipairs(row) do
        slots=slots+6*#clip
        if clip.page then
          width=math.max(width,B.pageWidth(clip))
        elseif clip.count and not (ordinary and seen[clip.sample]) then
          frames=frames+clip.count
          if clip.sample then seen[clip.sample]=true end
        end
        midi=midi or #clip>0
        audio=audio or clip.count~=nil
      end
    end
    if midi or audio or not ordinary then
      if width>0 then slots=slots+3*(5+width*2) end
      row.width=width
      lanes[#lanes+1]=i
      slots=slots+3*#row
      row.midi,row.audio=midi,audio
    end
  end
  local at=(#lanes+1)*B.stride
  local free=B.capacity-at-slots-(reserved or 0)
  assert(free>=0 and #lanes<=65535,'Not enough shared memory. Use fewer tracks or longer loop lengths.')
  return lanes,at,math.min(1,free/(2*math.max(1,frames)))
end

function B.load(row,lane,at,scale,cache,stretch)
  local write,dir=reaper.gmem_write,at
  at=B.directory(lane,at,row)
  for col,clip in ipairs(row) do
    local p=dir+3*(col-1)
    local key=B.identity(clip)
    local data=cache and cache[key]
    if clip.page then
      data={-p,-clip.count} -- stable identity for the shared MIDI/audio clock
    elseif not data and clip.count then
      local frames=math.floor(clip.count*scale)
      assert(frames>0,'Insufficient shared memory for audio')
      data={at,-frames}
      writeAudio(clip,frames,at)
      at=at+frames*2
    elseif not data then
      local ev=B.events(clip)
      data={at,#ev}
      for _,v in ipairs(ev) do
        write(at,v[1]) write(at+1,v[2]) write(at+2,v[3])
        at=at+3
      end
    end
    if cache then cache[key]=data end
    write(p+1,data[1])
    write(p+2,stretch and clip.preserve and clip.count and stretch.register(clip,row,p,data) or data[2])
  end
  return at
end
return B
