local track,fields,fxid,answer,warning,blocks,fail,changed,master,item,idx
local function reset()
  track,fields,fxid,answer,warning,blocks={},{},"id","0.5,10",nil,0
  fail,changed,master,item,idx=nil,false,false,-1,0
end
local function key(k) return assert(k:match("^param%.12%.(.+)$")) end
reaper={
  GetTouchedOrFocusedFX=function(mode) assert(mode==0) return true,master and -1 or 0,item,0,idx,12 end,
  GetTrack=function(_,i) assert(i==0) return track end,GetMasterTrack=function() return track end,
  TrackFX_GetCount=function() return 1 end,TrackFX_GetNumParams=function() return 15 end,
  TrackFX_GetParamName=function() return true,"Cutoff" end,
  GetTrackName=function() return true,"Lead" end,TrackFX_GetFXName=function() return true,"Cassata" end,
  TrackFX_GetFXGUID=function() return fxid end,TrackFX_GetParamNormalized=function() return .42 end,
  TrackFX_GetNamedConfigParm=function(_,_,k)
    local v=fields[key(k)]
    return v~=nil,tostring(v)
  end,
  TrackFX_SetNamedConfigParm=function(_,_,k,v)
    local name=key(k)
    assert(blocks==1)
    if name==fail then fail=nil return false end
    if not fields["mod.baseline"] then
      for _,n in ipairs({"mod.baseline","mod.active","lfo.active","lfo.speed","lfo.strength",
        "lfo.temposync","lfo.dir","lfo.shape"}) do fields[n]=0 end
    end
    fields[name]=tonumber(v)
    return true
  end,
  Undo_BeginBlock2=function() blocks=blocks+1 end,Undo_EndBlock2=function() blocks=blocks-1 end,
  GetUserInputs=function(label) assert(label:find("Cutoff")) if changed then fxid="new" end return answer~=nil,answer end,
  ShowMessageBox=function(msg) warning=msg end,defer=function() end
}
local function run()
  dofile("Actions/Petit Fours Touch and Assign.lua")
  assert(blocks==0)
end
for _,m in ipairs({false,true}) do
  reset() master=m run()
  assert(not warning and fields["mod.baseline"]==.42 and fields["lfo.speed"]==.5)
  assert(fields["lfo.strength"]==.1 and fields["lfo.active"]==1 and fields["mod.active"]==1)
end
for _,n in ipairs({"lfo.active","plink.active","acs.active"}) do
  reset() fields[n]=1 run() assert(warning and fields[n]==1 and not fields["mod.baseline"])
end
reset() answer=nil run() assert(not warning and not next(fields))
for _,s in ipairs({"0,1","0.1,101","a,b","1","1,-1"}) do
  reset() answer=s run() assert(warning and not next(fields))
end
reset() changed=true run() assert(warning and not next(fields))
reset() item=0 run() assert(warning and not next(fields))
reset() idx=0x1000000 run() assert(warning and not next(fields))
reset() fail="lfo.active" run() assert(warning and not next(fields))
reset() fail="lfo.strength" run() assert(warning and fields["lfo.speed"]==0 and fields["mod.baseline"]==0)
print("Touch & Assign: track/master, existing modulation, cancellation, scope and rollback OK")
