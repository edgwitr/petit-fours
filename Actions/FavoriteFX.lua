local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local fxlib=dofile(dir..'fx/init.lua')
local r=reaper
local key,list,accept=...
local favorites=list or fxlib.favorites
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
  local name=favorites[key]
  if not name then return false,'Unknown favorite: '..key end
  local matches,id=fxlib.resolve(name)
  if not matches then return false,id end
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
if ...==nil then r.defer(function() end) end
local n,err=run()
if err and ...==nil then r.ShowMessageBox(err,'Favorite FX',0) end
return n,err
