-- Lab only. Convert native mono tape banks before import. Never edit an INI or RPP.
local root=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local media=dofile(root..'../../Actions/media.lua')
local M={}
local titles={['Tart (Sampler)']=true,['Granita (Granular Sampler)']=true}
local function read(path,max)
  local f <close> = assert(io.open(path,'rb'))
  assert(f:seek('end')<=max,'Oversized file')
  f:seek('set')
  return f:read('a')
end

local function name(data)
  local n,hz=string.unpack('<ff',data)
  assert(n>=2 and n<=768000 and n%1==0 and hz>=8000 and hz<=768000 and hz%1==0 and #data==8+4*n,'Invalid tape')
  for i=9,#data,4 do assert(math.abs((string.unpack('<f',data,i)))<math.huge,'Invalid PCM') end
  local id=0
  for i=1,#data do id=id*31+data:byte(i) end
  return ('PF-%016x.wav'):format(id)
end
M.name=name

local function fromWave(path,file)
  local w=read(path,3072044)
  local hz=string.unpack('<I4',w,25)
  local pcm=w:sub(45)
  local data=string.pack('<ff',#pcm/4,hz)..pcm
  assert(name(data)==file and w==media.wavBytes({pcm=pcm,ch=1,hz=hz}),'Invalid Pantry WAV')
  return data,w
end

local function reference(data,folder)
  local tag,path,pos=string.unpack('<fs4',data)
  local file=path:match('^'..folder..'/(PF%-%x+%.wav)$')
  assert(tag==-1 and file and #file==23 and data:sub(pos)==string.rep('\0',-#path%4),'Unexpected Pantry reference')
  return file
end

-- Only write to new files in pre-created test directories. Undo new writes on failure.
local function transaction(fn)
  local created={}
  local function put(path,bytes,reuse)
    if reaper.file_exists(path) then
      assert(reuse and read(path,#bytes)==bytes,'Destination conflict: '..path)
      return
    end
    local f <close> = assert(io.open(path,'wb'))
    created[#created+1]=path
    assert(f:write(bytes))
    assert(f:flush())
    assert(read(path,#bytes)==bytes)
  end
  local ok,result=pcall(fn,put)
  if not ok then
    for _,path in ipairs(created) do assert(os.remove(path)) end
    error(result)
  end
  return result
end

local function folderName(folder)
  assert(folder:match('^%w+$'))
  return folder
end

function M.convert(src,dest,dataDir,folder,pack)
  local dir=dataDir..'/'..folderName(folder)..'/'
  return transaction(function(put)
    local f <close> = assert(io.open(src,'rb'))
    assert(f:seek('end')<=32*1024*1024,'Bank too large')
    f:seek('set')
    local function line() return (assert(f:read('l')):gsub('\r$','')) end
    local title=line()
    assert(titles[title:match('^<REAPER_PRESET_LIBRARY "JS: Petit Fours %- (.+)"$')],'Unsupported product')
    local out={title}
    local seen,size={},0
    while true do
      local preset=line()
      if preset=='>' then break end
      local label=assert(preset:match('^%s*<PRESET `([^`%c]+)`$'))
      assert(not seen[label],'Duplicate preset')
      seen[label]=true
      local raw=media.decode(f:lines())
      local pos=assert(raw:find('\0',1,true))
      local header,data=raw:sub(1,pos),raw:sub(pos+1)
      local slots=assert(header:match('^([^"]+)"([^"]+)"%z$'))
      assert(header==slots..'"'..label..'"\0')
      local count=0
      for v in slots:gmatch('%S+') do
        assert(v=='-' or (tonumber(v) and math.abs(tonumber(v))<math.huge))
        count=count+1
      end
      assert(count==64)
      if pack then
        local file=reference(data,folder)
        data=fromWave(dir..file,file)
      else
        local file=name(data)
        local _,hz=string.unpack('<ff',data)
        put(dir..file,media.wavBytes({pcm=data:sub(9),ch=1,hz=hz}),true)
        local path=folder..'/'..file
        data=string.pack('<fs4',-1,path)..string.rep('\0',-#path%4)
      end
      size=size+#header+#data
      assert(size<=24*1024*1024,'Expanded bank too large')
      out[#out+1]=preset..'\n    '..media.encode(header..data):gsub('\n','\n    ')..'\n  >'
    end
    assert(next(seen) and not f:read(1))
    put(dest,table.concat(out,'\n')..'\n>\n')
    return #out-1
  end)
end

-- Explicit direction. Read a saved RPP before opening it, or collect after saving.
function M.sync(rpp,dataDir,folder,mediaDir,restore)
  local dir=dataDir..'/'..folderName(folder)
  local src,dest=dir,mediaDir
  if restore then src,dest=dest,src end
  return transaction(function(put)
    local f <close> = assert(io.open(rpp,'rb'))
    local done,num={},0
    for line in f:lines() do
      local fx=line:gsub('\\','/'):match('^%s*<JS "?petit%-fours/(%a+)%.jsfx"?%s')
      if fx=='slice' or fx=='granita' then
        assert(f:read('l'))
        assert(assert(f:read('l')):match('^%s*>%s*$'))
        local mark=f:seek()
        if assert(f:read('l')):match('^%s*<JS_SER%s*$') then
          local data=media.decode(f:lines())
          if #data>=8 and string.unpack('<f',data)==-1 and data:sub(9,9+#folder)==folder..'/' then
            local file=reference(data,folder)
            if not done[file] then
              local _,wav=fromWave(src..'/'..file,file)
              put(dest..'/'..file,wav,true)
              done[file],num=true,num+1
            end
          end
        else assert(f:seek('set',mark)) end
      end
    end
    return num
  end)
end
return M
