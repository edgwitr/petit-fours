-- Convert native tape banks before import. Never edit an INI or RPP.
local root=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local media=dofile(root..'media.lua')
local M={}
local multi='Multisampler - Rocky Road'
local convolution='Convolution Reverb / IR - Baked Alaska'
local racks={['Rack Synth - Sweets']='sweets',['Modular synth - Patisserie']='patisserie',
  ['Stereo FX rack - Dobos Torte']='dobos-torte'}
local titles={[convolution]=true,[multi]=true,['Sampler - Truffle']=true,['Granular Sampler - Rice Pudding']=true}
local function read(path,max)
  local f <close> = assert(io.open(path,'rb'))
  assert(f:seek('end')<=max,'Oversized file')
  f:seek('set')
  return f:read('a')
end

-- Continue the same byte-wise ID across aligned float32 blocks. Reject
-- exponent 255 (NaN and infinity), including overflow during float packing.
local function extend(id,data)
  for i=1,#data,4 do
    local a,b,c,d=data:byte(i,i+3)
    assert(d&127~=127 or c<128,'Invalid PCM')
    id=(((id*31+a)*31+b)*31+c)*31+d
  end
  return id
end
-- REAPER returns doubles even for channel counts. Start with a Lua integer.
local function seed(ch) return ch==2 and 1 or 0 end
local function filename(id) return ('PF-%016x.wav'):format(id) end
local function name(data,ch)
  ch=ch or 1
  local n,hz=string.unpack('<ff',data)
  assert(n>=2 and n<=(ch==2 and 576000 or 768000) and n%1==0 and hz>=8000 and hz<=768000 and hz%1==0 and #data==8+4*n*ch,'Invalid tape')
  return filename(extend(seed(ch),data))
end
M.name=name

local function fromWave(path,file)
  local w=read(path,4608044)
  local ch,hz=string.unpack('<I2I4',w,23)
  assert(ch==1 or ch==2)
  local pcm=w:sub(45)
  local data=string.pack('<ff',#pcm/(4*ch),hz)..pcm
  assert(name(data,ch)==file:sub(-23) and w==media.wavBytes({pcm=pcm,ch=ch,hz=hz}),'Invalid Pantry WAV')
  return data,w,ch
end

-- Old flat references stay valid. Never accept arbitrary subpaths from a project.
local function relative(path,folder)
  if not path then return end
  local sub,file=path:match('^'..folder..'/(%a+/)([^/]+)$')
  if not sub then sub,file='',path:match('^'..folder..'/([^/]+)$') end
  if not file or #file>200 or file:find('[%c\\:*?"<>|]') then return end
  local prefix,id=file:match('^(.-)(PF%-%x+%.wav)$')
  if id and #id==23 and (prefix=='' or prefix:sub(-3)==' - ') and
      (sub=='' or sub=='IR/' or sub=='Samples/') then return sub..file end
end

local function ensure(dir,sub)
  if reaper.RecursiveCreateDirectory then
    -- Do not recreate a missing external mount when making a category.
    local ok,_,err=os.rename(dir,dir)
    assert(ok or err==13,'Pantry unavailable: '..dir)
    reaper.RecursiveCreateDirectory(dir..'/'..sub,0)
  end
end

local function reference(data,folder)
  local tag,path,pos=string.unpack('<fs4',data)
  local file=relative(path,folder)
  assert(tag==-1 and file and data:sub(pos)==string.rep('\0',-#path%4),'Unexpected Pantry reference')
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

-- Keep the readable stem, with the existing PCM identity at the end.
local function leafName(source,id)
  local stem=(source or ''):gsub('.*[/\\]',''):gsub('%.[^%.]+$','')
  stem=stem:gsub(' %- PF%-%x+$',''):gsub('[%c\\/:*?"<>|]','_'):gsub('^[%. ]+','')
  if stem:match('^PF%-%x+$') then stem='' end
  if #stem>88 then stem=stem:sub(1,utf8.offset(stem,0,89)-1) end
  stem=stem:gsub('[%. ]+$','')
  return stem=='' and id or stem..' - '..id
end

local function store(dir,put,pcm,hz,ch,ir,source,id)
  local sub=ir and 'IR' or 'Samples'
  ensure(dir,sub)
  id=id or name(string.pack('<ff',#pcm/(4*ch),hz)..pcm,ch)
  local leaf=leafName(source,id)
  local base=dir..'/'..sub
  if reaper.EnumerateFiles and not reaper.file_exists(base..'/'..leaf) then
    reaper.EnumerateFiles(base,-1)
    local i=0
    while true do
      local old=reaper.EnumerateFiles(base,i)
      if not old then break end
      if old:sub(-23)==id and relative('Pantry/'..old,'Pantry') then leaf=old break end
      i=i+1
    end
  end
  local file=sub..'/'..leaf
  put(dir..'/'..file,media.wavBytes({pcm=pcm,ch=ch,hz=hz}),true)
  return file
end

local function convertIR(data,folder,dir,put,pack)
  local path,body,cut=media.irLink(data)
  if path then
    local file=assert(relative(path,folder),'Expected a Pantry IR')
    if not pack then return body,data:sub(#body+1) end
    local tape,_,ch=fromWave(dir..file,file)
    local n,hz=string.unpack('<ff',tape)
    assert(n<=393216,'IR too long')
    return body,string.pack('<fffff',7341021,n,hz,ch,cut)..tape:sub(9)..string.pack('<ff',n*ch,7341021)
  end
  local ir,prefix=media.impulse(data)
  if not ir then return data,'' end
  if pack then return prefix,ir.state end
  local link=folder..'/'..store(dir,put,ir.state:sub(21,-9),ir.hz,ir.ch,true)
  local truncated=string.unpack('<f',ir.state,17)
  return prefix,string.pack('<ffs4',7341022,truncated,link)..string.rep('\0',-#link%4)..string.pack('<ff',#link,7341022)
end

local function convertRack(data,host,folder,dir,put,pack)
  local tail=''
  if host~='patisserie' then data,tail=convertIR(data,folder,dir,put,pack) end
  local parts,at={},1
  if host~='dobos-torte' then
    local valid=media.rack(data,function(path,n,hz,ch,start,last)
      local file=path and assert(relative(path,folder),'External sample: import into Pantry first')
      if pack and path then
        local tape,_,channels=fromWave(dir..file,file)
        assert(channels==ch and tape:sub(1,8)==string.pack('<ff',-n,hz),'Changed sample')
        parts[#parts+1]=data:sub(at,start-1)..string.pack('<fff',-n,hz,ch)..tape:sub(9)
        at=last
      elseif not pack and not path then
        local link=folder..'/'..store(dir,put,data:sub(start+12,last-1),hz,ch)
        parts[#parts+1]=data:sub(at,start-1)..string.pack('<fffs4',-n,hz,ch,link)..string.rep('\0',-#link%4)
        at=last
      end
    end)
    assert(valid or not data:find(string.pack('<f',-1801),1,true),'Invalid rack bank')
  end
  return table.concat(parts)..data:sub(at)..tail
end

local function convertMap(data,folder,dir,put,pack)
  local parts,at={},1
  assert(media.multisample(data,function(path,n,hz,ch,start,first,last)
    local file=n<0 and assert(relative(path,folder),'Expected Pantry links')
    if (pack and n>0) or (not pack and n<0) then return end
    parts[#parts+1]=data:sub(at,start-1)
    local pcm=''
    if pack then
      local tape,_,channels=fromWave(dir..file,file)
      assert(channels==ch and tape:sub(1,8)==string.pack('<ff',-n,hz),'Changed tape')
      path,pcm=file:match('[^/]+$'),tape:sub(9)
      path=path:gsub(' %- PF%-%x+%.wav$','.wav')
    else
      path=folder..'/'..store(dir,put,data:sub(first,last-1),hz,ch,false,path)
    end
    parts[#parts+1]=string.pack('<fffs4',-n,hz,ch,path)..string.rep('\0',-#path%4)..pcm
    at=last
  end),'Invalid Rocky Road map')
  parts[#parts+1]=data:sub(at)
  return table.concat(parts)
end

function M.convert(src,dest,dataDir,folder,pack,custom)
  local dir=(custom or dataDir..'/'..folderName(folder))..'/'
  return transaction(function(put)
    local f <close> = assert(io.open(src,'rb'))
    assert(f:seek('end')<=32*1024*1024,'Bank too large')
    f:seek('set')
    local function line() return (assert(f:read('l')):gsub('\r$','')) end
    local title=line()
    local product=title:match('^<REAPER_PRESET_LIBRARY "JS: Petit Fours (.+)"$')
    assert(titles[product] or racks[product],'Unsupported product')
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
      local suffix='"'..label..'"\0'
      assert(header:sub(-#suffix)==suffix)
      local slots=header:sub(1,-#suffix-1)
      -- REAPER stores the amp_models file selector as a quoted name in the slider row.
      local selector=({[convolution]=5,['dobos-torte']=12,sweets=15})[racks[product] or product]
      if selector then
        local before,after=slots:match('^([^"]*)"[^"%c]*"([^"]*)$')
        if before then
          local _,n=before:gsub('%S+','')
          assert(n+1==selector and before:match('%s$') and after:match('^%s'))
          slots=before..'-'..after
        end
      end
      local count=0
      for v in slots:gmatch('%S+') do
        assert(v=='-' or (tonumber(v) and math.abs(tonumber(v))<math.huge))
        count=count+1
      end
      assert(count==64)
      if racks[product] then
        data=convertRack(data,racks[product],folder,dir,put,pack)
      elseif product==convolution then
        local prefix,tail=convertIR(data,folder,dir,put,pack)
        assert(prefix=='','Invalid Baked Alaska state')
        data=tail
      elseif product==multi then
        data=convertMap(data,folder,dir,put,pack)
      elseif string.unpack('<f',data)==-1 then
        local file=reference(data,folder)
        if pack then
          local tape,_,ch=fromWave(dir..file,file)
          assert(ch==1,'Mono tape required')
          data=tape
        end
      else
        local n,hz=string.unpack('<ff',data)
        assert(#data==8+4*n)
        if n>0 then
          local id=name(data)
          if not pack then
            local file=store(dir,put,data:sub(9),hz,1,false,nil,id)
            local path=folder..'/'..file
            data=string.pack('<fs4',-1,path)..string.rep('\0',-#path%4)
          end
        end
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

-- Tape links start with -1. Maps and racks can contain multiple kinds of media.
local function references(rpp,folder)
  local f <close> = assert(io.open(rpp,'rb'))
  local files={}
  for line in f:lines() do
    local fx=line:match('^%s*<JS "?petit%-fours[/\\]([%a-]+)%.jsfx"?%s')
    if fx=='truffle' or fx=='rice-pudding' or fx=='rocky-road' or fx=='patisserie' or media.irHosts[fx] then
      assert(f:read('l'))
      assert(assert(f:read('l')):match('^%s*>%s*$'))
      if assert(f:read('l')):match('^%s*<JS_SER%s*$') then
        local mark=f:seek()
        local function collect(path)
          local file=relative(path,folder)
          if file then files[file]=true end
        end
        if media.irHosts[fx] or fx=='patisserie' then
          local data=media.decode(f:lines())
          if media.irHosts[fx] then
            local path,body=media.irLink(data)
            collect(path)
            if not body and fx=='sweets' then body=select(2,media.impulse(data)) end
            data=body or data
          end
          if fx=='sweets' or fx=='patisserie' then media.rack(data,collect) end
        elseif fx=='rocky-road' then
          media.multisample(media.decode(f:lines()),function(path,n)
            if n<0 then collect(path) end
          end)
        elseif assert(f:read('l')):match('^%s*AACAv') then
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
function M.sync(rpp,dataDir,folder,mediaDir,restore,custom)
  local dir=custom or dataDir..'/'..folderName(folder)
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
        assert(read(src..'/'..file,4608044)==read(target,4608044),'Destination conflict: '..target)
      else
        local _,wav=fromWave(src..'/'..file,file)
        if (not custom or not toPool) and reaper.RecursiveCreateDirectory then reaper.RecursiveCreateDirectory(dest,0) end
        local sub=file:match("^(%a+)/")
        if sub then ensure(dest,sub) end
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
local function location()
  local path=r.GetExtState('PetitFours','PantryPath')
  if path~='' then return path end
end

local function signal()
  -- Notify missing links only after a verified write.
  r.gmem_attach('PetitFoursTheme')
  r.gmem_write(2,r.gmem_read(2)+1)
end
function M.project(path)
  local parent=assert(path:match('^(.*[/\\])[^/\\]+$'),'Save the project first')
  local n,restored=M.sync(path,r.GetResourcePath()..'/Data','Pantry',parent..'Media',nil,location())
  if restored>0 then signal() end
  return n,restored
end

function M.bank(src,pack)
  local stem=assert(src:match('^(.*)%.[rR][pP][lL]$'),'Choose a .rpl file')
  local dest=stem..(pack and ' - Portable.rpl' or ' - Pantry.rpl')
  local data=r.GetResourcePath()..'/Data'
  if not pack and not location() then r.RecursiveCreateDirectory(data..'/Pantry',0) end
  local n=M.convert(src,dest,data,'Pantry',pack,location())
  if not pack then signal() end
  return dest,n
end

-- The GUI publishes already decoded samples. Never open a path supplied by a drop request.
-- 3 enabled, 4 ticket, 5 status, 6..8 dimensions, 9 deadline, 33 category, 34 byte count,
-- 40..940 UTF-8 directory, 1024..1153023 interleaved PCM, 1153024 onwards basename/result. Per slot.
local stride,capacity=1154048,6
-- One slice per defer tick across all six slots. Pack in batches so that a
-- long stereo file does not allocate one Lua string per sample.
local batch=512
local format='<'..('f'):rep(batch)
local function receive(base,job)
  local function get(i) return r.gmem_read(base+i) end
  local function set(i,v) r.gmem_write(base+i,v) end
  local ticket=get(4)
  if ticket==0 or get(5)~=1 then return end
  local ok,file=pcall(function()
    if not job or job.ticket~=ticket then
      local n,hz,ch=get(6),get(7),get(8)
      assert((ch==1 or ch==2) and n%1==0 and n>=2 and n<=(ch==1 and 768000 or 576000))
      assert(hz>=8000 and hz<=768000 and hz%1==0)
      local bytes={}
      for i=1,math.min(255,get(34)) do bytes[i]=string.char(get(1153023+i)%256) end
      local source=table.concat(bytes)
      job={ticket=ticket,hz=hz,ch=ch,ir=get(33)==1,source=utf8.len(source) and source or '',
        count=n*ch,offset=0,blocks={},id=extend(seed(ch),string.pack('<ff',n,hz))}
    end
    local part,blocks={},{}
    local last=math.min(job.count,job.offset+32768)
    local sample=r.gmem_read
    for start=job.offset,last-1,batch do
      local size=math.min(batch,last-start)
      for i=1,size do part[i]=sample(base+1023+start+i) end
      local fmt=size==batch and format or '<'..('f'):rep(size)
      blocks[#blocks+1]=string.pack(fmt,table.unpack(part,1,size))
    end
    local chunk=table.concat(blocks)
    job.id=extend(job.id,chunk)
    job.blocks[#job.blocks+1]=chunk
    job.offset=last
    if get(4)~=ticket or get(5)~=1 then return end
    if last<job.count then
      set(9,r.time_precise()+5)
      return
    end
    local dir=location()
    if not dir then
      dir=r.GetResourcePath()..'/Data/Pantry'
      r.RecursiveCreateDirectory(dir,0)
    end
    return transaction(function(put)
      return store(dir,put,table.concat(job.blocks),job.hz,job.ch,job.ir,job.source,filename(job.id))
    end)
  end)
  if get(4)~=ticket or get(5)~=1 then return end
  if ok and not file then return job end
  if ok then
    local leaf=file:match('[^/]+$')
    set(34,#leaf)
    for i=1,#leaf do set(1153023+i,leaf:byte(i)) end
    set(5,2)
  else
    set(5,-1)
    r.ShowConsoleMsg('Pantry • keeping original link: '..tostring(file)..'\n')
  end
end

-- Save via REAPER and collect the exact file before returning to the caller.
function M.save(as)
  local proj,prior=r.EnumProjects(-1,'')
  assert(proj and r.GetPlayStateEx(proj)==0,'Stop playback before collecting media')
  r.gmem_attach('PetitFoursTheme')
  if r.gmem_read(3)~=0 then
    for i=0,capacity-1 do
      local base=i*stride
      assert(r.gmem_read(base+4)==0 or r.time_precise()>r.gmem_read(base+9),'Finish the current drop first')
    end
  end
  if as then r.Main_OnCommand(40022,0) else r.Main_SaveProject(proj,false) end
  local current,path=r.EnumProjects(-1,'')
  if current~=proj or path=='' or (as and path==prior) or r.IsProjectDirty(proj)~=0 then return end
  return M.project(path)
end

function M.saveAction(as)
  local ok,err=pcall(M.save,as)
  if not ok then r.ShowMessageBox(tostring(err),'Pantry • Collection incomplete',0) end
end

function M.watch()
  local key='PantryOwner'
  local owner=r.genGuid()
  r.SetExtState('PetitFours',key,owner,false)
  r.gmem_attach('PetitFoursTheme')
  local path=location() or ''
  local set=r.gmem_write
  set(3,0)
  for i=1,#path do set(40+i,path:byte(i)) end
  set(40,#path)
  set(3,1)
  signal()
  local known,nextCheck,cursor,jobs={},0,0,{}
  local function sync(path,quiet)
    local ok,err=pcall(M.project,path)
    if not ok and not quiet then r.ShowConsoleMsg('Pantry • '..path..'\n'..tostring(err)..'\n') end
    return ok
  end
  r.atexit(function()
    if r.GetExtState('PetitFours',key)~=owner then return end
    set(3,0)
    -- A final Save or Save As may have happened after the last defer tick.
    local seen={}
    local function flush(file)
      if file:lower():match('%.rpp$') and not seen[file] then
        seen[file]=true
        sync(file)
      end
    end
    local i=0
    while true do
      local proj,file=r.EnumProjects(i,'')
      if not proj then break end
      flush(file)
      i=i+1
    end
    for _,old in pairs(known) do flush(old.path) end
  end)
  local function tick()
    local now=r.time_precise()
    local current=r.GetExtState('PetitFours',key)
    if current~=owner then
      if current=='' then set(3,0) end
      return
    end
    -- Drop abandoned buffers even if no replacement arrives.
    for _=1,capacity do
      local base=cursor*stride
      cursor=(cursor+1)%capacity
      if r.gmem_read(base+5)==1 and r.gmem_read(base+4)~=0 and now<r.gmem_read(base+9) then
        jobs[base]=receive(base,jobs[base])
        break
      end
      jobs[base]=nil
    end
    if now>=nextCheck then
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
        local item={path=path,rev=rev,dirty=dirty}
        if not old or old.path~=path or (not dirty and (old.dirty or old.rev~=rev)) then
          item.due=now
        else
          item.due,item.failures=old.due,old.failures
        end
        if item.due and now>=item.due and path:lower():match('%.rpp$') and r.GetPlayStateEx(proj)==0 then
          -- Retry transient file errors without rescanning permanent conflicts forever.
          local failures=item.failures or 0
          item.due,item.failures=nil,nil
          if not sync(path,failures==1 or failures==2) and failures<3 then
            item.due,item.failures=r.time_precise()+4^failures,failures+1
          end
        end
        active[proj]=item
      end
      known=active
    end
    r.defer(tick)
  end
  tick()
end
return M
