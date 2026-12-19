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

local function commit(ui,bank,rows,changes,editor)
  ui.edit('Assign clips',function()
    -- Pin numbered folders too. Roll back earlier writes if a later track fails.
    local undo={}
    local ok,err=pcall(function()
      for k,v in ipairs(rows) do
        if changes[k] or v.folder and not v.saved and not v.source then
          local _,old=r.GetSetMediaTrackInfo_String(v.track,bank.key,'',false)
          undo[v]=old or ''
          bank.save(changes[k] or v)
        end
      end
    end)
    if not ok then
      for v,old in pairs(undo) do
        r.GetSetMediaTrackInfo_String(v.track,bank.key,old,true)
        v.saved=old~=''
      end
      error(err)
    end
    if editor then editor:close() end
  end)
  for k,v in pairs(changes) do rows[k]=v end
end

local function transfer(ui,bank,rows,i,j,action)
  local mark=assert(C.mark,'Mark a source cell with K first')
  local a,b=mark.i,mark.j
  local src,dst=rows[a],rows[i]
  assert(src and src[b]==mark.clip and not src.bypass,'Mark the source again')
  assert(a~=i or b~=j,'Choose another cell')
  local target=dst[j] or {}
  if action=='swap' then
    assert(target.file and target.kind,'Swap needs two file clips')
  else
    assert(not target.kind and not target.file,'Choose an empty cell or use Swap')
  end
  local changes={[i]=bank.edit(dst,j,mark.clip)}
  if action~='copy' then
    changes[a]=bank.edit(changes[a] or src,b,action=='swap' and target or nil)
  end
  commit(ui,bank,rows,changes)
  if action~='copy' then C.mark=nil end
  return a,b
end

function C.edit(ui,bank,rows,i,j,action,editor)
  local row=rows[i]
  local clip=row[j] or {}
  local canEdit=clip.kind~='wav' and not clip.missing
  assert(not row.bypass,'Thru: enable track FX and check for repeated MIDI items')
  if action=='menu' then
    g.x,g.y=g.mouse_x,g.mouse_y
    local selected=g.showmenu('Load MIDI or WAV…|'..(clip.kind and clip.file and '' or '#')..'Loop length…|'..
      (clip.file and '' or '#')..'Clear cell|'..(clip.trim and 'Trim WAV (M)|' or (canEdit and '' or '#')..'REAPER MIDI (M)|')..
      (clip.file and clip.kind and '' or '#')..'Mark source (K)|Copy selected item (9)|'..
      (C.mark and 'Copy here (U)|Move here (J)|Swap (I)' or '#Mark a source first'))
    action=({'open','length','clear','edit','mark','item','copy','move','swap'})[selected]
    if not action then return end
  end
  if action=='item' then
    assert(not clip.file and not clip.kind,'Choose an empty cell')
    return 'item'
  end
  local path,bars,body
  if action=='mark' then
    assert(clip.file and clip.kind,'Mark a saved MIDI or WAV cell')
    C.mark={i=i,j=j,clip=clip}
    return
  elseif action=='copy' or action=='move' or action=='swap' then
    return transfer(ui,bank,rows,i,j,action)
  elseif action=='edit' and clip.trim then
    local defaults=('0,%.6f,%d'):format(clip.count*1000/clip.hz,clip.bars)
    local ok,s=r.GetUserInputs('Trim WAV · new copy',3,'Start (ms),End (ms),Loop bars',defaults)
    if not ok then return end
    local a,b,n=s:match('^([^,]+),([^,]+),([^,]+)$')
    assert(tonumber(a) and tonumber(b) and tonumber(n),'Enter start, end and bars')
    path,bars,body='trim.wav',tonumber(n),clip.trim(tonumber(a),tonumber(b))
  elseif action=='midi' or action=='edit' then
    assert(canEdit,'Choose an empty or MIDI cell')
    return 'midi'
  elseif type(action)=='table' and action.wav then
    path,bars,body='print.wav',action.bars or 1,action.wav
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
  commit(ui,bank,rows,{[i]=changed},editor)
  if C.mark and C.mark.i==i and C.mark.j==j then C.mark=nil end
end
return C
