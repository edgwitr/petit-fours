-- One-shot REAPER 7 action. REAPER runs the LFO after this script exits.
local r=reaper
local title="Petit Fours - Touch & Assign"
local function target()
  local ok,idx,item,_,fx,p=r.GetTouchedOrFocusedFX(0)
  if not ok or item~=-1 or fx<0 or fx>=0x1000000 or p<0 then return end
  local t=idx==-1 and r.GetMasterTrack(0) or r.GetTrack(0,idx)
  if not t or fx>=r.TrackFX_GetCount(t) or p>=r.TrackFX_GetNumParams(t,fx) then return end
  local valid,name=r.TrackFX_GetParamName(t,fx,p,"")
  if not valid then return end
  local _,track=r.GetTrackName(t,"")
  local _,effect=r.TrackFX_GetFXName(t,fx,"")
  return {track=t,fx=fx,param=p,id=r.TrackFX_GetFXGUID(t,fx),
    label=track.." / "..effect.." / "..name,prefix="param."..p.."."}
end

local function read(a,key)
  local ok,v=r.TrackFX_GetNamedConfigParm(a.track,a.fx,a.prefix..key)
  if ok then return tonumber(v) end
end
local function write(a,key,v)
  return r.TrackFX_SetNamedConfigParm(a.track,a.fx,a.prefix..key,tostring(v))
end
local function check(a)
  if not a or not a.id then
    error("Touch a parameter on a top-level track or master FX first.",0)
  end
  for _,key in ipairs({"plink.active","acs.active","lfo.active"}) do
    if (read(a,key) or 0)~=0 then
      error(a.label.."\nExisting modulation detected. Use REAPER's parameter modulation editor.",0)
    end
  end
end

local function assign(a,hz,depth)
  local b=target()
  if not b or a.track~=b.track or a.id~=b.id or a.fx~=b.fx or a.param~=b.param then
    error("Target changed. Touch the parameter again.",0)
  end
  check(b)
  local base=r.TrackFX_GetParamNormalized(a.track,a.fx,a.param)
  local fields={{"mod.baseline",base},{"lfo.temposync",0},{"lfo.speed",hz},
    {"lfo.strength",depth/100},{"lfo.dir",0},{"lfo.shape",0},
    {"mod.active",1},{"lfo.active",1}}
  local changed={}
  local function edit()
    -- Modulation fields are created on demand by REAPER.
    if read(a,"mod.baseline")==nil then
      assert(write(a,"lfo.active",0),"Cannot initialize modulation")
    end
    for _,f in ipairs(fields) do
      f[3]=read(a,f[1])
      assert(f[3]~=nil,"Cannot read "..f[1])
    end
    for _,f in ipairs(fields) do
      if math.abs(f[2]-f[3])>0.000001 then
        changed[#changed+1]=f
        assert(write(a,f[1],f[2]),"Cannot write "..f[1])
        local actual=read(a,f[1])
        assert(actual and math.abs(actual-f[2])<0.0001,"Cannot verify "..f[1])
      end
    end
  end
  r.Undo_BeginBlock2(0)
  local ok,err=pcall(edit)
  if not ok then
    for i=#changed,1,-1 do
      local f=changed[i]
      local restored,success=pcall(write,a,f[1],f[3])
      if not restored or not success then err=err.."\nCheck Undo." end
    end
  end
  r.Undo_EndBlock2(0,title.." / "..a.label,-1)
  if not ok then error(err,0) end
end

local function run()
  local a=target()
  check(a)
  local ok,values=r.GetUserInputs(title.." / "..a.label,2,
    "Sine rate in Hz (0.05-10),Depth in % (0.1-100)","0.5,10")
  if not ok then return end
  local x,y=values:match("^([^,]+),([^,]+)$")
  local hz,depth=tonumber(x),tonumber(y)
  if not (hz and hz>=0.05 and hz<=10 and depth and depth>=0.1 and depth<=100) then
    error("Enter 0.05-10 Hz and 0.1-100 percent.",0)
  end
  assign(a,hz,depth)
end
local ok,err=pcall(run)
if not ok then r.ShowMessageBox(tostring(err),title,0) end
-- Disable ReaScript's automatic undo point on cancel or refusal.
r.defer(function() end)
