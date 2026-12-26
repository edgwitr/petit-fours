-- The dock owns the controls, not the transport while idle.
local r,g=reaper,gfx
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'waffle/'
local ui=dofile(dir..'init.lua')
local loadLab=assert(loadfile(dir..'lab.lua'))
local opts=(...) or {}
local launch=dofile(dir..'launcher.lua')
local lookup,labelKey=dofile(dir..'clip_keys.lua')(opts)
local preview=loadLab(nil,nil,opts.source)
local lab
local cells=dofile(dir..'cells.lua')
local content,bank=preview.rows,preview.bank
local performance=assert(loadfile(dir..'performance.lua'))(bank)
local editor,log,printing,click,drag,printSignature,printLength
-- Keep temporary players out of the cell assignment undo point.
local undo,redo,deferred
local function stage(changes)
  local inverse={}
  local nextRows=table.move(content,1,#content,1,{})
  for i,row in pairs(changes) do inverse[i],nextRows[i]=content[i],row end
  deferred=not lab.stage(nextRows)
  content=nextRows
  if not deferred then lab.publish() end
  return inverse
end
local live={}
function live.stage(changes)
  undo[#undo+1]=stage(changes)
  redo={}
end
local function rewind(from,to)
  if #from==0 then return end
  to[#to+1]=stage(from[#from])
  table.remove(from)
end
local native=dofile(dir..'native.lua')
local focusI,focusJ=1,1
local modal,perform=opts.modal,false
local project,tracks=preview.project,preview.tracks
local names,choices=opts.names or {},opts.choices or {}
local ordinary=not opts.source
for i,t in ipairs(tracks) do names[i],choices[i]=names[i] or ui.name(t),choices[i] or 1 end
preview=nil
local find=modal and dofile(dir..'find.lua')
local reveal=false
if modal and ordinary and r.CountSelectedTracks(project)==1 then
  local selected=r.GetSelectedTrack(project,0)
  for i,t in ipairs(tracks) do
    if t==selected then focusI,reveal=i,true break end
  end
end
local offset=0
local function shift(delta)
  local nextOffset=math.max(0,math.min(bank.maxCols-4,offset+delta))
  focusJ=focusJ+nextOffset-offset
  offset=nextOffset
end
local function column(j) return j==5 and 0 or offset+j end
local bases={}
local function start(printRow)
  lab=launch.start(tracks,choices,printRow,opts.source)
  bases=lab.bases
  if printRow then printSignature,printLength=dofile(dir..'meter.lua').signature(r.GetCursorPosition()) end
  if printRow then printing=r.time_precise()+5+lab.printSeconds end
  content=lab.rows
  if ordinary and not printRow then
    undo,redo={},{}
    log=performance.begin(lab)
  end
end
local function stop()
  local session=lab
  lab=nil
  if session then session.stop() end
  if log then for _,line in ipairs(log) do line.versions=nil end end
  deferred,printing,click=false,nil,nil
  if session and undo and #undo>0 and r.ValidatePtr(project,'ReaProject*') then
    local ok,err=pcall(function()
      local changes={}
      for i,row in ipairs(session.rows) do
        assert(r.ValidatePtr2(project,row.track,'MediaTrack*'),'Track removed')
        local _,current=r.GetSetMediaTrackInfo_String(row.track,bank.key,'',false)
        assert(current==row.assignment,'Cell assignments changed outside Waffle')
        if row~=content[i] then changes[i]=content[i] end
      end
      if next(changes) then cells.commit(ui,bank,session.rows,changes,nil,project) end
    end)
    if not ok then
      content=session.rows
      r.ShowMessageBox('Live edits not saved: '..tostring(err),'Waffle',0)
    end
  end
  undo,redo=nil,nil
end
-- Only an empty, fully collapsed folder can lend its cells to its children.
local function sceneRow(i)
  local t=ordinary and tracks[i]
  if not t or r.GetMediaTrackInfo_Value(t,'I_FOLDERCOMPACT')~=2
    or r.GetMediaTrackInfo_Value(t,'I_FOLDERDEPTH')~=1 or r.CountTrackMediaItems(t)>0 then return false end
  for _,c in ipairs(content[i]) do
    if c.file or c.kind or #c>0 then return false end
  end
  return true
end
local function selectCell(i,col,group)
  if i and (not tracks[i] or not group and content[i] and content[i].bypass) then return end
  if not lab and col<0 then return end
  if not launch.select(choices,#tracks,i,col,group,not lab and col~=0) then return end
  if lab then lab.publish(not i)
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
local poll,close=launch.listen(project)
r.atexit(function() close() if drag then tooltip('') end dismiss() stop() end)
-- The audio thread may already be preparing the next measure.
local function playingSlot(base,bar)
  if not base then return end
  local slot=(r.gmem_read(base+2)-1)%4
  if r.gmem_read(base+34+4*slot)==bar then return slot end
  slot=(slot-1)%4
  if r.gmem_read(base+34+4*slot)==bar then return slot end
end
local function editCell(action)
  local i,j=focusI,focusJ
  local ok,err=pcall(function()
    if action=='reopen' then return editor:show() end
    local applying=action=='apply'
    if applying then
      assert(r.ValidatePtr2(project,tracks[i],'MediaTrack*'),'Track removed')
      action=editor:read(bank.maxBars)
      if not action then return dismiss() end
    end
    local result=cells.edit(lab and live or ui,bank,content,i,j,action,applying and editor)
    if result=='arrange' then return selectCell(i,-1) end
    if result=='undo' then return rewind(undo,redo) end
    if result=='redo' then return rewind(redo,undo) end
    if result=='truffle' or result=='rice-pudding' then
      assert(not lab and r.GetPlayState()==0,'Stop playback before creating an instrument')
      local media=dofile(dir..'../media.lua')
      return media.fromClip(content[i][j],result)
    end
    if result=='item' then
      assert(not lab and r.CountSelectedMediaItems(project)==1,'Stop and select one item')
      local draft=performance.item(r.GetSelectedMediaItem(project,0))
      cells.edit(ui,bank,content,i,j,draft)
    end
    if result=='overdub' or type(result)=='number' then
      local clip=result=='overdub' and content[i][j]
      local bars=clip and clip.bars or result
      local phase=0
      if clip and lab then
        local base=bases[i]
        local slot=playingSlot(base,math.floor(lab.position()/4))
        assert(not deferred and slot and choices[i]==j and r.gmem_read(base+33+4*slot)==j
          and r.gmem_read(base+56+slot)==(lab.dirs[i] or 0),
          'Launch this MIDI cell and wait for playback before overdubbing')
        phase=(r.gmem_read(base+24+slot)+lab.position()%4/4*r.gmem_read(base+28+slot))%bars
      end
      local position=lab and #lab.lanes>0 and lab.position
      editor=dofile(dir..'record.lua')(project,tracks[i],names[i]..'  /  S'..j,bars,lab~=nil,phase,clip,position)
    elseif result=='midi' then
      editor=native.open(project,tracks[i],content[i][j] or {},names[i]..'  /  S'..j,lab~=nil)
    else
      if editor and not lab then choices[i]=j end
      editor=nil
    end
  end)
  if not ok then
    if editor then editor.failed=true end
    r.ShowMessageBox(tostring(err),'Waffle',0)
  end
  return ok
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
  if not changed and revision==version() then return end
  if not changed and lab and lab.intact() then revision=version() return end
  revision=version()
  stop()
  dismiss()
  local previous={}
  for i,t in ipairs(tracks) do previous[t]=choices[i] end
  local nextLab=loadLab()
  if nextLab.rows[1] and content[1] and nextLab.rows[1].folder~=content[1].folder then cells.copy=nil end
  tracks,content=nextLab.tracks,nextLab.rows
  if changed then focusI,focusJ,scroll=1,offset+1,0 end
  for i,t in ipairs(tracks) do names[i],choices[i]=ui.name(t),previous[t] or 1 end
end
local shortcuts={[57]='item',[109]='edit',[111]='open',[108]='length'}
local function frame()
  local k=g.getchar()
  -- Only handle unmodified keys and Shift inside the focused window.
  if modal and k>0 and (g.getchar(65537)&2==0 or g.mouse_cap&52~=0) then k=0 end
  if find and find.query and k==27 then find.query=nil k=0 end
  if k==27 and drag then tooltip('') drag=nil k=0 end
  if modal and perform and not editor and k==27 then perform=false k=0 end
  if k<0 or (k==27 and not editor) or r.EnumProjects(-1,'')~=project then
    dismiss()
    stop()
    g.quit()
    return
  end
  if editor and editor.live and k==32 then dismiss() stop() k=0 end
  if not editor and (r.GetPlayState()<=1 or lab) then refresh() end
  for i,t in ipairs(tracks) do
    if (not editor or editor.recording) and not r.ValidatePtr2(project,t,'MediaTrack*') then
      dismiss() stop() g.quit() return
    end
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
      editCell({wav=performance.wav(),signature=printSignature,bars=printLength})
    end)
    if not ok then r.ShowMessageBox(tostring(err),'Waffle',0) end
    state=r.GetPlayState()
  end
  if lab and (log or printing) then
    if log then performance.poll(log) end
    if lab.pump and state==1 then
      local ok,err=pcall(lab.pump)
      if not ok then stop() r.ShowMessageBox(tostring(err),'Waffle',0) end
    end
  end
  if lab and state~=1 then stop() end
  local locked=printing or state~=0 and (state~=1 or not ordinary and not lab)
  local ok,err=pcall(poll,selectCell,stop,locked or editor)
  if not ok then stop() r.ShowMessageBox(tostring(err),'Waffle',0) end
  if editor and editor.live and not lab then dismiss() end
  local action=cells.input()
  local editing=ordinary and not locked and (state==0 or lab~=nil)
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
  local moved=reveal
  reveal=false
  local hot=lookup(k)
  if modal and not editor and not printing then
    if perform then
      -- Performance keys must never fall through to destructive editing commands.
      if k~=32 and k~=91 and k~=93 then k=0 end
    else
      hot=nil
      if find.query or k==47 or k==110 or k==78 then
        local row=find.input(k,tracks,focusI,g.mouse_cap&8~=0)
        if row then focusI,moved=row,true end
        k=0
      elseif k==105 then perform=true k=0
      elseif k==72 then k=104
      elseif k==76 then k=108
      elseif k==104 or k==106 or k==107 or k==108 then
        local dx=k==104 and -1 or k==108 and 1 or 0
        local dy=k==107 and -1 or k==106 and 1 or 0
        focusI=math.max(1,math.min(#tracks,focusI+dy))
        focusJ=math.max(1,math.min(paging and bank.maxCols or 4,focusJ+dx))
        offset=(focusJ-1)//4*4
        moved=true
        k=0
      elseif k==13 and not locked and tracks[focusI] then
        local clip=content[focusI] and content[focusI][focusJ]
        if sceneRow(focusI) then
          ui.pending=function() selectCell(focusI,focusJ,true) end
        elseif not ordinary or clip and (clip.kind or #clip>0) then
          ui.pending=function() selectCell(focusI,focusJ) end
        end
      end
    end
  end
  if paging then
    if k==112 or k==91 then shift(-4) elseif k==110 or k==93 then shift(4) end
  end
  if editing and not editor then
    if k==9 and #tracks>0 then
      moved=modal
      focusJ=offset+focusJ%4+1
      if focusJ==offset+1 then focusI=focusI%#tracks+1 end
    end
    action=shortcuts[k] or action
  end
  local editI,editJ,drop
  if shortcuts[k] then editI,editJ=focusI,focusJ end
  local q=lab and lab.position() or 0
  local bar=math.floor(q/4)
  ui.theme()
  ui.box(0,0,g.w,g.h,1)
  local down=g.mouse_cap&1~=0
  ui.clicked,ui.down=down and not ui.down,down
  if find and (ui.clicked or action) then find.query=nil end
  local previous=ui.clicked and click
  if ui.clicked then click=nil end
  local mx,my=g.mouse_x,g.mouse_y
  if drag then
    local d=drag
    if k~=0 or action or not editing or editor or content[d.i]~=d.row then
      drag=nil
    else
      d.moved=d.moved or math.abs(mx-d.x)+math.abs(my-d.y)>=5
      if not down then
        drag=nil
        if d.moved then
          if mx>=0 and mx<g.w and my>=0 and my<g.h then drop=d
          elseif not lab then ui.pending=function() performance.drop(ui,d.row,d.col) end end
        else ui.pending=d.tap end
      elseif d.moved and r.TrackCtl_SetToolTip then
        local t,pos
        if not lab then t,pos=performance.target() end
        local to=t and ('%s · %.2fs'):format(ui.name(t),pos) or 'Move / swap'
        tooltip(('S%d %s  →  %s'):format(d.col,d.row[d.col].kind:upper(),to))
      end
    end
    if not drag then tooltip('') end
  end
  if editor then
    local result=editor:frame(ui,k,editing)
    if type(result)=='table' then
      local source=editor.overdub
      dismiss()
      local row=content[focusI]
      local _,current=r.GetSetMediaTrackInfo_String(tracks[focusI],bank.key,'',false)
      local original=lab and lab.rows[focusI] or row
      local valid=lab and lab.intact() and r.GetTrack(project,focusI-1)==tracks[focusI]
        or not lab and version()==revision and r.GetPlayState()==0
      if valid and current==original.assignment then
        if source then result=bank.overdub(source,result) end
        if editCell(result) and not lab then choices[focusI]=focusJ end
      else r.ShowMessageBox('Project changed. Recording cancelled.','Waffle',0) end
    elseif result=='cancel' then dismiss()
    elseif result then editCell(result) end
    if not editor then revision=nil elseif not editor.recording then revision=version() end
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
      performance.drop(ui,content[focusI],focusJ,tracks[focusI],r.GetCursorPosition())
    end
  elseif editing and not lab and k==104 then
    ui.pending=function()
      performance.append(ui,log)
      log=nil
    end
  end
  if hot and not locked then
    if modal and hot[2]<5 and (not hot[1] or tracks[hot[1]]) then
      focusI,focusJ=hot[1] or focusI,column(hot[2])
    end
    ui.pending=function() selectCell(hot[1],column(hot[2]),hot[1] and sceneRow(hot[1])) end
  end
  if #tracks==0 then
    ui.text(0,4,g.w,'Add a track',5,13,true)
  elseif w<32 or g.h<240 or (w<128 and g.h<620) then
    ui.text(0,4,g.w,'Waffle   /   widen',5,13,true)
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
    if moved and modal and aligned and tracks[focusI] then
      local y=r.GetMediaTrackInfo_Value(tracks[focusI],'I_TCPY')
      local h=r.GetMediaTrackInfo_Value(tracks[focusI],'I_TCPH')
      local overflow=y+math.min(h,g.h-header)-(g.h-header)
      if y<0 then r.CSurf_OnScroll(0,math.floor(y/8))
      elseif overflow>0 then r.CSurf_OnScroll(0,math.ceil(overflow/8)) end
    elseif moved and not aligned then
      local visible=math.max(1,(g.h-header)//rowHeight)
      scroll=math.max(focusI-visible,math.min(scroll,focusI-1))
    end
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
    if deferred then
      ui.text(pad,4,w-68,'Edits on next Play',8,13)
    elseif lab and lab.stretch and lab.stretch.warning then
      ui.text(pad,4,w-68,lab.stretch.warning,8,13)
    elseif modal and not printing then
      local mode=perform and 'LIVE' or 'MOVE'
      local status=mode..'  '..focusI..' / '..focusJ
      if w>=260 then status=status..(perform and '   Esc → Move' or '   i → Live') end
      local room=w-(w>=132 and 68 or 0)
      if paging and room>=216 then
        ui.button(pad+room-54,4,24,'‹',offset>0 and function() shift(-4) end,nil,28)
        ui.button(pad+room-27,4,24,'›',offset+4<bank.maxCols and function() shift(4) end,nil,28)
        room=room-56
      end
      if find.query then status=find.status()
      elseif not perform and room>=242 then status=status..'   / Find' end
      ui.text(pad,4,room,status,perform and 8 or 6,13)
    elseif paging and w>=168 then
      local start=pad+(w>=248 and 60 or 0)
      local span=math.min(144,w-68-(start-pad))
      if start>pad then ui.text(pad,4,56,locked and 'Busy' or 'Waffle',4,17) end
      ui.button(start,4,24,'‹',offset>0 and function() shift(-4) end,nil,28)
      ui.text(start+24,4,span-48,(offset+1)..'–'..(offset+4),4,13,true)
      ui.button(start+span-24,4,24,'›',offset+4<bank.maxCols and function() shift(4) end,nil,28)
    elseif not printing and w>=132 then ui.text(pad,4,w-64,locked and 'Busy' or 'Waffle',4,17) end
    if printing then ui.text(pad,4,w,'Printing 1 bar · Space cancels',7,14,true)
    elseif not locked and (not modal or w>=132) then
      local label=lab and (lab.joined and 'Leave' or 'Stop') or state==1 and 'Join' or 'Play'
      ui.button(g.w-pad-math.min(w,64),4,math.min(w,64),label,toggle,lab and 7 or 6,28)
    end
    local selected=editing and not lab and r.CountSelectedMediaItems and r.CountSelectedMediaItems(project)==1
    if not printing and ordinary and content[focusI].folder and header>=96 and not mini then
      local hint=editing and (narrow and 'Tab · M Edit · O Load · L Loop' or 'P/N page · Tab select · M Edit · O load · L loop') or 'Stop to edit'
      if drag and drag.moved then hint=lab and 'Move · Swap' or 'Move · Swap · Copy to arrange'
      elseif selected then hint='Copy selected item · 9 or click'
      elseif editing and lab then hint=deferred and 'Edits on next Play' or 'M Edit · Next bar'
      elseif editing and log then hint='H arrange · Y print bar' end
      if modal and editing and not drag then
        hint=perform and '[ ] Page · Esc Move' or 'hjkl Move · / Find · Enter Launch'
      end
      ui.text(pad,header-67,w,hint,selected and 6 or 5,13,true)
    end
    for j=1,5 do
      local col=column(j)
      local function launch() selectCell(nil,col) end
      if header>=76 and not mini then
        local label=col==0 and (width<42 and '–' or 'Rest') or 'S'..col
        local key=(not modal or perform) and labelKey(nil,j)
        if key and width>=56 and col<100 then label=key..'  '..label end
        ui.button(pad+(j-1)*width,header-32,width-4,label,not locked and launch,nil,28)
      end
    end
    for i=1,#tracks do
      local base=bases[i]
      local y,rh=table.unpack(rows[i])
      if rh>=(mini and 65 or 16) then
        local inset=rh>=60 and 25 or 2
        local height=(rh-inset)//(mini and 5 or 1)
        local slot=lab and playingSlot(base,bar)
        local active=slot and r.gmem_read(base+33+4*slot)
        local phase=slot and r.gmem_read(base+24+slot) or 0
        local played=active and (lab.versions[r.gmem_read(base+56+slot)] or lab.rows[i])
        local length=played and played[active] and played[active].bars or 1
        local unit=slot and r.gmem_read(base+28+slot) or 1
        local progress=(phase+q%4/4*unit)%length
        local group=sceneRow(i)
        local target=choices[i]
        if group then
          target=nil
          for child=i+1,launch.folderEnd(project,i) do
            if not content[child].bypass then
              if target and target~=choices[child] then target=nil break end
              target=choices[child]
            end
          end
        end
        if inset==25 then
          if ordinary then names[i]=ui.name(tracks[i]) end
          ui.text(pad,y-3,mini and w or w-48,names[i],4,15,mini)
          local status=content[i] and (content[i].bypass or lab and not base) and 'Thru' or active==0 and 'Rest' or active and (played[active] and played[active].signature or ('%g/%g'):format(phase+1,length)) or ''
          if active==-1 then status='Thru'
          elseif lab and base and target==-1 then status='→Thru' end
          if group then status='Group' end
          local muted=r.GetMediaTrackInfo_Value(tracks[i],'B_MUTE')==1
          if not mini then ui.text(g.w-pad-45,y-3,45,muted and 'Mute' or status,muted and 7 or 5,13,true) end
        end
        for j=1,5 do
          local col=column(j)
          local x=pad+(j-1)%cols*width
          local top=y+inset+(j-1)//cols*height
          if group then
            local title=col==0 and (width<42 and '–' or 'Rest') or 'S'..col
            local function playGroup() selectCell(i,col,true) end
            ui.button(x,top,width-4,title,not locked and playGroup,target==col and 5,height-5)
            if modal and focusI==i and focusJ==col then ui.box(x,top,width-4,2,8) end
            goto nextCell
          end
          local row=content[i]
          local clip=row and col>0 and (row[col] or {})
          local bars=clip and clip.bars or 1
          local fileCell=clip and row.folder and not row.bypass
          local empty=clip and row.folder and not clip.kind
          local hover=mx>=x and mx<x+width-4 and my>=top and my<top+height-5
          local copyable=selected and fileCell and empty and not clip.file
          if hover and drop and fileCell and drop.row[drop.col].file then
            editI,editJ,action=i,col,drop
          end
          if hover and j<5 and action and not editI then editI,editJ=i,col end
          local on=active==col
          local queued=target==col and not on
          local label=(not modal or perform) and labelKey(i,j) or (j==5 and '–' or 'S'..col)
          local split=height>=49 and width>=44
          local detail
          if split or width>=68 then
            detail=j==5 and 'Rest' or clip and clip.signature or bars..'b'
            if opts.details and opts.details[i] then detail=opts.details[i][j] or detail end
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
            if modal and j<5 then focusI,focusJ=i,col end
            if copyable then
              editI,editJ,action=i,col,'item'
            elseif empty then
              if not editing then return end
              editI,editJ,action=i,col,'open'
            elseif fileCell and clip.kind and editing then
              drag={x=g.mouse_x,y=g.mouse_y,i=i,row=row,col=col,tap=tap}
            else tap() end
          end
          local accent=on and 6 or queued and (lab and 8 or 5)
          if empty or (row and row.bypass) then accent=nil end
          if (modal and focusI==i and focusJ==col) or fileCell and editing and (focusI==i and focusJ==col or
              drag and drag.i==i and drag.col==col) then
            ui.box(x-1,top-1,width-2,height-3,modal and 8 or 6)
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
              cells.draw(ui,clip,x+5,top+22,width-14,height-37,ink or (clip.peaks and 6 or 8),bars)
            else
              ui.text(x,middle-24,width-4,label,ink or 5,12,true)
              ui.text(x,middle-7,width-4,detail,ink or 4,width<52 and 11 or 14,true)
            end
          end
          if on and col>0 then
            ui.box(x+3,top+height-10,math.floor((width-10)*progress/length),3,1)
          end
          ::nextCell::
        end
      end
    end
    if bottom+30<=g.h and not mini then
      local hint=narrow and 'Space   /   Esc' or 'Space  Play / Stop     Esc  Close'
      if modal then
        hint=perform and 'Space Stop / Play · Esc Move' or 'hjkl Move · / Find · Enter Launch · Esc Close'
        if narrow then hint=perform and 'Esc Move' or 'hjkl · / Find · Enter' end
      end
      ui.text(pad,bottom,w,hint,5,13,true)
    end
  end
  if ui.pending and not action then
    local ok,err=pcall(ui.pending)
    if not ok then
      if not ordinary then error(err) end
      stop()
      r.ShowMessageBox(tostring(err),'Waffle',0)
    end
  end
  if action then
    if editing and editI and content[editI] and content[editI].folder and not sceneRow(editI) then
      focusI,focusJ=editI,editJ
      editCell(action)
      revision=version()
    elseif action~='menu' then
      r.ShowMessageBox('Stop playback and choose a cell in a saved project.','Waffle',0)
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
g.init('Waffle',350,490,opts.dock==false and 0 or dock)
if opts.autoplay then start() end
r.defer(frame)
