local r,g=reaper,gfx
local meter=dofile(debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'meter.lua')
local C={}
function C.draw(ui,clip,x,y,w,h,ink,bars)
  if clip.peaks then
    local peak=.001
    for _,v in pairs(clip.peaks) do peak=math.max(peak,v) end
    for i=0,w-1,2 do
      local v=0
      for k=1+i*64//w,math.min(64,math.ceil((i+2)*64/w)) do
        v=math.max(v,clip.peaks[k] or 0)
      end
      local size=math.max(1,math.floor(h*v/peak))
      ui.box(x+i,y+(h-size)//2,1,size,ink)
    end
  else
    -- Clips are replaced on edit. Coalesce notes that start on the same pixel.
    local view=clip.view
    if not view or view.w~=w or view.h~=h or view.bars~=bars then
      view={w=w,h=h,bars=bars,lines={}}
      clip.view=view
      local lo,hi=127,0
      for _,n in ipairs(clip) do lo,hi=math.min(lo,n[4]),math.max(hi,n[4]) end
      for _,n in ipairs(clip) do
        local a=math.floor(w*n[1]/(4*bars))
        if a<w then
          local b=math.ceil(w*n[2]/(4*bars))
          local dy=hi==lo and h//2 or math.floor((h-2)*(hi-n[4])/(hi-lo))
          local pixel=dy*w+a
          view.lines[pixel]=math.min(w-a,math.max(view.lines[pixel] or 2,b-a))
        end
      end
    end
    for pixel,len in pairs(view.lines) do ui.box(x+pixel%w,y+pixel//w,len,2,ink) end
  end
end

function C.input()
  local right=g.mouse_cap&2~=0
  local click=right and not C.right
  C.right=right
  if g.getdropfile then
    local ok,path=g.getdropfile(0)
    if ok and ok~=0 and path and path~='' then
      local more,other=g.getdropfile(1)
      g.getdropfile(-1)
      if more and more~=0 and other and other~='' then
        r.ShowMessageBox('Drop one file per cell.','Waffle',0)
      else return path end
    end
  end
  return click and 'menu' or nil
end

function C.commit(ui,bank,rows,changes,editor,project)
  if ui.stage then
    ui.stage(changes)
    if editor then editor:close() end
    return
  end
  ui.edit('Assign clips',function()
    -- Pin numbered folders too. Roll back earlier writes if a later track fails.
    local undo={}
    local ok,err=pcall(function()
      for k,v in ipairs(rows) do
        if changes[k] or v.folder and not v.saved then
          local _,old=r.GetSetMediaTrackInfo_String(v.track,bank.key,'',false)
          undo[v]=old or ''
          bank.save(changes[k] or v)
        end
      end
    end)
    if not ok then
      for v,old in pairs(undo) do
        r.GetSetMediaTrackInfo_String(v.track,bank.key,old,true)
        v.saved,v.assignment=old~='',old
      end
      error(err)
    end
    if editor then editor:close() end
  end,project)
  for k,v in pairs(changes) do rows[k]=v end
end

-- Only saved cells can change places. Arrangement notes reappear on clear.
local function transfer(ui,bank,rows,i,j,drag)
  local a,b=drag.i,drag.col
  if a==i and b==j then return end
  local src,dst=rows[a],rows[i]
  assert(src==drag.row and not src.bypass,'Source changed')
  local clip,target=src[b],dst[j]
  assert(clip.file and clip.kind,'Save the source as a clip first')
  if target and (target.file or target.kind) then
    assert(target.file and target.kind,'Only saved clips can swap')
  else target=nil end
  local changes={[i]=bank.edit(dst,j,clip)}
  changes[a]=bank.edit(changes[a] or src,b,target)
  C.commit(ui,bank,rows,changes)
end

function C.edit(ui,bank,rows,i,j,action,editor)
  local row=rows[i]
  local clip=row[j] or {}
  local canEdit=clip.kind~='wav' and not clip.missing
  assert(not row.bypass,'Save the project and enable track FX')
  if action=='menu' then
    g.x,g.y=g.mouse_x,g.mouse_y
    local extra,commands
    if ui.stage then
      extra,commands='Undo live edit|Redo live edit|Back to arrangement',{'undo','redo','arrange'}
    elseif clip.mono then
      extra,commands='New Tart track (mono)|New Granita track (mono)',{'slice','granita'}
    end
    if clip.kind=='wav' and not ui.stage and (not clip.page or clip.preserve) then
      extra=extra..'|'..(clip.preserve and '!' or '')..'Preserve pitch'
      commands[#commands+1]='preserve'
    end
    if clip.kind=='mid' and not clip.missing then
      extra=(extra and extra..'|' or '')..'Overdub MIDI'
      commands=commands or {}
      commands[#commands+1]='overdub'
    elseif not clip.file and not clip.kind then
      extra=(extra and extra..'|' or '')..'>Record MIDI|1 bar|2 bars|4 bars|8 bars|<16 bars'
      commands=commands or {}
      for _,bars in ipairs{1,2,4,8,16} do commands[#commands+1]=bars end
    end
    local selected=g.showmenu('Load MIDI or WAV…|'..(clip.kind and clip.file and '' or '#')..'Loop length…|'..
      (clip.file and '' or '#')..'Clear cell|'..(clip.trim and 'Trim WAV (M)|' or (canEdit and '' or '#')..'REAPER MIDI (M)|')..
      (clip.file and clip.kind and '' or '#')..'Copy clip|'..
      (C.copy and not clip.file and not clip.kind and '' or '#')..'Paste clip|Copy selected item (9)'..
      (extra and '||'..extra or ''))
    if selected>7 then
      action=commands[selected-7]
      if action~='preserve' then return action end
    else
      action=({'open','length','clear','edit','copy','paste','item'})[selected]
    end
    if not action then return end
  end
  if action=='item' then
    assert(not clip.file and not clip.kind,'Choose an empty cell')
    return 'item'
  end
  local path,bars,body,signature
  if action=='preserve' then
    assert(clip.kind=='wav' and not ui.stage and (not clip.page or clip.preserve),'Choose a short WAV while stopped')
    bars=clip.bars
  elseif action=='copy' then
    assert(clip.file and clip.kind,'Copy a saved MIDI or WAV cell')
    C.copy=clip
    return
  elseif action=='paste' then
    assert(C.copy and not clip.file and not clip.kind,'Paste into an empty cell')
    path=C.copy
  elseif type(action)=='table' and action.row then
    return transfer(ui,bank,rows,i,j,action)
  elseif action=='edit' and clip.trim then
    local defaults=('0,%.6f,%g'):format(clip.count*1000/clip.hz,clip.bars*4)
    local ok,s=r.GetUserInputs('Trim WAV · new copy',3,'Start (ms),End (ms),Loop QN',defaults)
    if not ok then return end
    local a,b,n=s:match('^([^,]+),([^,]+),([^,]+)$')
    assert(tonumber(a) and tonumber(b) and tonumber(n),'Enter start, end and length in quarter notes')
    signature=clip.signature
    path,bars,body='trim.wav',tonumber(n)/4,clip.trim(tonumber(a),tonumber(b))
  elseif action=='midi' or action=='edit' then
    assert(canEdit,'Choose an empty or MIDI cell')
    return 'midi'
  elseif type(action)=='table' and action.wav then
    signature=action.signature
    path,bars,body='print.wav',action.bars or 1,action.wav
  elseif type(action)=='table' then
    signature=action.signature
    path,bars,body='notes.mid',action.bars,bank.encode(action)
  elseif action=='open' then
    local ok,file=r.GetUserFileNameForRead('','Choose a MIDI or WAV clip','')
    if not ok then return end
    path=file
  elseif action=='length' then
    assert(not clip.kind or clip.file,'Save the MIDI as a clip first')
    if not clip.kind then return end
    local ok,s=r.GetUserInputs('Clip loop',2,'Meter (display),Length (quarter notes)',(clip.signature or '4/4')..','..tostring(clip.bars*4))
    if not ok then return end
    local value
    signature,value=s:match('^%s*(%d+/%d+)%s*,%s*(.-)%s*$')
    local unit=meter.ratio(assert(signature,'Enter a meter and a length'))
    bars=value=='' and unit or assert(tonumber(value),'Enter quarter notes or leave blank for one bar')/4
  elseif action~='clear' then path=action end
  local changed=bank.edit(row,j,path,bars,body)
  if action=='preserve' then changed[j].preserve=not clip.preserve end
  if action=='edit' and clip.trim then changed[j].preserve=clip.preserve end
  if signature then changed[j].signature=signature end
  C.commit(ui,bank,rows,{[i]=changed},editor)
end
return C
