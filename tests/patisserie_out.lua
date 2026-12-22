-- Run on the fixture from patisserie_out.py after saving and reopening.
local r=reaper
local project=r.EnumProjects(-1,'')
local t=r.GetTrack(project,0)
assert(t and select(2,r.GetTrackName(t,''))=='Plate link QA' and r.GetPlayState()==0)
assert(r.GetMediaTrackInfo_Value(t,'B_MAINSEND')==0)
local function value(fx,p) return r.TrackFX_GetParamNormalized(t,fx,p) end
for p,name in ipairs({'CV Out','Gate Out'}) do
  assert(select(2,r.TrackFX_GetParamName(t,0,9+p,'')):find(name))
end
local lo,hi,on,off=1,0,0,0
local start=r.time_precise()
r.atexit(function() if r.ValidatePtr(project,'ReaProject*') then r.OnStopButtonEx(project) end end)
r.OnPlayButtonEx(project)
local function sample()
  assert(r.EnumProjects(-1,'')==project and r.ValidatePtr2(project,t,'MediaTrack*'))
  local cv,gate=value(0,10),value(0,11)
  local decay,mix=value(1,1),value(1,3)
  if math.abs(decay-cv)<.015 and cv>.65 then lo,hi=math.min(lo,cv),math.max(hi,cv) end
  if gate==1 and mix==1 then on=on+1 elseif gate==0 and mix==0 then off=off+1 end
  assert(r.Track_GetPeakInfo(t,0)<1e-10,r.Track_GetPeakInfo(t,0))
  if r.time_precise()-start<3 then return r.defer(sample) end
  assert(hi-lo>.025 and on>2 and off>2,table.concat({lo,hi,on,off},' '))
end
sample()
