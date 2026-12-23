-- Start on the next bar in Waffle, or the first attack while stopped.
local meter=dofile(debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'meter.lua')
local r=reaper
return function(project,track,title,bars,live,phase,overdub,position)
  local input=r.GetMediaTrackInfo_Value(track,'I_RECINPUT')
  assert(input>=0 and input&4096~=0,'Choose a MIDI input on the track (or Virtual MIDI Keyboard)')
  local device,channel=(input>>5)&63,input&31
  bars=bars or 1
  local rate
  if not live then
    local ok,value=r.GetAudioDeviceInfo('SRATE')
    rate=ok and tonumber(value)
    assert(rate and rate>0,'Open the audio device before recording MIDI')
  end
  local cursor=live and r.GetPlayPositionEx(project) or (r.GetCursorPosition and r.GetCursorPosition() or 0)
  local function qn(t) return r.TimeMap2_timeToQN(project,t) end
  local origin=qn(cursor)
  local function grid(time) return qn(cursor+time)-origin end
  local loop=0
  if live and r.GetSetRepeatEx(project,-1)==1 then
    local a,b=r.GetSet_LoopTimeRange2(project,false,true,0,0,false)
    loop=qn(b)-qn(a)
  end
  local previous,elapsed,serial=origin,origin,0
  local host=meter.fromQN(origin)
  if position then host,serial=position() end
  local signature,unit=meter.signature(cursor)
  local first=live and (math.floor(host/4)+1)*4 or host
  local start=live and origin+(first-host)*unit or nil
  local duration
  if overdub then
    signature=overdub.signature or signature
    duration=4*bars
    if live then start=origin+4*(bars-phase) end
  else
    duration=meter.toQN(first+bars*4)-meter.toQN(first)
    if live then signature=meter.signature(meter.time(first)) end
  end
  local notes,held,latest={bars=duration/4,signature=signature,ppq=960},{},{}
  local last=r.MIDI_GetRecentInputEvent(0)
  local function close(key,tick)
    local note=held[key]
    if note then
      note[2]=math.max(note[1]+1/960,tick/960)
      held[key]=nil
    end
  end
  local function distance(a,b)
    return loop>0 and (a-b+loop/2)%loop-loop/2 or a-b
  end
  local function poll()
    local now=r.time_precise()
    if live then
      local pos=qn(r.GetPlayPositionEx(project))
      local delta=distance(pos,previous)
      if position then
        local _,seek=position()
        assert(seek==serial,'Seek detected. Recording cancelled.')
      end
      assert(delta>=-.1 and delta<4,
        'Transport changed. Recording cancelled.')
      elapsed=elapsed+delta
      previous,now=pos,elapsed
    end
    local events,index={},0
    local seq,msg,offset,dev,pos=r.MIDI_GetRecentInputEvent(0)
    local newest=seq
    while seq~=0 and seq~=last do
      -- Match the event to the nearest pass of the transport.
      if not live or pos and pos>=0 then
        local time=live and now+distance(qn(pos),previous) or now+offset/rate
        events[#events+1]={msg,time,dev}
      end
      index=index+1
      seq,msg,offset,dev,pos=r.MIDI_GetRecentInputEvent(index)
    end
    assert(seq==last,'MIDI input history overflow. Try again.')
    last=newest
    for i=#events,1,-1 do
      local data,time,id=table.unpack(events[i])
      local status,pitch,vel=data:byte(1,3)
      if vel and (status>>4==8 or status>>4==9) and id&65536==0
        and (device==63 or device==id&65535) and (channel==0 or channel==(status&15)+1) then
        local attack=status>>4==9 and vel>0
        if attack and not start then start=time end
        if start and time>=start-1e-8 then
          local offset=live and time-start or grid(time-start)
          local tick=math.max(0,math.floor(offset*960+.5))
          if tick>=960*duration then break end
          local key=(status&15)*128+pitch
          local prev=latest[key]
          if attack and prev and tick<=math.floor(prev[1]*960+.5) then
            prev[2],prev[5],held[key]=duration,vel,prev -- same-tick retrigger cannot be a second non-overlapping note
          elseif attack then
            close(key,tick)
            local note={tick/960,duration,status&15,pitch,vel}
            notes[#notes+1],held[key],latest[key]=note,note,note
          else close(key,tick) end
        end
      end
    end
    if start then
      local offset=live and now-start or grid(now-start)
      if offset>=duration then return #notes>0 and notes or 'cancel' end
      return nil,math.floor(offset/(4*meter.ratio(signature)))+1
    end
  end
  local capture={recording=true,live=live,overdub=overdub,close=function() end}
  function capture:frame(ui,k,enabled)
    if k==27 or not enabled or not r.ValidatePtr2(project,track,'MediaTrack*')
      or r.GetMediaTrackInfo_Value(track,'I_RECINPUT')~=input then return 'cancel' end
    local ok,result,index=pcall(poll)
    if not ok then r.ShowMessageBox(result,'Waffle',0) return 'cancel' end
    if result then return result end
    ui.text(6,4,gfx.w-12,title,4,16,true)
    local label=not index and 'MIDI · play to start' or index<1 and ('Starts in %d'):format(1-index)
      or ('%s · %d / %d'):format(overdub and 'Overdub' or 'Recording MIDI',index,math.ceil(duration/(4*meter.ratio(signature))))
    ui.text(6,38,gfx.w-12,label,7,14,true)
    ui.text(6,68,gfx.w-12,'Esc · Cancel',5,13,true)
  end
  return capture
end
