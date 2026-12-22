local r=reaper
-- Include implicit folder sends when checking for a return path.
local function reaches(t,target,seen)
  if not t or seen[t] then return false end
  if t==target then return true end
  seen[t]=true
  if r.GetMediaTrackInfo_Value(t,'B_MAINSEND')~=0 and reaches(r.GetParentTrack(t),target,seen) then return true end
  for i=0,r.GetTrackNumSends(t,0)-1 do
    if reaches(r.GetTrackSendInfo_Value(t,0,i,'P_DESTTRACK'),target,seen) then return true end
  end
  return false
end
return function(w)
  local t=w.track
  if not t then return end
  local n=r.GetTrackNumSends(t,0)
  local first,last=w.page(n+r.CountTracks(0),(gfx.h-(w.short and 124 or 222))//44)
  for i=first,last do
    local y=116+(i-first)*44
    if i<n then
      local function get(k) return r.GetTrackSendInfo_Value(t,0,i,k) end
      local function set(k,v)
        w.edit('Send',function() assert(r.SetTrackSendInfo_Value(t,0,i,k,v)) end)
      end
      local vol=get('D_VOL')
      w.text(32,y,gfx.w-390,'Send '..(i+1)..'    /    '..w.name(get('P_DESTTRACK')))
      local x=gfx.w-350
      w.button(x,y,38,'-',function() set('D_VOL',vol/10^.05) end)
      w.text(x+40,y,85,('%.1f dB'):format(20*math.log(vol,10)),4,14,true)
      w.button(x+128,y,38,'+',function() set('D_VOL',math.min(4,math.max(.00001,vol)*10^.05)) end)
      w.button(x+176,y,64,'Mute',function() set('B_MUTE',1-get('B_MUTE')) end,get('B_MUTE')~=0 and 7)
      w.button(x+250,y,68,'Delete',function()
        if r.ShowMessageBox('Remove send '..(i+1)..'?','Waffle',4)==6 then
          w.edit('Delete send',function() assert(r.RemoveTrackSend(t,0,i)) end)
        end
      end)
    else
      local dest=r.GetTrack(0,i-n)
      w.text(32,y,gfx.w-235,w.name(dest),5)
      if dest==t then w.text(gfx.w-185,y,145,'Source',6)
      else
        w.button(gfx.w-185,y,150,'+  Muted send',function()
          assert(not reaches(dest,t,{}),'Blocked: feedback path')
          w.edit('Create muted send',function()
            local idx=r.CreateTrackSend(t,dest)
            assert(idx>=0,'Send failed')
            if not r.SetTrackSendInfo_Value(t,0,idx,'B_MUTE',1) then
              r.RemoveTrackSend(t,0,idx)
              error('Mute failed')
            end
          end)
        end)
      end
    end
  end
end
