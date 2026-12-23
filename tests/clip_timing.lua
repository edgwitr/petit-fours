-- Open clip_stream.py --timing's disposable Timing.RPP at 48 kHz.
-- Install clip_timing.jsfx in Effects for the test only. All mains are off.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/waffle/'
local project,path=r.EnumProjects(-1,'')
assert(path:match('Timing%.RPP$') and r.CountTracks(0)==8 and r.CountMediaItems(0)==0)
assert(r.GetPlayState()==0 and r.CountTempoTimeSigMarkers(0)==0 and r.Master_GetTempo()==120)
assert(tonumber(select(2,r.GetAudioDeviceInfo('SRATE')))==48000)
local folder=path:match('^(.+)[/\\]')
local bank=dofile(dir..'bank.lua')
local launch=dofile(dir..'launcher.lua')
local g,now=r.gmem_read,r.time_precise
local function log(fmt,...) r.ShowConsoleMsg(fmt:format(...)..'\n') end
local duration,lanes,bpm=300,8,150
local tracks,choices,original,probes={},{},{},{}
local lab
local cursor,repeatMode=r.GetCursorPosition(),r.GetSetRepeatEx(0,-1)
r.atexit(function()
  if lab then lab.stop() end
  if r.EnumProjects(-1,'')~=project then return end
  for track,value in pairs(original) do
    if probes[track] and r.TrackFX_GetFXGUID(track,0)==probes[track] then r.TrackFX_Delete(track,0) end
    r.GetSetMediaTrackInfo_String(track,bank.key,value,true)
  end
  for i=r.CountTempoTimeSigMarkers(0)-1,0,-1 do r.DeleteTempoTimeSigMarker(0,i) end
  r.SetCurrentBPM(0,120,false)
  r.SetEditCurPos(cursor,false,false)
  r.GetSetRepeatEx(0,repeatMode)
end)
r.gmem_attach('PFWaffleTiming')
for i=1,lanes do
  local tr=r.GetTrack(0,i-1)
  assert(r.GetMediaTrackInfo_Value(tr,'B_MAINSEND')==0 and r.TrackFX_GetCount(tr)==0)
  local row=bank.row(folder,i,tr)
  assert(row[1].page and row[1].bars==16)
  original[tr]=row.assignment
  row[1].preserve=true
  bank.save(row)
  for j=0,6 do r.gmem_write(i*65536+j,0) end
  assert(r.TrackFX_AddByName(tr,'JS: PF Waffle Timing Probe',false,-1)==0,'Install clip_timing.jsfx')
  probes[tr]=r.TrackFX_GetFXGUID(tr,0)
  assert(r.TrackFX_SetParam(tr,0,0,i))
  tracks[i],choices[i]=tr,1
end
local meters={{7,8},{5,4},{3,8},{11,16}}
local q,offsets,edges=0,{},{}
while q*60/bpm<duration+5 do
  for _,m in ipairs(meters) do
    assert(r.SetTempoTimeSigMarker(0,-1,q*60/bpm,-1,-1,bpm,m[1],m[2],false))
    for j=1,4 do
      edges[math.floor(q*600/bpm+.5)]=true
      offsets[#offsets+1]=q/4%16
      q=q+4*m[1]/m[2]
    end
  end
end
r.GetSetRepeatEx(0,0)
r.SetEditCurPos(0,false,false)
local audioBefore,mediaBefore=r.GetUnderrunTime()
local start=now()
lab=launch.start(tracks,choices)
local setup=now()-start
local checked,miss,worst,total=0,0,0,0
local lastAudio,lastMedia=audioBefore,mediaBefore
local audioChanges,mediaChanges=0,0
local function report()
  local audioAfter,mediaAfter=r.GetUnderrunTime()
  log('Underrun timestamps (ms) audio %d -> %d, media %d -> %d',audioBefore,audioAfter,mediaBefore,mediaAfter)
  log('Observed timestamp changes audio %d, media %d',audioChanges,mediaChanges)
  local frames=duration*48000
  local period=48000*30/bpm
  r.gmem_attach('PFWaffleTiming')
  local bad=0
  for lane=1,lanes do
    local b=lane*65536
    local lo,hi,err,hits,missing,extra=math.huge,0,{},0,0,0
    local edgeErr,innerErr,outliers=0,0,0
    for j=0,duration*10-1 do
      local f=g(b+16016+j)
      lo,hi=math.min(lo,f),math.max(hi,f)
      if math.abs(f-100)>2 then outliers=outliers+1 end
      if edges[j] or edges[j+1] then edgeErr=math.max(edgeErr,math.abs(f-100))
      else innerErr=math.max(innerErr,math.abs(f-100)) end
    end
    local seen={}
    assert(g(b+5)<=16000 and duration*10<=48000,'Probe capacity exceeded')
    for j=0,g(b+5)-1 do
      local pos=g(b+16+j)
      local beat=math.floor(pos/period+.5)
      if beat*period<frames then
        if seen[beat] then extra=extra+1 else
          seen[beat]=true
          hits=hits+1
          err[hits]=math.abs(pos-beat*period)/48
        end
      end
    end
    missing=math.ceil(frames/period)-hits
    table.sort(err)
    local latency=(g(b)-start)*1000
    log('%d first %.2f ms sample %d hits %d missing %d extra %d p95 %.2f max %.2f ms quiet %.3f ms jumps %d Hz %.2f..%.2f delta %.5f frames %d',
      lane,latency,g(b+1),hits,missing,extra,err[math.ceil(hits*.95)] or -1,err[hits] or -1,g(b+2)/48,g(b+4),lo,hi,g(b+3),g(b+6))
    log('max error near boundary %.2f Hz, interior %.2f Hz, %d windows over 2 Hz',edgeErr,innerErr,outliers)
    if g(b+6)<frames or g(b+2)>480 or g(b+4)>0 or latency<=0 or missing>0 or extra>0 or
       lo<90 or hi>110 or (err[hits] or math.huge)>10 then bad=bad+1 end
  end
  r.gmem_attach('PetitFoursClipLab4')
  log('setup %.2f ms, pump %.2f s max %.1f ms, %d bars, %d phase errors, %d renders',setup*1000,total,worst*1000,checked,miss,lab.stretch.renders)
  lab.stop()
  lab=nil
  assert(bad==0 and miss==0 and audioBefore==audioAfter and mediaBefore==mediaAfter,'Inspect timing probe')
end
local function tick()
  assert(r.EnumProjects(-1,'')==project and r.GetPlayState()==1 and now()-start<duration+15,'Interrupted')
  local t=now()
  lab.pump()
  local elapsed=now()-t
  local audio,media=r.GetUnderrunTime()
  if lastAudio~=audio then audioChanges=audioChanges+1 end
  if lastMedia~=media then mediaChanges=mediaChanges+1 end
  lastAudio,lastMedia=audio,media
  worst,total=math.max(worst,elapsed),total+elapsed
  local n=g(82)
  if n>checked then
    for i=1,lanes do
      if g(i*80+2)<n then return r.defer(tick) end
      if g(i*80+24+checked%4)~=offsets[checked+1] then miss=miss+1 end
    end
    checked=checked+1
    if checked%16==1 then log('bar %d at %.2f s, misses %d',checked,r.GetPlayPosition(),miss) end
  end
  if r.GetPlayPosition()>=duration then return report() end
  r.defer(tick)
end
r.defer(tick)
