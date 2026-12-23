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
      if preserve==1 and rate~=1 then
        local row=bank.row(folder,1,track)
        bank.save(bank.edit(row,rate==1.5 and 1 or 2,'test.wav',1,wav))
      end
    end
  end
end
-- Accessors run on the main ReaScript thread, before the deferred transport test.
run()
assert(r.DeleteTrackMediaItem(track,item))
local launch=dofile(dir..'launcher.lua')
local function playback()
  for _,rate in ipairs{1.5,.75,1} do
    r.SetCurrentBPM(0,120*rate,false)
    r.SetEditCurPos(0,false,false)
    lab=launch.start({track},{rate==1.5 and 1 or 2},1)
    local deadline=r.time_precise()+5
    while r.gmem_read(3)==0 do
      assert(r.time_precise()<deadline,'Capture timeout')
      lab.pump()
      coroutine.yield()
    end
    local wav=p.wav()
    lab.stop()
    lab=nil
    assert(r.CountTrackMediaItems(track)==0)
    inspect('Cell',rate,wav,0,rate==1 and 440/.75 or 440)
    for i=1,8 do coroutine.yield() end
  end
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
      report(mode==1 and 'Granita' or 'WSOLA',rate,g(6),
        function(i) return g(32+2*i),g(33+2*i) end,g(4)*1000,g(5)*1000)
    end
  end
  w(0,0)
  r.OnStopButton()
end
local co=coroutine.create(playback)
local function tick()
  assert(r.EnumProjects(-1,'')==project,'Project changed')
  local ok,msg=coroutine.resume(co)
  assert(ok,msg)
  if coroutine.status(co)~='dead' then r.defer(tick) end
end
tick()
