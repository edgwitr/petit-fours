local a={id='a',name='Lead / A',fx={'Cream Horn','Baked Alaska'}}
local b={id='b',name='Lead / B',fx={'Cream Horn'}}
local c={id='c',name='低音 [1]',fx={'Treacle'}}
local tracks,selected,store,dirty,answer={a,b,c},{[c]=true},{},0,6
local first
local function chosen()
  local list={}
  for _,t in ipairs(tracks) do if selected[t] then list[#list+1]=t end end
  return list
end
reaper={
  CountTracks=function() return #tracks end,GetTrack=function(_,i) return tracks[i+1] end,
  GetTrackGUID=function(t) return t.id end,GetTrackName=function(t) return true,t.name end,
  TrackFX_GetCount=function(t) return #t.fx end,
  TrackFX_GetFXName=function(t,i) return true,t.fx[i+1] end,
  SetOnlyTrackSelected=function(t) selected={[t]=true} end,
  SetTrackSelected=function(t,v) selected[t]=v end,SetMixerScroll=function(t) first=t end,
  CountSelectedTracks=function() return #chosen() end,GetSelectedTrack=function(_,i) return chosen()[i+1] end,
  GetProjExtState=function(_,section,k) return 1,store[section..k] or '' end,
  SetProjExtState=function(_,section,k,v) store[section..k]=v end,
  MarkProjectDirty=function() dirty=dirty+1 end,ShowMessageBox=function() return answer end,
}
local search=assert(loadfile('Actions/TrackSearch.lua'))
local sets=assert(loadfile('Actions/TrackSets.lua'))
assert(not search('  ') and not search('fx:') and selected[c])
assert(search('低音 [1]')==1 and first==c)
assert(search('lead fx:BAKED fx:ALASKA')==1 and first==a)
assert(search('fx:horn')==2 and selected[b])
assert(sets('+Keys A')==2 and dirty==1)
assert(search('#3')==1 and first==c)
assert(not search('#0') and not search('fx:nope') and selected[c])
answer=7
assert(not sets('+Keys A') and not sets('-Keys A') and dirty==1)
a.name='New name'
tracks={c,b,a}
assert(sets('keys a')==2 and selected[a] and selected[b] and first==b)
tracks={c,a}
assert(sets('keys a')==1 and first==a)
tracks={c}
assert(search('#1')==1 and not sets('keys a') and selected[c])
answer=6
assert(sets('-keys a')==0 and dirty==2 and not sets('keys a'))
assert(sets('+低音')==1 and sets('低音')==1)
local saved=store
store={}
assert(not sets('低音'))
store=saved
selected={}
assert(not sets('+empty') and not sets('+') and dirty==3)
print('Track Search and Track Sets: queries, reorder, missing tracks, confirmations and project isolation OK')
