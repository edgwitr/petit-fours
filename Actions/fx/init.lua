local favorites={
  eq='VST: ReaEQ (Cockos)',
  room='JS: Petit Fours Reverb - Angel Cake',
  delay='JS: Petit Fours Delay - Millefeuille',
}
local r=reaper
local function resolve(name)
  local i,id=0
  while true do
    local ok,title,ident=r.EnumInstalledFX(i)
    if not ok then break end
    if title==name then
      if id then return false,'Ambiguous FX: '..name end
      id=ident
    end
    i=i+1
  end
  if not id or id=='' then return false,'FX not found: '..name end

  local function matches(t,fx)
    local ok,actual=r.TrackFX_GetNamedConfigParm(t,fx,'fx_ident')
    if not ok then return nil end
    if actual==id then return true end
    -- VST instances may append a plug-in ID to the enumerated library path.
    return actual:sub(1,#id+1)==id..'<' and
      select(2,r.TrackFX_GetNamedConfigParm(t,fx,'fx_name'))==name
  end

  return matches,id
end
return {favorites=favorites,resolve=resolve}
