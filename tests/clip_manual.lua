-- Exercise keyboard requests and transport cleanup without an audio device.
local mem,project={},{}
local exit,frame,key,playing
local cursor,left,right,rep=7,2,6,0
local function noop() end
local function id(_,q) return q end
gfx={w=590,h=242,init=noop,setfont=noop,set=noop,rect=noop,drawstr=noop,
     update=noop,quit=noop,getchar=function() return key end}
reaper={
  EnumProjects=function() return project,'/tmp/PetitClipLab.RPP' end,
  CountTracks=function() return 3 end,CountMediaItems=function() return 3 end,
  GetTrack=function(_,i) return i+1 end, GetTrackGUID=function(i) return tostring(i) end,
  CountTrackMediaItems=function() return 1 end,GetTrackMediaItem=function(i) return i end,
  GetMediaItemInfo_Value=function(_,k) return k=='D_LENGTH' and 16 or 0 end,
  GetActiveTake=function(i) return i end,TakeIsMIDI=function() return true end,
  MIDI_CountEvts=function() return true,1 end,
  MIDI_GetNote=function(i) return true,false,false,0,1,0,60+i,90 end,
  MIDI_GetProjTimeFromPPQPos=id,TimeMap2_timeToQN=id,TimeMap2_QNToTime=id,
  TrackFX_GetFXName=function() return true,'Clip Lab' end,TrackFX_GetParam=function(i) return i end,
  gmem_attach=noop,gmem_read=function(i) return mem[i] or 0 end,gmem_write=function(i,v) mem[i]=v end,
  GetCursorPosition=function() return cursor end,SetEditCurPos=function(x) cursor=x end,
  GetPlayPosition=function() return 1 end,GetPlayState=function() return playing and 1 or 0 end,
  OnPlayButton=function() playing=true end,OnStopButton=function() playing=false end,
  GetSet_LoopTimeRange2=function(_,set,_,a,b) if set then left,right=a,b end return left,right end,
  GetSetRepeatEx=function(_,v) if v>=0 then rep=v end return rep end,
  ValidatePtr=function() return true end,atexit=function(f) exit=f end,defer=function(f) frame=f end,
}
dofile('Actions/ClipManual.lua')
assert(playing and left==0 and right==16 and rep==1 and cursor==0)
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
print('Clip Manual: per-lane requests, rests and cleanup OK')
