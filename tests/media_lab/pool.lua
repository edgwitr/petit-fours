-- Disposable saved projects only. One Tart or Granita as the first track FX.
local root=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local media=dofile(root..'../../Actions/media.lua')
local r=reaper
local function read(path)
  local f <close> = assert(io.open(path,'rb'))
  return f:read('a')
end

-- Filename is a lookup hint. Compare the entire WAV before reusing it.
local function key(bytes)
  local id=0
  for i=1,#bytes do id=(id*31+bytes:byte(i)) end
  return ('PF-%016x.wav'):format(id)
end

local function put(dir,name,bytes)
  local path=dir..'/'..name
  if not r.file_exists(path) then
    local f=assert(io.open(path,'wb'))
    local ok,err=f:write(bytes)
    assert(f:close())
    assert(ok,err)
  end
  assert(read(path)==bytes,'Conflicting or damaged WAV: '..path)
  return path
end

local function state(t)
  local ok,s=r.GetTrackStateChunk(t,'',false)
  assert(ok)
  local pos=assert(s:match('<FXCHAIN%s()'))
  local a,b,fx=s:find('<JS "?petit%-fours/(%a+)%.jsfx"? [^\n]*\n[^\n]*\n%s*>%s*<JS_SER%s+',pos)
  assert(a and (fx=='slice' or fx=='granita') and not s:sub(pos,a-1):find('<[%u]'))
  local last=assert(s:find('>',b+1,true))
  return media.decode(s:gmatch('[^\r\n]+',b+1)),s:sub(1,b),s:sub(last)
end

local function link(t,path,head,tail)
  local data=string.pack('<fI4',-1,#path)..path..string.rep('\0',-#path%4)
  assert(r.SetTrackStateChunk(t,head..media.encode(data)..'\n'..tail,false))
  assert(state(t)==data,'Linked state rejected')
end

local function extract(t,pool)
  local data,head,tail=state(t)
  local n,hz=string.unpack('<ff',data)
  assert(n>=2 and n<=768000 and n%1==0 and hz>=8000 and hz<=768000 and hz%1==0 and #data==8+4*n)
  local pcm=data:sub(9)
  local name=key(data)
  local path=pool..'/'..name
  if not r.file_exists(path) then media.export({pcm=pcm,ch=1,hz=hz},path) end
  local bytes=read(path)
  assert(#bytes==44+#pcm and bytes:sub(45)==pcm and string.unpack('<I4',bytes,25)==hz)
  return name,bytes,head,tail
end

local function recall(t,preset,pool,dir)
  assert(r.TrackFX_SetPreset(t,0,preset))
  local name,bytes,head,tail=extract(t,pool)
  link(t,put(dir,name,bytes),head,tail)
  return name
end

-- Import once in a disposable track, then use REAPER's Save preset as a new name.
local function pantry(t,folder)
  assert(folder:match('^[%w_-]+$'))
  local dir=r.GetResourcePath()..'/Data/'..folder
  r.RecursiveCreateDirectory(dir,0)
  local name,_,head,tail=extract(t,dir)
  link(t,folder..'/'..name,head,tail)
  return dir..'/'..name
end

local function relocate(t,dir)
  local data,head,tail=state(t)
  local tag,path=string.unpack('<fs4',data)
  local name=assert(path:match('[/\\](PF%-%x+%.wav)$'))
  assert(tag==-1)
  local bytes=read(dir..'/'..name)
  assert(key(string.pack('<ff',(#bytes-44)/4,(string.unpack('<I4',bytes,25)))..bytes:sub(45))==name)
  link(t,dir..'/'..name,head,tail)
end
return {pantry=pantry,recall=recall,relocate=relocate}
