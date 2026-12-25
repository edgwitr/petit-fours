-- Run in an empty, stopped, saved test project with a disposable project folder.
-- A 440 Hz left channel and regular bursts on the right distinguish pitch from timing.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/waffle/'
local project,path=r.EnumProjects(-1,'')
assert(path:match('StretchTest%.RPP$') and r.CountTracks(0)==0 and r.GetPlayState()==0)
assert(r.Master_GetTempo()==120 and r.CountTempoTimeSigMarkers(0)==0 and r.GetSetRepeatEx(0,-1)==0)
assert(tonumber(select(2,r.GetAudioDeviceInfo('SRATE')))==48000)
local folder=path:match('^(.+[/\\])')
local bank=dofile(dir..'bank.lua')
local p=assert(loadfile(dir..'performance.lua'))(bank)
local hz=48000
local function report(name,rate,n,read,ms,peak)
  local first,last,cross,prev=nil,nil,0,0
  local hits,at,err=0,-4000,0
  for i=0,n-1 do
    local a,b=read(i)
    if i>=4800 and i<n-4800 and prev<=0 and a>0 then
      first,last,cross=first or i,i,cross+1
    end
    if math.abs(b)>.15 and i-at>3000 then
      err=math.max(err,math.abs(i-hits*12000/rate)/48)
      at,hits=i,hits+1
    end
    prev=a
  end
  assert(cross>1,'Missing tone')
  local pitch=(cross-1)*hz/(last-first)
  r.ShowConsoleMsg(('%s x%g %.2f Hz %d hits, max %.2f ms, work %.2f ms, peak block %s\n')
    :format(name,rate,pitch,hits,err,ms,peak and ('%.3f ms'):format(peak) or '-'))
  return pitch,hits
end
local function inspect(name,rate,wav,ms,target)
  local n=(#wav-44)//8
  assert(n==math.floor(hz*2/rate+.5))
  local pitch,hits=report(name,rate,n,function(i) return string.unpack('<ff',wav,45+8*i) end,ms)
  assert(math.abs(pitch-target)<4 and hits==8,'Unexpected pitch or pulse count')
end

local function source(i)
  local j=i%12000
  return math.sin(2*math.pi*440*i/hz)*.5,j<480 and math.sin(2*math.pi*j/48)*.6 or 0
end
local file=folder..'stretch-source.wav'
assert(not r.file_exists(file))
local f=assert(io.open(file,'wb'))
f:write(string.pack('<c4I4c8I4I2I2I4I4I2I2c4I4','RIFF',36+hz*16,'WAVEfmt ',16,3,2,hz,hz*8,8,32,'data',hz*16))
for i=0,2*hz-1 do f:write(string.pack('<ff',source(i))) end
assert(f:close())
r.InsertTrackAtIndex(0,false)
local track=r.GetTrack(0,0)
r.SetMediaTrackInfo_Value(track,'B_MAINSEND',0)
local cursor=r.GetCursorPosition()
local lab
r.atexit(function()
  if lab then lab.stop() end
  if r.ValidatePtr2(project,track,'MediaTrack*') then r.DeleteTrack(track) end
  if r.EnumProjects(-1,'')==project then
    r.OnStopButton()
    r.SetCurrentBPM(0,120,false)
    r.SetEditCurPos(cursor,false,false)
  end
end)
local item=r.AddMediaItemToTrack(track)
local take=r.AddTakeToMediaItem(item)
assert(r.SetMediaItemTake_Source(take,r.PCM_Source_CreateFromFile(file)))
r.SetMediaItemInfo_Value(item,'D_POSITION',1)
r.SetMediaItemInfo_Value(item,'B_LOOPSRC',0)
local function run()
  for _,rate in ipairs{1.5,.75,1} do
    for preserve=0,1 do
      assert(r.SetMediaItemInfo_Value(item,'D_LENGTH',2/rate))
      assert(r.SetMediaItemTakeInfo_Value(take,'D_PLAYRATE',rate))
      assert(r.SetMediaItemTakeInfo_Value(take,'B_PPITCH',preserve))
      r.UpdateItemInProject(item)
      local t=r.time_precise()
      local wav=p.item(item).wav
      local elapsed=r.time_precise()-t
      inspect(preserve==1 and 'Preserve' or 'Tape',rate,wav,elapsed*1000,preserve==1 and 440 or 440*rate)
    end
  end
end
-- Accessors run on the main ReaScript thread, before the deferred transport test.
run()
assert(r.DeleteTrackMediaItem(track,item))
local row=bank.edit(bank.row(folder,1,track),1,file,1)
row[1].preserve=true
bank.save(bank.edit(row,2,row[1]))
local launch=dofile(dir..'launcher.lua')
local function probes()
  local fx=r.TrackFX_AddByName(track,'JS: PF Stretch Probe',false,-1000)
  assert(fx>=0,'Install tests/clip_stretch.jsfx beside grain.jsfx-inc')
  r.gmem_attach('PFStretchProbe')
  local g,w=r.gmem_read,r.gmem_write
  w(0,0) w(3,0)
  r.SetEditCurPos(0,false,false)
  r.OnPlayButton()
  local id=0
  for _,rate in ipairs{1.5,.75,1} do
    for mode=1,2 do
      id=id+1
      w(1,rate) w(2,mode) w(0,id)
      local deadline=r.time_precise()+6
      while g(3)~=id do
        assert(r.time_precise()<deadline,'Probe timeout')
        coroutine.yield()
      end
      report(mode==1 and 'Rice Pudding' or 'WSOLA',rate,g(6),
        function(i) return g(32+2*i),g(33+2*i) end,g(4)*1000,g(5)*1000)
    end
  end
  w(0,0)
  r.OnStopButton()
end

local function compare()
  local co=coroutine.create(probes)
  local function tick()
    assert(r.EnumProjects(-1,'')==project,'Project changed')
    local ok,msg=coroutine.resume(co)
    assert(ok,msg)
    if coroutine.status(co)~='dead' then r.defer(tick) end
  end
  tick()
end

-- Extend the existing print tap, keeping the ordinary launch and pump path.
local function transition(manual,ramp)
  local function marker(time,bpm)
    assert(r.SetTempoTimeSigMarker(project,-1,time,-1,-1,bpm,4,4,ramp and time==0 or false))
  end
  r.SetEditCurPos(0,false,false)
  if ramp then marker(0,120) marker(4,150)
  elseif not manual then marker(0,120) marker(2,180) marker(10/3,90) marker(6,180) end
  lab=launch.start({track},{1},1)
  local g=r.gmem_read
  local seconds=(manual or ramp) and 5 or 7
  r.gmem_write(11,seconds)
  local deadline=r.time_precise()+seconds+5
  local changed=false
  local function tick()
    if g(3)==0 then
      assert(r.GetPlayState()==1 and r.time_precise()<deadline,'Tempo capture interrupted')
      lab.pump()
      if manual and not changed and r.GetPlayPosition()>1 then
        r.SetCurrentBPM(0,180,false)
        changed=true
      end
      return r.defer(tick)
    end
    local function check(t)
      local a,b,count=nil,nil,0
      for i=math.floor(t*hz),math.floor((t+.6)*hz) do
        local addr=g(2)+2*i
        if g(addr-2)<=0 and g(addr)>0 then
          a,b,count=a or i,i,count+1
        end
      end
      local freq=(count-1)*hz/(b-a)
      r.ShowConsoleMsg(('At %.2f s: %.2f Hz, %d renders\n'):format(t,freq,lab.stretch.renders))
      assert(math.abs(freq-440)<(ramp and 15 or 5))
    end
    assert(g(3)==seconds*hz)
    local low,high=math.huge,0
    for k=0,seconds*20-1 do
      local first,last,count=nil,nil,0
      for i=k*2400+1,(k+1)*2400-1 do
        local addr=g(2)+2*i
        if g(addr-2)<=0 and g(addr)>0 then first,last,count=first or i,i,count+1 end
      end
      assert(count>1,'Silent window')
      local f=(count-1)*hz/(last-first)
      low,high=math.min(f,low),math.max(f,high)
    end
    r.ShowConsoleMsg(('50 ms windows: %.2f to %.2f Hz\n'):format(low,high))
    check(.2) check(2.2) check(3.8)
    if ramp then check(1.2) check(3.1) elseif not manual then check(6.2) end
    assert(lab.stretch.renders==(manual and 1 or ramp and 6 or 2))
    lab.stop()
    lab=nil
    assert(r.CountTracks(project)==1 and r.CountTrackMediaItems(track)==0)
    r.SetCurrentBPM(0,120,false)
    if manual then r.defer(function() transition(false) end)
    else
      for i=r.CountTempoTimeSigMarkers(project)-1,0,-1 do r.DeleteTempoTimeSigMarker(project,i) end
      if ramp then r.defer(compare) else r.defer(function() transition(false,true) end) end
    end
  end
  r.defer(tick)
end
local rates={1.5,.75,1}
local index=1
local function capture()
  local rate=rates[index]
  r.SetCurrentBPM(0,120*rate,false)
  r.SetEditCurPos(0,false,false)
  lab=launch.start({track},{1},1)
  assert(lab.stretch.renders==(rate==1 and 0 or 1))
  lab.stretch.select({2})
  lab.stretch.select({1})
  assert(lab.stretch.renders==(rate==1 and 0 or 1))
  local deadline=r.time_precise()+5
  local function tick()
    if r.gmem_read(3)==0 then
      assert(r.time_precise()<deadline,'Capture timeout')
      lab.pump()
      return r.defer(tick)
    end
    local wav=p.wav()
    lab.stop()
    lab=nil
    assert(r.CountTrackMediaItems(track)==0)
    inspect('Cell',rate,wav,0,440)
    index=index+1
    if rates[index] then r.defer(capture) else r.defer(function() transition(true) end) end
  end
  r.defer(tick)
end
capture()
