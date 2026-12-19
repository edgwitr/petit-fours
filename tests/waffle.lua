-- Run with Lua 5.4 from repository root. No DAW or extensions required.
local t1,t2={name='Lead'},{name='Room'}
local active=t1
local project,undo,notes,button,keystroke,clock={},0,{},nil,0,0
local function nop() end
local draw
gfx={mouse_x=0,mouse_y=0,mouse_cap=0,w=920,h=550,
  init=nop,setfont=nop,set=nop,circle=nop,rect=nop,drawstr=nop,update=nop,
  measurestr=function(s) return #s*7 end,getchar=function() return keystroke end}
reaper={
  defer=function(f) draw=f end,EnumProjects=function() return project end,
  GetProjectStateChangeCount=function() return undo end,
  GetSelectedTrack=function() return active end,GetTrackName=function(t) return true,t.name end,
  GetTrackGUID=function(t) return t.name end,
  GetTrack=function(_,i) return i==0 and t1 or t2 end,CountTracks=function() return 2 end,
  GetMediaTrackInfo_Value=function(t,k) return t[k] or 0 end,
  SetMediaTrackInfo_Value=function(t,k,v) t[k]=v end,
  GetPlayState=function() return 0 end,GetCursorPosition=function() return 0 end,
  Master_GetTempo=function() return 120 end,format_timestr_pos=function() return '1' end,
  time_precise=function() return clock end,GetLastColorThemeFile=function() return 'Petit Fours - Whipped Cream.ReaperThemeZip' end,
  Undo_BeginBlock2=function(p) assert(p==project) end,Undo_EndBlock2=function() undo=undo+1 end,UpdateArrange=nop,
  GetTrackNumSends=function(t) return t.dest and 1 or 0 end,
  GetTrackSendInfo_Value=function(t,_,i,k) return k=='P_DESTTRACK' and t.dest or t[k] or 1 end,
  SetTrackSendInfo_Value=function(t,_,i,k,v) t[k]=v return true end,
  CreateTrackSend=function(t,dest) t.dest=dest return 0 end,
  TimeMap2_timeToQN=function(_,q) return q end,TimeMap2_QNToTime=function(_,q) return q end,
  CountTrackMediaItems=function(t) return t.item and 1 or 0 end,GetTrackMediaItem=function(t) return t.item end,
  GetMediaItemInfo_Value=function(i,k) return i[k] end,
  CreateNewMIDIItemInProj=function(t,a,b) t.item={D_POSITION=a,D_LENGTH=b-a} return t.item end,
  GetActiveTake=function(i) return i end,MIDI_GetPPQPosFromProjTime=function(_,v) return v*960 end,
  MIDI_InsertNote=function(_,_,_,ppq,_,_,pitch,v) notes[ppq]={pitch,v} return true end,MIDI_Sort=nop,
}
local w=dofile('Actions/waffle/init.lua')
w.setup{panels={'grid','routing','custom'},pitches={48},keys={s={'solo','custom'}},
  custom={custom=function(ui) button=ui.track end}}
assert(w.colors[6]==0x08694f)
local function click(x,y)
  gfx.mouse_cap,gfx.mouse_x,gfx.mouse_y=1,x,y
  draw()
  gfx.mouse_cap=0
  draw()
end
click(75,170)
click(310,125)
active=t2
click(710,120)
assert(not t2.item and w.message:find('Add some notes'))
active=t1
click(710,120)
assert(t1.item.D_LENGTH==16 and notes[0][1]==48 and notes[3840][2]==88 and undo==1)
click(710,120)
assert(w.message:find('Occupied') and undo==1)
w.run('routing')
click(750,170)
assert(t1.dest==t2 and t1.B_MUTE==1 and undo==2)
active=t2
click(750,120)
assert(not t2.dest and w.message:find('feedback'))
keystroke=string.byte('s')
draw()
keystroke=0
draw()
assert(button==t2 and t2.I_SOLO==1 and undo==3)
print('Waffle: mouse, draft isolation, notes, overlap, sends, feedback, custom panel and key sequence OK')
