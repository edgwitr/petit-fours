local r=reaper
return function(w)
  local first,last=w.page(r.CountTracks(0),(gfx.w-48)//166)
  for i=first,last do
    local t=r.GetTrack(0,i)
    local x=28+(i-first)*166
    local function trim(key,step)
      w.edit('Mixer',function()
        local v=r.GetMediaTrackInfo_Value(t,key)
        if key=='D_VOL' then v=math.min(4,math.max(.00001,v)*10^(step/20))
        else v=math.max(-1,math.min(1,v+step)) end
        r.SetMediaTrackInfo_Value(t,key,v)
      end)
    end
    w.box(x,114,156,gfx.h-217,1)
    local name=w.name(t):gsub('^.- / ','')
    w.button(x+6,122,144,name,function() r.SetOnlyTrackSelected(t) end,t==w.track and 6)
    local n=r.TrackFX_GetCount(t)
    w.button(x+6,159,144,n..' inserts',function() r.TrackFX_Show(t,0,1) end)
    for j=0,math.min(n-1,(gfx.h-425)//33) do
      local _,s=r.TrackFX_GetFXName(t,j,'')
      w.button(x+6,196+33*j,144,s:gsub('^JS: Petit Fours %- ',''),function() r.TrackFX_Show(t,j,3) end)
    end
    local y=gfx.h-191
    for ch=0,1 do
      local v=math.min(1,math.sqrt(r.Track_GetPeakInfo(t,ch)))
      w.box(x+8,y+ch*6,140,4,3)
      if v>.02 then w.box(x+8,y+ch*6,math.floor(v*140),4,v>.93 and 7 or 6) end
    end
    for j,key in ipairs{'D_VOL','D_PAN'} do
      local v=r.GetMediaTrackInfo_Value(t,key)
      local d=j==1 and 1 or .05
      local s=j==1 and ('%.1f dB'):format(20*math.log(v,10)) or ('Pan %.0f'):format(100*v)
      local top=y+16+36*(j-1)
      w.button(x+6,top,30,'-',function() trim(key,-d) end)
      w.text(x+36,top,84,s,4,14,true)
      w.button(x+120,top,30,'+',function() trim(key,d) end)
    end
  end
end
