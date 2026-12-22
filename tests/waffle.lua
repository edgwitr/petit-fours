-- Run with Lua 5.4 from repository root. No DAW or extensions required.
local t1,t2={name='Lead'},{name='Room'}
local active=t1
local project,undo,button,keystroke,clock={},0,nil,0,0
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
  GetTrack=function(_,i) return i==0 and t1 or i==1 and t2 or nil end,CountTracks=function() return 2 end,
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
}
local w=dofile('Actions/waffle/init.lua')
w.setup{panels={'routing','custom'},keys={s={'solo','custom'}},
  custom={custom=function(ui) button=ui.track end}}
assert(w.colors[6]==0x08694f)
local function click(x,y)
  gfx.mouse_cap,gfx.mouse_x,gfx.mouse_y=1,x,y
  draw()
  gfx.mouse_cap=0
  draw()
end
click(750,170)
assert(t1.dest==t2 and t1.B_MUTE==1 and undo==1)
active=t2
click(750,120)
assert(not t2.dest and w.message:find('feedback'))
keystroke=string.byte('s')
draw()
keystroke=0
draw()
assert(button==t2 and t2.I_SOLO==1 and undo==2)
print('Waffle: mouse, sends, feedback, custom panel and key sequence OK')

local shown
local parallel,labels=1,{}
gfx.drawstr=function(s) labels[s]=true end
reaper.TrackFX_GetNamedConfigParm=function(t,i,k)
  if k=='parallel' and i==1 then return true,tostring(parallel) end
  return false,''
end
reaper.TrackFX_GetCount=function(t) return t==t1 and 2 or 1 end
reaper.TrackFX_GetFXName=function(_,i) return true,i==0 and 'Scone' or 'Assort' end
reaper.TrackFX_GetEnabled=function(t,i) return t[i]~=false end
reaper.TrackFX_SetEnabled=function(t,i,v) t[i]=v end
reaper.TrackFX_GetNumParams=function() return 3 end
reaper.TrackFX_Show=function(t,i,mode) shown={t,i,mode} end
gfx.h=238
active=t1
dofile('Actions/Waffle.lua')
assert(labels['2 || Assort'])
parallel=2
click(500,60)
assert(shown[1]==t1 and shown[2]==1 and shown[3]==3)
click(640,60)
assert(t1[1]==false and undo==3 and labels['2 ||M Assort'])
active=t2
click(390,60)
assert(t2[0]==false and t1[0]==nil and undo==4)
print('Device Rack: compact dock, FX order, bypass and track change OK')

-- Run the documented configurations, including native commands in sequences.
local commands={}
reaper.Main_OnCommand=function(id) commands[#commands+1]=id end
reaper.SetOnlyTrackSelected=function(t) active=t end
reaper.GetParentTrack=function() end
t1.IP_TRACKNUMBER,t2.IP_TRACKNUMBER=1,2
local screen=gfx
gfx=nil
local headless=dofile('Actions/waffle/init.lua')
local sequence={'next_track','stop','home','play'}
active=t1
headless.run(sequence)
assert(active==t2 and table.concat(commands,',')=='1016,40042,40044')
assert(headless.run(sequence)==false and #commands==3)
gfx=screen
gfx.h=550
local function verify()
  assert(active==t2 and table.concat(commands,',')=='1016,40042,40044')
  active,commands=t1,{}
end
verify()
w.setup{panels={'routing','rack'},actions={listen=sequence},keys={n='listen'},transport={'listen'}}
click(45,505)
verify()
keystroke=string.byte('n')
draw()
keystroke=0
verify()
print('Waffle: shared sequence via standalone action, button and key OK')
gfx.h=550
active=t1
w.setup{}
assert(w.current=='rack')
local file=assert(io.open('Actions/waffle/README.md'))
local examples=file:read('a')
file:close()
local count=0
for code in examples:gmatch('```lua\n(.-)\n```') do
  count=count+1
  assert(load(code,'example','t',{waffle=w,reaper=reaper}))()
  assert(not w.message,w.message)
  if count==1 then
    w.run('next')
    assert(active==t2 and table.concat(commands,',')=='1016,40042,40044')
  elseif count==2 then
    click(60,130)
    assert(t2.I_SOLO==0 and commands[4]==40078)
  else
    assert(w.panels.routing and w.panels.pantry)
    w.run(w.config.keys.x)
    assert(commands[5]==40078)
  end
end
assert(count==3)
print('Default rack and documented Waffle configurations OK')
gfx.w,gfx.h=760,220
local calls=0
w.setup{panels={'rack','routing','pantry'},keys={v=function() calls=calls+1 end}}
assert(w.compact and w.short)
click(320,18)
assert(w.current=='routing')
click(420,36)
assert(w.current=='pantry')
gfx.h=120
keystroke=string.byte('v')
draw()
assert(calls==1)
print('Short dock: tabs and focused keys OK')

-- An independent Clips action must not take over Waffle after closing.
local state,opened={},0
reaper.GetExtState=function(_,id) return state[id] or '' end
reaper.SetExtState=function(_,id,v) state[id]=v end
reaper.DeleteExtState=function(_,id) state[id]=nil end
local pf=dofile('Actions/init.lua')
local close,receive
reaper.NamedCommandLookup=function(id) return id=='_QA' and 17 or 0 end
reaper.Main_OnCommand=function(id)
  assert(id==17)
  opened=opened+1
  local poll
  poll,close,receive=pf.clips.listen(project,true)
end
assert(not pcall(pf.command('_missing')))
local function typeKey(k) keystroke=string.byte(k) draw() end
gfx.h=220
keystroke=0
w=pf.setup{waffle={panels={'rack','routing'},keys={c=pf.clips.dock('_QA'),l='routing'}}}
typeKey('c') typeKey('l')
assert(w.current=='rack' and receive()==108 and receive()==0)
typeKey('\t') typeKey('l')
assert(w.current=='routing' and not w.forward)
typeKey('c') typeKey('\27')
assert(opened==1 and receive()==27)
close()
typeKey('l')
assert(not w.forward and not next(state))
assert(type(pf.pantry().scan)=='function')
local argc
pf.run(function(...) argc=select('#',...) end)(w)
assert(argc==0)
print('Lua setup: keyboard handoff, Tab, Esc, reuse, missing action and cleanup OK')
