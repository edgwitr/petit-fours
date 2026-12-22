-- Lua 5.4, from the repository root. No project mutation API is provided.
local a,b={},{}
local chain={
 [0]={name='Mix',children={101,205}},
 [101]={name='Group',children={900,421}},
 [900]={name='JS: A'},[421]={name='JS: B',parallel=2},
 [205]={name='Empty',parallel=1,children={}},
 [1]={name='Delay',parallel=1,bypass=true},[2]={name='Out'},
}
local console,selection='', {a,b}
reaper={
  CountSelectedTracks=function() return #selection end,
  GetSelectedTrack=function(_,i) return selection[i+1] end,
  GetTrackName=function(t) return true,t==a and '弦' or 'Bass' end,
  GetMediaTrackInfo_Value=function(t) return t==a and 1 or 3 end,
  TrackFX_GetCount=function(t) return t==a and 3 or 0 end,
  TrackFX_GetFXName=function(_,i) return true,chain[i].name end,
  TrackFX_GetEnabled=function(_,i) return not chain[i].bypass end,
  TrackFX_GetNamedConfigParm=function(_,i,k)
    local f=chain[i]
    if k=='parallel' then return true,tostring(f.parallel or 0) end
    if not f.children then return false,'' end
    if k=='container_count' then return true,tostring(#f.children) end
    local id=f.children[tonumber(k:match('^container_item%.(%d+)$'))+1]
    return id~=nil,tostring(id)
  end,
  defer=function() end,ShowConsoleMsg=function(s) console=s end
}
local scan=assert(loadfile('Actions/FXFlow.lua'))
assert(not scan(nil) and console=='')
local rows=scan(a)
assert(#rows==7 and rows[4].path=='1.1.2' and rows[4].parallel==2 and rows[4].index==421)
assert(rows[5].children==0 and rows[6].parallel==1 and not rows[6].enabled)
assert(#scan(b)==0 and #scan(a,true)==3 and console=='')
scan()
assert(console==[[FX Flow
#1  弦
  1  serial  Mix
    1.1  serial  Group
      1.1.1  serial  JS: A
      1.1.2  parallel + MIDI  JS: B
    1.2  parallel  Empty [empty]
  2  parallel  [bypass] Delay
  3  serial  Out
#3  Bass
  No FX
]])
chain[0].children[1]=false
assert(not scan(a) and #scan(a,true)==3)
selection={}
scan()
assert(console:find('Select one'))
print('FX Flow: nesting, both parallel modes, bypass, empty, missing child and multi-selection OK')
