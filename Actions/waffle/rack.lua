local r=reaper
local last,changed,rows
return function(w)
  local header=w.single and 206 or 176+103*#w.config.panels
  local t=w.track
  if not t then w.text(16,44,gfx.w-32,'Select a track to see its devices',6) return end
  if t~=last then rows=nil last=t w.pages.rack=0 end
  if not rows or changed~=w.changed or #rows~=r.TrackFX_GetCount(t) then
    local err
    rows,err=w.fxflow(t,true)
    if not rows then w.text(16,44,gfx.w-32,err,7) return end
    changed=w.changed
  end
  local count=#rows
  local first,final=w.page(count,(gfx.w-218)//252)
  w.text(16,6,154,'DEVICE RACK',6,16)
  w.text(16,38,180,w.name(t),4,15)
  w.button(16,74,172,'FX chain  ·  '..count,function() r.TrackFX_Show(t,0,1) end)
  if count==0 then w.text(210,44,410,'Open FX chain to add an instrument or effect.',5) end
  for i=first,final do
    local x=206+(i-first)*252
    local enabled=r.TrackFX_GetEnabled(t,i)
    local fx=rows[i+1]
    local name=fx.name
    name=name:gsub('^JS: ',''):gsub('^Petit Fours %- ','')
    w.box(x,42,240,gfx.h-50,2)
    local link=fx.parallel==2 and ' ||M ' or fx.parallel==1 and ' || ' or '   '
    w.button(x+6,48,164,fx.path..link..name,function() r.TrackFX_Show(t,i,3) end,enabled and 6)
    w.button(x+176,48,58,enabled and 'On' or 'Off',function()
      w.edit('Bypass '..name,function() r.TrackFX_SetEnabled(t,i,not enabled) end)
    end,not enabled and 7)
    local params=(w.config.parameters or {})[name] or {0,1,2,3,4,5}
    for j,k in ipairs(params) do
      local y=84+(j-1)*34
      if y+38>gfx.h then break end
      if k>=0 and k<r.TrackFX_GetNumParams(t,i)-3 then
        local _,label=r.TrackFX_GetParamName(t,i,k,'')
        local _,value=r.TrackFX_GetFormattedParamValue(t,i,k,'')
        w.text(x+8,y,114,label,4,13)
        w.text(x+122,y,110,value,5,13,true)
        w.box(x+8,y+27,224,2,3)
        w.box(x+8,y+27,math.floor(224*r.TrackFX_GetParamNormalized(t,i,k)),2,enabled and 6 or 5)
      end
    end
  end
  w.text(header,6,gfx.w-header-124,w.message or 'Signal flow   →    Open a device to edit its parameters',5,14)
end
