-- REAPER 7. Run in a fresh tab, never modify the active song.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/'
local pf=dofile(dir..'init.lua')
local r=reaper
local previous=r.EnumProjects(-1,'')
r.Main_OnCommand(40859,0)
assert(r.EnumProjects(-1,'')~=previous and r.CountTracks(0)==0)
for i=0,3 do r.InsertTrackAtIndex(i,false) end
local function track(i) return r.GetTrack(0,i) end
pf.setup {favorites={space='JS: Petit Fours Reverb - Angel Cake'}}
assert(pf.tracks.select('#2')==1)
assert(pf.fx.add('eq')==1)
r.SetTrackSelected(track(0),true)
r.SetTrackSelected(track(3),true)
assert(pf.fx.add('space')==3)
r.SetTrackSelected(track(3),false)
r.SetTrackSelected(track(2),true)
assert(r.TrackFX_SetNamedConfigParm(track(1),1,'renamed_name','Test room'))
local function mix(i) return r.TrackFX_GetParamNormalized(track(i),i==1 and 1 or 0,3) end
local a,b,c=mix(0),mix(1),mix(3)
local function check(x,y)
  assert(math.abs(mix(0)-x)<1e-6 and math.abs(mix(1)-y)<1e-6)
  assert(mix(3)==c and r.TrackFX_GetCount(track(2))==0)
  assert(r.CountSelectedTracks(0)==3 and not r.IsTrackSelected(track(3)))
end
local function set(v) return pf.fx.set('space','Mix (%)',v) end
assert(set(.25)==2)
check(.25,.25)
local revision=r.GetProjectStateChangeCount(0)
assert(set(.25)==0 and not set(2) and not pf.fx.set('room','Unknown',.3))
assert(r.GetProjectStateChangeCount(0)==revision)
r.Undo_DoUndo2(0)
check(a,b)
r.Undo_DoRedo2(0)
check(.25,.25)
assert(r.GetFXEnvelope(track(1),1,3,true))
assert(not set(.7))
check(.25,.25)
