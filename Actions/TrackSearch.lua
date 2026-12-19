-- Select tracks by literal words. Run directly or call the file with a query.
local r=reaper
local query=...
local function run()
  if type(query)~='string' then
    local ok
    ok,query=r.GetUserInputs('Track Search',1,'Track / fx:name / #number,extrawidth=160','')
    if not ok then return end
  end
  local terms={}
  for word in query:lower():gmatch('%S+') do
    local fx=word:match('^fx:(.+)')
    local number=word:match('^#(%d+)$')
    if word=='fx:' then return end
    terms[#terms+1]={fx=fx,number=tonumber(number),text=word}
  end
  if #terms==0 then return end

  local function matches(t,i)
    local _,name=r.GetTrackName(t)
    name=name:lower()
    for _,term in ipairs(terms) do
      if term.number then
        if term.number~=i then return false end
      elseif term.fx then
        local found=false
        for j=0,r.TrackFX_GetCount(t)-1 do
          local _,title=r.TrackFX_GetFXName(t,j,'')
          if title:lower():find(term.fx,1,true) then found=true break end
        end
        if not found then return false end
      elseif not name:find(term.text,1,true) then return false end
    end
    return true
  end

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
