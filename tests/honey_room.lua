-- Run as a REAPER action. New tab, no master send. Test the shipped chain after RPP recall.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local f <close> = assert(io.open(dir..'../FXChains/Honey Room.RfxChain','rb'))
local path=os.tmpname()
os.remove(path)
assert(r.RecursiveCreateDirectory(path,0)>0)
local file=path..'/HoneyRoom.RPP'
local prev=r.EnumProjects(-1,'')
r.Main_OnCommand(40859,0)
local project=r.EnumProjects(-1,'')
assert(project~=prev and r.CountTracks(project)==0 and r.GetPlayState()==0)
r.InsertTrackAtIndex(0,false)
local state='<TRACK\nNAME "Honey Room"\nMAINSEND 0 0\n<FXCHAIN\n'..f:read('a')..'>\n>\n'
assert(r.SetTrackStateChunk(r.GetTrack(0,0),state,false))
r.Main_SaveProjectEx(0,file,0)
r.Main_openProject('noprompt:'..file)
local project,name=r.EnumProjects(-1,'')
assert(name==file)
local t=r.GetTrack(project,0)
assert(r.GetMediaTrackInfo_Value(t,'B_MAINSEND')==0)
local function value(fx,p) return (r.TrackFX_GetParam(t,fx,p)) end
local function config(key)
  local ok,v=r.TrackFX_GetNamedConfigParm(t,1,'param.'..key)
  assert(ok,key)
  return tonumber(v)
end
assert(config('1.plink.active')==1 and config('1.plink.effect')==0 and config('1.plink.param')==2)
assert(config('3.acs.active')==1 and config('3.acs.chan')==0)
local running=true
r.atexit(function() if running and r.ValidatePtr(project,'ReaProject*') then r.OnStopButtonEx(project) end end)
r.OnPlayButtonEx(project)
local start=r.time_precise()
local phase=1
local function measure()
  assert(r.EnumProjects(-1,'')==project and r.ValidatePtr2(project,t,'MediaTrack*'))
  local elapsed=r.time_precise()-start
  assert(elapsed<6,'No response from Honey Room')
  if elapsed>.7 then
    local decay,mix=value(1,1),value(1,3)
    if phase==1 then
      assert(math.abs(decay-1.4)<.11 and mix>15 and mix<=36 and r.Track_GetPeakInfo(t,0)>0)
      assert(r.TrackFX_SetParamNormalized(t,0,2,.75))
    elseif phase==2 then
      assert(math.abs(decay-3.6125)<.11 and mix>15)
      assert(r.TrackFX_SetParamNormalized(t,0,0,0))
    else
      assert(math.abs(decay-3.6125)<.11 and math.abs(mix-10)<=1)
      r.OnStopButtonEx(project)
      running=false
      return
    end
    phase,start=phase+1,r.time_precise()
  end
  r.defer(measure)
end
measure()
