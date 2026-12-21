-- Run via ClipLab.lua with a copy of PetitStream.RPP named PetitHeadless.RPP.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/waffle/'
local project=r.EnumProjects(-1,'')
assert(r.CountTracks(project)==8 and r.CountMediaItems(project)==0 and r.GetPlayState()==0)
for i=0,7 do
  local t=r.GetTrack(project,i)
  assert(r.TrackFX_GetCount(t)==0 and r.GetMediaTrackInfo_Value(t,'B_MAINSEND')==0)
end
local cursor=r.GetCursorPosition()
local repeatMode=r.GetSetRepeatEx(project,-1)
local left,right=r.GetSet_LoopTimeRange2(project,false,true,0,0,false)
local clips=dofile(dir..'init.lua').clips
clips.launch(4,1)
local remote=dofile(dir..'launcher.lua')
local read=r.gmem_read
local deadline=r.time_precise()+14
local bar=0
local function tick()
  assert(r.EnumProjects(-1,'')==project and r.time_precise()<deadline,'Interrupted or timeout at bar '..bar)
  if bar==3 then
    if read(0)~=0 then return r.defer(tick) end
    assert(r.GetPlayState()==0 and r.GetCursorPosition()==cursor and r.GetSetRepeatEx(project,-1)==repeatMode)
    local a,b=r.GetSet_LoopTimeRange2(project,false,true,0,0,false)
    assert(a==left and b==right)
    for i=0,7 do assert(r.TrackFX_GetCount(r.GetTrack(project,i))==0) end
    return r.ShowMessageBox('Track 4 only, scene, track 4 rest, transport and FX restored','Headless PASS',0)
  end
  for i=1,8 do if read(i*80+2)<=bar then return r.defer(tick) end end
  if r.GetPlayPosition()<2*bar+0.5 then return r.defer(tick) end
  for i=1,8 do
    local p=i*80+32+4*bar
    local on=bar==1 or (bar==0 and i==4) or (bar==2 and i~=4)
    assert(read(p+1)==(on and 1 or 0) and (read(p+3)>1)==on,('Bar %d lane %d'):format(bar,i))
  end
  bar=bar+1
  if bar==1 then remote.scene(1) elseif bar==2 then remote.stop(4) else remote.stop() end
  r.defer(tick)
end
r.defer(tick)
