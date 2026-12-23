-- Keep the decisions made by the players, including rests and scene restarts.
local r,P=reaper,{}
local meter=dofile(debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'meter.lua')
local bank=...
function P.begin(lab)
  local log={}
  for lane,i in ipairs(lab.lanes) do
    log[#log+1]={base=lane*lab.bank.stride,elapsed=0,row=lab.rows[i],versions=lab.versions,track=lab.tracks[i],seen=0}
  end
  return log
end

function P.poll(log)
  for _,line in ipairs(log) do
    local base=line.base
    local count=r.gmem_read(base+2)
    if r.gmem_read(base+79)>0 or count-line.seen>4 then log.lost=true return end
    while line.seen<count do
      local bar=line.seen%4
      local addr=base+32+4*bar
      if r.gmem_read(addr+2)<0 then log.lost=true return end
      local col=math.floor(r.gmem_read(addr+1))
      local row=line.versions and line.versions[r.gmem_read(base+56+bar)] or line.row
      local clip=row[col]
      local phase=r.gmem_read(base+24+bar)
      local width=r.gmem_read(base+28+bar)
      if width<=0 then width=1 end
      if clip and (clip.kind or #clip>0) then
        local left=width
        while left>1e-9 do
          local span=clip.bars or math.huge
          local part=math.min(left,span-phase)
          if part<=0 then log.lost=true return end
          local last=line[#line]
          local start=line.elapsed+width-left
          if phase>0 and last and last.clip==clip and last.col==col and
             math.abs(last.start+last.bars-start)<1e-8 and math.abs((last.offset or 0)+last.bars-phase)<1e-8 then
            last.bars=last.bars+part
          else
            line[#line+1]={clip=clip,col=col,start=start,bars=part,offset=phase>0 and phase or nil}
          end
          left,phase=left-part,0
        end
      end
      line.elapsed=line.elapsed+width
      line.seen=line.seen+1
    end
  end
end

-- One item writer for a full cell and for a partial performance pass.
local function write(track,folder,origin,e,items)
  local function time(bar) return r.TimeMap2_QNToTime(0,4*(origin+bar)) end
  local clip=e.clip
  local a,b=time(e.start),time(e.start+e.bars)
  local take
  if clip.count then
    local it=assert(r.AddMediaItemToTrack(track))
    items[it]=track
    take=assert(r.AddTakeToMediaItem(it))
    local src=assert(r.PCM_Source_CreateFromFile(folder..'/'..clip.file),'Missing WAV')
    if not r.SetMediaItemTake_Source(take,src) then r.PCM_Source_Destroy(src) error('Cannot attach WAV') end
    -- A directly attached source can play while its arrange waveform is blank.
    if r.PCM_Source_BuildPeaks(src,0)~=0 then
      while r.PCM_Source_BuildPeaks(src,1)>0 do end
      r.PCM_Source_BuildPeaks(src,2)
    end
    assert(r.SetMediaItemInfo_Value(it,'D_POSITION',a))
    assert(r.SetMediaItemInfo_Value(it,'D_LENGTH',b-a))
    if e.offset then assert(r.SetMediaItemTakeInfo_Value(take,'D_STARTOFFS',e.offset*r.GetMediaSourceLength(src)/clip.bars)) end
    assert(r.SetMediaItemTakeInfo_Value(take,'B_PPITCH',0))
    assert(r.SetMediaItemTakeInfo_Value(take,'D_PLAYRATE',r.GetMediaSourceLength(src)*e.bars/clip.bars/(b-a)))
  else
    local it=assert(r.CreateNewMIDIItemInProj(track,a,b))
    items[it]=track
    take=assert(r.GetActiveTake(it))
    local function tick(q) return math.floor(r.MIDI_GetPPQPosFromProjQN(take,4*(origin+e.start)+q)+0.5) end
    for _,v in ipairs(clip) do
      local offset=4*(e.offset or 0)
      if v[1]>=offset and v[1]<offset+4*e.bars then
        assert(r.MIDI_InsertNote(take,false,false,tick(v[1]-offset),tick(math.min(4*e.bars,v[2]-offset)),v[3],v[4],v[5],true))
      end
    end
    r.MIDI_Sort(take)
  end
  r.GetSetMediaItemTakeInfo_String(take,'P_NAME',e.col and 'Waffle · S'..e.col or clip.name or 'Euclidean rhythm',true)
end

local function transaction(ui,label,fn)
  local items,tracks={},{}
  ui.edit(label,function()
    local ok,err=pcall(fn,items,tracks)
    if not ok then
      for it,t in pairs(items) do r.DeleteTrackMediaItem(t,it) end
      for _,t in ipairs(tracks) do r.DeleteTrack(t) end
      error(err)
    end
  end)
end

function P.target()
  local x,y=r.GetMousePosition()
  local _,area=r.GetThingFromPoint(x,y)
  if not area or not area:match('^arrange') then return end
  local track,flags=r.GetTrackFromPoint(x,y)
  if not track or flags&3~=0 or track==r.GetMasterTrack(0) then return end
  local pos=r.GetSet_ArrangeView2(0,false,x,x+1,0,0)
  if r.GetToggleCommandState(1157)==1 then pos=r.SnapToGrid(0,pos) end
  return track,math.max(0,pos)
end

function P.drop(ui,row,col,track,pos)
  if not track then track,pos=P.target() end
  if not track then return end
  local clip=row[col]
  assert(clip and clip.kind,'Choose a populated cell')
  P.insert(ui,clip,track,pos,row.folder,col)
end

function P.insert(ui,clip,track,pos,folder,col)
  local origin=r.TimeMap2_timeToQN(0,pos)/4
  transaction(ui,col and 'Copy clip to arrangement' or 'Insert rhythm',function(items)
    write(track,folder,origin,{clip=clip,col=col,start=0,bars=clip.bars},items)
    if r.SetMediaItemSelected then
      r.SelectAllMediaItems(0,false)
      local item=next(items)
      r.SetMediaItemSelected(item,true)
    end
  end)
end

function P.append(ui,log)
  assert(log and not log.lost,'Play a complete pass without seeking first')
  local total=0
  for _,line in ipairs(log) do
    assert(r.ValidatePtr2(0,line.track,'MediaTrack*'),'Source track removed')
    total=total+#line
  end
  assert(total>0,'No played cells')
  local origin=meter.toQN(4*math.max(0,math.ceil(meter.at(r.GetProjectLength(0))/4-1e-8)))/4
  transaction(ui,'Append Waffle performance',function(items,tracks)
    for _,line in ipairs(log) do
      local audio
      for _,e in ipairs(line) do
        local track=line.track
        if e.clip.count then
          -- A synth may discard its input. Give WAV clips a separate audio track.
          if not audio then
            local idx=r.CountTracks(0)
            r.InsertTrackAtIndex(idx,false)
            audio=assert(r.GetTrack(0,idx))
            tracks[#tracks+1]=audio
            for _,key in ipairs({'D_VOL','D_PAN','B_MUTE'}) do
              assert(r.SetMediaTrackInfo_Value(audio,key,r.GetMediaTrackInfo_Value(line.track,key)))
            end
            r.GetSetMediaTrackInfo_String(audio,'P_NAME',ui.name(line.track)..' · Waffle',true)
            r.GetSetMediaTrackInfo_String(audio,'P_EXT:PetitFoursClips','v2|',true)
          end
          track=audio
        end
        write(track,line.row.folder,origin,e,items)
      end
    end
  end)
end
-- The temporary last FX taps stereo output without changing record arm or monitoring.
local function stereo(n,hz,read,at)
  assert(n>0 and n<=bank.printFrames,'Audio exceeds the clip size limit at this sample rate')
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
function P.wav()
  local read=r.gmem_read
  return stereo(read(3),read(4),read,read(2))
end

function P.item(item)
  assert(item and r.ValidatePtr2(0,item,'MediaItem*'),'Select one item')
  local take=assert(r.GetActiveTake(item),'No active take')
  local start=r.GetMediaItemInfo_Value(item,'D_POSITION')
  local length=r.GetMediaItemInfo_Value(item,'D_LENGTH')
  local origin=r.TimeMap2_timeToQN(0,start)
  local last=r.TimeMap2_timeToQN(0,start+length)
  local span=last-origin
  local signature=meter.signature(start)
  if r.TakeIsMIDI(take) then
    local draft={bars=span/4,ppq=960,signature=signature}
    assert(draft.bars<=bank.maxBars,'Item too long')
    assert(bank.notes(item,take,origin,last,function(a,b,ch,p,v)
      draft[#draft+1]={a-origin,b-origin,ch,p,v}
    end))
    return draft
  end
  local bars=span/4
  assert(bars<=bank.maxBars,'Item too long')
  -- Read only the audible source range of the active take, before FX.
  local hz=48000
  local n=math.floor(length*hz+.5)
  local buf=r.new_array(8192)
  local acc=assert(r.CreateTakeAudioAccessor(take))
  local ok,wav=pcall(function()
    local base=r.GetAudioAccessorStartTime(acc)
    local function read(i)
      if i%8192==0 then
        local count=math.min(4096,n-i//2)
        assert(r.GetAudioAccessorSamples(acc,hz,2,base+i/(2*hz),count,buf)==1,'Missing audio')
      end
      return buf[1+i%8192]
    end
    return stereo(n,hz,read,0)
  end)
  r.DestroyAudioAccessor(acc)
  assert(ok,wav)
  return {bars=bars,wav=wav,signature=signature}
end
return P
