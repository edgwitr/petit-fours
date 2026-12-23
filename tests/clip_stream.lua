-- Use the same project reader, transient players and queue as Actions/Waffle.lua.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/waffle/'
local project=r.EnumProjects(-1,'')
assert(r.GetPlayState()==0 and r.CountTracks(0)==8 and r.CountMediaItems(0)==0)
assert(r.Master_GetTempo()==120)
local tracks,choices={},{}
for i=1,8 do
  local t=r.GetTrack(0,i-1)
  assert(r.TrackFX_GetCount(t)==0 and r.GetMediaTrackInfo_Value(t,'B_MAINSEND')==0)
  tracks[i],choices[i]=t,1
end
local lab=assert(loadfile(dir..'lab.lua'))(tracks)
r.atexit(lab.stop)
assert(lab.queue and #lab.lanes==8,'Regenerate the stream fixture')
local read,now=r.gmem_read,r.time_precise
lab.queue(choices,1)
assert(r.GetCursorPosition()==0 and r.GetSetRepeatEx(project,-1)==0,'Start at zero without repeat')
lab.start()
local checked,worst,minimum=0,0,1
local deadline=now()+40
local function finish(err)
  lab.stop()
  for _,t in ipairs(tracks) do
    if r.ValidatePtr2(project,t,'MediaTrack*') and r.TrackFX_GetCount(t)~=0 then err='FX cleanup failed' end
  end
  r.ShowMessageBox(('%s\n%d x 8, max pump %.1f ms, min edge %.4f'):format(
    err or 'Mixed rates, recovery and restart OK',checked,worst*1000,minimum),err and 'Stream FAIL' or 'Stream PASS',0)
end
-- Deliberately stall halfway through a batch. No partial page may play.
local stalled,restarted=false,false
local function tick()
  if r.EnumProjects(-1,'')~=project or r.GetPlayState()~=1 or now()>deadline then return finish('Interrupted or timeout') end
  local count=read(82)
  if count>checked+2 then return finish('Skipped boundary') end
  if count==checked+2 then
    for i=1,8 do
      local base=i*80
      if read(base+2)<count then return r.defer(tick) end
      local index=checked%4
      local p=base+32+4*index
      local a,b=read(p+3),read(p+4)
      local phase=checked>=10 and checked-10 or checked>=5 and checked-1 or checked
      local ref=16*(i-1)+phase+1
      local edge=read(base+60+index)*32
      if phase>0 then minimum=math.min(minimum,edge) end
      if read(p+1)~=1 or read(p+2)~=checked or read(base+24+index)~=phase or
        not (phase==0 or edge>.985 and edge<=1.001) or
        not (math.abs(a-2864.8)<7 and math.abs(64*b/a-ref)<.18) then
        return finish(('Lane %d expected %d got %.3f, edge %.4f, phase %d, sum %.2f'):format(
          i,ref,64*b/a,edge,read(base+24+index),a))
      end
    end
    checked=checked+1
    if checked==16 then return finish() end
  end
  if count==10 and not restarted then lab.queue(choices,2) restarted=true end
  if count~=5 or not stalled then
    local t=now()
    lab.pump()
    worst=math.max(worst,now()-t)
    if count==5 and read(82)==5 and now()-t>.005 then stalled=true end
  end
  r.defer(tick)
end
r.defer(tick)
