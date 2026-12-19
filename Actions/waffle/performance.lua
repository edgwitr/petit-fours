-- Keep the decisions made by the players, including rests and scene restarts.
local r,P=reaper,{}
function P.begin(lab)
  local log={}
  for lane,i in ipairs(lab.lanes) do
    log[#log+1]={base=lane*lab.bank.stride,row=lab.rows[i],track=lab.tracks[i],seen=0}
  end
  return log
end

function P.poll(log)
  for _,line in ipairs(log) do
    local base=line.base
    local count=r.gmem_read(base+2)
    if count-line.seen>4 then log.lost=true return end
    while line.seen<count do
      local bar=line.seen%4
      local addr=base+32+4*bar
      if r.gmem_read(addr+2)~=bar then log.lost=true return end
      local col=math.floor(r.gmem_read(addr+1))
      local clip=line.row[col]
      local phase=r.gmem_read(base+24+bar)
      local last=line[#line]
      if clip and (clip.kind or #clip>0) then
        if phase==0 then
          line[#line+1]={clip=clip,col=col,start=line.seen,bars=1}
        elseif last and last.col==col and last.start+phase==line.seen then
          last.bars=phase+1
        else log.lost=true return end
      end
      line.seen=line.seen+1
    end
  end
end

function P.append(ui,log)
  assert(log and not log.lost,'Play a complete pass without seeking first')
  local total=0
  for _,line in ipairs(log) do
    assert(r.ValidatePtr2(0,line.track,'MediaTrack*'),'Source track removed')
    total=total+#line
  end
  assert(total>0,'No played cells')
  -- Keep the four launcher source bars clear, even in an empty project.
  local origin=math.max(4,math.ceil(r.TimeMap2_timeToQN(0,r.GetProjectLength(0))/4-1e-8))
  local function time(bar) return r.TimeMap2_QNToTime(0,4*(origin+bar)) end
  local items,tracks={},{}
  local function write(line)
    local audio
    for _,e in ipairs(line) do
      local clip=e.clip
      local a,b=time(e.start),time(e.start+e.bars)
      local take
      if clip.count then
        -- A synth may discard its input. Give WAV clips a separate audio track.
        if not audio then
          local idx=r.CountTracks(0)
          r.InsertTrackAtIndex(idx,false)
          audio=assert(r.GetTrack(0,idx))
          tracks[#tracks+1]=audio
          for _,key in ipairs({'D_VOL','D_PAN','B_MUTE'}) do
            assert(r.SetMediaTrackInfo_Value(audio,key,r.GetMediaTrackInfo_Value(line.track,key)))
          end
          r.GetSetMediaTrackInfo_String(audio,'P_NAME',ui.name(line.track)..' · Clips',true)
          r.GetSetMediaTrackInfo_String(audio,'P_EXT:PetitFoursClips','v2|',true)
        end
        local it=assert(r.AddMediaItemToTrack(audio))
        take=assert(r.AddTakeToMediaItem(it))
        local src=assert(r.PCM_Source_CreateFromFile(line.row.folder..'/'..clip.file),'Missing WAV')
        if not r.SetMediaItemTake_Source(take,src) then r.PCM_Source_Destroy(src) error('Cannot attach WAV') end
        assert(r.SetMediaItemInfo_Value(it,'D_POSITION',a))
        assert(r.SetMediaItemInfo_Value(it,'D_LENGTH',b-a))
        assert(r.SetMediaItemTakeInfo_Value(take,'B_PPITCH',0))
        assert(r.SetMediaItemTakeInfo_Value(take,'D_PLAYRATE',r.GetMediaSourceLength(src)/(time(clip.bars)-time(0))))
      else
        local it=assert(r.CreateNewMIDIItemInProj(line.track,a,b))
        items[it]=line.track
        take=assert(r.GetActiveTake(it))
        local function tick(q) return r.MIDI_GetPPQPosFromProjQN(take,4*(origin+e.start)+q) end
        for _,v in ipairs(clip) do
          if v[1]<4*e.bars then
            assert(r.MIDI_InsertNote(take,false,false,tick(v[1]),tick(math.min(4*e.bars,v[2])),v[3],v[4],v[5],true))
          end
        end
        r.MIDI_Sort(take)
      end
      r.GetSetMediaItemTakeInfo_String(take,'P_NAME','Clips · S'..e.col,true)
    end
  end
  ui.edit('Append Clips performance',function()
    local ok,err=pcall(function() for _,line in ipairs(log) do write(line) end end)
    if not ok then
      for it,t in pairs(items) do r.DeleteTrackMediaItem(t,it) end
      for _,t in ipairs(tracks) do r.DeleteTrack(t) end
      error(err)
    end
  end)
end
-- The temporary last FX taps stereo output without changing record arm or monitoring.
function P.wav()
  local read=r.gmem_read
  local at,n,hz=read(2),read(3),read(4)
  assert(n>0 and n<=1048570,'One bar exceeds 8 MiB at this sample rate')
  local parts,peak={},0
  for i=0,n-1 do
    local a,b=read(at+2*i),read(at+2*i+1)
    assert(math.abs(a)<math.huge and math.abs(b)<math.huge,'Invalid audio sample')
    peak=math.max(peak,math.abs(a),math.abs(b))
    parts[i+1]=string.pack('<ff',a,b)
  end
  assert(peak>0,'Silent track. Check mute and the selected clip.')
  return string.pack('<c4I4c8I4I2I2I4I4I2I2c4I4','RIFF',36+n*8,'WAVEfmt ',16,3,2,hz,hz*8,8,32,'data',n*8)..table.concat(parts)
end
return P
