-- Isolated playback test. Only for the generated PetitClipLab project.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local project,path=r.EnumProjects(-1,'')
assert(path:match('PetitClipLab%.RPP$') and r.CountTracks(0)==3 and r.GetPlayState()==0,
       'Open the stopped PetitClipLab.RPP fixture')
local rows=dofile(dir..'clips.lua').read()
assert(#rows==3 and r.CountMediaItems(0)==3)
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
r.gmem_attach('PetitFoursClipLab')
local read,write=r.gmem_read,r.gmem_write
assert(read(0)==0,'Clip Lab already running')
local expected={}
for i,row in ipairs(rows) do
  local t=r.GetTrack(0,i-1)
  local _,name=r.TrackFX_GetFXName(t,0,'')
  assert(name:find('Clip Lab') and r.TrackFX_GetParam(t,0,0)==i,'Check player on track '..i..' '..name)
  local base=i*16384
  expected[i]={[0]={0,0}}
  write(base+2,0)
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
  write(base,i)
  for j=0,3 do write(base+34+4*j,-1) end
end
local old=r.GetCursorPosition()
local stopped=false
local restore
local function stop()
  if stopped then return end
  stopped=true
  if r.EnumProjects(-1,'')==project then
    if r.GetPlayState()==1 then r.OnStopButton() end
    r.SetEditCurPos(old,false,false)
  end
  write(0,0)
  if restore then restore() end
end
r.atexit(stop)

local function start(loop)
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
  write(0,123456)
  r.OnPlayButton()
end
return {start=start,stop=stop,project=project,expected=expected}
