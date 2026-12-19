-- Isolated playback test. Only for the generated PetitClipLab project.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local project,path=r.EnumProjects(-1,'')
assert(path:match('PetitClipLab%.RPP$') and r.CountTracks(0)==3 and r.GetPlayState()==0,
       'Open the stopped PetitClipLab.RPP fixture')
local rows=dofile(dir..'waffle/clips.lua').read()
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
  expected[i]={}
  for col=1,4 do
    local ev=events(row[col])
    local p=base+16+col*3000
    write(p,#ev)
    local hash=0
    for j,v in ipairs(ev) do
      for k=1,3 do write(p+3*(j-1)+k,v[k]) end
      if v[3]>0 then hash=(hash*131+v[2])%1000003 end
    end
    expected[i][col]={#ev//2,hash}
  end
  write(base,i)
  for j=0,3 do write(base+34+4*j,-1) end
end
local old=r.GetCursorPosition()
local results={}
local stopped=false
local function stop()
  if stopped then return end
  stopped=true
  if r.EnumProjects(-1,'')==project then
    if r.GetPlayState()==1 then r.OnStopButton() end
    r.SetEditCurPos(old,false,false)
  end
  write(0,0)
end
r.atexit(stop)
local function report()
  local ok=#results==3 and r.CountMediaItems(0)==3
  for _,line in ipairs(results) do if line:find('FAIL') then ok=false end end
  stop()
  r.ShowMessageBox(table.concat(results,'\n')..'\nItems: 3 -> '..r.CountMediaItems(0),
    ok and 'Clip Lab PASS' or 'Clip Lab FAIL',0)
end
local plan={{1,2,3},{4,2,3},{4,2,3}}
local switched=false
local function tick()
  if r.EnumProjects(-1,'')~=project or r.GetPlayState()~=1 then return end
  local q=r.TimeMap2_timeToQN(0,r.GetPlayPosition())
  local j=#results+1
  if q>1 and not switched then write(16384,4) switched=true end
  if q>=j*4+.1 then
    local row={}
    for i,col in ipairs(plan[j]) do
      local p=i*16384+32+4*(j-1)
      local count,hash=read(p+3),read(p+4)
      local ok=read(p+1)==col and read(p+2)==j-1 and count==expected[i][col][1] and hash==expected[i][col][2]
      row[i]=('%d:%d %d/%d %s'):format(i,read(p+1),count,expected[i][col][1],ok and 'OK' or 'FAIL')
    end
    results[j]=table.concat(row,'   ')
    if j==#plan then report() return end
  end
  r.defer(tick)
end
r.SetEditCurPos(0,false,false)
write(0,123456)
r.OnPlayButton()
r.defer(tick)
