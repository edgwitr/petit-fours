local r,g=reaper,gfx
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
        r.ShowMessageBox('Drop one file per cell.','Clips',0)
      else return path end
    end
  end
  return click and 'menu' or nil
end

function C.edit(ui,bank,rows,i,j,action,editor)
  local row=rows[i]
  local clip=row[j]
  local canEdit=row.kind~='wav' and not clip.missing
  assert(not row.bypass,'Thru: enable track FX and use an empty or MIDI-only arrangement')
  if action=='menu' then
    g.x,g.y=g.mouse_x,g.mouse_y
    local selected=g.showmenu('Load MIDI or WAV…|'..(clip.kind and clip.file and '' or '#')..'Loop length…|'..
      (clip.file and '' or '#')..'Clear cell|'..(canEdit and '' or '#')..'REAPER MIDI (M)')
    action=({'open','length','clear','midi'})[selected]
    if not action then return end
  end
  local path,bars,body
  if action=='midi' then
    assert(canEdit,'Choose an empty or MIDI cell on a non-audio track')
    return action
  elseif type(action)=='table' then
    path,bars,body='notes.mid',action.bars,bank.encode(action)
  elseif action=='open' then
    local ok,file=r.GetUserFileNameForRead('','Choose a MIDI or WAV clip','')
    if not ok then return end
    path=file
  elseif action=='length' then
    assert(not clip.kind or clip.file,'Save the MIDI as a clip first')
    if not clip.kind then return end
    local ok,s=r.GetUserInputs('Clip length',1,'Bars (1–'..bank.maxBars..')',tostring(clip.bars))
    if not ok then return end
    bars=assert(tonumber(s),'Enter a number of bars')
  elseif action~='clear' then path=action end
  local changed=bank.edit(row,j,path,bars,body)
  ui.edit('Assign clip',function()
    -- Pin the other numbered folders too, so track reordering preserves them.
    for k,v in ipairs(rows) do
      if k==i then bank.save(changed)
      elseif v.folder and not v.saved and not v.source then bank.save(v) end
    end
    if editor then editor:close() end
  end)
  rows[i]=changed
end
return C
