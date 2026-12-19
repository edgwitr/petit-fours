-- REAPER Lua only. A record is seven float32 fields followed by interleaved PCM.
local r,M=reaper,{}
local alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
local enc,dec={},{}
for i=0,63 do
  enc[i]=alphabet:sub(i+1,i+1)
  dec[alphabet:byte(i+1)]=i
end
dec[61]=0
local function encode(s)
  local lines,parts={},{}
  for i=1,#s,3 do
    local a,b,c=s:byte(i,i+2)
    local v=a<<16 | (b or 0)<<8 | (c or 0)
    parts[#parts+1]=enc[v>>18]..enc[v>>12&63]..(b and enc[v>>6&63] or '=')..(c and enc[v&63] or '=')
    if #parts==32 or i+2>=#s then
      lines[#lines+1]=table.concat(parts)
      parts={}
    end
  end
  return table.concat(lines,'\n')
end
local function decode(s)
  local parts={}
  s=s:gsub('%s','')
  assert(#s%4==0 and #s<=4194344,'Invalid record size')
  for i=1,#s,4 do
    local a,b,c,d=s:byte(i,i+3)
    local v=dec[a]<<18 | dec[b]<<12 | dec[c]<<6 | dec[d]
    parts[#parts+1]=string.char(v>>16,v>>8&255,v&255):sub(1,d~=61 and 3 or c~=61 and 2 or 1)
  end
  return table.concat(parts)
end

local function validate(body)
  local ch,hz,n=string.unpack('<fff',body)
  assert((ch==1 or ch==2) and hz>=1 and hz<=768000 and hz%1==0 and
    n>0 and n<=393216 and n%1==0 and #body==12+4*n*ch,'Invalid PCM dimensions')
  for i=13,#body,4 do
    assert(math.abs((string.unpack('<f',body,i)))<math.huge,'Invalid PCM')
  end
  return ch,hz,n
end

function M.read(path)
  local f=assert(io.open(path,'rb'))
  local s=f:read(8388609) or ''
  f:close()
  assert(#s<=8388608 and s:sub(1,4)=='RIFF' and s:sub(9,12)=='WAVE','Expected WAV <= 8 MiB')
  local i,fmt,data=13
  while i+7<=#s do
    local id,len,start=string.unpack('<c4I4',s,i)
    assert(start+len-1<=#s,'Truncated WAV')
    if id=='fmt ' then fmt=s:sub(start,start+len-1) end
    if id=='data' then data=s:sub(start,start+len-1) end
    i=start+len+len%2
  end
  assert(fmt and data,'Missing WAV chunk')
  local kind,ch,hz,_,align,bits=string.unpack('<I2I2I4I4I2I2',fmt)
  assert((ch==1 or ch==2) and align==ch*bits/8 and align>0 and #data%align==0
    and #data<=393216*align,'Expected mono/stereo up to 393216 frames')
  local n=#data/align
  if kind==1 and (bits==16 or bits==24) then
    local samples={}
    for x in string.gmatch(data,('.'):rep(bits//8)) do
      samples[#samples+1]=string.pack('<f',string.unpack('<i'..(bits//8),x)/2^(bits-1))
    end
    data=table.concat(samples)
  else
    assert(kind==3 and bits==32,'Expected PCM16/24 or float32')
  end
  local body=string.pack('<fff',ch,hz,n)..data
  validate(body)
  return body
end

function M.export(record,path)
  local body=record:sub(17)
  local ch,hz=validate(body)
  local pcm=body:sub(13)
  assert(not r.file_exists(path),'Destination exists')
  local f=assert(io.open(path,'wb'))
  local ok,err=f:write(string.pack('<c4I4c4c4I4I2I2I4I4I2I2c4I4',
    'RIFF',36+#pcm,'WAVE','fmt ',16,3,ch,hz,hz*ch*4,ch*4,32,'data',#pcm),pcm)
  assert(f:close())
  assert(ok,err)
end

-- Only inspect the first effect of our dedicated lab tracks.
function M.record(track)
  local ok,s=r.GetTrackStateChunk(track,'',false)
  assert(ok,'Track chunk unavailable')
  local fx=s:match('<JS ([^ ]+) ')
  if fx~='pf-bank.jsfx' and fx~='pf-ir.jsfx' then return end
  local payload=s:match('<JS [^\n]*\n[^\n]*\n%s*>%s*<JS_SER%s+([^>]+)>')
  if not payload then return end
  local record=decode(payload)
  validate(record:sub(17))
  return record,fx
end

local function create(fx,params,record)
  local idx=r.CountTracks(0)
  r.InsertTrackAtIndex(idx,true)
  local t=assert(r.GetTrack(0,idx))
  local ser=record and ('<JS_SER\n'..encode(record)..'\n>\n') or ''
  local chunk=('<TRACK\nNAME "%s"\nMAINSEND %d 0\n<FXCHAIN\nSHOW 0\nBYPASS 0 0 0\n'..
    '<JS %s ""\n%s\n>\n%sWAK 0 0\n>\n>\n'):format(fx,fx=='pf-bank.jsfx' and 0 or 1,fx,params,ser)
  assert(r.SetTrackStateChunk(t,chunk,false),'Cannot create FX')
  assert(r.TrackFX_GetCount(t)==1 and (not record or M.record(t)==record),'State round trip failed')
  return t
end

function M.reader(record,mode)
  local a,b,c,d=string.unpack('<ffff',record)
  return create('pf-ir.jsfx',('%d %d %d %d %d'):format(a,b,c,d,mode or 0))
end

function M.add(body,shared,mode)
  validate(body)
  if shared then
    for i=0,r.CountTracks(0)-1 do
      local record,fx=M.record(r.GetTrack(0,i))
      if fx=='pf-bank.jsfx' and record:sub(17)==body then
        return M.reader(record,mode),record
      end
    end
  end
  local guid=r.genGuid():gsub('%W','')
  local key=''
  for i=1,24,6 do
    key=key..string.pack('<f',math.max(1,tonumber(guid:sub(i,i+5),16)))
  end
  local record=key..body
  if shared then
    create('pf-bank.jsfx','0',record)
    return M.reader(record,mode),record
  end
  return create('pf-ir.jsfx','0 0 0 0 '..(mode or 0),record),record
end
-- Read only the lab's JS_SER blocks. No project load or script execution.
function M.fromProject(path,index)
  local remaining=index or 1
  local file <close> = assert(io.open(path,'rb'))
  for line in file:lines() do
    local name=line:match('^%s*<JS ([^ ]+) ')
    if name=='pf-bank.jsfx' or name=='pf-ir.jsfx' then
      assert(file:read('l'))
      assert((file:read('l') or ''):match('^%s*>'))
      if (file:read('l') or ''):match('^%s*<JS_SER%s*$') then
        remaining=remaining-1
        if remaining==0 then
          local lines,total={},0
          for row in file:lines() do
            if row:match('^%s*>') then
              local body=decode(table.concat(lines)):sub(17)
              validate(body)
              return body
            end
            total=total+#row
            assert(total<=5000000,'Oversized record')
            lines[#lines+1]=row
          end
        end
      end
    end
  end
  error('No such embedded Pantry asset')
end
return M
