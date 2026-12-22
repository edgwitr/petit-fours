local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local fxlib=dofile(dir..'fx/init.lua')
local r=reaper
-- Set a single normalized parameter once, without creating a persistent link.
local key,param,value,list=...
local favorites=list or fxlib.favorites
local function run()
  if r.CountSelectedTracks(0)==0 then return false,'Select tracks first' end
  if not key then
    local ok,fields=r.GetUserInputs('Set FX',3,'Favorite,Parameter,Knob position (0-100%),separator=;','room;Mix (%);25')
    if not ok then return end
    key,param,value=fields:match('^([^;]+);([^;]+);([^;]+)$')
    value=(tonumber(value) or -1)/100
  end
  local name=favorites[key]
  if not name then return false,'Unknown favorite: '..tostring(key) end
  if type(value)~='number' or not (value>=0 and value<=1) then return false,'Invalid knob position' end
  local matches,err=fxlib.resolve(name)
  if not matches then return false,err end
  local targets={}
  local function inspect(t,fx)
    if r.TrackFX_GetOffline(t,fx) then return 'FX is offline' end
    local p
    for i=0,r.TrackFX_GetNumParams(t,fx)-1 do
      local ok,label=r.TrackFX_GetParamName(t,fx,i,'')
      if ok and label==param then
        if p then return 'Ambiguous parameter: '..param end
        p=i
      end
    end
    if not p then return 'Parameter not found: '..tostring(param) end
    if r.GetFXEnvelope(t,fx,p,false) then return 'Parameter has an envelope' end
    for _,field in ipairs({'plink.active','acs.active','lfo.active'}) do
      local _,active=r.TrackFX_GetNamedConfigParm(t,fx,'param.'..p..'.'..field)
      if (tonumber(active) or 0)~=0 then return 'Parameter has modulation' end
    end
    local old=r.TrackFX_GetParamNormalized(t,fx,p)
    if math.abs(old-value)>1e-7 then targets[#targets+1]={t,fx,p,old} end
  end
  for j=0,r.CountSelectedTracks(0)-1 do
    local t=r.GetSelectedTrack(0,j)
    for fx=0,r.TrackFX_GetCount(t)-1 do
      local hit=matches(t,fx)
      if hit==nil then return false,'Cannot identify track FX' end
      if hit then
        local problem=inspect(t,fx)
        if problem then return false,problem end
      end
    end
  end
  if #targets==0 then return 0 end
  local function write(a,v)
    local ok=r.TrackFX_SetParamNormalized(a[1],a[2],a[3],v)
    r.TrackFX_EndParamEdit(a[1],a[2],a[3])
    return ok
  end
  r.Undo_BeginBlock2(0)
  for i,a in ipairs(targets) do
    if not write(a,value) then
      for j=i-1,1,-1 do write(targets[j],targets[j][4]) end
      r.Undo_EndBlock2(0,'Set FX - cancelled',-1)
      return false,'Could not set '..param
    end
  end
  r.Undo_EndBlock2(0,'Set FX - '..key..' / '..param,-1)
  return #targets
end
if ...==nil then r.defer(function() end) end
local n,err=run()
if ...==nil and (err or n==0) then r.ShowMessageBox(err or 'No changes','Set FX',0) end
return n,err
