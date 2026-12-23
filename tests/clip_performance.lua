local mem,tracks,items={},{{}},{}
local function id(_,n) return n end
local function set(obj,k,v) obj[k]=v return true end
local function item(t,a,b)
  local it={track=t,a=a,b=b}
  items[it]=true
  return it
end
local fail,peaks=false,{}
reaper={
  gmem_read=function(i) return mem[i] or 0 end,
  ValidatePtr2=function(_,t) return t==tracks[1] end,
  TimeMap2_QNToTime=id,TimeMap2_timeToQN=id,GetProjectLength=function() return 17 end,
  CountTracks=function() return #tracks end,GetTrack=function(_,i) return tracks[i+1] end,
  InsertTrackAtIndex=function(i) tracks[i+1]={} end,
  DeleteTrack=function(t)
    assert(table.remove(tracks)==t)
    for it in pairs(items) do if it.track==t then items[it]=nil end end
  end,
  DeleteTrackMediaItem=function(t,it) assert(it.track==t) items[it]=nil end,
  CreateNewMIDIItemInProj=item,GetActiveTake=function(it) return it end,
  MIDI_GetPPQPosFromProjQN=function(it,q) return (q-it.a)*960 end,
  MIDI_InsertNote=function(it,_,_,a,b) it.note={a,b} return true end,
  MIDI_Sort=function() end,GetSetMediaItemTakeInfo_String=set,
  SetMediaTrackInfo_Value=set,GetMediaTrackInfo_Value=function() return 1 end,
  GetSetMediaTrackInfo_String=set,AddMediaItemToTrack=item,AddTakeToMediaItem=function(it) return it end,
  PCM_Source_CreateFromFile=function(path) assert(path=='/song/5.wav') return not fail end,
  PCM_Source_BuildPeaks=function(_,mode)
    peaks[#peaks+1]=mode
    return mode==0 and 1 or 0
  end,
  SetMediaItemTake_Source=function() return true end,SetMediaItemInfo_Value=set,
  SetMediaItemTakeInfo_Value=set,GetMediaSourceLength=function() return 2 end,
}
local ui={name=function() return 'Drums' end,edit=function(_,f) f() end}
local bank=dofile('Actions/waffle/bank.lua')
local p=assert(loadfile('Actions/waffle/performance.lua'))(bank)
local row={folder='/song',[1]={kind='mid',{0,12,1,60,90}},[5]={kind='wav',count=4,file='5.wav',bars=2}}
local versions={[900]={{kind="mid",{0,4,1,72,88}}}}
local log=p.begin{versions=versions,lanes={1},rows={row},tracks=tracks,bank={stride=80}}
local function bar(n,col,phase)
  local j=(n-1)%4
  mem[82],mem[113+4*j],mem[114+4*j],mem[104+j]=n,col,5+j,phase
end
bar(1,1,0) bar(2,1,1) bar(3,0,0) bar(4,5,0)
p.poll(log)
mem[136]=900
bar(5,1,0) p.poll(log)
bar(6,-1,0) p.poll(log)
assert(#log[1]==3 and log[1].seen==6 and not log.lost)
assert(log[1][1].clip==row[1] and log[1][3].clip==versions[900][1])
assert(#log[1]==3 and log[1][1].bars==2)
local poly=p.begin{lanes={1},rows={{{kind='mid',bars=.875}}},tracks=tracks,bank={stride=80}}
mem[136]=0
bar(1,1,0) bar(2,1,.125)
p.poll(poly)
assert(#poly[1]==3 and poly[1][2].start==.875 and poly[1][2].bars==.875 and poly[1][3].bars==.25)
fail=true
assert(not pcall(p.append,ui,log) and #tracks==1 and not next(items))
fail=false
p.append(ui,log)
local count=0
for it in pairs(items) do
  count=count+1
  if it.note then
    assert(it.note[1]==0 and it.note[2]==(it.b-it.a)*960)
    assert(it.a==20 and it.b==28 or it.a==36 and it.b==40)
  else
    assert(it.D_POSITION==32 and it.D_LENGTH==4 and it.D_PLAYRATE==.25 and it.B_PPITCH==0)
  end
end
assert(count==3 and table.concat(peaks)=='012')
local length=reaper.GetProjectLength
reaper.GetProjectLength=function() return 0 end
items={}
p.append(ui,{{track=tracks[1],row=row,{clip=row[1],col=1,start=0,bars=1}}})
assert(next(items).a==0)
reaper.GetProjectLength=length
local audioRow={folder='/song',{kind='wav',count=4,page=true,file='5.wav',bars=4}}
local history=p.begin{lanes={1},rows={audioRow},tracks=tracks,bank=bank}
mem[136]=0
for i,phase in ipairs{0,1,1,2} do bar(i,1,phase) p.poll(history) end
assert(not history.lost and #history[1]==2 and history[1][2].offset==1 and history[1][2].bars==2)
mem[159]=1
p.poll(history)
assert(history.lost and not pcall(p.append,ui,history))
mem[159]=0
local area,snap='mcp',1
reaper.GetMousePosition=function() return 800,200 end
reaper.GetThingFromPoint=function() return nil,area end
reaper.GetTrackFromPoint=function() return tracks[2],0 end
reaper.GetMasterTrack=function() return 0 end
reaper.GetSet_ArrangeView2=function(_,set,x,x2) assert(not set and x==800 and x2==801) return 5.25,5.5 end
reaper.GetToggleCommandState=function(cmd) assert(cmd==1157) return snap end
reaper.SnapToGrid=function(_,pos) return math.floor(pos) end
local function drop(col)
  p.drop(ui,row,col)
end
items={}
drop(5)
assert(not next(items))
area,fail='arrange',true
assert(not pcall(drop,5) and not next(items))
fail=false
row[5].preserve=true
drop(5)
local wavItem=next(items)
assert(wavItem.B_PPITCH==1 and wavItem.track==tracks[2] and wavItem.D_POSITION==5 and wavItem.D_LENGTH==8 and wavItem.D_PLAYRATE==.25)
items={}
row[1].bars,snap=1,0
drop(1)
local midiItem=next(items)
assert(midiItem.track==tracks[2] and midiItem.a==5.25 and midiItem.note[2]==3840 and row[1][1][2]==12)
items={}
local beat=dofile('Actions/waffle/rhythm.lua').notes(36,13,5,-1)
p.insert(ui,beat,tracks[2],5.25)
local generated=next(items)
local events=bank.events(beat,960)
assert(generated.note[1]==events[#events-1][1] and generated.note[2]==events[#events][1])
print('Drop: target, snap on/off, MIDI clipping, WAV rate, cancellation and rollback OK')
mem[82]=10
p.poll(log)
assert(log.lost and not pcall(p.append,ui,log))
mem[2],mem[3],mem[4]=500,1,96000
assert(not pcall(p.wav))
mem[500],mem[501]=.75,-.25
local wav=p.wav()
assert(#wav==52 and string.unpack('<I4',wav,25)==96000 and string.unpack('<f',wav,45)==.75)
mem[3]=bank.printFrames+1
assert(not pcall(p.wav))
mem[3]=-1
assert(not pcall(p.wav))
print('Clips: performance wrap, rests, truncation, WAV speed, rollback, history loss and stereo print OK')

local r=reaper
local source=tracks[1]
r.GetMediaItemInfo_Value=function(_,k) return k=='D_POSITION' and 8 or k=='D_LENGTH' and 8 or 0 end
r.MIDI_CountEvts=function() return true,2,0,0 end
r.MIDI_GetNote=function(_,i) return true,false,i==1,7,20,2,60,90 end
r.MIDI_GetProjQNFromPPQPos=id
r.TakeIsMIDI=function() return true end
local draft=p.item(source)
assert(#draft==1 and draft.bars==2 and draft[1][1]==0 and draft[1][2]==8)
-- Four source beats, double speed, slipped by half a project beat.
local info=r.GetMediaItemInfo_Value
local props={D_POSITION=8,D_LENGTH=4.25,B_LOOPSRC=1}
r.GetMediaItemInfo_Value=function(_,k) return props[k] or 0 end
r.CountTrackMediaItems=function() return 1 end
r.GetTrackMediaItem=function() return source end
r.GetMediaItemTake_Source=function() return source end
r.GetMediaSourceLength=function() return 4,true end
r.GetMediaItemTakeInfo_Value=function(_,k) assert(k=='D_PLAYRATE') return 2 end
r.MIDI_GetProjQNFromPPQPos=function(_,q) return 7.5+q/2 end
r.MIDI_GetNote=function(_,i) return true,false,i==1,.5,2,2,60,90 end
local loop=p.item(source)
assert(loop.bars==4.25/4 and #loop==3 and loop[1][1]==0 and loop[1][2]==.5)
assert(loop[2][1]==1.75 and loop[2][2]==2.5 and loop[3][1]==3.75 and loop[3][2]==4.25)
props.D_LENGTH=1.75
assert(#p.item(source)==1)
r.GetMediaSourceLength=function() return 0,true end
assert(not pcall(p.item,source))
r.GetMediaItemInfo_Value=info
print('Looped MIDI: rate, slip, muted note, exact end, partial repeats, invalid period OK')
r.TakeIsMIDI=function() return false end
local closed=0
r.CreateTakeAudioAccessor=function() return source end
r.GetAudioAccessorStartTime=function() return 8 end
r.DestroyAudioAccessor=function() closed=closed+1 end
r.new_array=function() return {} end
r.GetAudioAccessorSamples=function(_,hz,ch,start,n,buf)
  assert(start>=8 and hz==48000 and ch==2)
  for i=1,n*2 do buf[i]=.25 end
  return 1
end
local audio=p.item(source)
assert(audio.bars==2 and #audio.wav==44+8*48000*8 and closed==1)
r.GetAudioAccessorSamples=function() return -1 end
assert(not pcall(p.item,source) and closed==2)
print('Selected item: MIDI bounds, stereo WAV and accessor cleanup OK')
