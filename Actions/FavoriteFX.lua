-- Edit these short names or pass a table from another action.
local favorites={
  eq='VST: ReaEQ (Cockos)',
  room='JS: Petit Fours - Mousse (Reverb)',
  delay='JS: Petit Fours - Madeleine (Delay)',
}
local r=reaper
local key,list,accept=...
local function run()
  if r.CountSelectedTracks(0)==0 then return false,'Select tracks first' end
  if not key then
    local keys={}
    for k in pairs(favorites) do keys[#keys+1]=k end
    table.sort(keys)
    local ok
    ok,key=r.GetUserInputs('Favorite FX',1,table.concat(keys,' / ')..',extrawidth=120','')
    if not ok then return end
  end
  local name=(list or favorites)[key]
  if not name then return false,'Unknown favorite: '..key end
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

  local targets={}
  for j=0,r.CountSelectedTracks(0)-1 do
    local t=r.GetSelectedTrack(0,j)
    local found=false
    for fx=0,r.TrackFX_GetCount(t)-1 do
      found=matches(t,fx)
      if found==nil then return false,'Cannot identify track FX' end
      if found then break end
    end
    if (accept and accept(t,found,id)) or (not accept and not found) then
      targets[#targets+1]=t
    end
  end
  if #targets==0 then return 0 end
  r.Undo_BeginBlock2(0)
  local added={}
  for _,t in ipairs(targets) do
    local fx=r.TrackFX_AddByName(t,name,false,-1)
    if fx>=0 then added[#added+1]={t,fx} end
    if fx<0 or not matches(t,fx) then
      for i=#added,1,-1 do r.TrackFX_Delete(table.unpack(added[i])) end
      r.Undo_EndBlock2(0,'Favorite FX - cancelled',-1)
      return false,'Could not insert '..name
    end
  end
  r.Undo_EndBlock2(0,'Favorite FX - '..key,-1)
  return #added
end
if not key then r.defer(function() end) end
local n,err=run()
if err and ...==nil then r.ShowMessageBox(err,'Favorite FX',0) end
return n,err
