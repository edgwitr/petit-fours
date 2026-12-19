-- One bar per file, four slots per track. No temporary REAPER items.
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
  local notes,held,t,status={},{},0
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
        assert(t<4*ppq and not held[key] and #notes<499,'Use one bar without overlapping equal pitches')
        local note={t/ppq,4,ch,a,v}
        notes[#notes+1]=note
        held[key]=note
      elseif (kind==8 or kind==9) and held[key] then
        assert(t/ppq>held[key][1],'Zero length MIDI note')
        held[key][2]=math.min(4,t/ppq)
        held[key]=nil
      end
    end
  end
  assert(#notes>0,'No MIDI notes')
  return notes
end

local function read(path)
  local f=assert(io.open(path,'rb'))
  local s=f:read(8388609) or ''
  f:close()
  assert(#s<=8388608,'Clip exceeds 8 MiB')
  return s
end

function B.row(folder,track)
  local prefix=folder..('/Clips/%02d/'):format(track)
  local row={{},{},{},{}}
  for col=1,4 do
    for _,kind in ipairs({'mid','wav'}) do
      local file=prefix..col..'.'..kind
      if reaper.file_exists(file) then
        assert(not row.kind or row.kind==kind,'Use one file type per track: '..prefix)
        row.kind=kind
        row[col]=file
      end
    end
  end
  return row
end

local function wav(s,frames,at)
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
  for j=0,frames-1 do
    local x=j*count/frames
    local pos=1+math.floor(x)*align
    local l,nextPos=string.unpack(decode,data,pos)
    local r=ch==1 and l or string.unpack(decode,data,nextPos)
    local f=x%1
    if f>0 and pos+align<=#data then
      local l2,p=string.unpack(decode,data,pos+align)
      local r2=ch==1 and l2 or string.unpack(decode,data,p)
      l,r=l+(l2-l)*f,r+(r2-r)*f
    end
    reaper.gmem_write(at+2*j,l/scale)
    reaper.gmem_write(at+2*j+1,r/scale)
  end
end

function B.load(row,lane)
  local frames=math.floor(reaper.TimeMap2_QNToTime(0,4)*48000+.5)
  if row.kind=='wav' then
    assert(frames>192 and frames*8<=2000000,'Clip buffer limit')
    reaper.gmem_write(lane*16384+1,frames)
  end
  for col=1,4 do
    local file=row[col]
    if row.kind=='wav' then
      local at=65536+(lane-1)*2000000+(col-1)*frames*2
      if type(file)=='string' then wav(read(file),frames,at)
      else for i=at,at+frames*2-1 do reaper.gmem_write(i,0) end end
    elseif type(file)=='string' then row[col]=midi(read(file)) end
  end
end
return B
