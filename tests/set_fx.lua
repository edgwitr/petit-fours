-- Lua 5.4. Verify preflight, rollback and private configurations.
local tracks={{.1,.2},{.3}}
local undo,writes,fail,mod,duplicate=false,0
local prompt
reaper={
  CountSelectedTracks=function() return #tracks end,
  GetSelectedTrack=function(_,i) return tracks[i+1] end,
  EnumInstalledFX=function(i) return i==0,'My FX','id' end,
  TrackFX_GetCount=function(t) return #t end,
  TrackFX_GetOffline=function() return false end,
  TrackFX_GetNamedConfigParm=function(t,i,k)
    if k=='fx_ident' then return true,'id' end
    return true,t==mod and k=='param.0.lfo.active' and '1' or '0'
  end,
  TrackFX_GetNumParams=function() return duplicate and 2 or 1 end,
  TrackFX_GetParamName=function() return true,'Mix (%)' end,
  GetFXEnvelope=function(_,_,_,create) assert(not create) end,
  TrackFX_GetParamNormalized=function(t,i) return t[i+1] end,
  TrackFX_SetParamNormalized=function(t,i,p,v)
    assert(undo and p==0)
    if t==fail then return false end
    writes=writes+1
    t[i+1]=v
    return true
  end,
  TrackFX_EndParamEdit=function() assert(undo) end,
  Undo_BeginBlock2=function() assert(not undo) undo=true end,
  Undo_EndBlock2=function() assert(undo) undo=false end,
  GetUserInputs=function() return prompt~=nil,prompt end,
}
local pf=dofile('Actions/init.lua')
pf.setup{favorites={test='My FX'}}
local function set() return pf.fx.set('test','Mix (%)',.25) end
mod=tracks[2]
assert(not set() and writes==0)
mod,duplicate=nil,true
assert(not set() and writes==0)
duplicate,fail=false,tracks[2]
assert(not set() and writes==4 and not undo)
assert(tracks[1][1]==.1 and tracks[1][2]==.2 and tracks[2][1]==.3)
fail=nil
local w={}
local edit=pf.prompt(pf.fx.set)
assert(not edit(w))
prompt='test;Mix (%);25'
assert(edit(w)==3 and set()==0 and writes==7)
assert(not dofile('Actions/init.lua').fx.set('test','Mix (%)',.2))
print('FX batch: preflight, rollback, prompt, repeated instances and alias isolation OK')
