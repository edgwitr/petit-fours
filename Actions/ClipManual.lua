-- The dock owns the controls, not the transport while idle.
local r,g=reaper,gfx
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'waffle/'
local ui=dofile(dir..'init.lua')
local loadLab=assert(loadfile(dir..'lab.lua'))
local lengths=...
local lab=loadLab(lengths,true)
local cells=dofile(dir..'cells.lua')
local content,bank=lab.rows,lab.bank
local performance=dofile(dir..'performance.lua')
local editor,log,printing,click,drag
-- Keep the performance and its history immutable. Group edits after removing transient FX.
local dirty=false
local function liveEdit(_,fn)
  fn()
  dirty=true
end
local native=dofile(dir..'native.lua')
local focusI,focusJ=1,1
local project=lab.project
local spans=lab.lengths
local keys={'12340','qwert','asdfg'}
local names={lab.audio and 'Bells' or 'Lead','Bass','Drums'}
local bells={'Up','Down','Pair','Run'}
local choices={1,2,3}
local tracks=lab.tracks
local ordinary=lab.ordinary
if ordinary then
  for i,t in ipairs(tracks) do names[i],choices[i]=ui.name(t),1 end
end
local offset=0
local function shift(delta)
  local nextOffset=math.max(0,math.min(bank.maxCols-4,offset+delta))
  focusJ=focusJ+nextOffset-offset
  offset=nextOffset
end
local function column(j) return j==5 and 0 or offset+j end
local scene,page=0,0
local bases={}
local function publish()
  -- Publish the inactive page in one write so a scene changes as a unit.
  page=1-page
  for i,base in pairs(bases) do r.gmem_write(base+70+page,choices[i]) end
  r.gmem_write(1,2*scene+page)
end
local function start(printRow)
  if not lab then lab=loadLab(lengths,true,tracks,printRow) end
  if printRow then printing=r.time_precise()+5+r.TimeMap2_QNToTime(0,4) end
  cells.mark=nil
  content,spans=lab.rows,lab.lengths
  if ordinary and not printRow then
    content=table.move(content,1,#content,1,{})
    spans={}
    for i,v in ipairs(lab.lengths) do spans[i]=table.move(v,1,#v,1,{}) end
  end
  bases={}
  for lane,i in ipairs(lab.lanes) do bases[i]=lane*bank.stride end
  scene=1
  publish()
  local ok,err=pcall(lab.start,true)
  if not ok then lab.stop() error(err) end
  if ordinary and not printRow then log=performance.begin(lab) end
end
local function stop()
  if lab then lab.stop() lab=nil end
  if dirty and r.ValidatePtr(project,'ReaProject*') then
    r.Undo_OnStateChange2(project,'Waffle - Assign clips')
  end
  dirty,printing,click=false,nil,nil
end
local function selectCell(i,col)
  if i then choices[i]=col else
    for j=1,#tracks do choices[j]=col end
    scene=scene+1
  end
  if lab then publish()
  elseif col~=0 then start() end
end
local function dismiss()
  if editor then editor:close() end
  editor=nil
end
local function tooltip(text)
  if r.TrackCtl_SetToolTip then
    local x,y=r.GetMousePosition()
    r.TrackCtl_SetToolTip(text,x+16,y+16,true)
  end
end
r.atexit(function() if drag then tooltip('') end dismiss() stop() end)
local function editCell(action,item)
  local i,j=focusI,focusJ
  local ok,err=pcall(function()
    if action=='reopen' then return editor:show() end
    local applying=action=='apply'
    if applying then
      assert(r.ValidatePtr2(project,tracks[i],'MediaTrack*'),'Track removed')
      action=editor:read(bank.maxBars)
      if not action then return dismiss() end
    end
    local result,other=cells.edit(lab and {edit=liveEdit} or ui,bank,content,i,j,action,applying and editor)
    if result=='item' then
      assert(not lab and (item or r.CountSelectedMediaItems(project)==1),'Stop and select one item')
      local draft=performance.item(item or r.GetSelectedMediaItem(project,0),bank.maxBars)
      cells.edit(ui,bank,content,i,j,draft)
    end
    if result=='midi' then
      editor=native.open(project,tracks[i],content[i][j] or {},names[i]..'  /  S'..j,lab~=nil)
    else
      if other then spans[result][other]=content[result][other].bars or 1 end
      spans[i][j]=(content[i][j] or {}).bars or 1
      if editor and not lab then choices[i]=j end
      editor=nil
    end
  end)
  if not ok then
    if editor then editor.failed=true end
    r.ShowMessageBox(tostring(err),'Clips',0)
  end
end

local scroll=0
local function version() return r.GetProjectStateChangeCount and r.GetProjectStateChangeCount(project) end
local revision=version()
local function refresh()
  if not ordinary then return end
  local changed=#tracks~=r.CountTracks(project)
  if not changed then
    for i,t in ipairs(tracks) do
      if t~=r.GetTrack(project,i-1) then changed=true break end
    end
  end
  if not changed and (lab or revision==version()) then return end
  cells.mark=nil
  revision=version()
  stop()
  dismiss()
  local previous={}
  for i,t in ipairs(tracks) do previous[t]=choices[i] end
  local nextLab=loadLab(lengths,true)
  tracks,content,spans=nextLab.tracks,nextLab.rows,nextLab.lengths
  if changed then focusI,focusJ,scroll=1,offset+1,0 end
  for i,t in ipairs(tracks) do names[i],choices[i]=ui.name(t),previous[t] or 1 end
end
local shortcuts={[57]='item',[109]='edit',[111]='open',[108]='length',[107]='mark',[117]='copy',[106]='move',[105]='swap'}
-- Keep the arrange mouse button free. REAPER owns normal item moves.
local carryMask=8|16 -- Shift + Option/Alt
local cancelled=false
local function frame()
  local k=g.getchar()
  if k==27 and drag then tooltip('') drag=nil cancelled=true k=0 end
  if k<0 or (k==27 and not editor) or r.EnumProjects(-1,'')~=project then
    dismiss()
    stop()
    g.quit()
    return
  end
  if not editor and (r.GetPlayState()==0 or lab) then refresh() end
  for i,t in ipairs(tracks) do
    if not r.ValidatePtr2(project,t,'MediaTrack*') and not editor then stop() g.quit() return end
  end
  local state=r.GetPlayState()
  if printing and (state~=1 or k==32) then stop() k=0 state=r.GetPlayState() end
  if printing and (r.gmem_read(3)~=0 or r.time_precise()>printing) then
    local done=r.gmem_read(3)
    stop()
    local ok,err=pcall(function()
      assert(done~=0,'No signal from recorder. Check mute and FX.')
      local row=content[focusI]
      assert(not (row[focusJ] or {}).file,'Cell changed')
      editCell({wav=performance.wav()})
    end)
    if not ok then r.ShowMessageBox(tostring(err),'Clips',0) end
    state=r.GetPlayState()
  end
  if lab and log and not printing then performance.poll(log) end
  if lab and state~=1 then stop() end
  local locked=printing or not lab and state~=0
  local action=cells.input()
  local editing=ordinary and not locked
  local paging=not printing and ordinary and content[1] and content[1].folder and not editor
  ui.pending=nil
  if click then
    if action or k~=0 or not editing or not content[click.i] or content[click.i][click.col]~=click.clip then
      click=nil
    elseif r.time_precise()>=click.untilTime then
      local single=click
      click=nil
      ui.pending=function() selectCell(single.i,single.col) end
    end
  end
  if paging then
    if k==112 or k==91 then shift(-4) elseif k==110 or k==93 then shift(4) end
  end
  if editing and not editor then
    if k==9 and #tracks>0 then
      focusJ=offset+focusJ%4+1
      if focusJ==offset+1 then focusI=focusI%#tracks+1 end
    end
    action=shortcuts[k] or action
  end
  local editI,editJ
  if shortcuts[k] then editI,editJ=focusI,focusJ end
  local q=lab and r.TimeMap2_timeToQN(0,r.GetPlayPosition()) or 0
  local bar=math.floor(q/4)
  ui.theme()
  ui.box(0,0,g.w,g.h,1)
  local down=g.mouse_cap&1~=0
  ui.clicked,ui.down=down and not ui.down,down
  local previous=ui.clicked and click
  if ui.clicked then click=nil end
  local incoming,release
  local mx,my=g.mouse_x,g.mouse_y
  local chord=g.mouse_cap&carryMask==carryMask
  if g.mouse_cap&carryMask==0 then cancelled=false end
  if chord and (down or action or locked or editor or lab) then cancelled=true end
  if chord and not cancelled and not drag and not click and k==0 and not action and
     paging and editing and not lab and g.mouse_cap&127==carryMask then
    local x,y=r.GetMousePosition()
    local _,area=r.GetThingFromPoint(x,y)
    if area and area:match('^arrange') then
      local item=r.GetItemFromPoint(x,y,false)
      local take=item and r.GetActiveTake(item)
      if take then drag={item=item,take=take,version=version()} end
    end
  end
  if drag then
    local d=drag
    if k~=0 or action or lab or not editing or editor then
      drag=nil
    elseif d.item then
      if d.take then
        ui.clicked=false
        mx,my=g.screentoclient(r.GetMousePosition())
        release=g.mouse_cap&carryMask==0
        if g.mouse_cap&127&~carryMask~=0 or version()~=d.version or not r.ValidatePtr2(project,d.item,'MediaItem*')
           or r.GetActiveTake(d.item)~=d.take then drag=nil end
      else
        release=not down
        if r.GetSelectedMediaItem(project,0)~=d.item then drag=nil end
      end
      if drag then
        incoming=d.item
        if release then drag=nil end
      end
    elseif content[d.i]~=d.row then
      drag=nil
    else
      d.moved=d.moved or math.abs(mx-d.x)+math.abs(my-d.y)>=5
      if not down then
        drag=nil
        if d.moved then
          ui.pending=function() performance.drop(ui,content,d.row,d.col,bank) end
        else ui.pending=d.tap end
      elseif d.moved and r.TrackCtl_SetToolTip then
        local t,pos=performance.target()
        local to=t and ('%s · %.2fs'):format(ui.name(t),pos) or 'Arrange'
        tooltip(('S%d %s  →  %s'):format(d.col,d.row[d.col].kind:upper(),to))
      end
    end
    if not drag then tooltip('') cancelled=chord end
  end
  local destination
  ui.focusCount=0
  if editor then
    local result=editor:frame(ui,k,editing)
    if result=='cancel' then dismiss()
    elseif result then editCell(result) end
    revision=version()
    g.update()
    r.defer(frame)
    return
  end
  local narrow=g.w<300
  local pad=narrow and 6 or 12
  local w=g.w-2*pad
  local function toggle()
    if lab then stop() else start() end
  end
  if k==32 and not locked then ui.pending=toggle end
  if editing and not lab and paging and k==121 then
    ui.pending=function()
      local row=content[focusI]
      local target=row[focusJ] or {}
      assert(not row.bypass and not target.file and not target.kind,'Focus an empty cell with Tab')
      assert((row[choices[focusI]] or {}).kind,'Launch a source on this track, then stop')
      start(focusI)
    end
  elseif paging and editing and not lab and k==56 then
    ui.pending=function()
      performance.drop(ui,content,content[focusI],focusJ,bank,tracks[focusI],r.GetCursorPosition())
    end
  elseif editing and not lab and k==104 then
    ui.pending=function()
      dofile(dir..'project.lua')(project,tracks)
      performance.append(ui,log)
      log=nil
    end
  end
  if #tracks==0 then
    ui.text(0,4,g.w,'Add a track',5,13,true)
  elseif w<32 or g.h<240 or (w<128 and g.h<620) then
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
    local side=r.DockGetPosition((dock>>8)&255)
    local aligned=not mini and dock&1==1 and (side==1 or side==3)
    if aligned then
      local first=tracks[1]
      local screen=r.GetMediaTrackInfo_Value(first,'I_TCPSCREENY')
      local _,sy=g.clienttoscreen(0,0)
      local _,below=g.clienttoscreen(0,1)
      local offset=(screen-sy)*(below<sy and -1 or 1)-r.GetMediaTrackInfo_Value(first,'I_TCPY')
      if offset>=36 and offset<g.h then header=math.floor(offset) end
    end
    local rowHeight=math.min(mini and 208 or 136,(g.h-header)//3)
    if not aligned and (g.mouse_wheel or 0)~=0 then
      scroll=math.max(0,math.min(#tracks-3,scroll+(g.mouse_wheel>0 and -1 or 1)))
    end
    g.mouse_wheel=0
    for i,track in ipairs(tracks) do
      local y=header+r.GetMediaTrackInfo_Value(track,'I_TCPY')
      local height=r.GetMediaTrackInfo_Value(track,'I_TCPH')
      if not aligned then
        height=rowHeight
        y=header+(i-1-scroll)*height
      end
      local top=math.max(header,y)
      local edge=math.min(g.h,y+height)
      rows[i]={top,edge-top}
      bottom=math.max(bottom,edge)
    end
    if paging and w>=168 then
      local start=pad+(w>=248 and 60 or 0)
      local span=math.min(144,w-68-(start-pad))
      if start>pad then ui.text(pad,4,56,locked and 'Busy' or 'Clips',4,17) end
      ui.button(start,4,24,'‹',offset>0 and function() shift(-4) end,nil,28)
      ui.text(start+24,4,span-48,(offset+1)..'–'..(offset+4),4,13,true)
      ui.button(start+span-24,4,24,'›',offset+4<bank.maxCols and function() shift(4) end,nil,28)
    elseif not printing and w>=132 then ui.text(pad,4,w-64,locked and 'Busy' or 'Clips',4,17) end
    if printing then ui.text(pad,4,w,'Printing 1 bar · Space cancels',7,14,true)
    elseif not locked then ui.button(g.w-pad-math.min(w,64),4,math.min(w,64),lab and 'Stop' or 'Play',toggle,lab and 7 or 6,28) end
    local selected=editing and not lab and r.CountSelectedMediaItems and r.CountSelectedMediaItems(project)==1
    if not printing and ordinary and content[focusI].folder and header>=96 and not mini then
      local hint=editing and (narrow and 'Tab · M Edit · O Load · L Bars' or 'P/N page · Tab select · M Edit · O load · L bars') or 'Stop to edit'
      if incoming then
        hint='Copy item → empty cell'
      elseif selected then
        hint='Copy selected item · 9 or click'
        if ui.clicked and g.mouse_y>=header-67 and g.mouse_y<header-37 then
          drag={item=r.GetSelectedMediaItem(project,0)}
        end
      elseif drag and drag.moved then hint='Drop on an arrange track'
      elseif editing and lab then hint='M Edit · Changes on next Play'
      elseif editing and log then hint='H arrange · Y print bar · K mark' end
      if not selected and editing and cells.mark then hint=('T%d S%d · U copy · J move · I swap'):format(cells.mark.i,cells.mark.j) end
      ui.text(pad,header-67,w,hint,selected and 6 or 5,13,true)
    end
    for j=1,5 do
      local col=column(j)
      local function launch() selectCell(nil,col) end
      if k==('zxcvb'):byte(j) and not locked then ui.pending=launch end
      if header>=76 and not mini then
        local label=col==0 and 'Rest' or 'S'..col
        if width>=56 and col<100 then label=('ZXCVB'):sub(j,j)..'  '..label end
        ui.button(pad+(j-1)*width,header-32,width-4,label,not locked and launch,nil,28)
      end
    end
    for i=1,#tracks do
      local line=keys[i] or '1234-'
      local base=bases[i]
      local y,rh=table.unpack(rows[i])
      local hot=keys[i] and k>0 and k<128 and line:find(string.char(k):lower(),1,true)
      if hot and not locked and not (content[i] and content[i].bypass) then ui.pending=function() selectCell(i,column(hot)) end end
      if rh>=(mini and 65 or 16) then
        local inset=rh>=60 and 25 or 2
        local height=(rh-inset)//(mini and 5 or 1)
        local addr=(base or 0)+32+4*(bar%4)
        local active=lab and base and r.gmem_read(addr+2)==bar and r.gmem_read(addr+1)
        local phase=lab and base and r.gmem_read(base+24+bar%4) or 0
        local length=active and lab.lengths[i][active] or 1
        local target=choices[i]
        if inset==25 then
          if ordinary then names[i]=ui.name(tracks[i]) end
          ui.text(pad,y-3,mini and w or w-48,names[i],4,15,mini)
          local status=content[i] and (content[i].bypass or lab and content[i].arrangement and not base) and 'Thru' or active==0 and 'Rest' or active and ('%d/%d'):format(phase+1,length) or ''
          local muted=r.GetMediaTrackInfo_Value(tracks[i],'B_MUTE')==1
          if not mini then ui.text(g.w-pad-45,y-3,45,muted and 'Mute' or status,muted and 7 or 5,13,true) end
        end
        for j=1,5 do
          local col=column(j)
          local x=pad+(j-1)%cols*width
          local top=y+inset+(j-1)//cols*height
          local row=content[i]
          local clip=row and col>0 and (row[col] or {})
          local fileCell=clip and row.folder and not row.bypass
          local empty=clip and row.folder and not clip.kind
          local hover=mx>=x and mx<x+width-4 and my>=top and my<top+height-5
          local copyable=fileCell and empty and not clip.file and (selected or incoming)
          local accepts=incoming and hover and copyable
          if accepts then
            destination=names[i]..' · S'..col
            if release then editI,editJ,action=i,col,'item' end
          end
          if hover and j<5 and action and not editI then editI,editJ=i,col end
          local on=active==col
          local queued=target==col and not on
          local label=line:sub(j,j):upper()
          if not keys[i] then label=j==5 and '–' or 'S'..col end
          local split=height>=49 and width>=44
          local detail
          if split or width>=68 then
            detail=j==5 and 'Rest' or (spans[i][col] or 1)..'b'
            if not ordinary and names[i]=='Bells' and j<5 then detail=bells[j] end
            if not split then label=label..' '..detail end
          end
          local function tap()
            if editing and not lab and clip and clip.trim then
              if previous and previous.clip==clip and previous.i==i and previous.col==col then
                focusI,focusJ=i,col
                editCell('edit')
                revision=version()
              else
                click={i=i,col=col,clip=clip,untilTime=r.time_precise()+.3}
              end
            else selectCell(i,col) end
          end
          local function play()
            if fileCell and editing and g.mouse_cap&8~=0 then
              editI,editJ,action=i,col,'edit'
            elseif copyable then
              editI,editJ,action=i,col,'item'
            elseif empty and editing then
              editI,editJ,action=i,col,'open'
            elseif fileCell and clip.kind and editing and not lab then
              drag={x=g.mouse_x,y=g.mouse_y,i=i,row=row,col=col,tap=tap}
            else tap() end
          end
          local accent=on and 6 or queued and (lab and 8 or 5)
          if empty or (row and row.bypass) then accent=nil end
          if fileCell and editing and (not incoming and focusI==i and focusJ==col or accepts or
              drag and drag.i==i and drag.col==col) then
            ui.box(x-1,top-1,width-2,height-3,6)
          end
          local prompt=empty and (clip.missing and '?' or copyable and (width>=46 and 'Copy' or '↓') or '+')
          ui.button(x,top,width-4,split and '' or prompt or label,not locked and not (row and row.bypass) and play,accent,height-5)
          if split then
            local ink=(accent or (hover and not locked)) and 1
            local middle=top+(height-5)//2
            if empty then
              ui.text(x,middle-15,width-4,prompt,ink or (copyable and 6 or 5),copyable and 12 or 17,true)
            elseif clip and (clip.peaks or #clip>0) then
              ui.text(x,top-4,width-4,label..'  '..detail,ink or 4,11,true)
              cells.draw(ui,clip,x+5,top+22,width-14,height-37,ink or (clip.peaks and 6 or 8),spans[i][col] or 1)
            else
              ui.text(x,middle-24,width-4,label,ink or 5,12,true)
              ui.text(x,middle-7,width-4,detail,ink or 4,width<52 and 11 or 14,true)
            end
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
  if incoming and not release then
    local take=r.GetActiveTake(incoming)
    local kind=take and (r.TakeIsMIDI(take) and 'MIDI' or 'Audio') or 'Item'
    tooltip(kind..' → '..(destination or '+'))
  end
  if ui.pending and not action then
    local ok,err=pcall(ui.pending)
    if not ok then
      if not ordinary then error(err) end
      stop()
      r.ShowMessageBox(tostring(err),'Clips',0)
    end
  end
  if action then
    if editing and editI and content[editI] and content[editI].folder then
      focusI,focusJ=editI,editJ
      editCell(action,incoming)
      revision=version()
    elseif action~='menu' then
      r.ShowMessageBox('Stop playback and choose a cell in a saved project.','Clips',0)
    end
  end
  g.update()
  r.defer(frame)
end
local dock=1|(1<<8)
for i=0,15 do
  local side=r.DockGetPosition(i)
  if side==3 then dock=1|(i<<8) break end
  if side==1 then dock=1|(i<<8) end
end
g.init('Clips',350,490,dock)
if ordinary then lab=nil else start() end
r.defer(frame)
