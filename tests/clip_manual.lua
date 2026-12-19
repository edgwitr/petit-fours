-- Exercise keyboard requests and transport cleanup without an audio device.
local mem,project={},{}
local flags={1,2,0}
local current,params=project,{}
local exit,frame,key,playing
local cursor,left,right,rep=7,2,6,0
local function noop() end
local function id(_,q) return q end
gfx={w=590,h=242,init=noop,setfont=noop,set=noop,rect=noop,drawstr=noop,
     update=noop,quit=noop,getchar=function() return key end}
reaper={
  EnumProjects=function() return current,'/tmp/PetitClipLab.RPP' end,
  CountTracks=function() return 3 end,CountMediaItems=function() return 3 end,
  GetMediaTrackInfo_Value=function(i) return flags[i] end,
  SetMediaTrackInfo_Value=function(i,_,v) flags[i]=v return true end,
  GetTrack=function(_,i) return i+1 end, GetTrackGUID=function(i) return tostring(i) end,
  CountTrackMediaItems=function() return 1 end,GetTrackMediaItem=function(i) return i end,
  GetMediaItemInfo_Value=function(_,k) return k=='D_LENGTH' and 16 or 0 end,
  GetActiveTake=function(i) return i end,TakeIsMIDI=function() return true end,
  MIDI_CountEvts=function() return true,1 end,
  MIDI_GetNote=function(i) return true,false,false,0,1,0,60+i,90 end,
  MIDI_GetProjTimeFromPPQPos=id,TimeMap2_timeToQN=id,TimeMap2_QNToTime=id,
  TrackFX_GetFXName=function() return true,'Clip Lab' end,TrackFX_GetParamName=function() return true,'Session' end,
  TrackFX_GetParam=function(i,_,k) return k==0 and i or params[i] or 0 end,
  TrackFX_SetParam=function(i,_,k,v) assert(k==1) params[i]=v return true end,
  ValidatePtr2=function(p) return p==project end,
  GetPlayStateEx=function(p) assert(p==project) return playing and 1 or 0 end,
  SetEditCurPos2=function(p,x) assert(p==project) cursor=x end,
  gmem_attach=noop,gmem_read=function(i) return mem[i] or 0 end,gmem_write=function(i,v) mem[i]=v end,
  GetCursorPosition=function() return cursor end,SetEditCurPos=function(x) cursor=x end,
  GetPlayPosition=function() return 1 end,GetPlayState=function() return playing and 1 or 0 end,
  OnPlayButton=function() playing=true end,OnStopButtonEx=function(p) assert(p==project) playing=false end,
  GetSet_LoopTimeRange2=function(_,set,_,a,b) if set then left,right=a,b end return left,right end,
  GetSetRepeatEx=function(_,v) if v>=0 then rep=v end return rep end,
  ValidatePtr=function() return true end,atexit=function(f) exit=f end,defer=function(f) frame=f end,
}
dofile('Actions/ClipManual.lua')
assert(playing and left==0 and right==16 and rep==1 and cursor==0)
assert(mem[16384+17]==3 and mem[32768+18]==2 and mem[49152+19]==1)
local function press(c,a,b,d)
  key=c:byte()
  frame()
  assert(mem[16384]==a and mem[32768]==b and mem[49152]==d)
end
press('4',4,2,3)
press('t',4,0,3)
press('e',4,3,3)
press('g',4,3,0)
press(' ',4,3,0)
exit()
assert(not playing and left==2 and right==6 and cursor==7 and rep==0 and mem[0]==0)
local manual=assert(loadfile('Actions/ClipManual.lua'))
local custom={{4,1,1,1},{1,3,1,1},{1,1,2,1}}
manual(custom)
assert(mem[16384+17]==4 and mem[32768+18]==3 and mem[49152+19]==2)
assert(mem[0]>0 and params[1]==mem[0] and params[3]==mem[0])
assert(flags[1]==3 and flags[2]==2 and flags[3]==2)
flags[3]=3
current={}
key=0
frame()
exit()
assert(not playing and cursor==7 and rep==0 and mem[0]==0 and params[1]==0)
assert(flags[1]==1 and flags[2]==2 and flags[3]==1)
print('Clip Manual: per-lane requests, rests and cleanup OK')

for _,invalid in ipairs({0,5,1.5}) do
  custom[1][1]=invalid
  assert(not pcall(manual,custom) and not playing and mem[0]==0)
end
-- A second launch may not write into a live session, even from another tab.
current=project
mem[0],mem[16384]=198,4
local ok,err=pcall(dofile,'Actions/ClipManual.lua')
assert(not ok and err:find('already running') and mem[0]==198 and mem[16384]==4)
mem[0]=0
-- A failure partway through arming must undo the successful writes.
local setParam=reaper.TrackFX_SetParam
reaper.TrackFX_SetParam=function(i,fx,k,v)
  if i==2 then return false end
  return setParam(i,fx,k,v)
end
assert(not pcall(dofile,'Actions/ClipManual.lua'))
assert(params[1]>0)
exit()
assert(params[1]==0 and cursor==7 and rep==0 and left==2 and right==6 and mem[0]==0)
print('Clip Manual: session lock and failed launch cleanup OK')
