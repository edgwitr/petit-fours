-- Fixture only. Two single-bar cells per lane, published together via the scene flag.
local r=reaper
local project,path=r.EnumProjects(-1,'')
local folder=assert(path:match('^(.*[/\\])PetitStream%.RPP$'))
local lanes,frames,bars=8,96000,16
local now,read,write=r.time_precise,r.gmem_read,r.gmem_write
assert(r.GetPlayState()==0 and r.CountTracks(0)==lanes and r.CountMediaItems(0)==0)
assert(r.GetSetRepeatEx(project,-1)==0,'Turn off Repeat for the fixture')
assert(r.Master_GetTempo()==120 and r.CountTempoTimeSigMarkers(project)==0)
local tracks,files,flags={},{},{}
for i=1,lanes do
  local t=r.GetTrack(0,i-1)
  local _,name=r.TrackFX_GetFXName(t,0,'')
  assert(name:find('Clip Lab %(stereo test%)') and r.TrackFX_GetParam(t,0,0)==i)
  tracks[i]=t
  flags[i]=r.GetMediaTrackInfo_Value(t,"I_PERFFLAGS")
  files[i]=assert(io.open(folder..'Stream'..i..'.wav','rb'))
  assert(files[i]:seek('end')==44+frames*8*bars)
end
r.gmem_attach('PetitFoursClipLab4')
assert(read(0)==0,'Stop Clips first')
local session=math.random(1,16777215)
local started=false
local cursor=r.GetCursorPosition()
local function close()
  if not files then return end
  for _,f in ipairs(files) do f:close() end
  files=nil
  if read(0)==session then write(0,0) end
  if r.ValidatePtr(project,'ReaProject*') then
    if started then r.OnStopButtonEx(project) end
    for i,t in ipairs(tracks) do
      if r.ValidatePtr2(project,t,'MediaTrack*') and r.TrackFX_GetParam(t,0,1)==session then
        r.TrackFX_SetParam(t,0,1,0)
        r.SetMediaTrackInfo_Value(t,"I_PERFFLAGS",flags[i])
      end
    end
    r.SetEditCurPos2(project,cursor,false,false)
  end
end
r.atexit(close)
local first=1024
local spare=first+lanes*4*frames
assert(spare+2*frames<=8388608)
for i,t in ipairs(tracks) do
  local base=i*80
  for j=0,79 do write(base+j,0) end
  write(base+14,2)
  write(base+15,base+17)
  write(base+16,2)
  for slot=0,1 do
    local p=base+17+slot*3
    write(p,1)
    write(p+1,first+((i-1)*2+slot)*frames*2)
    write(p+2,-frames)
    write(base+70+slot,slot+1)
  end
  assert(r.TrackFX_SetParam(t,0,1,session))
  r.SetMediaTrackInfo_Value(t,"I_PERFFLAGS",flags[i]|2)
end
local function source(bar,i) return (bar+2*(i-1))%bars end
local function transfer(bar,i,dest)
  local wav=files[i]
  assert(wav:seek('set',44+source(bar,i)*8*frames))
  local data=assert(wav:read(8*frames))
  assert(#data==8*frames)
  for j=0,frames*2-1 do write(dest+j,(string.unpack('<f',data,1+j*4))) end
end
local function fill(bar,i,requested)
  local dest=first+((i-1)*2+bar%2)*frames*2
  transfer(requested or bar,i,dest)
  write(i*80+18+3*(bar%2),dest)
end
local function publish(bar) write(1,2*(bar+1)+bar%2) end
for i=1,lanes do fill(0,i) end
publish(0)
write(0,session)
r.SetEditCurPos(0,false,false)
r.OnPlayButton()
started=true
local checked,lane,worst,slowest,margin=0,1,0,0,2
local edits,lead,deferred,minimum=0,2,0,1
-- Ask for bar 6 too late. Keep its original audio and apply the change on bar 7.
local function changed(bar) return bar==6 or (bar%2==1 and bar~=5) end
local deadline=now()+38
local began,pending
local function report(err)
  close()
  r.ShowMessageBox(('%s\n%d bars x %d lanes, max lane %.1f ms, max batch %.1f ms, min lead %.1f ms\n%d late changes, min lead %.1f ms, %d deferred, min edge %.4f'):format(
    err or 'Stereo sums and slot IDs OK',checked,lanes,1000*slowest,1000*worst,1000*margin,edits,1000*lead,deferred,minimum),
    err and 'Stream FAIL' or 'Stream PASS',0)
end
local function tick()
  if r.EnumProjects(-1,'')~=project or r.GetPlayState()~=1 or now()>deadline then return report('Interrupted or timeout') end
  local count=read(82)
  if count>checked+2 then return report('Skipped boundary') end
  if count==checked+2 then
    for i=1,lanes do
      local base=i*80
      if read(base+2)<count then return r.defer(tick) end
      local p=base+32+4*(checked%4)
      local a,b=read(p+3),read(p+4)
      local replace=i==1 and changed(checked)
      local edge=read(base+60+checked%4)
      minimum=math.min(minimum,edge*32)
      local ref=16*(i-1)+source(checked+(replace and 5 or 0),i)+1
      if read(p+1)~=checked%2+1 or read(p+2)~=checked or
        not (edge*32>.96 and edge*32<=1.001 and math.abs(a-2864.8)<6 and math.abs(64*b/a-ref)<.08) then
        return report(('Lane %d expected %d, got %.2f / %.2f, cell %d, bar %d'):format(i,ref,a,b,read(p+1),read(p+2)))
      end
    end
    checked,lane=checked+1,1
    if checked==bars then
      if edits~=7 or deferred~=1 then return report('Unexpected switch counts') end
      return report()
    end
  end
  if count==checked+1 and lane<=lanes then
    for i=1,lanes do if read(i*80+2)<count then return r.defer(tick) end end
    local t=now()
    if lane==1 then began=t end
    if pending and lane==1 then
      fill(count,lane,pending)
      pending=nil
    else
      fill(count,lane)
    end
    slowest=math.max(slowest,now()-t)
    if lane==lanes then
      publish(checked+1)
      worst=math.max(worst,now()-began)
      margin=math.min(margin,2*count-r.GetPlayPosition2())
    end
    lane=lane+1
  elseif count==checked+1 and count%2==1 and lane==lanes+1 and 2*count-r.GetPlayPosition2()<=(count==5 and .045 or .25) then
    -- Odd bars use slot 1. Its replacement is never written into a playing buffer.
    if 2*count-r.GetPlayPosition2()<.05 then
      pending=count+6
      deferred=deferred+1
      lane=lane+1
      return r.defer(tick)
    end
    transfer(count+5,1,spare)
    local remaining=2*count-r.GetPlayPosition2()
    if remaining<.05 or read(82)~=count then return report('Missed late change') end
    write(80+18+3,spare)
    edits,lead=edits+1,math.min(lead,remaining)
    lane=lane+1
  end
  r.defer(tick)
end
r.defer(tick)
