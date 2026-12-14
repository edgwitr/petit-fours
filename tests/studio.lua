-- Run from the repository root with lua tests/studio.lua.
local frame,key,selected,opened,theme,blocks=nil,0,0,nil,"",0
local chain={}
local function noop() end
gfx={w=720,h=550,mouse_x=0,mouse_y=0,mouse_cap=0,mouse_wheel=0,
  init=noop,setfont=noop,rect=noop,drawstr=noop,set=noop,update=noop,
  getchar=function() return key end}
reaper={
  defer=function(f) frame=f end, time_precise=os.clock,
  GetResourcePath=function() return "." end,file_exists=function() return true end,
  GetExtState=function() return theme end,SetExtState=function(_,_,v) theme=v end,
  CountSelectedTracks=function() return selected end,GetSelectedTrack=function() return chain end,
  GetTrackGUID=tostring,GetTrackName=function() return true,"Test" end,
  GetMediaTrackInfo_Value=function() return 1 end,
  Undo_BeginBlock2=function() blocks=blocks+1 end,
  Undo_EndBlock2=function() blocks=blocks-1 end,
  TrackFX_GetCount=function(t) return #t end,
  TrackFX_GetInstrument=function(t) return t[1] and t[1].instrument and 0 or -1 end,
  TrackFX_AddByName=function(t,name,_,mode)
    local i=mode==-1000 and 1 or #t+1
    table.insert(t,i,{name=name,instrument=mode==-1000,on=true})
    return i-1
  end,
  TrackFX_Show=function(t,i) opened=t[i+1].name end,
  TrackFX_GetFXName=function(t,i) return true,t[i+1].name end,
  TrackFX_GetEnabled=function(t,i) return t[i+1].on end,
  TrackFX_SetEnabled=function(t,i,on) t[i+1].on=on end
}
dofile("Actions/Petit Fours Studio.lua")
local function tick(k)
  key=k and k:byte() or 0
  frame()
  assert(blocks==0)
end
tick("1")
selected=2
tick("9")
assert(#chain==0)
selected=1
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=77,421,1
tick()
tick()
assert(#chain==1 and opened=="JS: dotfiles/halo.jsfx")
gfx.mouse_cap=0
tick("1")
tick("2")
assert(#chain==2 and opened=="JS: dotfiles/sprout.jsfx")
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=663,159,1
tick()
assert(not chain[1].on and chain[2].on)
gfx.mouse_cap=0
tick("b")
assert(chain[1].on)
tick("8")
tick("b")
assert(not chain[3].on)
tick("t")
assert(theme=="cream")
print("Studio OK")
