-- Select tracks by literal words. Run directly or call the file with a query.
local r=reaper
local query=...
local function run()
  if type(query)~='string' then
    local ok
    ok,query=r.GetUserInputs('Track Search',1,'Track / fx:name / #number,extrawidth=160','')
    if not ok then return end
  end
  local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
  local matches=dofile(dir..'track_match.lua')(query)
  if not matches then return end
  local hits={}
  for i=1,r.CountTracks(0) do
    local t=r.GetTrack(0,i-1)
    if matches(t,i) then hits[#hits+1]=t end
  end
  if #hits==0 then return false,'No matching tracks' end
  r.SetOnlyTrackSelected(hits[1])
  for i=2,#hits do r.SetTrackSelected(hits[i],true) end
  r.SetMixerScroll(hits[1])
  return #hits
end
-- A cancelled or empty search should not create an automatic undo point.
if ...==nil then r.defer(function() end) end
local n,err=run()
if err and ...==nil then r.ShowMessageBox(err,'Track Search',0) end
return n,err
