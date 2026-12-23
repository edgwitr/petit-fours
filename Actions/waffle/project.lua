local r=reaper
return function(project,tracks)
  if tracks then return tracks end
  tracks={}
  for i=0,r.CountTracks(project)-1 do tracks[i+1]=r.GetTrack(project,i) end
  return tracks
end
