-- Shared transport and player setup for the dock and the automated fixtures.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local project,path=r.EnumProjects(-1,'')
local audio=path:match('PetitAudioLab%.RPP$')
local lengths,manual,tracks,printRow=...
local ordinary=not audio and not path:match('PetitClipLab%.RPP$')
assert(r.GetPlayState()==0,'Stop transport before opening Clips')
local preview=ordinary and not tracks
if ordinary then
  assert(manual,'Open PetitClipLab.RPP or PetitAudioLab.RPP for automated checks')
  tracks=dofile(dir..'project.lua')(project,tracks)
else
  assert(r.CountTracks(0)==3 and r.CountMediaItems(0)==3)
end
local bank=dofile(dir..'bank.lua')
local folder=ordinary and path:match('^(.+)[/\\]')
local rows=dofile(dir..'clips.lua').read(ordinary and tracks or nil,folder,bank)
if audio then rows={false,false,assert(rows[1])} end
if not ordinary then
  assert(#rows==3)
  tracks={r.GetTrack(0,0),r.GetTrack(0,1),r.GetTrack(0,2)}
end
lengths=lengths or (ordinary and {})
  or (audio and {{1,1,1,1},{1,2,1,1},{1,1,1,4}}) or {{3,2,1,1},{1,2,1,1},{1,1,1,4}}
-- Opening an ordinary project must not arm FX or claim shared memory.
local lab={rows=rows,bank=bank,tracks=tracks,ordinary=ordinary,audio=audio,lengths=lengths,project=project}
if preview then return lab end
r.gmem_attach('PetitFoursClipLab4')
local read,write=r.gmem_read,r.gmem_write
assert(read(0)==0,'Clip Lab already running')
write(1,0) -- Automated plans use the individual lane addresses.
local session=math.random(1,16777215)
local frames=audio and math.floor(r.TimeMap2_QNToTime(0,4)*48000+.5)
local reserve=printRow and 2*bank.printFrames or frames and frames*16
local lanes,at,scale=bank.layout(rows,ordinary,reserve)
if printRow then
  assert(rows[printRow].audio or rows[printRow].midi,'Choose a track with a playing cell')
  write(2,bank.capacity-reserve)
  write(3,0)
  write(5,bank.printFrames)
end
local players,expected,flags={},{},{}
lab.lanes=lanes
local cache=ordinary and {}
lab.dirs,lab.versions={},{}
for lane,i in ipairs(lanes) do
  local row,t=rows[i],tracks[i]
  flags[t]=r.GetMediaTrackInfo_Value(t,'I_PERFFLAGS')
  if not ordinary then
    local _,name=r.TrackFX_GetFXName(t,0,'')
    assert(name:find('Clip Lab') and r.TrackFX_GetParam(t,0,0)==i,'Check player on track '..i..' '..name)
    if audio then assert((not row)==(name:find('stereo test')~=nil),'Check audio lane') end
    local _,param=r.TrackFX_GetParamName(t,0,1,'')
    assert(param=='Session','Reload the updated Clip Lab player')
    local _,probe=r.TrackFX_GetFXName(t,1,'')
    for fx=0,probe:find('Clip Monitor') and 1 or 0 do
      players[#players+1]={t,fx,r.TrackFX_GetParam(t,fx,1)}
    end
  end
  local base=lane*bank.stride
  for k=8,13 do write(base+k,0) end
  if not manual then expected[i]={[0]={0,0}} end
  write(base+2,0)
  for _,k in ipairs{64,65,74,75} do write(base+k,0) end
  if row and (row.width or 0)>0 then
    lab.buffers=lab.buffers or {}
    local size=2+2*row.width
    lab.buffers[i]={at,at+size,at+size*2}
    at=at+size*3
  end
  write(base+14,row and row.folder and 1 or 0)
  write(base+13,row and row.midi and row.audio and 1 or 0)
  if row then
    at=bank.load(row,lane,at,scale,expected[i],lengths[i],cache)
  else
    local dirStart=at
    at=bank.directory(lane,at,4,lengths[i])
    at=dofile(dir..'audio.lua')(t,at,expected[i] or {},dirStart,frames)
  end
  write(base,lane)
  for j=0,3 do write(base+34+4*j,-1) end
end
if lab.buffers then dofile(dir..'stream.lua')(lab) end
-- Append immutable directories. A move spanning two rows must fit as a unit.
function lab.stage(content)
  local changed,finish={},at
  for i,row in ipairs(content) do
    local original=rows[i]
    if row~=(lab.versions[lab.dirs[i]] or original) then
      changed[i]=row
      finish=finish+1+3*#row
      for _,clip in ipairs(row) do
        if clip.count and not original.audio or #clip>0 and not original.midi then return false end
        if clip.page and math.ceil(clip.count/clip.bars)>(original.width or 0) then return false end
        if not clip.page and not cache[clip.sample or clip] then
          local frames=clip.count and math.floor(clip.count*scale)
          if frames==0 then return false end
          finish=finish+(frames and 2*frames or 6*#clip)
        end
      end
    end
  end
  if finish>bank.capacity then return false end
  for i,row in pairs(changed) do
    write(at,#row)
    lab.dirs[i],lab.versions[at]=at,row
    at=bank.load(row,nil,at+1,scale,nil,nil,cache)
  end
  return true
end
local old=r.GetCursorPosition()
local stopped=false
local inserted={}
local restore
local function stop()
  if stopped then return end
  stopped=true
  if read(0)==session then write(0,0) end
  if not r.ValidatePtr(project,'ReaProject*') then return end
  if r.GetPlayStateEx(project)==1 then r.OnStopButtonEx(project) end
  r.SetEditCurPos2(project,old,false,false)
  for _,v in ipairs(players) do
    if r.ValidatePtr2(project,v[1],'MediaTrack*') and r.TrackFX_GetParam(v[1],v[2],1)==session then
      r.TrackFX_SetParam(v[1],v[2],1,v[3])
    end
  end
  for t,guids in pairs(inserted) do
    if r.ValidatePtr2(project,t,'MediaTrack*') then
      for fx=r.TrackFX_GetCount(t)-1,0,-1 do
        if guids[r.TrackFX_GetFXGUID(t,fx)] then r.TrackFX_Delete(t,fx) end
      end
    end
  end
  for t,oldFlags in pairs(flags) do
    if r.ValidatePtr2(project,t,'MediaTrack*') and oldFlags&2==0 then
      local now=r.GetMediaTrackInfo_Value(t,'I_PERFFLAGS')
      if now&2~=0 then r.SetMediaTrackInfo_Value(t,'I_PERFFLAGS',now&~2) end
    end
  end
  if restore then restore() end
end
if not manual then r.atexit(stop) end

local function start(loop)
  assert(read(0)==0,'Clip Lab already running')
  if ordinary then
    for lane,i in ipairs(lanes) do
      local t=tracks[i]
      inserted[t]={}
      local function insert(player,index,mode)
        local fx=r.TrackFX_AddByName(t,'JS: Petit Fours - Clip Lab ('..player..' test)',false,-1000-index)
        assert(fx>=0,'Install Petit Fours Clip Lab players')
        inserted[t][r.TrackFX_GetFXGUID(t,fx)]=true
        if mode then assert(r.TrackFX_SetParam(t,fx,mode,1)) end
        assert(r.TrackFX_SetParam(t,fx,0,lane) and r.TrackFX_SetParam(t,fx,1,session))
      end
      local row=rows[i]
      if row.audio then
        local instrument=r.TrackFX_GetInstrument(t)
        insert('stereo',instrument>=0 and instrument+1 or row.midi and r.TrackFX_GetCount(t) or 0)
      end
      if row.midi then insert('MIDI',0) end
      if row.arrangement then insert('stereo',0,3) end
      if printRow==i then insert('stereo',r.TrackFX_GetCount(t),2) end
    end
  end
  if loop then
    local function range(set,a,b)
      return r.GetSet_LoopTimeRange2(project,set,true,a or 0,b or 0,false)
    end
    local a,b=range(false)
    local finish=r.TimeMap2_QNToTime(project,16)
    local repeatMode=r.GetSetRepeatEx(project,-1)
    restore=function()
      if not r.ValidatePtr(project,'ReaProject*') then return end
      local x,y=range(false)
      if x==0 and math.abs(y-finish)<1e-6 then range(true,a,b) end
      if repeatMode==0 then r.GetSetRepeatEx(project,0) end
    end
    range(true,0,finish)
    r.GetSetRepeatEx(project,1)
  end
  r.SetEditCurPos(0,false,false)
  for _,v in ipairs(players) do
    assert(r.TrackFX_SetParam(v[1],v[2],1,session))
  end
  for t,bits in pairs(flags) do
    if bits&2==0 then assert(r.SetMediaTrackInfo_Value(t,'I_PERFFLAGS',bits|2)) end
  end
  write(0,session)
  r.OnPlayButton()
end
lab.start,lab.stop,lab.expected=start,stop,expected
return lab
