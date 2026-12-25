-- Run on a fresh ganache_hosts.py --pantry project in REAPER. Only this
-- disposable project is saved. No installation, user pool or global watcher.
local r=reaper
local function read(path)
  local f <close> = assert(io.open(path,'rb'))
  return f:read('a')
end
local project,path=r.EnumProjects(-1,'')
local dir=assert(path:match('^(.*/Walls%-[%w_]+/)Walls%.RPP$'),'Open the Pantry Walls fixture')
local scope=read(dir..'scope')
assert(scope:match('^PFWalls[%w_]+$') and not r.file_exists(dir..'results'))
local function write(name,bytes)
  assert(not r.file_exists(dir..name))
  local f <close> = assert(io.open(dir..name,'wb'))
  assert(f:write(bytes))
end
local hosts={'ganache','assort','charlotte'}
for _,host in ipairs(hosts) do
  local name=host..'-walls-check.jsfx'
  assert(read(path):find(name,1,true) and read(dir..'Effects/'..name):find('gmem='..scope,1,true))
end
local owner,tick
local log={}
local api=setmetatable({
  gmem_attach=function() r.gmem_attach(scope) end,
  SetExtState=function(_,_,v) owner=v end,
  GetExtState=function(_,key) return key=='PantryOwner' and owner or dir..'Pool' end,
  ShowConsoleMsg=function(msg) log[#log+1]=msg end,
  EnumProjects=function() end,
  defer=function(fn) tick=fn end,
  atexit=function() end,
},{__index=r})
local root=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../../Actions/'
local pantry=assert(loadfile(root..'pantry.lua','t',setmetatable({reaper=api},{__index=_G})))()
local now,get,set=r.time_precise,r.gmem_read,r.gmem_write
local start=now()
local function report(fmt,...) log[#log+1]=fmt:format(...) end
local function save()
  assert(r.EnumProjects(-1,'')==project and r.GetPlayStateEx(project)==0)
  r.Main_SaveProject(project,false)
  assert(r.IsProjectDirty(project)==0)
  return read(path)
end
local function ready(v) return get(950)==v and get(951)==v and get(952)==v end
local function run()
  pantry.watch()
  while not ready(1) do coroutine.yield() end
  -- Force reselection after one slice in each occupied slot.
  local tickets={}
  for i=0,2 do
    tickets[i]=get(4+i*1154048)
    assert(tickets[i]~=0)
    tick()
  end
  set(953,1)
  for i=0,2 do
    local b=i*1154048
    while get(b+4)==tickets[i] or get(b+5)~=1 do coroutine.yield() end
  end
  report('3 new tickets after mid-transfer reselection')
  write('pending.rpp',save())
  local count,max,total=0,0,0
  while not ready(2) do
    local at=now()
    tick()
    local ms=1000*(now()-at)
    max=math.max(max,ms)
    total=total+ms
    count=count+1
    coroutine.yield()
  end
  report('3 hosts: %d ticks, %.3f ms total, %.3f ms max',count,total,max)
  local text=save()
  -- Use canonical FX names in a separate copy for the product RPP scanner.
  for _,host in ipairs(hosts) do
    local n
    text,n=text:gsub(host..'%-walls%-check%.jsfx','petit-fours/'..host..'.jsfx')
    assert(n>=1)
  end
  write('collect.rpp',text)
  local at=now()
  assert(pantry.project(dir..'collect.rpp')==1)
  report('collect %.3f ms',1000*(now()-at))
  r.RecursiveCreateDirectory(dir..'Moved',0)
  at=now()
  local n,restored=pantry.sync(dir..'collect.rpp',dir..'Moved','Pantry',dir..'Media')
  assert(n==1 and restored==1)
  report('restore %.3f ms',1000*(now()-at))
  -- Direct producer in the same private memory. Time only the real deferred
  -- watcher and its disk operations, excluding stimulus and result checking.
  local stride=1154048
  for _,test in ipairs({{1,96000},{1,384000},{6,576000}}) do
    local slots,frames=table.unpack(test)
    for slot=0,slots-1 do
      local b=slot*stride
      assert(get(b+4)==0)
      for i=0,frames-1 do
        set(b+1024+2*i,(slot+2)/8)
        set(b+1025+2*i,-0.5)
        if i%65536==0 then coroutine.yield() end
      end
      set(b+6,frames) set(b+7,48000) set(b+8,2) set(b+33,slots==1 and 1 or 0) set(b+34,0)
    end
    local first=now()
    for slot=0,slots-1 do
      local b=slot*stride
      set(b+4,slot+1) set(b+9,first+5) set(b+5,1)
    end
    count,max,total=0,0,0
    local remaining,final
    repeat
      coroutine.yield()
      at=now()
      tick()
      final=1000*(now()-at)
      total=total+final
      max=math.max(max,final)
      count=count+1
      remaining=0
      for slot=0,slots-1 do
        local b=slot*stride
        if get(b+5)==1 then
          assert(now()<get(b+9),'Expired transfer')
          remaining=remaining+1
        else assert(get(b+5)==2) end
      end
    until remaining==0
    report('%d x %d frames: %d ticks, %.3f ms total, %.3f ms max, %.3f ms final, %.3f ms elapsed',
      slots,frames,count,total,max,final,1000*(now()-first))
    for slot=0,slots-1 do
      local b,bytes=slot*stride,{}
      for i=1,get(b+34) do bytes[i]=string.char(get(b+1153023+i)) end
      local sub=slots==1 and 'IR/' or 'Samples/'
      assert(read(dir..'Pool/'..sub..table.concat(bytes)):sub(45)==string.pack('<ff',(slot+2)/8,-0.5):rep(frames))
      set(b+5,0) set(b+4,0)
    end
  end
end
local worker=coroutine.create(run)
local function advance()
  local ok,err=coroutine.resume(worker)
  if ok and coroutine.status(worker)~='dead' and now()-start<30 then return r.defer(advance) end
  set(3,0)
  report('%s',ok and coroutine.status(worker)=='dead' and 'PASS' or
    debug.traceback(worker,tostring(err or ('Timeout '..get(950)..' '..get(951)..' '..get(952)))))
  write('results',table.concat(log,'\n')..'\n')
end
advance()
