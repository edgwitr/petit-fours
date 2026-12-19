local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local clips=dofile(dir..'clips.lua')
local r=reaper
local session,bank
local function range(a,b)
  return r.GetSet_LoopTimeRange2(0,a~=nil,true,a or 0,b or 0,false)
end
local function owns()
  local a,b=range()
  return math.abs(a-session.a)<1e-6 and math.abs(b-session.b)<1e-6
end
local function release()
  if not session then return end
  local s=session
  session=nil
  if not r.ValidatePtr(s.project,'ReaProject*') then return end
  local a,b=r.GetSet_LoopTimeRange2(s.project,false,true,0,0,false)
  if math.abs(a-s.a)<1e-6 and math.abs(b-s.b)<1e-6 then
    r.GetSet_LoopTimeRange2(s.project,true,true,s.left,s.right,false)
  end
  if s.repeatMode==0 then r.GetSetRepeatEx(s.project,0) end
end
r.atexit(release)
local function tick(w)
  if not session then return end
  if session.project~=w.project then release() return end
  for it in pairs(session.items) do
    if not r.ValidatePtr2(0,it,'MediaItem*') then release() return end
  end
  local pos=r.GetPlayPosition()
  if r.GetPlayState()~=1 or not owns() or r.GetSetRepeat(-1)==0 or
     pos>session.b+.1 or pos<session.a-.1 then
    release()
  elseif session.next and pos>=session.next then
    session.a,session.next=session.next,nil
    session.active,session.queued=session.queued,nil
    range(session.a,session.b)
  end
end

local function launch(w)
  assert(bank and bank.project==w.project,'Reload the current project')
  local state=r.GetPlayState()
  assert(state==0 or (session and state==1),'Stop normal playback before launching')
  assert(not session or not session.next,'A switch is already queued')
  assert(not session or session.b-r.GetPlayPosition()>.25,'Too close to boundary. Retry on next pass.')
  local q=session and session.q+4 or 4*math.ceil(r.TimeMap2_timeToQN(0,r.GetProjectLength(0))/4-1e-7)
  local a,b,items=clips.write(w,bank.rows,bank.choices,q)
  if not session then
    local left,right=range()
    session={project=w.project,left=left,right=right,repeatMode=r.GetSetRepeat(-1),a=a,b=b,q=q}
    range(a,b)
    r.GetSetRepeat(1)
    r.SetEditCurPos(a,true,false)
    r.OnPlayButton()
  else
    session.q,session.next,session.b=q,a,b
    range(session.a,b)
  end
  session.items=items
  local copy={table.unpack(bank.choices)}
  if session.next then session.queued=copy else session.active=copy end
end

local function load(w)
  assert(not session,'Stop before refreshing')
  bank={project=w.project,rows=clips.read(),choices={}}
  for i in ipairs(bank.rows) do bank.choices[i]=1 end
  w.pages.launcher=0
end
return function(w)
  w.tick=tick
  local names={}
  for j=0,r.CountTracks(0)-1 do
    local t=r.GetTrack(0,j)
    names[r.GetTrackGUID(t)]=w.name(t) or ''
  end
  -- Reopening a project in the same tab can reuse its pointer with new track IDs.
  local refresh=not bank or bank.project~=w.project
  if not refresh and not session and #bank.rows>0 then
    refresh=true
    for _,row in ipairs(bank.rows) do
      if names[row.guid] then refresh=false break end
    end
  end
  if refresh then load(w) end
  local rows,choices=bank.rows,bank.choices
  local dx=(gfx.w-318)//4
  local function scene(col)
    local prev=bank.choices
    bank.choices={}
    for i in ipairs(rows) do bank.choices[i]=col end
    local ok,err=pcall(launch,w)
    if not ok then bank.choices=prev error(err,0) end
  end
  local pos=session and r.GetPlayPosition()
  local phase=session and math.max(0,math.min(1,(r.TimeMap2_timeToQN(0,pos)-session.q+(session.next and 4 or 0))/4))
  local compact=w.compact
  local header=compact and 6 or 116
  local top=compact and 43 or 158
  local step=compact and 42 or 46
  local capacity=compact and (gfx.h-83)//step or (gfx.h-321)//step
  if not compact then
    w.text(32,76,145,'Pick a clip per row',5,14)
    w.text(208,76,130,'●  Playing',6,14)
    w.text(348,76,140,'+  Queued',8,14)
    w.text(488,76,135,'○  Selected',7,14)
    w.text(620,76,math.max(0,gfx.w-740),'1 – 4    Launch scene',5,14)
    w.button(32,header,160,'Reload notes',function() load(w) end)
  else
    w.text(18,header,180,'CLIP LAUNCHER',6,16)
  end
  for col=1,4 do
    w.button(208+(col-1)*dx,header,dx-8,'▶  Scene '..col,function() scene(col) end)
  end
  local first,last=w.page(#rows,capacity)
  if #rows==0 then w.text(32,top,gfx.w-64,'No MIDI notes in the first 16 quarter notes. Open Glasshouse and reload.',5) end
  for i=first+1,last+1 do
    local row,y=rows[i],top+(i-first-1)*step
    if compact then
      w.text(18,y+4,178,names[row.guid] or 'Missing track',4,14)
    else
      w.text(32,y,165,names[row.guid] or 'Missing track')
    end
    for index=1,5 do
      local col=index%5
      local notes=row[col] or {}
      local x=col==0 and gfx.w-100 or 208+(col-1)*dx
      local width=col==0 and 68 or dx-8
      local active=session and session.active[i]==col
      local queued=session and session.queued and session.queued[i]==col
      local selected=choices[i]==col
      local fill=active and 6 or queued and 8 or selected and 7
      w.button(x,y,width,'',function() choices[i]=col end,fill,38)
      local ink=fill and 1 or 4
      w.text(x+3,y+4,20,active and '●' or queued and '+' or selected and '○' or '',ink,14,true)
      if #notes==0 then w.text(x+22,y+4,width-27,col==0 and 'Rest' or '-',ink,14,true) end
      if queued and active then w.box(x+5,y+34,width-10,3,8) end
      for n=1,#notes,math.max(1,math.ceil(#notes/64)) do
        local v=notes[n]
        local scale=(dx-44)/4
        local py=math.max(0,math.min(23,(v[4]-32)//2))
        w.box(x+25+math.floor(v[1]*scale),y+29-py,math.max(2,math.floor((v[2]-v[1])*scale)),3,ink)
      end
      if active then w.box(x+24+math.floor(phase*(width-36)),y+3,2,32,1) end
    end
  end
  local y=gfx.h-(compact and 36 or 143)
  w.button(32,y,190,session and (session.next and 'Queued' or 'Queue next bar') or 'Capture + play',function() launch(w) end,8)
  w.button(232,y,78,'Stop',function() r.OnStopButton() release() end)
  if compact then
    w.button(320,y,72,'Undo',function() w.run('undo') end)
    w.button(402,y,78,'Reload',function() load(w) end)
    w.text(494,y,gfx.w-510,w.message or 'Adds one MIDI bar at end   •   C to launch',5,14)
    if gfx.w>1180 and not w.message then
      w.text(gfx.w-360,y,110,'●  Playing',6,14)
      w.text(gfx.w-244,y,108,'+  Queued',8,14)
      w.text(gfx.w-130,y,110,'○  Selected',7,14)
    end
  else
    w.text(327,y,gfx.w-360,'4/4   •   Each launch adds one MIDI bar at the end',5,14)
  end
  w.launch=function(col)
    if col then scene(col) else launch(w) end
  end
end
