-- Run on a disposable copy of PetitStream.RPP named PetitTransport.RPP.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/waffle/'
local project,path=r.EnumProjects(-1,'')
assert(path:match('PetitTransport%.RPP$') and r.GetPlayState()==0 and r.Master_GetTempo()==120)
local tracks={r.GetTrack(0,0),r.GetTrack(0,1)}
for _,t in ipairs(tracks) do
  assert(r.GetMediaTrackInfo_Value(t,'B_MAINSEND')==0 and r.TrackFX_GetCount(t)==0)
end
local choices={1,1}
local a,b=r.GetSet_LoopTimeRange2(project,false,true,0,0,false)
local cursor,repeatMode=r.GetCursorPosition(),r.GetSetRepeatEx(project,-1)
local lab
r.atexit(function()
  if lab then lab.stop() end
  r.GetSet_LoopTimeRange2(project,true,true,a,b,false)
  r.GetSetRepeatEx(project,repeatMode)
  r.SetEditCurPos2(project,cursor,false,false)
end)
r.GetSet_LoopTimeRange2(project,true,true,.625,1.875,false)
r.GetSetRepeatEx(project,1)
r.SetEditCurPos(0,false,false)
lab=dofile(dir..'launcher.lua').start(tracks,choices)
local g=r.gmem_read
local deadline,stage=r.time_precise()+14,0
local function tick()
  assert(r.EnumProjects(-1,'')==project and r.GetPlayState()==1 and r.time_precise()<deadline)
  lab.pump()
  local q,seek=lab.position()
  if stage==0 and q>8.4 then
    assert(seek==0 and g(82)==3 and g(162)==3 and g(106)==2 and g(186)==2)
    choices[1]=-1
    lab.publish()
    stage=1
  elseif stage==1 and q>9 then
    r.GetSetRepeatEx(project,0)
    r.SetEditCurPos(6.17/2,false,true)
    stage=2
  elseif stage==2 and seek==1 and q>10.3 then
    assert(g(82)==3 and g(121)==1 and g(106)==2)
    stage=3
  elseif stage==3 and q>12.4 then
    assert(g(125)==-1 and g(187)==3)
    r.SetEditCurPos(1.2/2,false,true)
    stage=4
  elseif stage==4 and seek==2 and q>13.5 then
    assert(g(82)==4 and g(162)==4 and g(125)==-1 and g(187)==3)
    lab.stop()
    return r.ShowMessageBox('Fractional repeats, queued return and two seeks OK','Transport PASS',0)
  end
  r.defer(tick)
end
r.defer(tick)
