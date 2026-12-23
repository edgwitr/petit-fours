-- One bar from the first attack. REAPER timestamps input in audio samples.
local r=reaper
return function(project,track,title)
  local input=r.GetMediaTrackInfo_Value(track,'I_RECINPUT')
  assert(input>=0 and input&4096~=0,'Choose a MIDI input on the track (or Virtual MIDI Keyboard)')
  local device,channel=(input>>5)&63,input&31
  local ok,rate=r.GetAudioDeviceInfo('SRATE')
  rate=ok and tonumber(rate)
  assert(rate and rate>0,'Open the audio device before recording MIDI')
  local bar=r.TimeMap2_QNToTime(project,4)-r.TimeMap2_QNToTime(project,0)
  local notes,held,latest={bars=1,ppq=960},{},{}
  local last=r.MIDI_GetRecentInputEvent(0)
  local start
  local function close(key,tick)
    local note=held[key]
    if note then
      note[2]=math.max(note[1]+1/960,tick/960)
      held[key]=nil
    end
  end
  local function poll()
    local now=r.time_precise()
    local events={}
    local seq,msg,offset,dev=r.MIDI_GetRecentInputEvent(0)
    local newest=seq
    while seq~=0 and seq~=last do
      events[#events+1]={msg,offset,dev}
      seq,msg,offset,dev=r.MIDI_GetRecentInputEvent(#events)
    end
    assert(seq==last,'MIDI input history overflow. Try again.')
    last=newest
    for i=#events,1,-1 do
      local data,ts,id=table.unpack(events[i])
      local status,pitch,vel=data:byte(1,3)
      if vel and (status>>4==8 or status>>4==9) and id&65536==0
        and (device==63 or device==id&65535) and (channel==0 or channel==(status&15)+1) then
        local time=now+ts/rate
        local attack=status>>4==9 and vel>0
        if attack and not start then start=time end
        if start then
          local tick=math.max(0,math.floor((time-start)*3840/bar+.5))
          if tick>=3840 then break end
          local key=(status&15)*128+pitch
          local prev=latest[key]
          if attack and prev and tick<=math.floor(prev[1]*960+.5) then
            prev[2],prev[5],held[key]=4,vel,prev -- same-tick retrigger cannot be a second non-overlapping note
          elseif attack then
            close(key,tick)
            local note={tick/960,4,status&15,pitch,vel}
            notes[#notes+1],held[key],latest[key]=note,note,note
          else close(key,tick) end
        end
      end
    end
    if start and now-start>=bar then return notes end
  end
  local capture={recording=true,close=function() end}
  function capture:frame(ui,k,enabled)
    if k==27 or not enabled or not r.ValidatePtr2(project,track,'MediaTrack*')
      or r.GetMediaTrackInfo_Value(track,'I_RECINPUT')~=input then return 'cancel' end
    local ok,result=pcall(poll)
    if not ok then r.ShowMessageBox(result,'Waffle',0) return 'cancel' end
    if result then return result end
    ui.text(6,4,gfx.w-12,title,4,16,true)
    ui.text(6,38,gfx.w-12,start and 'Recording MIDI · 1 bar' or 'MIDI · play to start',7,14,true)
    ui.text(6,68,gfx.w-12,'Esc · Cancel',5,13,true)
  end
  return capture
end
