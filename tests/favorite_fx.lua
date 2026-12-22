-- Lua 5.4. Simulate missing, ambiguous and failed insertions without installing FX.
local a,b={'other'},{}
local tracks={a,b}
local installed={'id'}
local fail,wrong,cancel,undo
reaper={
  CountSelectedTracks=function() return #tracks end,
  GetSelectedTrack=function(_,i) return tracks[i+1] end,
  EnumInstalledFX=function(i) return installed[i+1]~=nil,'JS: QA',installed[i+1] end,
  TrackFX_GetCount=function(t) return #t end,
  TrackFX_GetNamedConfigParm=function(t,i,k) assert(k=='fx_ident') return true,t[i+1] end,
  TrackFX_AddByName=function(t,name,rec,mode)
    assert(undo and name=='JS: QA' and not rec and mode==-1)
    if t==fail then return -1 end
    t[#t+1]=t==wrong and 'wrong' or 'id'
    return #t-1
  end,
  TrackFX_Delete=function(t,i) assert(undo) table.remove(t,i+1) end,
  Undo_BeginBlock2=function() assert(not undo) undo=true end,
  Undo_EndBlock2=function() assert(undo) undo=false end,
  defer=function() end,
  GetUserInputs=function() cancel=true return false end,
}
local add=assert(loadfile('Actions/FavoriteFX.lua'))
local function insert(filter) return add('qa',{qa='JS: QA'},filter) end
assert(not add() and cancel and undo==nil)
assert(not add('unknown') and not add('room'))
installed[2]='other'
assert(not insert() and undo==nil)
installed[2]=nil
fail=b
assert(not insert() and #a==1 and #b==0 and undo==false)
fail,wrong=nil,b
assert(not insert() and #a==1 and a[1]=='other' and #b==0 and not undo)
wrong=nil
assert(insert()==2 and insert()==0)
assert(insert(function(t,found) return found and t==a end)==1 and #a==3 and #b==1)
tracks={}
assert(not insert())
print('Favorite FX: cancellation, ambiguity, rollback, repeat and filter OK')
