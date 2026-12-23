-- Short WAVs cache complete variants. Long WAVs render into the next page.
-- Cache headers are published only after the last stereo frame is available.
local r=reaper
local hz=48000
local function render(bank,path,n,at,rate,period,offset,slope)
  local index=r.CountTracks(0)
  r.InsertTrackAtIndex(index,false)
  assert(r.CountTracks(0)==index+1,'Cannot create stretch track')
  local track=assert(r.GetTrack(0,index))
  local ok,err=pcall(function()
    assert(r.SetMediaTrackInfo_Value(track,'B_MAINSEND',0))
    assert(r.SetMediaTrackInfo_Value(track,'B_SHOWINTCP',0))
    assert(r.SetMediaTrackInfo_Value(track,'B_SHOWINMIXER',0))
    -- Only the take accessor needs this audio. Keep it out of live playback.
    assert(r.SetMediaTrackInfo_Value(track,'B_MUTE',1))
    local item=assert(r.AddMediaItemToTrack(track))
    -- A temporary project end behind the playhead can stop an empty arrangement.
    local pos=r.GetPlayState()==1 and r.GetPlayPosition()+2 or 0
    assert(r.SetMediaItemInfo_Value(item,'D_POSITION',pos))
    assert(r.SetMediaItemInfo_Value(item,'B_LOOPSRC',offset and 1 or 0))
    local take=assert(r.AddTakeToMediaItem(item))
    local src=assert(r.PCM_Source_CreateFromFile(path),'Missing WAV')
    if not r.SetMediaItemTake_Source(take,src) then r.PCM_Source_Destroy(src) error('Cannot attach WAV') end
    local length=r.GetMediaSourceLength(src)
    -- Warm up constant-rate pages only within one uninterrupted source span.
    -- Discard the prefix on copy, preserving the beat and the buffer bounds.
    local lead=0
    if offset and not slope and offset/length+n/period<1 then
      lead=math.min(math.floor(offset/length*period),math.floor(rate*0.04))
    end
    assert(r.SetMediaItemInfo_Value(item,'D_LENGTH',(n+lead)/rate))
    if offset then
      assert(r.SetMediaItemTakeInfo_Value(take,'D_STARTOFFS',math.max(0,offset-lead*length/period)))
    end
    assert(r.SetMediaItemTakeInfo_Value(take,'B_PPITCH',1))
    assert(r.SetMediaItemTakeInfo_Value(take,'D_PLAYRATE',length*rate/period))
    if slope then
      local span=(n-bank.pageTail)*length/period
      assert(r.SetTakeStretchMarker(take,-1,0,offset)==0)
      assert(r.SetTakeStretchMarker(take,-1,span,offset+span)==1)
      assert(r.SetTakeStretchMarkerSlope(take,0,slope))
    end
    r.UpdateItemInProject(item)
    bank.readTake(take,rate,n+lead,function(buf,first)
      local write=r.gmem_write
      local base=at+first-1-2*lead
      for j=math.max(1,1+2*lead-first),#buf do
        local v=buf[j]
        if v>1 or v< -1 or v~=v then
          assert(math.abs(v)<math.huge,'Invalid audio')
          v=v>0 and 1 or -1
        end
        write(base+j,v)
      end
    end,offset and 8192 or 4096)
  end)
  r.DeleteTrack(track)
  assert(ok,err)
end

return function(lab,allocate)
  local s={renders=0}
  local groups,byClip,choices={},{}
  local write=r.gmem_write
  local function fill(path,n,at,rate,period,offset,slope)
    r.PreventUIRefresh(1)
    local ok,err=pcall(render,lab.bank,path,n,at,rate,period,offset,slope)
    r.PreventUIRefresh(-1)
    assert(ok,err)
    s.renders=s.renders+1
  end
  function s.page(clip,phase,at,bpm,slope,width)
    local span=math.min(width,clip.bars)
    local seconds=span*240/bpm
    local rate=math.min(hz,math.floor((lab.bank.pageWidth(clip)-lab.bank.pageTail)/seconds+1e-7))
    assert(rate>=8000,'Tempo too slow for pitch-preserving pages')
    local frames=math.ceil(seconds*rate-1e-7)
    local period=clip.bars*240*rate/bpm
    fill(clip.disk.path,frames+lab.bank.pageTail,at,rate,period,phase/clip.bars*clip.count/clip.hz,slope)
    return frames,-period,rate
  end
  function s.register(clip,row,p,data)
    if clip.page then return data[2] end
    local group=groups[clip.sample] or {}
    groups[clip.sample]=group
    local entry=group[clip.bars]
    if not entry then
      entry={path=row.folder..'/'..clip.file,slots={},speeds={},frames=-data[2]}
      group[clip.bars]=entry
    end
    byClip[clip]=entry
    entry.slots[#entry.slots+1]=p
    if entry.head then return -10000000-entry.head end
    return data[2]
  end
  local function prepare(clip,bpm)
    local entry=byClip[clip]
    if not entry or not bpm or bpm<=0 then return end
    local n=math.floor(clip.bars*240*hz/bpm+.5)
    local key=math.floor(bpm*1000+.5)
    if entry.speeds[key] then return end
    entry.speeds[key]=true
    local original=math.abs(clip.count/clip.hz*hz-n)<=1
    local at=n>1 and (original or n<=lab.bank.printFrames) and allocate(4+(original and 0 or 2*n))
    if not at then
      s.warning='Pitch cache full'
      return
    end
    if not original then
      fill(entry.path,n,at+4,hz,n)
    end
    write(at,key)
    write(at+1,original and 0 or n)
    write(at+2,entry.head or 0)
    write(at+3,entry.frames)
    entry.head=at
    for _,p in ipairs(entry.slots) do write(p+2,-10000000-at) end
  end
  local function selected(bpm,one)
    for lane,i in ipairs(lab.lanes) do
      local row=lab.versions[lab.dirs[i]] or lab.rows[i]
      local before=s.renders
      prepare(row[choices[i]],bpm)
      if one and before~=s.renders then return true end
      -- A queued launch can leave another clip playing up to the boundary.
      local base=lane*lab.bank.stride
      local n=r.gmem_read(base+2)
      if n>0 then
        local slot=(n-1)%4
        local playing=lab.versions[r.gmem_read(base+56+slot)] or lab.rows[i]
        prepare(playing[r.gmem_read(base+33+4*slot)],bpm)
      end
      if one and before~=s.renders then return true end
    end
  end
  function s.select(request)
    choices=request
    if not next(groups) then return end
    local t=r.GetPlayState()==1 and r.GetPlayPosition() or r.GetCursorPosition()
    selected(select(3,r.TimeMap_GetTimeSigAtTime(lab.project,t)))
  end
  function s.update()
    if not next(groups) then return end
    local t=r.GetPlayPosition()
    local i=r.FindTempoTimeSigMarker(lab.project,t)
    local _,_,bpm=r.TimeMap_GetTimeSigAtTime(lab.project,t)
    if i+1<r.CountTempoTimeSigMarkers(lab.project) then
      local _,_,_,_,start,_,_,linear=r.GetTempoTimeSigMarker(lab.project,math.max(0,i))
      local _,_,_,_,target=r.GetTempoTimeSigMarker(lab.project,i+1)
      if i>=0 and linear and start~=target then
        -- Bound the number of variants, even on very long accelerandi.
        local steps=math.max(1,math.min(12,math.ceil(math.abs(math.log(target/start))/.04)))
        local step=(target-start)/steps
        local k=math.max(0,math.min(steps,math.floor((bpm-start)/step+.5)))
        if not selected(start+step*k,true) and k<steps then selected(start+step*(k+1),true) end
        return
      end
      if not selected(bpm,true) then selected(target,true) end
    else selected(bpm,true) end
  end
  return s
end
