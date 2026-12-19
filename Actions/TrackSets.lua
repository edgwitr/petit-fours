-- Named track selections stored in this project. No mix parameters are saved.
local r=reaper
local request=...
local section='PetitFours.TrackSets'
local function run()
  if type(request)~='string' then
    local ok
    ok,request=r.GetUserInputs('Track Sets',1,'+save / name recall / -remove,extrawidth=160','')
    if not ok then return end
  end
  local prefix,name=request:match('^%s*([+%-]?)%s*(.-)%s*$')
  if name=='' then return end
  if name:find('%c') or #name>72 then return false,'Invalid selection name' end
  -- Project keys are case insensitive. Escape delimiters and whitespace.
  local key=name:upper():gsub('[^A-Z0-9_%-]',function(c) return ('%%%02X'):format(c:byte()) end)
  local _,saved=r.GetProjExtState(0,section,key)
  if prefix=='+' then
    local ids={}
    for i=0,r.CountSelectedTracks(0)-1 do
      ids[#ids+1]=r.GetTrackGUID(r.GetSelectedTrack(0,i))
    end
    if #ids==0 then return false,'Select tracks first' end
    local value=table.concat(ids,' ')
    if value==saved then return #ids end
    if saved~='' and r.ShowMessageBox('Replace selection "'..name..'"?','Track Sets',4)~=6 then return end
    r.SetProjExtState(0,section,key,value)
    r.MarkProjectDirty(0)
    return #ids
  end
  if saved=='' then return false,'Unknown selection' end
  if prefix=='-' then
    if r.ShowMessageBox('Remove selection "'..name..'"?','Track Sets',4)~=6 then return end
    r.SetProjExtState(0,section,key,'')
    r.MarkProjectDirty(0)
    return 0
  end
  local selected={}
  for id in saved:gmatch('%S+') do selected[id]=true end
  local hits={}
  for i=0,r.CountTracks(0)-1 do
    local t=r.GetTrack(0,i)
    if selected[r.GetTrackGUID(t)] then hits[#hits+1]=t end
  end
  if #hits==0 then return false,'Saved tracks no longer exist' end
  r.SetOnlyTrackSelected(hits[1])
  for i=2,#hits do r.SetTrackSelected(hits[i],true) end
  r.SetMixerScroll(hits[1])
  return #hits
end
if ...==nil then r.defer(function() end) end
local n,err=run()
if err and ...==nil then r.ShowMessageBox(err,'Track Sets',0) end
return n,err
