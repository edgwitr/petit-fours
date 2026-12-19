local r=reaper
return function(w)
  local t=w.track
  if not t then return end
  local mode=r.GetTrackAutomationMode(t)
  for i,name in ipairs{'Trim / Read','Read','Touch','Write','Latch','Preview'} do
    w.button(30+116*(i-1),119,108,name,function()
      if i>2 and r.ShowMessageBox('Enable '..name..' on '..w.name(t)..'? This can write automation.','Waffle',4)~=6 then return end
      w.edit('Automation mode',function() r.SetTrackAutomationMode(t,i-1) end)
    end,i-1==mode and (i>2 and 7 or 6))
  end
  w.text(32,160,gfx.w-64,'Existing envelopes    /    select a lane to edit in REAPER',5)
  local first,last=w.page(r.CountTrackEnvelopes(t),(gfx.h-304)//38)
  for i=first,last do
    local env=r.GetTrackEnvelope(t,i)
    local _,name=r.GetEnvelopeName(env,'')
    local y=198+38*(i-first)
    w.button(32,y,gfx.w-235,name,function() r.SetCursorContext(2,env) end,
      env==r.GetSelectedEnvelope(0) and 6)
    w.text(gfx.w-184,y,150,r.CountEnvelopePoints(env)..' points',5)
  end
end
