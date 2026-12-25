-- Shared transport and player setup for the dock and the automated fixtures.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local project,path=r.EnumProjects(-1,'')
local tracks,printRow,source=...
local state=r.GetPlayState()
assert(state==0 or state==1 and not source and not printRow,'Stop recording or paused playback first')
local meter=dofile(dir..'meter.lua')
local bank=dofile(dir..'bank.lua')
local preview=not tracks
local lab
if source then
  lab=source(project,path,bank)
else
  tracks=dofile(dir..'project.lua')(project,tracks)
  local folder=path:match('^(.+)[/\\]')
  lab={tracks=tracks,rows=dofile(dir..'clips.lua').read(tracks,folder,bank)}
end
lab.bank,lab.project=bank,project
if preview then return lab end
tracks=lab.tracks
local rows=lab.rows
r.gmem_attach('PetitFoursClipLab4')
local read,write=r.gmem_read,r.gmem_write
assert(read(0)==0,'Clip Lab already running')
lab.joined=state==1
write(6,lab.joined and 1 or 0)
write(1,0) -- Automated plans use the individual lane addresses.
local session=math.random(1,16777215)
local reserve=printRow and 2*bank.printFrames or lab.reserve
local map=source and {0,0,4,4} or meter.map(project)
bank.maxMeasure=0
for i=3,#map,4 do bank.maxMeasure=math.max(bank.maxMeasure,map[i]/map[i+1]) end
local lanes,at,scale=bank.layout(rows,not source,(reserve or 0)+#map)
local address=bank.capacity-(reserve or 0)-#map
write(9,address)
write(10,#map)
for j,value in ipairs(map) do write(address+j-1,value) end
if printRow then
  local cursor=r.GetCursorPosition()
  lab.printSeconds=meter.time(meter.at(cursor)+4)-cursor
  write(11,lab.printSeconds)
  assert(rows[printRow].audio or rows[printRow].midi,'Choose a track with a playing cell')
  write(2,bank.capacity-reserve)
  write(3,0)
  write(5,bank.printFrames)
end
local players,flags=lab.players or {},{}
lab.lanes=lanes
local cache={}
local stretch=not source and dofile(dir..'stretch.lua')(lab,function(size)
  if at+size>address then return end
  local block=at
  at=at+size
  return block
end)
lab.stretch=stretch
lab.dirs,lab.versions={},{}
for lane,i in ipairs(lanes) do
  local row,t=rows[i],tracks[i]
  flags[t]=r.GetMediaTrackInfo_Value(t,'I_PERFFLAGS')
  local base=lane*bank.stride
  for k=8,13 do write(base+k,0) end
  write(base+2,0)
  for k=18,23 do write(base+k,0) end
  for k=76,79 do write(base+k,0) end
  for _,k in ipairs{64,65,74,75} do write(base+k,0) end
  if row.width>0 then
    lab.buffers=lab.buffers or {}
    local size=5+2*row.width
    lab.buffers[i]={at,at+size,at+size*2}
    at=at+size*3
  end
  write(base+14,row.folder and 1 or 0)
  write(base+13,row.midi and row.audio and 1 or 0)
  if lab.load then at=lab.load(i,lane,at,scale)
  else at=bank.load(row,lane,at,scale,cache,stretch) end
  write(base,lane)
  for j=0,3 do write(base+34+4*j,-1) end
end
if lab.buffers then dofile(dir..'stream.lua')(lab) end
-- Append immutable directories. A move spanning two rows must fit as a unit.
local directories={}
function lab.stage(content)
  local changed,finish={},at
  for i,row in ipairs(content) do
    local original=rows[i]
    if row~=original and not directories[row] then
      changed[i]=row
      finish=finish+1+3*#row
      for _,clip in ipairs(row) do
        if clip.count and not original.audio or #clip>0 and not original.midi then return false end
        if clip.page and bank.pageWidth(clip)>(original.width or 0) then return false end
        if not clip.page and not cache[bank.identity(clip)] then
          local frames=clip.count and math.floor(clip.count*scale)
          if frames==0 then return false end
          finish=finish+(frames and 2*frames or 6*#clip)
        end
      end
    end
  end
  if finish>math.min(address,bank.capacity) then return false end
  for i,row in pairs(changed) do
    write(at,#row)
    directories[row],lab.versions[at]=at,row
    at=bank.load(row,nil,at+1,scale,cache,stretch)
  end
  for i,row in ipairs(content) do lab.dirs[i]=directories[row] end
  return true
end
local stopped=false
local inserted={}
local function visit(t,players,fn)
  local function chain(offset,count)
    for i=count-1,0,-1 do
      local fx=offset+i
      if players.ids[r.TrackFX_GetFXGUID(t,fx)] then fn(t,fx) end
    end
  end
  chain(0,r.TrackFX_GetCount(t))
  if players.input then chain(0x1000000,r.TrackFX_GetRecCount(t)) end
end
-- A native Undo can remove the FX independently of the running script.
function lab.intact()
  for t,group in pairs(inserted) do
    local found=0
    visit(t,group,function() found=found+1 end)
    if found~=group.count then return false end
  end
  return true
end
local function stop()
  if stopped then return end
  stopped=true
  if read(0)==session then write(0,0) end
  if not r.ValidatePtr(project,'ReaProject*') then return end
  if not lab.joined and r.GetPlayStateEx(project)==1 then r.OnStopButtonEx(project) end
  for _,v in ipairs(players) do
    if r.ValidatePtr2(project,v[1],'MediaTrack*') and r.TrackFX_GetParam(v[1],v[2],1)==session then
      r.TrackFX_SetParam(v[1],v[2],1,v[3])
    end
  end
  for t,group in pairs(inserted) do
    if r.ValidatePtr2(project,t,'MediaTrack*') then
      visit(t,group,r.TrackFX_Delete)
    end
  end
  for t,oldFlags in pairs(flags) do
    if r.ValidatePtr2(project,t,'MediaTrack*') and oldFlags&2==0 then
      local now=r.GetMediaTrackInfo_Value(t,'I_PERFFLAGS')
      if now&2~=0 then r.SetMediaTrackInfo_Value(t,'I_PERFFLAGS',now&~2) end
    end
  end
  if lab.restore then lab.restore() end
end

-- Follow REAPER's arm and monitor switches even when a key is held.
local inputs={}
local function monitor()
  for t,addr in pairs(inputs) do
    if r.ValidatePtr2(project,t,'MediaTrack*') then
      local input=r.GetMediaTrackInfo_Value(t,'I_RECINPUT')
      local enabled=input>=0 and input&4096~=0 and r.GetMediaTrackInfo_Value(t,'I_RECARM')==1
        and r.GetMediaTrackInfo_Value(t,'I_RECMON')~=0
      write(addr,enabled and input+1 or 0)
    end
  end
end

-- Only read the native loop. The audio thread owns clip time.
local version
local function transport()
  local revision=r.GetProjectStateChangeCount and r.GetProjectStateChangeCount(project)
  if not source and revision~=version then
    if version then
      local current=meter.map(project)
      for i=1,math.max(#map,#current) do
        assert(map[i]==current[i],'Meter map changed. Restart Waffle playback.')
      end
    end
    version=revision
  end
  local a,b=0,0
  if r.GetSetRepeatEx(project,-1)==1 then
    a,b=r.GetSet_LoopTimeRange2(project,false,true,0,0,false)
  end
  write(7,meter.at(a))
  write(8,meter.at(b))
end
function lab.position()
  local q=meter.at(r.GetPlayPosition())
  local base=bank.stride
  if source or #lanes==0 or read(base+2)==0 then return q,0 end
  -- Compensate output latency even when the render cursor has already wrapped.
  local delta=q-read(base+78)
  local len=read(8)-read(7)
  if len>0 and delta>len/2 then delta=delta-len end
  return read(base+77)+delta,read(base+79)
end

local function start()
  assert(read(0)==0,'Clip Lab already running')
  if not source then
    for lane,i in ipairs(lanes) do
      local t=tracks[i]
      local group={ids={},count=0}
      inserted[t]=group
      local function insert(player,index,mode,input)
        local fx=r.TrackFX_AddByName(t,'JS: Petit Fours Clip Lab ('..player..' test) - Waffle',input or false,input and -1 or -1000-index)
        assert(fx>=0,'Install Petit Fours Clip Lab players')
        if input then
          fx=fx|0x1000000
          group.input=true
        end
        group.ids[r.TrackFX_GetFXGUID(t,fx)]=true
        group.count=group.count+1
        if mode then assert(r.TrackFX_SetParam(t,fx,mode,1)) end
        assert(r.TrackFX_SetParam(t,fx,0,lane) and r.TrackFX_SetParam(t,fx,1,session))
      end
      local row=rows[i]
      if row.audio then
        local instrument=r.TrackFX_GetInstrument(t)
        insert('stereo',instrument>=0 and instrument+1 or row.midi and r.TrackFX_GetCount(t) or 0)
      end
      if row.midi then
        insert('MIDI',0)
        local input=r.GetMediaTrackInfo_Value(t,'I_RECINPUT')
        if input>=0 and input&4096~=0 then
          insert('MIDI',0,2,true)
          inputs[t]=lane*bank.stride+76
        end
      end
      -- A MIDI player already removes arrangement MIDI. Gate any other input before FX.
      for j=0,r.CountTrackMediaItems(t)-1 do
        local take=r.GetActiveTake(r.GetTrackMediaItem(t,j))
        if take and (not row.midi or not r.TakeIsMIDI(take)) then
          insert('stereo',0,3)
          break
        end
      end
      if printRow==i then insert('stereo',r.TrackFX_GetCount(t),2) end
    end
  end
  if not source then
    monitor()
    local pump=lab.pump
    function lab.pump()
      transport()
      monitor()
      if pump then pump() end
      if stretch then stretch.update() end
    end
  end
  for _,v in ipairs(players) do
    assert(r.TrackFX_SetParam(v[1],v[2],1,session))
  end
  for t,bits in pairs(flags) do
    if bits&2==0 then assert(r.SetMediaTrackInfo_Value(t,'I_PERFFLAGS',bits|2)) end
  end
  if lab.prepare then lab.prepare() end
  transport()
  write(0,session)
  if not lab.joined then r.OnPlayButton() end
end
lab.start,lab.stop=start,stop
return lab
