-- Exercise keyboard requests and transport cleanup without an audio device.
local mem,project={},{}
local flags={1,2,0}
local current,params=project,{}
local exit,frame,key,playing
local cursor,left,right,rep=7,2,6,0
local function noop() end
local function id(_,q) return q end
local dock,scroll=nil,0
local focused=true
gfx={dock=function() return dock end,clienttoscreen=function(x,y) return x,900-y end,
     mouse_x=0,mouse_y=0,mouse_cap=0,circle=noop,measurestr=function(s) return #s*7 end,
     w=590,h=242,init=function(_,_,_,v) dock=v end,setfont=noop,set=noop,rect=noop,drawstr=noop,
     update=noop,quit=noop,getchar=function(c) if c==65537 then return focused and 3 or 5 end return key end}
reaper={
  DockGetPosition=function(i) return i==4 and 1 or 0 end,
  time_precise=function() return 0 end,GetLastColorThemeFile=function() return '' end,
  EnumProjects=function() return current,'/tmp/PetitClipLab.RPP' end,
  CountTracks=function() return 3 end,CountMediaItems=function() return 3 end,
  GetMediaTrackInfo_Value=function(i,k) return k=="I_PERFFLAGS" and flags[i] or 0 end,
  SetMediaTrackInfo_Value=function(i,_,v) flags[i]=v return true end,
  GetTrack=function(_,i) return i+1 end, GetTrackGUID=function(i) return tostring(i) end,
  CountTrackMediaItems=function() return 1 end,GetTrackMediaItem=function(i) return i end,
  GetMediaItemInfo_Value=function(_,k) return k=='D_LENGTH' and 16 or 0 end,
  GetActiveTake=function(i) return i end,TakeIsMIDI=function() return true end,
  MIDI_CountEvts=function() return true,1,0,0 end,
  MIDI_GetNote=function(i) return true,false,false,0,1,0,60+i,90 end,
  MIDI_GetProjQNFromPPQPos=id,TimeMap2_timeToQN=id,TimeMap2_QNToTime=id,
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
local state={}
function reaper.GetExtState(_,id) return state[id] or '' end
function reaper.SetExtState(_,id,value,persist) assert(not persist) state[id]=value end
function reaper.DeleteExtState(_,id) state[id]=nil end
dofile('tests/ClipDock.lua')
assert(playing and left==0 and right==16 and rep==1 and cursor==0)
assert(mem[mem[80+15]+0]==3 and mem[mem[160+15]+3]==2 and mem[mem[240+15]+6]==1)
local info=reaper.GetMediaTrackInfo_Value
reaper.GetMediaTrackInfo_Value=function(i,k)
  if k=='I_TCPY' then return (i-1)*83-scroll end
  if k=='I_TCPSCREENY' then return 814-(i-1)*83+scroll end
  if k=='I_TCPH' then return ({83,83,134})[i] or 84 end
  return info(i,k)
end
local function choice(i)
  return mem[i*80+70+(mem[1]&1)]
end
local function press(c,a,b,d)
  key=c:byte()
  frame()
  assert(choice(1)==a and choice(2)==b and choice(3)==d)
end
press('4',4,2,3)
press('t',4,0,3)
press('e',4,3,3)
press('g',4,3,0)
assert(dock==1025)
press(' ',4,3,0)
assert(not playing and mem[0]==0)
gfx.w,gfx.h=320,500
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=95,125,1
key=0
frame()
assert(playing and choice(1)==2 and choice(2)==3 and choice(3)==0)
gfx.mouse_x=30
frame()
assert(choice(1)==2)
gfx.mouse_cap=0
frame()
press(' ',2,3,0)
local function click(x,y)
  key=0
  gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=x,y,1
  frame()
  gfx.mouse_cap=0
  frame()
end
gfx.w,gfx.h=335,1020
click(104,139)
assert(playing and choice(1)==2)
click(288,139)
assert(choice(1)==0 and choice(2)==3)
click(291,18)
assert(not playing and mem[0]==0)
gfx.w=247
click(73,132)
assert(playing and choice(1)==2)
click(73,218)
click(166,310)
assert(choice(2)==2 and choice(3)==4)
click(73,65)
assert(choice(1)==2 and choice(2)==2 and choice(3)==2)
local previous=mem[1]
press('x',2,2,2)
assert(mem[1]//2==previous//2+1)
press('g',2,2,0)
assert(mem[1]//2==previous//2+1)
press('b',0,0,0)
assert(playing)
scroll=80
click(73,132)
assert(choice(1)==0 and choice(2)==2 and choice(3)==0)
scroll=0
click(205,18)
assert(not playing and mem[0]==0)
print('Clip dock: aligned wide and narrow cells, stop and relaunch OK')

exit()
assert(not playing and left==2 and right==6 and cursor==7 and rep==0 and mem[0]==0)
local manual=assert(loadfile('tests/ClipDock.lua'))
local custom={{4,1,1,1},{1,3,1,1},{1,1,2,1}}
manual(custom)
assert(mem[mem[80+15]+0]==4 and mem[mem[160+15]+3]==3 and mem[mem[240+15]+6]==2)
assert(mem[0]>0 and params[1]==mem[0] and params[3]==mem[0])
assert(flags[1]==3 and flags[2]==2 and flags[3]==2)
flags[3]=3
current={}
key=0
frame()
exit()
assert(not playing and cursor==7 and rep==0 and mem[0]==0 and params[1]==0)
assert(flags[1]==1 and flags[2]==2 and flags[3]==1)
print('Clips: per-lane requests, rests and cleanup OK')

for _,invalid in ipairs({0,5,1.5}) do
  custom[1][1]=invalid
  assert(not pcall(manual,custom) and not playing and mem[0]==0)
  exit()
end
-- A second launch may not write into a live session, even from another tab.
current=project
mem[0],mem[80]=198,4
local ok,err=pcall(dofile,'tests/ClipDock.lua')
exit()
assert(not ok and err:find('already running') and mem[0]==198 and mem[80]==4)
mem[0]=0
-- A failure partway through arming must undo the successful writes.
local setParam=reaper.TrackFX_SetParam
reaper.TrackFX_SetParam=function(i,fx,k,v)
  if i==2 then return false end
  return setParam(i,fx,k,v)
end
assert(not pcall(dofile,'tests/ClipDock.lua'))
assert(params[1]==0)
exit()
assert(params[1]==0 and cursor==7 and rep==0 and left==2 and right==6 and mem[0]==0)
print('Clips: session lock and failed launch cleanup OK')

-- Selection changes must not suppress any of the five lanes.
local fx={{'synth'},{'bass'},{'drums'},{'four'},{'five'}}
flags[4],flags[5]=0,0
reaper.CountTracks=function() return #fx end
local selected={3,1}
local manual=assert(loadfile('Actions/Waffle.lua'))
local r=reaper
r.EnumProjects=function() return current,'/tmp/Music.RPP' end
r.CountSelectedTracks=function() return #selected end
r.GetSelectedTrack=function(_,i) return selected[i+1] end
r.GetTrackName=function(t) return true,'Track '..t end
r.TimeMap_GetTimeSigAtTime=function() return 4,4,100 end
r.CountTempoTimeSigMarkers=function() return 0 end
r.GetSetMediaTrackInfo_String=function() return true,'' end
r.EnumerateFiles=noop
r.file_exists=function() return true end
local open=io.open
local midi=dofile('Actions/waffle/bank.lua').encode({bars=1,ppq=960,{0,1,0,61,90}})
local function midfile() return {read=function() return midi end,close=noop} end
io.open=midfile
local preview=dofile('Actions/waffle/lab.lua')
assert(not preview.rows[1][1].kind and #preview.rows[1][1]==0)
r.GetSetMediaTrackInfo_String=function(t) return true,r.CountTrackMediaItems(t)==0 and '' or 'v2|1:1:Clips/test.mid|' end
local value=r.GetMediaTrackInfo_Value
r.GetMediaTrackInfo_Value=function(t,k) return k=='I_FXEN' and 1 or value(t,k) end
local function add(t,_,_,where)
  assert(where==-1000)
  table.insert(fx[t],1,'player'..t)
  return 0
end
r.TrackFX_AddByName=add
r.TrackFX_GetCount=function(t) return #fx[t] end
r.TrackFX_GetFXGUID=function(t,i) return fx[t][i+1] end
r.TrackFX_Delete=function(t,i) assert(table.remove(fx[t],i+1)=='player'..t) end
r.TrackFX_SetParam=function(t,i,k,v)
  assert(fx[t][i+1]=='player'..t and (k==1 or v==t))
  return true
end
-- A filename alone must never activate the three-track fixture.
r.EnumProjects=function() return current,'/tmp/PetitClipLab.RPP' end
assert(not pcall(manual,{rows={[4]='zz'}}))
assert(not pcall(manual,{rows={[4]='m'}}))
local pf=dofile('Actions/init.lua')
local labels={}
gfx.w=350
gfx.drawstr=function(s) labels[s]=true end
local function send(c)
  labels={}
  key=c:byte()
  frame()
end
pf.setup{waffle={modal=true,rows={'12340','qwert','asdfg','uijk;'}}}
assert(dock==1025)
local function typeKeys(s)
  for c in s:gmatch('.') do send(c) end
end
focused=false
typeKeys('/ij ')
focused=true
gfx.mouse_cap=4
send('j')
gfx.mouse_cap=0
assert(labels['MOVE  1 / 1   i → Live'] and not playing)
typeKeys('/#3\r')
assert(labels['MOVE  3 / 1   i → Live'] and not playing)
typeKeys('/j m\r')
assert(labels['No match  /j m|'] and not playing)
send('\27')
typeKeys('/Track\rn')
assert(labels['MOVE  5 / 1   i → Live'])
gfx.mouse_cap=8
send('n')
gfx.mouse_cap=0
send('N')
assert(labels['MOVE  3 / 1   i → Live'])
send('/')
key=(117<<24)|utf8.codepoint('曲')
frame()
assert(labels['/曲|'])
typeKeys('\8#1\r')
assert(labels['MOVE  1 / 1   i → Live'] and not playing)
send('1') send('h') send('k')
send('l') send('j')
assert(not playing and labels['MOVE  2 / 2   i → Live'])
send('l') send('l') send('l') send('\r')
assert(labels['MOVE  2 / 5   i → Live'] and not playing)
send('h') send('h') send('h') send('h') send('k')
send('\r')
assert(playing and choice(1)==1)
typeKeys('/#2\r')
assert(playing and choice(1)==1 and labels['MOVE  2 / 1   i → Live'])
send('2')
assert(choice(1)==1)
send('i') send('2')
assert(choice(1)==2 and labels['LIVE  1 / 2   Esc → Move'])
send('j')
assert(choice(4)==3)
send('m') send('h') send('l')
assert(playing and choice(4)==3)
send('\27') send('j') send('k')
assert(playing and choice(4)==3 and labels['MOVE  4 / 3   i → Live'])
send(' ') assert(not playing)
exit()
assert(not next(state))
dofile('Actions/Waffle Keys.lua')
assert(dock==0)
typeKeys('jl')
assert(labels['MOVE  2 / 2   i → Live'] and not playing)
send('\27')
exit()
gfx.drawstr=noop
print('Clips: focus, search, UTF-8, wrap, silent navigation, page crossings, Enter, Live bindings and Esc OK')
manual{rows={[4]=' u  k'},scenes='ij'}
local oldW=gfx.w
gfx.w=20
press('u',1,1,1)
assert(playing and choice(4)==2)
press('k',1,1,1)
assert(choice(4)==0)
press('j',2,2,2)
assert(choice(4)==2)
press('z',2,2,2)
local remote=dofile('Actions/waffle/launcher.lua')
local depths={0,1,2,1,0}
r.GetTrackDepth=function(t) return depths[t] end
assert(not pcall(remote.folder,4,1) and not pcall(remote.folder,1,-1))
local before=mem[1]
remote.folder(1,3)
key=0
frame()
assert(choice(1)==2 and choice(2)==3 and choice(3)==3 and choice(4)==3 and choice(5)==2)
assert(mem[1]==(before~1)) -- one publication, no scene reset
remote.folder(2,0)
frame()
assert(choice(3)==0 and choice(2)==3 and choice(4)==3)
remote.launch(2,2)
remote.launch(4,7)
remote.stop(3)
press(' ',2,2,0)
assert(choice(4)==7 and not playing)
exit()
gfx.w=oldW
local originalCount,originalInfo=r.CountTrackMediaItems,r.GetMediaTrackInfo_Value
local compact=2
r.CountTrackMediaItems=function(t) return t==1 and 0 or originalCount(t) end
r.GetMediaTrackInfo_Value=function(t,k)
  if t==1 and k=='I_FOLDERCOMPACT' then return compact end
  if t==1 and k=='I_FOLDERDEPTH' then return 1 end
  return originalInfo(t,k)
end
-- The empty parent has no player. Lane 1 belongs to track 2.
local setPlayer=r.TrackFX_SetParam
r.TrackFX_SetParam=function(t,i,k,v) return setPlayer(t,i,k,k==0 and v+1 or v) end
manual{dock=false}
click(110,143)
assert(playing and choice(1)==2 and choice(2)==2 and choice(3)==2 and choice(4)==0)
remote.launch(5,4)
send('3')
assert(choice(1)==3 and choice(2)==3 and choice(3)==3 and choice(4)==4)
click(310,143)
assert(choice(1)==0 and choice(2)==0 and choice(3)==0 and choice(4)==4)
compact=0
send('2')
assert(choice(1)==0 and choice(4)==4)
exit()
r.CountTrackMediaItems,r.GetMediaTrackInfo_Value=originalCount,originalInfo
r.TrackFX_SetParam=setPlayer
local screen=gfx
gfx=nil
local clips=pf.clips
assert(not pcall(clips.launch,6,1) and not pcall(clips.launch,1,1.5))
clips.folder(1,2)
assert(playing and choice(1)==0 and choice(2)==2 and choice(3)==2 and choice(4)==2 and choice(5)==0)
remote.folder(1,0)
frame()
assert(playing and choice(2)==0 and choice(3)==0 and choice(4)==0)
remote.stop()
frame()
exit()
playing=true
local play=r.OnPlayButton
r.OnPlayButton=function() error('Restarted transport') end
clips.launch(4,1)
assert(choice(1)==-1 and choice(4)==1 and mem[6]==1)
remote.arrange(4)
remote.launch(2,2)
frame()
assert(choice(4)==-1 and choice(2)==2 and choice(5)==-1)
remote.stop()
frame()
exit()
assert(playing and mem[0]==0 and #fx[4]==1 and not next(state))
playing=false
r.OnPlayButton=play
left,right=4,20
clips.launch(4,2)
assert(cursor==7 and left==4 and right==20 and rep==0)
assert(playing and choice(4)==2 and choice(1)==0)
remote.scene(3)
remote.launch(4,6)
remote.stop(1)
frame()
assert(choice(4)==6 and choice(1)==0 and choice(5)==3)
remote.stop()
frame()
assert(not playing and mem[0]==0 and #fx[4]==1 and not next(state))
exit()
assert(left==4 and right==20 and cursor==7)
left,right=2,6
clips.launch(4,1)
current={}
frame()
assert(not playing and mem[0]==0 and #fx[4]==1 and not next(state))
exit()
current=project
gfx=screen
print('Remapped hidden row, scene, independent actions, no gfx, tab cleanup OK')
mem[1]=123
manual()
assert(not playing and mem[1]==123 and #fx[3]==1)
selected={2}
press('v',4,4,4)
press('n',4,4,4)
press('x',6,6,6)
press('a',6,6,5)
press('p',6,6,5)
press('v',4,4,4)
assert(playing and #fx[3]==2 and #fx[1]==2 and #fx[2]==2 and #fx[5]==2 and choice(5)==4)
table.insert(fx[3],1,'new')
press(' ',4,4,4)
assert(not playing and table.concat(fx[3])=='newdrums' and fx[1][1]=='synth')
assert(left==2 and right==6 and cursor==7 and rep==0)
r.TrackFX_AddByName=function(t,...)
  if t==5 then return -1 end
  return add(t,...)
end
key=32
local failure
r.ShowMessageBox=function(msg) failure=msg end
frame()
assert(failure and not playing and mem[0]==0 and #fx[3]==2)
for t=1,5 do assert(fx[t][1]~='player'..t) end
exit()
-- A WAV alongside the original MIDI must survive a synth that replaces its input.
local path=arg[1] or '/tmp'
r.EnumProjects=function() return current,path..'/test.RPP' end
r.GetSetMediaTrackInfo_String=function(t)
  return true,t==1 and 'v2|1:1:Clips/test.mid|5:1:Clips/01/1.wav|' or 'v2|1:1:Clips/test.mid|'
end
r.file_exists=function() return true end
io.open=function(file,mode)
  if file:match("%.mid$") then return midfile() end
  assert(file==path..'/Clips/01/1.wav' and mode=='rb')
  local fmt=string.pack('<I2I2I4I4I2I2',1,1,48000,96000,2,16)
  local wav='RIFF'..string.pack('<I4',38)..'WAVEfmt '..string.pack('<I4',16)..fmt..'data'..string.pack('<I4',2)..'xx'
  return {read=function() return wav end,close=noop}
end
r.TrackFX_GetInstrument=function(t) assert(t==1) return 0 end
local function insert(t,name,_,where)
  local kind=name:find('stereo') and 'audio' or 'midi'
  table.insert(fx[t],-999-where,kind)
  return -1000-where
end
r.TrackFX_AddByName=insert
r.TrackFX_Delete=function(t,i) table.remove(fx[t],i+1) end
r.TrackFX_SetParam=function() return true end
local printLab=assert(loadfile('Actions/waffle/lab.lua'))({1,2,3,4,5},1)
assert(mem[5]==printLab.bank.printFrames and mem[2]+2*mem[5]==printLab.bank.capacity)
-- Stage a replacement MIDI phrase alongside WAV without mutating either original.
local live=assert(loadfile('Actions/waffle/lab.lua'))({1,2,3,4,5})
-- Audio has wrapped into a 2.5-beat loop, but the audible cursor has not.
local playPosition=r.GetPlayPosition
r.GetPlayPosition=function() return 3.7 end
mem[7],mem[8],mem[82],mem[157],mem[158],mem[159]=1.25,3.75,2,6.3,1.3,0
assert(math.abs(live.position()-6.2)<1e-8)
r.GetPlayPosition=function() return 1.26 end
assert(math.abs(live.position()-6.26)<1e-8)
r.GetPlayPosition=playPosition
local rows=table.move(live.rows,1,5,1,{})
local bank=live.bank
local note={kind='mid',bars=3,{0,4,0,68,99}}
rows[1]=bank.edit(rows[1],1,note)
assert(live.stage(rows))
local dir=live.dirs[1]
assert(mem[dir+1]==3 and mem[dir+3]==2 and mem[mem[dir+2]+1]==68)
assert(mem[dir+14]==mem[mem[95]+13] and not live.dirs[2])
rows[1]=bank.edit(rows[1],1,nil,2)
rows[2]=bank.edit(rows[2],1,rows[1][5])
assert(not live.stage(rows) and live.dirs[1]==dir and not live.dirs[2])
rows[2]=live.rows[2]
bank.capacity=dir+1
assert(not live.stage(rows) and live.dirs[1]==dir)
print('Live MIDI: mixed lane, atomic type and memory fallback OK')
local now=0
r.time_precise=function() return now end
manual()
local hits=0
r.GetMousePosition=function() return 900,300 end
r.GetThingFromPoint=function() hits=hits+1 return nil,'mcp' end
local function dragAway()
  key=0
  gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=30,132,1
  frame()
  gfx.mouse_x=900
  frame()
  gfx.mouse_cap=0
  frame()
  now=now+1
  frame()
  assert(not playing)
end
dragAway()
key=110 frame()
dragAway()
assert(hits==2)
click(30,132)
assert(not playing)
now=now+.31
frame()
assert(playing and choice(1)==5,'WAV click should start after the double-click interval')
key=112 frame()
click(30,132)
assert(choice(1)==1)
key=110 frame()
click(30,132)
assert(choice(1)==5,'WAV click should queue while MIDI is playing')
local request=mem[1]
frame()
assert(mem[1]==request,'WAV click published twice')
key=32 frame()
assert(not playing)
local trims=0
r.GetUserInputs=function() trims=trims+1 return false end
click(30,132)
click(30,132)
now=now+1
frame()
assert(trims==1 and mem[1]==request,'Double click should only open the WAV editor')
press('z',5,5,5)
assert(playing and table.concat(fx[1],',')=='midi,synth,audio')
assert(mem[80+13]==1 and mem[mem[80+15]+14]==-1)
press(' ',5,5,5)
assert(table.concat(fx[1])=='synth')
-- Joining through the dock uses the same selection and release as actions.
exit()
playing=true
manual()
click(30,132)
assert(choice(1)==1 and choice(2)==-1 and mem[6]==1)
gfx.showmenu=function(s) assert(s:find('Back to arrangement')) return 10 end
gfx.mouse_cap=2 frame()
gfx.mouse_cap=0 frame()
assert(choice(1)==-1 and playing)
key=32 frame()
assert(playing and mem[0]==0)
playing=false
-- Native arrangement audio stays outside the grid. Only a populated row gets a gate.
exit()
r.TakeIsMIDI=function() return false end
local gate,undo,metadata
r.TrackFX_SetParam=function(t,index,k,v)
  if k==3 then gate=t end
  return true
end
r.GetSetMediaTrackInfo_String=function(t,k,s,set)
  if set and t==1 then metadata=s end
  return true,t==1 and (metadata or 'v1|5:1:Clips/01/1.wav|') or ''
end
r.Undo_BeginBlock2=function() assert(#fx[1]==1) end
r.Undo_EndBlock2=function() undo=true end
r.GetUserInputs=function() return true,'4/4,12' end
manual()
key=110 frame()
key=122 frame()
assert(playing and gate==1 and #fx[1]==3 and #fx[2]==1)
key=108 frame()
assert(playing and not metadata and mem[mem[80+15]+12]==1 and not undo)
local staged=mem[80+72+(mem[1]&1)]
assert(mem[staged]==5 and mem[staged+13]==3 and mem[staged+14]==mem[mem[95]+13])
r.GetUserInputs=function() return true,'4/4,8' end
key=108 frame()
local again=mem[80+72+(mem[1]&1)]
assert(mem[again+13]==2 and mem[staged+13]==3 and mem[again+14]==mem[staged+14])
local function history(n)
  gfx.showmenu=function() return n end
  gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=30,132,2
  key=0 frame()
  gfx.mouse_cap=0 frame()
  return mem[mem[80+72+(mem[1]&1)]+13]
end
assert(history(8)==3 and mem[80+72+(mem[1]&1)]==staged)
assert(history(9)==2 and mem[80+72+(mem[1]&1)]==again and not metadata)
assert(history(8)==3)
r.GetUserInputs=function() return true,'4/4,16' end
key=108 frame()
assert(history(9)==4) -- a new edit discards the redo branch
print('Live WAV: undo, redo, reused samples, current page OK')
key=32 frame()
assert(undo and not playing and #fx[1]==1 and metadata:find('5:4:'))
exit()
r.TakeIsMIDI=function() return true end
metadata="v2|1:1:Clips/test.mid|5:1:Clips/01/1.wav|"
manual()
r.TrackFX_AddByName=function(t,name,...)
  if name:find('MIDI') then return -1 end
  return insert(t,name,...)
end
failure=nil
key=32 frame()
assert(failure and not playing and table.concat(fx[1])=='synth')
exit()
io.open=open
print('Mixed row: page 2, MIDI before synth, WAV after synth, failure cleanup OK')
r.TakeIsMIDI=function() return false end
r.GetSetMediaTrackInfo_String=function() return true,"" end
r.file_exists=function() return false end
manual()
key=32 frame()
assert(#fx[1]==1)
frame()
r.TakeIsMIDI=function() return true end
exit()
r.TimeMap_GetTimeSigAtTime=function() return 7,8,110 end
r.CountTempoTimeSigMarkers=function() return 1 end
r.GetTempoTimeSigMarker=function() return true,1.75,1,0,150,5,4 end
r.TimeMap2_timeToBeats=function() return 0,1,5,7,4 end
manual()
key=32 frame()
assert(playing and mem[10]==8 and mem[mem[9]+4]==7 and mem[mem[9]+6]==5)
exit()
print('Project clips: selection, idle preview, FX identity, rollback and input checks OK')
