local dir = debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local r, g = reaper, gfx
local M = {fonts={}}
local themes = {
  dark = {0x1c1518,0x2b2225,0x47373d,0xfff2de,0xd1bdb5,0x6debc0,0xff8099,0xffb46f},
  light = {0xfff8eb,0xfffdfc,0xf2e4d1,0x392520,0x695249,0x08694f,0xac2345,0x964414},
}
function M.theme()
  if not M.nextTheme or r.time_precise()>M.nextTheme then
    local path=(r.GetLastColorThemeFile() or ''):lower():gsub('zip$','')
    M.colors=path:find('petit fours %- whipped cream%.reapertheme$') and themes.light or themes.dark
    M.nextTheme=r.time_precise()+.25
  end
end
local function color(i)
  local c = M.colors[i]
  g.set((c>>16)/255, ((c>>8)&255)/255, (c&255)/255, 1)
end
function M.box(x,y,w,h,c)
  color(c)
  if w<6 or h<6 then g.rect(x,y,w,h) return end
  local d = math.min(5,w//2,h//2)
  g.rect(x+d,y,w-2*d,h)
  g.rect(x,y+d,w,h-2*d)
  for _,dx in ipairs{d,w-d-1} do
    for _,dy in ipairs{d,h-d-1} do g.circle(x+dx,y+dy,d,1,1) end
  end
end
local function font(size)
  if size~=M.size then
    if M.fonts[size] then g.setfont(size) else
      g.setfont(size,'Arial Rounded MT Bold',size)
      M.fonts[size]=true
    end
    M.size=size
  end
end
function M.text(x,y,w,s,c,size,center)
  font(size or 15)
  color(c or 4)
  g.x,g.y=x,y
  s=tostring(s)
  if g.measurestr(s)>w-6 then
    local n=0
    for pos in utf8.codes(s) do
      if g.measurestr(s:sub(1,pos-1)..'…')>w-6 then break end
      n=pos-1
    end
    s=s:sub(1,n)..'…'
  end
  g.drawstr(s,center and 5 or 4,x+w,y+30)
end
function M.button(x,y,w,title,fn,active,h)
  h=h or 30
  local over=g.mouse_x>=x and g.mouse_x<x+w and g.mouse_y>=y and g.mouse_y<y+h
  if fn then
    M.focusCount=M.focusCount+1
    if M.focus==M.focusCount then
      M.box(x-2,y-2,w+4,h+4,8)
      M.focused=fn
    end
  end
  M.box(x,y,w,h,active or (over and fn and 5 or 3))
  if w>10 then M.text(x,y+(h-30)//2,w,title,(active or (over and fn)) and 1 or 4,14,true) end
  if over and M.clicked and fn then M.pending=fn end
end
function M.edit(label,fn)
  local proj=r.EnumProjects(-1,'')
  r.Undo_BeginBlock2(proj)
  local ok,err=pcall(fn)
  r.Undo_EndBlock2(proj,'Waffle - '..label,-1)
  r.UpdateArrange()
  if not ok then error(err) end
end
function M.name(t)
  local _,s=r.GetTrackName(t)
  return s
end
function M.toggle(t,key)
  M.edit(key,function()
    local v=r.GetMediaTrackInfo_Value(t,key)
    r.SetMediaTrackInfo_Value(t,key,v==0 and 1 or 0)
  end)
end
function M.page(count,rows)
  local k=M.current
  local i=math.max(0,math.min(M.pages[k] or 0,math.max(0,count-rows)))
  if count>rows then
    local y=M.compact and 6 or 76
    M.button(g.w-110,y,40,'<',function() M.pages[k]=i-rows end)
    M.button(g.w-64,y,40,'>',function() M.pages[k]=i+rows end)
  end
  return i,math.min(count,i+rows)-1
end
local commands={home=40042,play=40044,stop=1016,['repeat']=1068,undo=40029}
function M.run(action)
  if type(action)=='table' then
    for _,step in ipairs(action) do M.run(step) end
    return
  end
  M.track=r.GetSelectedTrack(0,0)
  if type(action)=='function' then return action(M) end
  if M.panels[action] then M.current,M.focus=action,nil
  elseif M.current=='launcher' and action=='audition' and M.launch then
    if r.GetPlayState()==0 then M.launch()
    elseif r.GetPlayState()==1 then r.OnStopButton() end
  elseif M.current=='launcher' and action=='launch' and M.launch then M.launch()
  elseif M.current=='launcher' and M.launch and type(action)=='string' and action:match('^scene[1-4]$') then
    M.launch(tonumber(action:sub(-1)))
  elseif action=='mute' and M.track then M.toggle(M.track,'B_MUTE')
  elseif action=='solo' and M.track then M.toggle(M.track,'I_SOLO')
  elseif M.config.actions[action] then M.config.actions[action](M)
  elseif commands[action] then r.Main_OnCommand(commands[action],0)
  elseif type(action)=='number' then r.Main_OnCommand(action,0)
  else M.message='Unavailable: '..tostring(action) end
end
local function frame()
  local key=g.getchar()
  if key<0 or key==27 then g.quit() return end
  local proj=r.EnumProjects(-1,'')
  if proj~=M.project then M.project,M.pages,M.message=proj,{},nil end
  if M.tick then M.tick(M) end
  local track=r.GetSelectedTrack(0,0)
  if M.track~=track or M.changed~=r.GetProjectStateChangeCount(0) then
    M.focus=nil
    M.changed=r.GetProjectStateChangeCount(0)
  end
  M.track=track
  if key==9 and M.focusCount and M.focusCount>0 then
    local backwards=g.mouse_cap&8~=0
    M.focus=((M.focus or (backwards and 1 or 0))+(backwards and -2 or 0))%M.focusCount+1
  end
  M.focusCount,M.focused=0,nil
  local down=g.mouse_cap&1~=0
  M.clicked,M.down,M.pending=down and not M.down,down,nil
  if M.clicked then M.focus=nil end
  M.theme()
  color(1) g.rect(0,0,g.w,g.h)
  M.compact=M.single and (M.current=='rack' or M.current=='launcher' and (g.h<430 or (g.dock and g.dock(-1)&1==1)))
  local minH=M.compact and 132 or 430
  if g.w<M.width or g.h<minH then
    M.text(16,18,g.w-32,M.title..'   /   minimum '..M.width..' x '..minH,6)
  else
    if not M.compact then
      for j=0,8 do M.box(23+j%3*10,25+j//3*10,8,8,j==4 and 7 or 8) end
      M.text(62,24,M.single and 330 or 115,M.title,4,M.single and 24 or 17)
      if M.single then
        M.text(g.w-360,24,330,M.current=='launcher' and 'PETIT FOURS    /    MIDI     4 × 4' or 'PETIT FOURS',5,14)
      else
        for i,id in ipairs(M.config.panels) do
          M.button(176+(i-1)*103,24,96,id:sub(1,1):upper()..id:sub(2),function() M.run(id) end,id==M.current and 6)
        end
      end
      M.box(16,67,g.w-32,g.h-158,2)
      if M.current~='launcher' then M.text(30,76,g.w-155,M.current:upper()..'    /    '..(M.track and M.name(M.track) or 'Select a track'),5,14) end
      local y=g.h-54
      local playing=r.GetPlayState()&1~=0
      for i,id in ipairs(M.config.transport) do
        local on=id=='play' and playing or id=='repeat' and r.GetSetRepeat(-1)==1
        M.button(20+(i-1)*84,y,77,id:upper(),function() M.run(id) end,on and 6)
      end
      local pos=playing and r.GetPlayPosition() or r.GetCursorPosition()
      M.text(g.w-301,y,192,r.format_timestr_pos(pos,'',2),6,23,true)
      M.text(g.w-122,y,110,('%.1f BPM'):format(r.Master_GetTempo()),5,14,true)
      M.text(24,y-37,g.w-48,M.message or 'Tab   /   Enter        •        '..(M.colors==themes.dark and 'Chocolat' or 'Whipped Cream'),5,13)
    end
    local ok,err=pcall(M.panels[M.current],M)
    if not ok then M.text(32,120,g.w-70,tostring(err),7) end
    if key==13 then M.pending=M.focused end
    if key>=32 and key<127 then
      local action=M.config.keys[string.char(key)]
      if action then M.pending=function() M.run(action) end end
    end
    if M.pending then
      M.message=nil
      local ok,err=pcall(M.pending)
      if not ok then M.message=tostring(err):gsub('^.-%.lua:%d+: ','') end
    end
  end
  g.update()
  r.defer(frame)
end
function M.setup(opts)
  opts=opts or {}
  opts.panels=opts.panels or {'tracks'}
  opts.transport=opts.transport or {'play','stop'}
  opts.keys=opts.keys or {}
  opts.actions=opts.actions or {}
  local seen={}
  for _,pitch in ipairs(opts.pitches or {}) do
    assert(math.type(pitch)=='integer' and pitch>=0 and pitch<=127 and not seen[pitch],'Invalid or repeated pitch')
    seen[pitch]=true
  end
  assert(not opts.pitches or (#opts.pitches>=1 and #opts.pitches<=12),'Use 1 to 12 pitches')
  assert(#opts.panels>0,'Choose a panel')
  M.config,M.panels,M.current=opts,{},opts.panels[1]
  M.width=math.max(760,192+103*#opts.panels,330+84*#opts.transport)
  for _,id in ipairs(opts.panels) do
    local custom=(opts.custom or {})[id]
    assert(id:match('^[%w_]+$'),'Invalid panel name')
    M.panels[id]=custom or dofile(dir..id..'.lua')
  end
  M.single=#opts.panels==1
  M.title=opts.title or (M.single and M.current or 'Panel Lab')
  g.init('Petit Fours - '..M.title,math.max(920,M.width),550,opts.dock or 0)
  frame()
end
return M
