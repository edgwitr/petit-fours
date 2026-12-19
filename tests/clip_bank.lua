-- Run with Lua 5.4 after tests/empty_clips.py <folder>.
local dir=assert(arg[1])
local mem,state={},{}
reaper={
  file_exists=function(path)
    local f=io.open(path,'rb')
    if f then f:close() return true end
    return false
  end,
  TimeMap2_QNToTime=function() return 2.4 end,
  gmem_write=function(k,v) mem[k]=v end,
  CountTrackMediaItems=function() return 0 end,
  GetMediaTrackInfo_Value=function(t,k) if k=='I_FXEN' then return 1 end assert(k=='IP_TRACKNUMBER') return t end,
  GetTrackGUID=function(t) return tostring(t) end,
  GetSetMediaTrackInfo_String=function(track,key,value,set)
    assert(key=='P_EXT:PetitFoursClips')
    if set then state[track]=value end
    return true,state[track] or ''
  end,
  genGuid=function() return '{test-clip-'..math.random(100000000)..'}' end,
  RecursiveCreateDirectory=function() end,
}
local bank=dofile('Actions/waffle/bank.lua')
local clips=dofile('Actions/waffle/clips.lua')
local rows=clips.read({3,1,4},dir,bank)
assert(rows[1].kind=='mid' and rows[2].kind=='wav' and not rows[3].kind)
for _,notes in ipairs(rows[1]) do
  assert(#notes>=16 and notes[1][1]==0 and notes[1][2]==.25 and notes[1][3]==9)
end
local at=65536+2000000
rows[2][2]={}
bank.load(rows[2],2,at,1000000)
assert(mem[32768+65]==115200 and mem[32768+66]==0)
assert(mem[at+500]~=0 and math.abs(mem[at+501]/mem[at+500]-.65)<.02)
assert(not mem[at-1] and not mem[at+691200])
assert(rows[2][1].peaks[1]>0)
local drop=dir..'/Bells.wav'
gfx={mouse_cap=0,getdropfile=function(n)
  if n==-1 then drop=nil end
  if n==0 and drop then return 1,drop end
  return 0,''
end}
local cells=dofile('Actions/waffle/cells.lua')
local ui={edit=function(_,fn) fn() end}
cells.edit(ui,bank,rows,3,2,cells.input())
assert(not cells.input() and rows[3][2].bars==4)
local stored=rows[3][2].file
assert(not state[4]:find(dir,1,true) and state[4]:find(stored,1,true))
assert(not pcall(bank.edit,rows[3],1,dir..'/Clips/03/1.mid'))
assert(not pcall(bank.edit,rows[3],2,nil,0))
assert(not pcall(bank.edit,rows[3],2,nil,65))
reaper.GetUserInputs=function() return true,'3' end
cells.edit(ui,bank,rows,3,2,'length')
local restored=bank.row(dir,99,4)
assert(restored[2].bars==3 and restored[2].file==stored and restored[2].peaks[1]>0)
cells.edit(ui,bank,rows,3,2,'clear')
assert(not bank.row(dir,1,4).kind and reaper.file_exists(dir..'/'..stored))
os.remove(dir..'/'..stored)
local long=bank.row(dir,3,3)[4]
assert(long.bars==2 and long[#long][2]==8)
print('File clips: previews, drop, relative paths, track reorder, lengths and clear OK')

-- Exercise the actual dock hit test, including the gutter and the Rest column.
local oldValue=reaper.GetMediaTrackInfo_Value
local project,frame,errors={},nil,0
local function noop() end
local r=reaper
r.EnumProjects=function() return project,dir..'/test.RPP' end
r.GetPlayState=function() return 0 end
r.TimeMap_GetTimeSigAtTime=function() return 4,4,100 end
r.CountTempoTimeSigMarkers=function() return 0 end
r.CountTracks=function() return 1 end
r.GetTrack=function() return 4 end
r.GetTrackName=function() return true,'Empty' end
r.GetMediaTrackInfo_Value=function(t,k)
  if k=='IP_TRACKNUMBER' then return oldValue(t,k) end
  if k=='I_FXEN' then return 1 end
  if k=='I_TCPH' then return 104 end
  if k=='I_TCPSCREENY' then return 86 end
  return 0
end
r.ValidatePtr2=function() return true end
r.GetLastColorThemeFile=function() return '' end
r.time_precise=function() return 0 end
r.DockGetPosition=function() return 1 end
r.defer=function(f) frame=f end
r.atexit=noop
r.Undo_BeginBlock2,r.Undo_EndBlock2,r.UpdateArrange=noop,noop,noop
r.ShowMessageBox=function() errors=errors+1 end
gfx.w,gfx.h,gfx.mouse_x,gfx.mouse_y=335,600,103,132
gfx.dock=function() return 1 end
gfx.clienttoscreen=function(x,y) return x,y end
gfx.getchar=function() return 0 end
gfx.measurestr=function(s) return #s*6 end
gfx.init,gfx.setfont,gfx.set,gfx.circle,gfx.rect,gfx.drawstr,gfx.update=noop,noop,noop,noop,noop,noop,noop
dofile('Actions/ClipManual.lua')
drop=dir..'/Clips/03/4.mid'
frame()
local edited=bank.row(dir,4,4)
assert(errors==0 and edited[2].bars==2 and not edited[1].kind)
local before=state[4]
for _,x in ipairs({72,290}) do
  gfx.mouse_x,drop=x,dir..'/Clips/03/1.mid'
  frame()
  assert(state[4]==before)
end
assert(errors==2)
print('Dock: drop to S2, ignore gutter and Rest OK')

local function press(key)
  gfx.getchar=function() return key end
  frame()
end
local function click(x,y,cap)
  gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=x,y,cap or 1
  press(0)
  gfx.mouse_cap=0
  press(0)
end
press(112)
press(32)
press(27)
assert(state[4]==before)
press(112)
press(32)
press(13)
local changed=bank.row(dir,4,4)[2]
assert(errors==2 and changed.bars==2 and #changed==#edited[2]-1)
assert(changed.file~=edited[2].file and changed[#changed][2]==8)
press(9)
press(112)
click(48,310)
click(48,310,2)
click(312,540)
click(152,570)
press(13)
local added=bank.row(dir,4,4)[3]
assert(errors==2 and #added==1 and added[1][2]==.5 and added[1][5]==105)
local roll=dofile('Actions/waffle/roll.lua')
local draft=roll.new({ppq=99,bars=2,{1/99,2/99,9,36,96},{4,4.25,0,60,90}})
draft.bar,draft.ch,draft.pitch,draft.step=2,0,60,1
draft:toggle()
local saved=bank.edit(rows[3],1,'draft.mid',2,draft:encode())[1]
assert(#saved==3 and saved[1][1]==1/99 and saved[1][2]==2/99 and saved[3][1]==4.25)
assert(not pcall(cells.edit,ui,bank,rows,2,1,'midi'))
for _,v in ipairs({changed,added,saved,edited[2]}) do os.remove(dir..'/'..v.file) end
print('Roll: cancel, apply, insert, select, velocity, length, timing and retrigger OK')

-- Arrangement-backed slots fall through to the untouched notes after Clear.
local source={{{0,.25,0,61,100}},{{0,1,0,67,88}},{},{}}
local overlay=bank.row(dir,8,8,source)
assert(overlay.kind=='mid' and overlay[1]==source[1])
local native=dofile('Actions/waffle/native.lua')
local original,item,take={},{},{}
local selected,tag,removed=true,nil,0
r.CountSelectedMediaItems=function() return 1 end
r.GetSelectedMediaItem=function() return original end
r.SelectAllMediaItems=function(_,flag) selected=flag end
r.SetMediaItemSelected=function(it,v) if it==original then selected=v end end
r.CountTrackMediaItems=function() return 1 end
r.GetProjectLength=function() return 13 end
r.TimeMap2_timeToQN=function(_,v) return v end
r.CreateNewMIDIItemInProj=function(t,a,b,qn)
  assert(t==8 and a==16 and b==20 and qn)
  return item
end
r.GetSetMediaItemInfo_String=function(it,k,v,set)
  assert(it==item)
  if set then tag=v end
  return true,tag
end
r.GetActiveTake=function() return take end
r.GetSetMediaItemTakeInfo_String=noop
r.MIDI_GetPPQPosFromProjQN=function(_,q) return (q-16)*960 end
r.MIDI_GetProjQNFromPPQPos=function(_,p) return p/960+16 end
r.MIDI_InsertNote=function(_,_,_,a,b) assert(a==0 and b==240) return true end
r.MIDI_Sort=noop
r.Main_OnCommand=function(id) assert(id==40153 and not selected) end
r.MIDIEditor_GetActive=function() return true end
r.MIDIEditor_GetTake=function() return take end
r.ValidatePtr=function() return true end
r.GetMediaItemTrack=function() return 8 end
r.MIDI_CountEvts=function() return true,1,0,0 end
r.MIDI_GetNote=function() return true,false,false,60,300,0,64,91 end
r.DeleteTrackMediaItem=function(t,it) assert(t==8 and it==item) removed=removed+1 end
local function open() return native.open(project,8,roll.new(overlay[1],'Test')) end
local e=open()
assert(selected and e:valid())
cells.edit(ui,bank,{overlay},1,1,e:read(),e)
local loaded=bank.row(dir,8,8,source)
assert(removed==1 and loaded[1][1][1]==1/16 and loaded[1][1][4]==64 and loaded[2]==source[2])
assert(bank.edit(loaded,1)[1]==source[1] and source[1][1][4]==61)
os.remove(dir..'/'..loaded[1].file)
open():close()
assert(removed==2)
e=open()
tag='another item'
assert(not pcall(e.read,e))
e:close()
assert(removed==2)
r.MIDIEditor_GetTake=function() return original end
assert(not pcall(open) and removed==3 and selected)
print('Native: isolated take, selection, timing, Apply, Clear, Cancel and editor mismatch OK')
