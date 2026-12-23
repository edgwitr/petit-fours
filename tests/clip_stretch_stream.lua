-- Run on a disposable copy of tests/clip_stream.py's PetitStream.RPP.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/waffle/'
local project,path=r.EnumProjects(-1,'')
assert(path:match('PetitStream%.RPP$') and r.CountTracks(0)==8 and r.CountMediaItems(0)==0)
assert(r.GetPlayState()==0 and r.CountTempoTimeSigMarkers(0)==0 and r.Master_GetTempo()==120)
assert(tonumber(select(2,r.GetAudioDeviceInfo('SRATE')))==48000)
local folder=path:match('^(.+)[/\\]')
local bank=dofile(dir..'bank.lua')
local launch=dofile(dir..'launcher.lua')
local g,now=r.gmem_read,r.time_precise
local lab,original=nil,{}
local cursor,repeatMode=r.GetCursorPosition(),r.GetSetRepeatEx(0,-1)
r.atexit(function()
  if lab then lab.stop() end
  if r.EnumProjects(-1,'')~=project then return end
  for track,value in pairs(original) do r.GetSetMediaTrackInfo_String(track,bank.key,value,true) end
  for i=r.CountTempoTimeSigMarkers(0)-1,0,-1 do r.DeleteTempoTimeSigMarker(0,i) end
  r.SetCurrentBPM(0,120,false)
  r.SetEditCurPos(cursor,false,false)
  r.GetSetRepeatEx(0,repeatMode)
end)
for i=1,8 do
  local tr=r.GetTrack(0,i-1)
  assert(r.GetMediaTrackInfo_Value(tr,'B_MAINSEND')==0 and r.TrackFX_GetCount(tr)==0)
  local row=bank.row(folder,i,tr)
  assert(row[1].page and row[1].bars==16)
  original[tr]=row.assignment
  row[1].preserve=true
  bank.save(row)
end
r.GetSetRepeatEx(0,0)
for _,m in ipairs{{0,180},{8/3,120},{14/3,150}} do
  assert(r.SetTempoTimeSigMarker(0,-1,m[1],-1,-1,m[2],4,4,false))
end
local cases={1,4,8,0}
local function run()
  local lanes=table.remove(cases,1)
  if lanes==0 then
    lanes=1
    for i=r.CountTempoTimeSigMarkers(0)-1,0,-1 do r.DeleteTempoTimeSigMarker(0,i) end
    assert(r.SetTempoTimeSigMarker(0,-1,0,-1,-1,120,4,4,true))
    assert(r.SetTempoTimeSigMarker(0,-1,32/9,-1,-1,150,4,4,false))
    r.ShowConsoleMsg('Linear ramp 120 to 150 BPM\n')
  end
  local tracks,choices={},{}
  for i=1,lanes do tracks[i],choices[i]=r.GetTrack(0,i-1),1 end
  r.SetEditCurPos(0,false,false)
  local start=now()
  lab=launch.start(tracks,choices,1)
  local setup=now()-start
  r.gmem_write(11,6)
  local checked,total,worst,peak=0,0,0,0
  local function tick()
    assert(r.EnumProjects(-1,'')==project and r.GetPlayState()==1 and now()-start<15,'Interrupted')
    local t=now()
    lab.pump()
    local elapsed=now()-t
    worst,total=math.max(worst,elapsed),total+elapsed
    local n=g(82)
    if n>checked+1 then
      for lane=1,lanes do
        local base=lane*80
        if g(base+2)<n then return r.defer(tick) end
        local slot=checked%4
        local a,b=g(base+35+4*slot),g(base+36+4*slot)
        local ref=16*(lane-1)+checked+1
        local phase=g(base+24+slot)
        r.ShowConsoleMsg(('%d/%d bar %d phase %.3f sum %.2f tag %.3f\n'):format(lane,lanes,checked,phase,a,64*b/a))
        assert(phase==checked and a>500 and math.abs(64*b/a-ref)<.6,'Wrong page or missing channel')
      end
      checked=checked+1
    end
    if g(3)==0 then return r.defer(tick) end
    assert(g(3)==288000 and checked>=3)
    local lo,hi=math.huge,0
    for k=0,59 do
      local first,last,count=nil,nil,0
      for i=k*4800+1,(k+1)*4800-1 do
        local addr=g(2)+2*i
        peak=math.max(peak,math.abs(g(addr)-g(addr-2)))
        if g(addr-2)<=0 and g(addr)>0 then first,last,count=first or i,i,count+1 end
      end
      assert(count>1,'Silence')
      local f=(count-1)*48000/(last-first)
      lo,hi=math.min(lo,f),math.max(hi,f)
    end
    r.ShowConsoleMsg(('%d lanes: start %.1f ms, pump %.1f ms total, %.1f ms max, %.2f..%.2f Hz, max delta %.5f, %d renders\n')
      :format(lanes,setup*1000,total*1000,worst*1000,lo,hi,peak,lab.stretch.renders))
    assert(lo>94 and hi<106 and peak<.015,'Pitch or page discontinuity')
    lab.stop()
    lab=nil
    assert(r.CountTracks(0)==8 and r.CountMediaItems(0)==0)
    if #cases>0 then r.defer(run) end
  end
  r.defer(tick)
end
run()
