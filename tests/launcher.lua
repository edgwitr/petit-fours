-- Lua 5.4. Simulate the transport, source notes and new takes.
local t,src,items={}, {}, {}
local pos,state,repeatMode,left,right,edits=0,0,0,2,6,0
local exit
local function id(_,n) return n end
local function noop() end
reaper={
  CountTracks=function() return 1 end,GetTrack=function() return t end,
  GetTrackGUID=function() return 'track1' end,
  CountTrackMediaItems=function() return 1 end,GetTrackMediaItem=function() return src end,
  GetMediaItemInfo_Value=function(_,k) return k=='D_LENGTH' and 16 or 0 end,
  TakeIsMIDI=function() return true end,GetActiveTake=function(it) return it end,
  MIDI_CountEvts=function() return true,3 end,
  MIDI_GetNote=function(_,n) return true,false,n==2,4*n,4*n+5,2,60+n,85 end,
  MIDI_GetProjTimeFromPPQPos=id,TimeMap2_timeToQN=id,TimeMap2_QNToTime=id,
  GetProjectLength=function() return 16+4*#items end,
  CreateNewMIDIItemInProj=function(track,a,b)
    assert(track==t and b-a==4 and a==16+#items*4)
    local it={start=a}
    table.insert(items,it)
    return it
  end,
  MIDI_GetPPQPosFromProjTime=function(it,q) return q-it.start end,
  MIDI_InsertNote=function(it,_,_,a,b,ch,p,v)
    assert(it~=src and a==0 and b==4 and ch==2 and v==85)
    it.pitch=p
    return true
  end,
  MIDI_Sort=noop,GetSetMediaItemTakeInfo_String=noop,
  GetPlayState=function() return state end,GetPlayPosition=function() return pos end,
  SetEditCurPos=function(q) pos=q end,OnPlayButton=function() state=1 end,
  GetSet_LoopTimeRange2=function(_,set,_,a,b)
    if set then left,right=a,b end
    return left,right
  end,
  GetSetRepeat=function(n) if n>=0 then repeatMode=n end return repeatMode end,
  GetSetRepeatEx=function(_,n) repeatMode=n end,
  ValidatePtr=function() return true end,ValidatePtr2=function() return true end,
  atexit=function(fn) exit=fn end,
}
gfx={w=1020,h=550}
local panel=dofile('Actions/waffle/launcher.lua')
local w={project={},pages={},button=noop,name=noop,text=noop,box=noop,page=function() return 0,0 end,
  edit=function(_,fn) fn() edits=edits+1 end}
panel(w)
assert(not pcall(w.launch,3) and #items==0)
w.launch(1)
assert(items[1].pitch==60 and left==16 and right==20 and repeatMode==1)
pos=19.95
assert(not pcall(w.launch,2))
pos=16.4
w.launch(2)
assert(items[2].pitch==61 and left==16 and right==24)
assert(not pcall(w.launch,1) and edits==2)
pos=20.1
w.tick(w)
assert(left==20 and right==24)
state=0
w.tick(w)
assert(left==2 and right==6 and repeatMode==0)
w.launch(1)
left,right=3,7
exit()
assert(left==3 and right==7)
print('Launcher: note clipping, muted notes, queued transition, timing guard and loop restoration OK')

-- Independent choices survive a queued change. Only the sounding cells move.
local controls,marks={},{}
w.button=function(x,y,width,text,fn,fill)
  controls[x..'/'..y]={fn=fn,fill=fill}
end
w.box=function(x,y,width,height)
  if height==32 then marks[#marks+1]=x end
end
local function draw()
  controls,marks={},{}
  panel(w)
end
state=0
draw()
controls['208/116'].fn()
pos=28.5
draw()
assert(controls['208/158'].fill==6 and #marks==1)
controls['383/158'].fn()
draw()
assert(controls['383/158'].fill==7 and items[4].pitch==60)
w.launch()
draw()
assert(controls['383/158'].fill==8 and controls['208/158'].fill==6 and marks[1]<383)
pos=32.3
w.tick(w)
draw()
assert(controls['383/158'].fill==6 and marks[1]>383 and items[5].pitch==61)
exit()

gfx.w,gfx.h=1920,238
w.compact=true
draw()
assert(controls['208/6'] and controls['208/43'] and controls['32/202'])

reaper.GetTrackGUID=function() return 'reopened' end
state=0
draw()
w.launch(1)
assert(items[6].pitch==60)
exit()

local t2={}
reaper.CountTracks=function() return 2 end
reaper.GetTrack=function(_,i) return i==0 and t or t2 end
reaper.GetTrackGUID=function(track) return track==t and 'A' or 'B' end
local out={}
reaper.CreateNewMIDIItemInProj=function(track,a) out[track]={start=a} return out[track] end
local clips=dofile('Actions/waffle/clips.lua')
clips.write(w,clips.read(),{2,1},40)
assert(out[t].pitch==61 and out[t2].pitch==60)
print('Launcher: mixed pitches, playback cursor, selection and queue OK')
