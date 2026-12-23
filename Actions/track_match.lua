-- Compile once per query. Matching never changes selection or mixer scroll.
local r=reaper
return function(query)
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

  return matches
end
