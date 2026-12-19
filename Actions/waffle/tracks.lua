local r=reaper
return function(w)
  local first,last=w.page(r.CountTracks(0),(gfx.h-220)//58)
  for i=first,last do
    local t=r.GetTrack(0,i)
    local y=115+58*(i-first)
    local function flag(x,label,key,c)
      w.button(x,y+9,48,label,function() w.toggle(t,key) end,
        r.GetMediaTrackInfo_Value(t,key)~=0 and c)
    end
    local x=gfx.w-400
    w.box(28,y,gfx.w-56,49,1)
    w.button(36,y+9,x-50,('%02d    %s'):format(i+1,w.name(t)),function()
      r.SetOnlyTrackSelected(t)
    end,t==w.track and 6)
    flag(x,'REC','I_RECARM',7)
    flag(x+54,'M','B_MUTE',7)
    flag(x+108,'S','I_SOLO',8)
    w.button(x+162,y+9,55,'FX '..r.TrackFX_GetCount(t),function() r.TrackFX_Show(t,0,1) end)
    for j,id in ipairs{'routing','automation'} do
      if w.panels[id] then
        w.button(x+223+(j-1)*74,y+9,68,j==1 and 'Route' or 'Auto',function()
          r.SetOnlyTrackSelected(t)
          w.run(id)
        end)
      end
    end
  end
end
