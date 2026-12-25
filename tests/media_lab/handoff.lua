-- Run only on the private Handoff.RPP after importing Mixed.rpl.
local r=reaper
local project,path=r.EnumProjects(-1,'')
local native=path:match('^(.*/Handoff%-[%w_]+/)Copy/Handoff%.RPP$')
local dir=native or assert(path:match('^(.*/Handoff%-[%w_]+/)Handoff%.RPP$'))
local result=dir..(native and 'native' or 'results')
local function read(file)
  local f <close> = assert(io.open(file,'rb'))
  return f:read('a')
end
local scope=read(dir..'scope')
local track=r.GetTrack(project,0)
assert(scope:match('^PFHandoff[%w_]+$') and r.CountTracks(project)==1 and
  read(path):find(scope..'.jsfx',1,true) and not r.file_exists(result))
local function stopped()
  assert(r.EnumProjects(-1,'')==project and r.GetPlayStateEx(project)==0)
end
local function log(line)
  local f <close> = assert(io.open(result,'a'))
  f:write(line,'\n')
end
local root=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../../Actions/'
local api=setmetatable({
  gmem_attach=function() r.gmem_attach(scope) end,
  GetExtState=function() return dir..'Pool' end,
},{__index=r})
local pantry=assert(loadfile(root..'pantry.lua','t',setmetatable({reaper=api},{__index=_G})))()
local media=dofile(root..'media.lua')
local collect=pantry.project
function pantry.project(file)
  -- Only rewrite the private product name in a separate scanner copy.
  local target=assert(file:match('^(.*[/\\])[^/\\]+$'))
  assert((target==dir..'Copy/' or target==dir..'Edit/' or target==dir..'Close/') and not r.file_exists(target..'scan.rpp'),file)
  local text,n=read(file):gsub(scope..'%.jsfx','petit-fours/charlotte.jsfx')
  assert(n==1)
  do
    local f <close> = assert(io.open(target..'scan.rpp','wb'))
    f:write(text)
  end
  return collect(target..'scan.rpp')
end
local function standard()
  stopped()
  assert(read(dir..'results'):find('PASS'))
  local owner,tick
  function api.SetExtState(_,_,v) owner=v end
  function api.GetExtState(_,key) return key=='PantryOwner' and owner or dir..'Pool' end
  function api.defer(f) tick=f end
  function api.atexit() end
  function api.EnumProjects(i)
    if i~=0 then return end
    local p,file=r.EnumProjects(-1,'')
    if p==project then return p,file end
  end
  local seen={}
  local scan=pantry.project
  function pantry.project(file)
    if file~=path then seen[file]=scan(file) end
  end
  pantry.watch()
  for _,name in ipairs({'Edit','Close'}) do
    stopped()
    local folder=dir..name..'/'
    local file=folder..'Handoff.RPP'
    assert(not r.file_exists(file))
    r.RecursiveCreateDirectory(folder,0)
    r.Main_SaveProjectEx(project,file,8)
    local p,current=r.EnumProjects(-1,'')
    assert(p==project and current==file and r.IsProjectDirty(p)==0,current)
    if name=='Edit' then
      r.MarkProjectDirty(p)
      local start=r.time_precise()
      while not seen[file] and r.time_precise()-start<3 do tick() coroutine.yield() end
      assert(seen[file]==2 and r.IsProjectDirty(p)~=0)
      log('Edit: 2 collected while dirty')
    else
      r.Main_OnCommand(40860,0) -- Close this saved test tab before the next poll.
      assert(r.EnumProjects(-1,'')~=project)
      tick()
      log('Closed before poll: '..(seen[file] or 0)..' collected')
    end
  end
  r.gmem_write(3,0)
end
local function run()
  if native then return standard() end
  r.gmem_attach(scope)
  local bank <close> = assert(io.open(dir..'Mixed.rpl'))
  bank:read('l')
  for _,label in ipairs({'QA Embedded','QA Sample link','QA IR link','QA Linked'}) do
    stopped()
    assert(bank:read('l'):find(label,1,true))
    local raw=media.decode(bank:lines())
    local expected=raw:sub(raw:find('\0',1,true)+1)
    assert(r.TrackFX_SetPreset(track,0,label),label)
    for i=1,6 do coroutine.yield() end
    stopped()
    local get=r.gmem_read
    log(('%s sample %d IR %d active %d'):format(label,get(950),get(951),get(952)))
    assert(get(950)==48000 and get(951)==48000 and get(952)==1)
    r.Main_SaveProject(project,false)
    local data=assert(read(path):match('<JS_SER%s+([^>]+)>'))
    local actual=media.decode((data..'\n>'):gmatch('[^\r\n]+'))
    assert(expected==actual,('State %d vs %d'):format(#expected,#actual))
  end
  stopped()
  local count=pantry.save(true)
  assert(count==2,'Save into Copy/ under this fixture')
  r.MarkProjectDirty(project)
  log('PASS Save As collected both before editing resumed')
end
local worker=coroutine.create(run)
local function advance()
  local ok,err=coroutine.resume(worker)
  if not ok then return log(debug.traceback(worker,err)) end
  if coroutine.status(worker)~='dead' then r.defer(advance) end
end
advance()
