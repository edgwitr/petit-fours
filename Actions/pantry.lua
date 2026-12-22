-- Convert native mono tape banks before import. Never edit an INI or RPP.
local root=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local media=dofile(root..'media.lua')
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

-- Only write to new files. Undo new writes on failure.
local function transaction(fn)
  local created={}
  local function put(path,bytes,reuse)
    if reaper.file_exists(path) then
      assert(reuse and read(path,#bytes)==bytes,'Destination conflict: '..path)
      return
    end
    local tmp=path..'.pf-part'
    assert(not reaper.file_exists(tmp),'Check temporary file: '..tmp)
    local f=assert(io.open(tmp,'wb'))
    created[#created+1]=tmp
    local ok,err=f:write(bytes)
    assert(f:close())
    assert(ok,err)
    assert(read(tmp,#bytes)==bytes and not reaper.file_exists(path))
    assert(os.rename(tmp,path))
    created[#created]=path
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

-- Read only link records, not embedded PCM. Accept line wrapping in external paths.
local function references(rpp,folder)
  local f <close> = assert(io.open(rpp,'rb'))
  local files={}
  for line in f:lines() do
    local fx=line:match('^%s*<JS "?petit%-fours[/\\](%a+)%.jsfx"?%s')
    if fx=='slice' or fx=='granita' then
      assert(f:read('l'))
      assert(assert(f:read('l')):match('^%s*>%s*$'))
      if assert(f:read('l')):match('^%s*<JS_SER%s*$') then
        local mark=f:seek()
        if assert(f:read('l')):match('^%s*AACAv') then
          assert(f:seek('set',mark))
          local data=media.decode(f:lines())
          if data:sub(9,9+#folder)==folder..'/' then files[reference(data,folder)]=true end
        end
      end
    end
  end
  return files
end

-- restore=nil reconciles both directions. Never overwrite conflicting files.
function M.sync(rpp,dataDir,folder,mediaDir,restore)
  local dir=dataDir..'/'..folderName(folder)
  local restored=0
  local count=transaction(function(put)
    local num=0
    for file in pairs(references(rpp,folder)) do
      local toPool=restore
      if toPool==nil then toPool=not reaper.file_exists(dir..'/'..file) end
      local src,dest=dir,mediaDir
      if toPool then src,dest=dest,src end
      local target=dest..'/'..file
      if reaper.file_exists(target) then
        assert(read(src..'/'..file,3072044)==read(target,3072044),'Destination conflict: '..target)
      else
        local _,wav=fromWave(src..'/'..file,file)
        if reaper.RecursiveCreateDirectory then reaper.RecursiveCreateDirectory(dest,0) end
        if toPool then restored=restored+1 end
        put(target,wav,true)
      end
      num=num+1
    end
    return num
  end)
  return count,restored
end

local r=reaper
local function signal()
  -- Same named memory as both instruments. No PCM or project data here.
  r.gmem_attach('PetitFoursTheme')
  r.gmem_write(2,r.gmem_read(2)+1)
end
function M.project(path)
  local parent=assert(path:match('^(.*[/\\])[^/\\]+$'),'Save the project first')
  local n,restored=M.sync(path,r.GetResourcePath()..'/Data','Pantry',parent..'Media')
  if restored>0 then signal() end
  return n,restored
end

function M.bank(src,pack)
  local stem=assert(src:match('^(.*)%.[rR][pP][lL]$'),'Choose a .rpl file')
  local dest=stem..(pack and ' - Portable.rpl' or ' - Pantry.rpl')
  local data=r.GetResourcePath()..'/Data'
  if not pack then r.RecursiveCreateDirectory(data..'/Pantry',0) end
  local n=M.convert(src,dest,data,'Pantry',pack)
  if not pack then signal() end
  return dest,n
end

function M.watch()
  local key='PantryOwner'
  local owner=r.genGuid()
  r.SetExtState('PetitFours',key,owner,false)
  local known,nextCheck={},0
  local function tick()
    local now=r.time_precise()
    if now>=nextCheck then
      if r.GetExtState('PetitFours',key)~=owner then return end
      nextCheck=now+0.3
      local active={}
      local i=0
      while true do
        local proj,path=r.EnumProjects(i,'')
        if not proj then break end
        i=i+1
        local rev=r.GetProjectStateChangeCount(proj)
        local dirty=r.IsProjectDirty(proj)~=0
        local old=known[proj]
        local pending=not old or old.path~=path or old.pending or
          (not dirty and (old.dirty or old.rev~=rev))
        if pending and path:lower():match('%.rpp$') and r.GetPlayStateEx(proj)==0 then
          local ok,err=pcall(M.project,path)
          if not ok then r.ShowConsoleMsg('Pantry • '..path..'\n'..tostring(err)..'\n') end
          pending=false
        end
        active[proj]={path=path,rev=rev,dirty=dirty,pending=pending}
      end
      known=active
    end
    r.defer(tick)
  end
  tick()
end
return M
