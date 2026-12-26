-- Run with Lua 5.4 after tests/empty_clips.py <folder>.
local dir=assert(arg[1])
local mem,state={},{}
reaper={
  EnumerateFiles=function(path,i)
    if i>=4 then return end
    local n=tonumber(path:match('(%d+)/$'))
    if n<=3 then return (i+1)..(n==3 and '.mid' or '.wav') end
  end,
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
assert(rows[1][1].kind=='mid' and rows[2][1].kind=='wav' and not rows[3][1].kind)
for _,notes in ipairs(rows[1]) do
  assert(#notes>=16 and notes[1][1]==0 and notes[1][2]==.25 and notes[1][3]==9)
end
state[4]='v2|1:3:Clips/01/1.wav|'
state[5]='v2|2:2:Clips/01/1.wav|'
local copies=clips.read({4,5},dir,bank)
state[4],state[5]=nil,nil
assert(copies[1][1].sample==copies[2][2].sample and copies[1][1].bars==3 and copies[2][2].bars==2)
local capacity=bank.capacity
bank.capacity=copies[1][1].count*2+3*bank.stride+24
assert(select(3,bank.layout(copies,true))==1)
bank.capacity=capacity
local at=1000
rows[2][2]={}
bank.load(rows[2],2,at,1)
assert(mem[at+2]==-115200 and mem[at+5]==0)
at=at+12
assert(mem[at+500]~=0 and math.abs(mem[at+501]/mem[at+500]-.65)<.02)
assert(not mem[at-13] and not mem[at+691200])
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
local mixed=bank.edit(rows[3],12,dir..'/Clips/03/1.mid')
bank.save(mixed)
mixed=bank.row(dir,99,4)
assert(mixed[2].peaks and mixed[12].kind=='mid' and not mixed[11].kind)
assert(cells.edit(ui,bank,{mixed},1,5,'midi')=='midi')
assert(bank.edit(mixed,12)[12].kind==nil)
os.remove(dir..'/'..mixed[12].file)
assert(not pcall(bank.edit,rows[3],2,nil,0))
assert(not pcall(bank.edit,rows[3],2,nil,2049))
reaper.GetUserInputs=function() return true,'4/4,12' end
cells.edit(ui,bank,rows,3,2,'length')
local restored=bank.row(dir,99,4)
assert(restored[2].bars==3 and restored[2].file==stored and restored[2].peaks[1]>0)
cells.edit(ui,bank,rows,3,2,'clear')
assert(not bank.row(dir,1,4)[2].kind and reaper.file_exists(dir..'/'..stored))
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
r.GetExtState=function() return '' end
r.SetExtState,r.DeleteExtState=noop,noop
r.Undo_BeginBlock2,r.Undo_EndBlock2,r.UpdateArrange=noop,noop,noop
r.ShowMessageBox=function() errors=errors+1 end
gfx.w,gfx.h,gfx.mouse_x,gfx.mouse_y=335,600,103,132
gfx.dock=function() return 1 end
gfx.clienttoscreen=function(x,y) return x,y end
gfx.getchar=function() return 0 end
gfx.measurestr=function(s) return #s*6 end
gfx.init,gfx.setfont,gfx.set,gfx.circle,gfx.rect,gfx.drawstr,gfx.update=noop,noop,noop,noop,noop,noop,noop
dofile('Actions/Waffle.lua')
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
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=203,16,1
press(0)
gfx.mouse_y,gfx.mouse_cap=132,0
gfx.mouse_x,drop=103,dir..'/Clips/01/1.wav'
press(0)
local extra=bank.row(dir,4,4)
assert(extra[6].peaks and extra[2].kind=='mid' and errors==2)
local originalWav=extra[6]
r.GetUserInputs=function() return true,'250,750,8' end
for _,button in ipairs({1,0,1,0}) do gfx.mouse_cap=button press(0) end
local cut=bank.row(dir,4,4)[6]
assert(errors==2 and cut.bars==2 and cut.count==24000 and cut.file~=originalWav.file)
assert(cut.sample(0)==originalWav.sample(12000) and r.file_exists(dir..'/'..originalWav.file))
assert(not pcall(cut.trim,200,100) and not pcall(cut.trim,0,501))
-- Exercise the dock's right-click dispatch on page two, including media loading.
do
  local chunk
  r.InsertTrackAtIndex,r.SetOnlyTrackSelected,r.TrackList_AdjustWindows=noop,noop,noop
  r.SetTrackStateChunk=function(_,s) chunk=s return true end
  r.GetTrackStateChunk=function() return true,chunk end
  r.TrackFX_GetFXName=function() return true,'Petit Fours' end
  for i,name in ipairs({'truffle','rice-pudding'}) do
    gfx.showmenu=function(menu)
      assert(menu:find('New Truffle track') and menu:find('New Rice Pudding track'))
      return i+7
    end
    gfx.mouse_cap=2 press(0)
    gfx.mouse_cap=0 press(0)
    assert(errors==2 and chunk:find('petit-fours/'..name..'.jsfx',1,true))
  end
  for _,enabled in ipairs{true,false} do
    gfx.showmenu=function(menu)
      assert(menu:find('Preserve pitch') and (menu:find('!Preserve pitch')~=nil)==not enabled)
      return 10
    end
    gfx.mouse_cap=2 press(0)
    gfx.mouse_cap=0 press(0)
    local saved=bank.row(dir,4,4)[6]
    assert((not not saved.preserve)==enabled and saved.file==cut.file)
  end
  gfx.showmenu=nil
end
local function dragCell(x,to)
  gfx.mouse_x,gfx.mouse_cap=x,1
  press(0)
  gfx.mouse_x,gfx.mouse_cap=to,0
  press(0)
end
dragCell(103,37)
local moved=bank.row(dir,4,4)
assert(moved[5].file==cut.file and not moved[6])
dragCell(37,103)
assert(bank.row(dir,4,4)[6].file==cut.file)
for key in ('kuji'):gmatch('.') do press(key:byte()) end
assert(errors==2)
print('Dock: move WAV between cells and ignore former shortcuts OK')
-- Only an explicit copy should import an arrangement item.
r.DockGetPosition=function() return 3 end
r.GetMediaTrackInfo_Value=function(t,k)
  if k=='I_TCPSCREENY' then return 120 end
  if k=='I_TCPH' then return 104 end
  if k=='I_FXEN' then return 1 end
  return 0
end
r.CountSelectedMediaItems=function() return 1 end
r.GetSelectedMediaItem=function() return 77 end
r.GetActiveTake=function(it) assert(it==77) return it end
r.GetMediaItemInfo_Value=function(_,key) return key=='D_LENGTH' and 4 or 0 end
r.TimeMap2_timeToQN=function(_,q) return q end
r.TakeIsMIDI=function() return true end
r.MIDI_CountEvts=function() return true,1,0,0 end
r.MIDI_GetNote=function() return true,false,false,0,1,0,67,100 end
r.MIDI_GetProjQNFromPPQPos=r.TimeMap2_timeToQN
local unchanged=state[4]
r.GetMousePosition=function() error('Do not intercept arrange shortcuts') end
gfx.mouse_x,gfx.mouse_y=35,167
for _,cap in ipairs({8,24,16,0}) do gfx.mouse_cap=cap press(0) end
assert(state[4]==unchanged)
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=225,167,1
press(0)
gfx.mouse_cap=0
press(0)
local tapped=bank.row(dir,4,4)[8]
assert(errors==2 and tapped[1][4]==67)
os.remove(dir..'/'..tapped.file)
print('Right dock: modifiers ignored and selected item copied on click OK')
os.remove(dir..'/'..cut.file)
os.remove(dir..'/'..originalWav.file)
print('Double click: trimmed WAV, original intact and bounds checked OK')
press(91)
before=state[4]
press(112)
assert(state[4]==before)
local draft={ppq=396,bars=2,{1/99,2/99,9,36,96},{4,4.25,0,60,90},{4.25,4.5,0,60,90}}
local saved=bank.edit(rows[3],1,'draft.mid',2,bank.encode(draft))[1]
assert(#saved==3 and saved[1][1]==1/99 and saved[1][2]==2/99 and saved[3][1]==4.25)
assert(not pcall(cells.edit,ui,bank,rows,2,1,'midi'))
for _,v in ipairs({saved,edited[2]}) do os.remove(dir..'/'..v.file) end
print('MIDI: timing and retrigger OK')

-- A saved MIDI cell edits independently of any arrangement notes.
local overlay=bank.row(dir,8,8)
overlay[1]={kind='mid',bars=1,{0,.25,0,61,100}}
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
local hash,mode='initial',0
r.MIDI_GetHash=function(t) assert(t==take) return true,hash end
r.MIDIEditor_GetMode=function(window) assert(window==true) return mode end
local function open() return native.open(project,8,overlay[1],'Test') end
local e=open()
assert(selected and e:valid() and not e:read(bank.maxBars))
ui.text,ui.button=noop,noop
r.MIDIEditor_GetTake=function() return original end
assert(not e:frame(ui,13,true))
mode=-1
assert(not e:frame(ui,0,false))
assert(e:frame(ui,0,true)=='apply')
hash='changed'
e.failed=true
assert(not e:frame(ui,0,true) and e:frame(ui,109,true)=='reopen')
r.MIDIEditor_GetTake=function() return take end
e:show()
assert(not e.failed and e:frame(ui,27,true)=='cancel')
cells.edit(ui,bank,{overlay},1,1,e:read(bank.maxBars),e)
local loaded=bank.row(dir,8,8)
assert(removed==1 and loaded[1][1][1]==1/16 and loaded[1][1][4]==64 and not loaded[2].kind)
bank.save(bank.edit(loaded,1))
assert(not bank.row(dir,8,8)[1].kind)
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
print('Native: isolated take, selection, timing, auto-save, Clear, Cancel and editor mismatch OK')

local pair={bank.row(dir,3,21),bank.row(dir,1,22)}
local function edit(i,j,op) cells.edit(ui,bank,pair,i,j,op) end
local function grab(i,j) return {i=i,col=j,row=pair[i]} end
gfx.showmenu=function(menu) assert(menu:find('Copy clip') and not menu:find('Mark')) return 5 end
edit(1,1,'menu')
gfx.showmenu=function(menu) assert(menu:find('|Paste clip')) return 6 end
edit(1,8,'menu')
assert(pair[1][8].file==pair[1][1].file)
assert(not pcall(edit,2,1,'paste'))
edit(2,1,grab(1,1))
assert(pair[1][1].peaks and pair[2][1].kind=='mid')
local drag=grab(1,8)
local save,revert=bank.save,state[21]
bank.save=function(row) if row.track==22 then error('simulated failure') end save(row) end
assert(not pcall(edit,2,10,drag) and state[21]==revert and pair[1][8].file)
bank.save=save
edit(2,10,drag)
assert(not pair[1][8].file and bank.row(dir,1,22)[10].kind=='mid')
print('Clips: copy, swap, move, occupied destination and partial save rollback OK')
