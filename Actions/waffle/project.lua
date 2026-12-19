-- Keep the same MIDI lanes across stop/relaunch, even if selection changes.
local r=reaper
return function(project,tracks)
  local num,den=r.TimeMap_GetTimeSigAtTime(project,0)
  assert(num==4 and den==4 and r.CountTempoTimeSigMarkers(project)==0,
         'Clips needs fixed 4/4 without tempo markers')
  if not tracks then
    tracks={}
    local n=r.CountSelectedTracks(project)
    local get=n>0 and r.GetSelectedTrack or r.GetTrack
    if n==0 then n=r.CountTracks(project) end
    assert(n>=1 and n<=3,'Select one to three MIDI tracks')
    for i=1,n do tracks[i]=get(project,i-1) end
  end
  for _,t in ipairs(tracks) do
    assert(r.ValidatePtr2(project,t,'MediaTrack*') and r.GetMediaTrackInfo_Value(t,'I_FXEN')>0,
           'Clips needs tracks with FX enabled')
    for j=0,r.CountTrackMediaItems(t)-1 do
      local item=r.GetTrackMediaItem(t,j)
      local take=r.GetActiveTake(item)
      if take and r.GetMediaItemInfo_Value(item,'B_MUTE')==0 and
         r.GetMediaItemInfo_Value(item,'D_POSITION')<r.TimeMap2_QNToTime(project,16)-1e-8 then
        assert(r.TakeIsMIDI(take),'Select MIDI-only tracks')
        if r.GetMediaItemInfo_Value(item,'B_LOOPSRC')~=0 then
          local length,qn=r.GetMediaSourceLength(r.GetMediaItemTake_Source(take))
          local start=r.GetMediaItemInfo_Value(item,'D_POSITION')
          local finish=start+r.GetMediaItemInfo_Value(item,'D_LENGTH')
          local span=r.TimeMap2_timeToQN(project,finish)-r.TimeMap2_timeToQN(project,start)
          assert(qn and r.GetMediaItemTakeInfo_Value(take,'D_STARTOFFS')==0 and
                 span*r.GetMediaItemTakeInfo_Value(take,'D_PLAYRATE')<=length+1e-6,
                 'Use unlooped MIDI items')
        end
      end
    end
  end
  return tracks
end
