local r=reaper
return function(project,tracks)
  local num,den=r.TimeMap_GetTimeSigAtTime(project,0)
  assert(num==4 and den==4 and r.CountTempoTimeSigMarkers(project)==0,
         'Waffle needs fixed 4/4 without tempo markers')
  if tracks then return tracks end
  tracks={}
  for i=0,r.CountTracks(project)-1 do tracks[i+1]=r.GetTrack(project,i) end
  return tracks
end
