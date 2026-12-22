-- One owner per project. Independent ReaScripts send ordered requests between
-- defer ticks. ExtState is session-only, never part of the RPP or undo history.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local maxCols
local M={}
local section='PetitFours.Clips'
local function key(project) return tostring(project) end
local function set(id,value) r.SetExtState(section,id,value,false) end
local function get(id) return r.GetExtState(section,id) end

-- A modal dock owns its own input queue, separate from transport requests.
local function input(project) return 'keys.'..key(project) end
function M.forward(project,k)
  local id=input(project)
  local queue=get(id)
  if queue=='' then return false end
  if k>0 and k<128 then set(id,queue..string.char(k)) end
  return true
end

function M.listen(project,modal)
  local id=key(project)
  assert(get(id)=='','Clips already open in this project')
  set(id,'ready')
  local keys=input(project)
  if modal then set(keys,'>') end
  local function receive()
    local queue=get(keys)
    if #queue<2 then return 0 end
    set(keys,'>'..queue:sub(3))
    return queue:byte(2)
  end
  local function close()
    r.DeleteExtState(section,id,false)
    if modal then r.DeleteExtState(section,keys,false) end
  end
  local function poll(selectCell,stop,blocked)
    local queue=get(id)
    if queue=='ready' then return end
    set(id,'ready')
    for row,col in queue:gmatch(' (%d+):(%d+)') do
      row,col=tonumber(row),tonumber(col)
      if row==0 and col==0 then stop() return end
      if not blocked then selectCell(row~=0 and row or nil,col) end
    end
  end
  return poll,close,receive
end

function M.select(choices,n,row,col)
  if row then choices[row]=col
  else for i=1,n do choices[i]=col end end
end

function M.start(tracks,choices,printRow,source)
  local lab=assert(loadfile(dir..'lab.lua'))(tracks,printRow,source)
  local scene,page=1,0
  lab.bases={}
  for lane,i in ipairs(lab.lanes) do lab.bases[i]=lane*lab.bank.stride end
  function lab.publish(restart)
    if restart then scene=scene+1 end
    if lab.queue then return lab.queue(choices,scene) end
    -- Publish the inactive page in one write so a scene changes as a unit.
    page=1-page
    for i,base in pairs(lab.bases) do
      r.gmem_write(base+70+page,choices[i] or 0)
      r.gmem_write(base+72+page,lab.dirs[i] or 0)
    end
    r.gmem_write(1,2*scene+page)
  end
  lab.publish()
  local ok,err=pcall(lab.start,true)
  if not ok then lab.stop() error(err) end
  return lab
end

local function request(row,col)
  local project=r.EnumProjects(-1,'')
  assert(math.type(row)=='integer' and row>=0 and row<=r.CountTracks(project),'Invalid track')
  maxCols=maxCols or dofile(dir..'bank.lua').maxCols
  assert(math.type(col)=='integer' and col>=0 and col<=maxCols,'Invalid column')
  local id=key(project)
  local queue=get(id)
  if queue~='' then
    set(id,queue..(' %d:%d'):format(row,col))
    return
  end
  if col==0 then return end
  local tracks=dofile(dir..'project.lua')(project)
  assert(#tracks>0,'Add a track')
  local choices={}
  M.select(choices,#tracks,row~=0 and row or nil,col)
  local lab=M.start(tracks,choices)
  local poll,close=M.listen(project)
  local function finish()
    if not lab then return end
    close()
    lab.stop()
    lab=nil
  end
  r.atexit(finish)
  local function selectCell(i,j)
    M.select(choices,#tracks,i,j)
    lab.publish(not i)
  end
  local function tick()
    if r.EnumProjects(-1,'')~=project or r.GetPlayState()~=1 or
       r.CountTracks(project)~=#tracks then return finish() end
    for i,t in ipairs(tracks) do
      if r.GetTrack(project,i-1)~=t then return finish() end
    end
    poll(selectCell,finish)
    if not lab then return end
    if lab.pump then lab.pump() end
    r.defer(tick)
  end
  r.defer(tick)
end
function M.launch(track,col)
  assert(track and track>0 and col and col>0,'Use positive track and column numbers')
  request(track,col)
end
function M.scene(col)
  assert(col and col>0,'Use a positive column number')
  request(0,col)
end
function M.stop(track)
  assert(track==nil or track>0,'Use a positive track number')
  request(track or 0,0)
end
return M
