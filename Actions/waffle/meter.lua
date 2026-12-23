-- Four internal units per measure, independent of REAPER beats and MIDI QN.
local M={}
-- Clip lengths use whole notes internally (4 QN), never project measures.
function M.signature(time)
  if not reaper.TimeMap_GetTimeSigAtTime then return '4/4',1 end
  local n,d=reaper.TimeMap_GetTimeSigAtTime(0,time or 0)
  return n..'/'..d,n/d
end
function M.ratio(signature)
  local n,d=signature:match('^(%d+)/(%d+)$')
  n,d=tonumber(n),tonumber(d)
  assert(n and n>=1 and n<=255 and d>=1 and d<=64 and d&(d-1)==0,'Use a meter such as 7/8 or 5/4')
  return n/d
end
function M.fromQN(q)
  if not reaper.TimeMap_QNToMeasures then return q end
  local index,a,b=reaper.TimeMap_QNToMeasures(0,q)
  local grid=4*(index-1+(q-a)/(b-a))
  local edge=4*math.floor(grid/4+.5)
  return math.abs(grid-edge)<1e-9 and edge or grid
end
function M.toQN(grid)
  if not reaper.TimeMap_GetMeasureInfo then return grid end
  local i=math.floor(grid/4)
  local _,a,b=reaper.TimeMap_GetMeasureInfo(0,i)
  return a+(grid/4-i)*(b-a)
end
function M.at(time)
  return M.fromQN(reaper.TimeMap2_timeToQN(0,time))
end
function M.time(grid)
  return reaper.TimeMap2_QNToTime(0,M.toQN(grid))
end
-- JSFX beat_position counts denominator beats, continuously across changes.
-- Store only changes of meter. REAPER supplies tempo every audio block.
function M.map(project)
  local r=reaper
  local num,den=r.TimeMap_GetTimeSigAtTime(project,0)
  local map={0,0,num,den}
  for i=0,r.CountTempoTimeSigMarkers(project)-1 do
    local _,time,_,_,_,n,d=r.GetTempoTimeSigMarker(project,i)
    if time>0 and n>0 and (n~=num or d~=den) then
      local beat,measure,_,full=r.TimeMap2_timeToBeats(project,time)
      assert(math.abs(beat)<1e-5,'Place time signature changes at measure boundaries')
      map[#map+1]=full
      map[#map+1]=measure*4
      map[#map+1]=n
      map[#map+1]=d
      num,den=n,d
    end
  end
  return map
end
return M
