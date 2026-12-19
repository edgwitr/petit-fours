-- Shared transport and player setup for the dock and the automated fixtures.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local project,path=r.EnumProjects(-1,'')
local audio=path:match('PetitAudioLab%.RPP$')
local lengths,manual,tracks=...
local ordinary=not audio and not path:match('PetitClipLab%.RPP$')
assert(r.GetPlayState()==0,'Stop transport before opening Clips')
local preview=ordinary and not tracks
if ordinary then
  assert(manual,'Open PetitClipLab.RPP or PetitAudioLab.RPP for automated checks')
  tracks=dofile(dir..'project.lua')(project,tracks)
else
  assert(r.CountTracks(0)==3 and r.CountMediaItems(0)==3)
end
local bank=dofile(dir..'bank.lua')
local folder=ordinary and path:match('^(.+)[/\\]')
local rows=dofile(dir..'clips.lua').read(ordinary and tracks or nil,folder,bank)
if audio then rows={false,false,assert(rows[1])} end
if not ordinary then
  assert(#rows==3)
  tracks={r.GetTrack(0,0),r.GetTrack(0,1),r.GetTrack(0,2)}
end
lengths=lengths or (ordinary and {})
  or (audio and {{1,1,1,1},{1,2,1,1},{1,1,1,4}}) or {{3,2,1,1},{1,2,1,1},{1,1,1,4}}
-- Opening an ordinary project must not arm FX or claim shared memory.
for i,row in ipairs(rows) do
  lengths[i]=lengths[i] or {1,1,1,1}
  if row and row.folder then
    for j,clip in ipairs(row) do lengths[i][j]=clip.bars or 1 end
  end
end
local lab={rows=rows,bank=bank,tracks=tracks,ordinary=ordinary,audio=audio,lengths=lengths,project=project}
if preview then return lab end
local function events(notes)
  local out={}
  for _,v in ipairs(notes) do
    local key=v[3]*128+v[4]
    out[#out+1]={v[1],key,v[5]}
    out[#out+1]={v[2],key,0}
  end
  table.sort(out,function(a,b)
    if a[1]~=b[1] then return a[1]<b[1] end
    if a[3]~=b[3] then return a[3]<b[3] end
    return a[2]<b[2]
  end)
  assert(#out<=998)
  return out
end
r.gmem_attach('PetitFoursClipLab2')
local read,write=r.gmem_read,r.gmem_write
assert(read(0)==0,'Clip Lab already running')
write(1,0) -- Automated plans use the individual lane addresses.
local session=math.random(1,16777215)
-- Pack only populated rows. Sample data follows the last lane, never its track number.
local lanes,waves={},0
for i,row in ipairs(rows) do
  if not ordinary or (not row.bypass and (row.kind or (not row.folder and
      (#row[1]+#row[2]+#row[3]+#row[4]>0)))) then
    lanes[#lanes+1]=i
    if row and row.kind=='wav' then waves=waves+1 end
  end
end
assert(#lanes<=511,'Shared memory full (511 populated lanes)')
local samples=(#lanes+1)*16384
local budget=math.min(1000000,(8388608-samples)//(2*math.max(1,waves)))
local players,expected,flags={},{},{}
lab.lanes=lanes
for lane,i in ipairs(lanes) do
  local row,t=rows[i],tracks[i]
  flags[t]=r.GetMediaTrackInfo_Value(t,'I_PERFFLAGS')
  if not ordinary then
    local _,name=r.TrackFX_GetFXName(t,0,'')
    assert(name:find('Clip Lab') and r.TrackFX_GetParam(t,0,0)==i,'Check player on track '..i..' '..name)
    if audio then assert((not row)==(name:find('stereo test')~=nil),'Check audio lane') end
    local _,param=r.TrackFX_GetParamName(t,0,1,'')
    assert(param=='Session','Reload the updated Clip Lab player')
    local _,probe=r.TrackFX_GetFXName(t,1,'')
    for fx=0,probe:find('Clip Monitor') and 1 or 0 do
      players[#players+1]={t,fx,r.TrackFX_GetParam(t,fx,1)}
    end
  end
  local base=lane*16384
  for k=8,13 do write(base+k,0) end
  expected[i]={[0]={0,0}}
  write(base+2,0)
  write(base+14,row and row.folder and 1 or 0)
  for col=1,4 do
    local span=lengths[i][col]
    assert(math.type(span)=='integer' and span>=1 and span<=(row and row.folder and 64 or 4),'Invalid clip length')
    write(base+16+col,span)
  end
  if row and row.kind=='wav' then
    bank.load(row,lane,samples,budget)
    samples=samples+2*budget
  end
  if not row then
    dofile(dir..'audio.lua')(t,i,expected[i])
  elseif row.kind~='wav' then
    for col=1,4 do
      local ev=events(row[col])
      local p=base+16+col*3000
      write(p,#ev)
      local hash=0
      for j,v in ipairs(ev) do
        for k=1,3 do write(p+3*(j-1)+k,v[k]) end
        if v[3]>0 then hash=(hash*131+v[2])%1000003 end
      end
      expected[i][col]={#ev//2,hash,ev}
    end
  end
  write(base,lane)
  for j=0,3 do write(base+34+4*j,-1) end
end
local old=r.GetCursorPosition()
local stopped=false
local inserted={}
local restore
local function stop()
  if stopped then return end
  stopped=true
  if read(0)==session then write(0,0) end
  if not r.ValidatePtr(project,'ReaProject*') then return end
  if r.GetPlayStateEx(project)==1 then r.OnStopButtonEx(project) end
  r.SetEditCurPos2(project,old,false,false)
  for _,v in ipairs(players) do
    if r.ValidatePtr2(project,v[1],'MediaTrack*') and r.TrackFX_GetParam(v[1],v[2],1)==session then
      r.TrackFX_SetParam(v[1],v[2],1,v[3])
    end
  end
  for t,guid in pairs(inserted) do
    if r.ValidatePtr2(project,t,'MediaTrack*') then
      for fx=0,r.TrackFX_GetCount(t)-1 do
        if r.TrackFX_GetFXGUID(t,fx)==guid then r.TrackFX_Delete(t,fx) break end
      end
    end
  end
  for t,oldFlags in pairs(flags) do
    if r.ValidatePtr2(project,t,'MediaTrack*') and oldFlags&2==0 then
      local now=r.GetMediaTrackInfo_Value(t,'I_PERFFLAGS')
      if now&2~=0 then r.SetMediaTrackInfo_Value(t,'I_PERFFLAGS',now&~2) end
    end
  end
  if restore then restore() end
end
if not manual then r.atexit(stop) end

local function start(loop)
  assert(read(0)==0,'Clip Lab already running')
  if ordinary then
    for lane,i in ipairs(lanes) do
      local t=tracks[i]
      local player=rows[i].kind=='wav' and 'stereo' or 'MIDI'
      local fx=r.TrackFX_AddByName(t,'JS: Petit Fours - Clip Lab ('..player..' test)',false,-1000)
      assert(fx>=0,'Install Petit Fours Clip Lab players')
      inserted[t]=r.TrackFX_GetFXGUID(t,fx)
      assert(r.TrackFX_SetParam(t,fx,0,lane) and r.TrackFX_SetParam(t,fx,1,session))
    end
  end
  if loop then
    local function range(set,a,b)
      return r.GetSet_LoopTimeRange2(project,set,true,a or 0,b or 0,false)
    end
    local a,b=range(false)
    local finish=r.TimeMap2_QNToTime(project,16)
    local repeatMode=r.GetSetRepeatEx(project,-1)
    restore=function()
      if not r.ValidatePtr(project,'ReaProject*') then return end
      local x,y=range(false)
      if x==0 and math.abs(y-finish)<1e-6 then range(true,a,b) end
      if repeatMode==0 then r.GetSetRepeatEx(project,0) end
    end
    range(true,0,finish)
    r.GetSetRepeatEx(project,1)
  end
  r.SetEditCurPos(0,false,false)
  for _,v in ipairs(players) do
    assert(r.TrackFX_SetParam(v[1],v[2],1,session))
  end
  for t,bits in pairs(flags) do
    if bits&2==0 then assert(r.SetMediaTrackInfo_Value(t,'I_PERFFLAGS',bits|2)) end
  end
  write(0,session)
  r.OnPlayButton()
end
lab.start,lab.stop,lab.expected=start,stop,expected
return lab
