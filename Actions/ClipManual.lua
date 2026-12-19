-- The dock owns the controls, not the transport while idle.
local r,g=reaper,gfx
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'waffle/'
local ui=dofile(dir..'init.lua')
local loadLab=assert(loadfile(dir..'lab.lua'))
local lengths=...
local lab=loadLab(lengths,true)
local project=lab.project
local spans=lab.lengths
local keys={'12340','qwert','asdfg'}
local names={lab.audio and 'Bells' or 'Lead','Bass','Drums'}
local bells={'Up','Down','Pair','Run'}
local choices={1,2,3}
local tracks=lab.tracks
local ordinary=lab.ordinary
if ordinary then
  choices={1,1,1}
  for i,t in ipairs(tracks) do names[i]=ui.name(t) end
end
local scene=0
local function publish()
  -- One write publishes all three choices and a scene restart counter.
  r.gmem_write(1,512*scene+choices[1]+8*choices[2]+64*choices[3])
end
local function start()
  if not lab then lab=loadLab(lengths,true,tracks) end
  scene=1
  publish()
  local ok,err=pcall(lab.start,true)
  if not ok then lab.stop() error(err) end
end
local function stop()
  if lab then lab.stop() lab=nil end
end
local function selectCell(i,col)
  if i then choices[i]=col else
    choices={col,col,col}
    scene=scene+1
  end
  if lab then publish()
  elseif col~=0 then start() end
end
local function frame()
  local k=g.getchar()
  if k<0 or k==27 or r.EnumProjects(-1,'')~=project then
    stop()
    g.quit()
    return
  end
  for i,t in ipairs(tracks) do
    if not r.ValidatePtr2(project,t,'MediaTrack*') then stop() g.quit() return end
  end
  local state=r.GetPlayState()
  if lab and state~=1 then stop() end
  local locked=not lab and state~=0
  local q=lab and r.TimeMap2_timeToQN(0,r.GetPlayPosition()) or 0
  local bar=math.floor(q/4)
  ui.theme()
  ui.box(0,0,g.w,g.h,1)
  local down=g.mouse_cap&1~=0
  ui.clicked,ui.down,ui.pending=down and not ui.down,down,nil
  ui.focusCount=0
  local narrow=g.w<300
  local pad=narrow and 6 or 12
  local w=g.w-2*pad
  local function toggle()
    if lab then stop() else start() end
  end
  if k==32 and not locked then ui.pending=toggle end
  if w<32 or g.h<240 or (w<128 and g.h<620) then
    ui.text(0,4,g.w,'Clips   /   widen',5,13,true)
  else
    local tall=g.h>=380
    local mini=w<128
    local cols=mini and 1 or 5
    local width=(w+4)//cols
    local header=tall and 86 or 36
    local rows={}
    local bottom=header
    local dock=g.dock(-1)
    local aligned=not mini and dock&1==1 and r.DockGetPosition((dock>>8)&255)==1
    if aligned then
      local first=tracks[1]
      local screen=r.GetMediaTrackInfo_Value(first,'I_TCPSCREENY')
      local _,sy=g.clienttoscreen(0,0)
      local _,below=g.clienttoscreen(0,1)
      local offset=(screen-sy)*(below<sy and -1 or 1)-r.GetMediaTrackInfo_Value(first,'I_TCPY')
      if offset>=36 and offset<g.h then header=math.floor(offset) end
    end
    for i,track in ipairs(tracks) do
      local y=header+r.GetMediaTrackInfo_Value(track,'I_TCPY')
      local height=r.GetMediaTrackInfo_Value(track,'I_TCPH')
      if not aligned then
        height=math.min(mini and 208 or 136,(g.h-header)//3)
        y=header+(i-1)*height
      end
      local top=math.max(header,y)
      local edge=math.min(g.h,y+height)
      rows[i]={top,edge-top}
      bottom=math.max(bottom,edge)
    end
    if w>=132 then ui.text(pad,4,w-64,locked and 'Busy' or 'Clips',4,17) end
    if not locked then ui.button(g.w-pad-math.min(w,64),4,math.min(w,64),lab and 'Stop' or 'Play',toggle,lab and 7 or 6,28) end
    for j=1,5 do
      local col=j%5
      local function launch() selectCell(nil,col) end
      if k==('zxcvb'):byte(j) and not locked then ui.pending=launch end
      if header>=76 and not mini then
        local label=col==0 and 'Rest' or 'S'..col
        if width>=56 then label=('ZXCVB'):sub(j,j)..'  '..label end
        ui.button(pad+(j-1)*width,header-32,width-4,label,not locked and launch,nil,28)
      end
    end
    for i=1,#tracks do
      local line=keys[i]
      local base=i*16384
      local y,rh=table.unpack(rows[i])
      local hot=k>0 and k<128 and line:find(string.char(k):lower(),1,true)
      if hot and not locked then ui.pending=function() selectCell(i,hot%5) end end
      if rh>=21 then
        local inset=rh>=60 and 25 or 2
        local height=(rh-inset)//(mini and 5 or 1)
        local addr=base+32+4*(bar%4)
        local active=lab and r.gmem_read(addr+2)==bar and r.gmem_read(addr+1)
        local phase=lab and r.gmem_read(base+24+bar%4) or 0
        local length=active and lab.lengths[i][active] or 1
        local target=choices[i]
        if inset==25 then
          ui.text(pad,y-3,mini and w or w-48,names[i],4,15,mini)
          local status=active==0 and 'Rest' or active and ('%d/%d'):format(phase+1,length) or ''
          if not mini then ui.text(g.w-pad-45,y-3,45,status,5,13,true) end
        end
        for j=1,5 do
          local col=j%5
          local x=pad+(j-1)%cols*width
          local top=y+inset+(j-1)//cols*height
          local on=active==col
          local queued=target==col and not on
          local label=line:sub(j,j):upper()
          local split=height>=49 and width>=44
          local detail
          if split or width>=68 then
            detail=j==5 and 'Rest' or spans[i][j]..'b'
            if not ordinary and names[i]=='Bells' and j<5 then detail=bells[j] end
            if not split then label=label..' '..detail end
          end
          local function play() selectCell(i,col) end
          local accent=on and 6 or queued and (lab and 8 or 5)
          ui.button(x,top,width-4,split and '' or label,not locked and play,accent,height-5)
          if split then
            local middle=top+(height-5)//2
            local hover=g.mouse_x>=x and g.mouse_x<x+width-4 and g.mouse_y>=top and g.mouse_y<top+height-5
            local ink=accent or (hover and not locked)
            ui.text(x,middle-24,width-4,label,ink and 1 or 5,12,true)
            ui.text(x,middle-7,width-4,detail,ink and 1 or 4,width<52 and 11 or 14,true)
          end
          if on and col>0 then
            ui.box(x+3,top+height-10,math.floor((width-10)*(phase+q%4/4)/length),3,1)
          end
        end
      end
    end
    if bottom+30<=g.h and not mini then
      ui.text(pad,bottom,w,narrow and 'Space   /   Esc' or 'Space  Play / Stop     Esc  Close',5,13,true)
    end
  end
  if ui.pending then ui.pending() end
  g.update()
  r.defer(frame)
end
local dock=1|(1<<8) -- Docker 2 until a left dock has been assigned.
for i=0,15 do
  if r.DockGetPosition(i)==1 then dock=1|(i<<8) break end
end
g.init('Clips',350,490,dock)
if ordinary then lab=nil else start() end
r.defer(frame)
