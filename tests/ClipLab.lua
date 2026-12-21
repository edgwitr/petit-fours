-- Exercise wraparound, rests and a mid-bar seek on the disposable fixture.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local _,path=r.EnumProjects(-1,'')
if path:match('[/\\]PetitHeadless%.RPP$') then return dofile(dir..'clip_headless.lua') end
if path:match('[/\\]PetitStream%.RPP$') then
  return dofile(dir..'clip_stream.lua')
end
local source=dofile(dir..'clip_fixture.lua')()
local lab=assert(loadfile(dir..'../Actions/waffle/lab.lua'))({},nil,source)
r.atexit(lab.stop)
if lab.audio then return dofile(dir..'audio_check.lua')(lab) end
for i=0,2 do
  local _,name=r.TrackFX_GetFXName(r.GetTrack(0,i),1,'')
  assert(name:find('Clip Monitor'),'Rebuild the Clip Lab fixture with tests/clip_lab.py')
end
local read,write=r.gmem_read,r.gmem_write
-- Requested cells and independently specified expected MIDI source bars.
local plan={{1,2,3},{1,2,3},{1,2,3},{1,2,3},{1,2,3},{1,2,4},
            {1,2,4},{2,2,4},{2,0,4},{0,0,0},{1,2,3},{4,2,3}}
local sources={{1,2,3},{2,3,3},{3,2,3},{1,3,3},{2,2,3},{3,3,4},
               {1,2,1},{2,3,2},{3,0,3},{0,0,0},{1,2,3},{4,3,3}}
-- Repeat the complete sequence when invoked from another Lua action.
local passes=... or 1
assert(math.type(passes)=='integer' and passes>=1)
local bars=#plan
for j=bars+1,bars*passes do plan[j]=plan[(j-1)%bars+1] end
local done,last,requested=0,0,false
local late,phase,deadline
local nextBoundary=r.time_precise()+8
local function advance(name)
  phase,deadline=name,r.time_precise()+8
end
local function report(err)
  lab.stop()
  local items=r.CountMediaItems(0)
  if items~=3 then err='Item count changed' end
  r.ShowMessageBox(('%d bars / %d items\n%s'):format(done,items,err or ('Seek + stop OK, request %.0f ms before edge'):format(late)),
    err and 'Clip Lab FAIL' or 'Clip Lab PASS',0)
end
local function check(j,seek)
  for i,col in ipairs(plan[j]) do
    local base=i*lab.bank.stride
    local bar=seek and 1 or (j-1)%4
    local p=base+32+4*bar
    local source=seek and col or sources[(j-1)%bars+1][i]
    local offset=read(base+24+bar)
    if offset~=(source-col)%4 then
      return ('Bar %d lane %d: phase %d, expected %d'):format(j,i,offset,(source-col)%4)
    end
    local count,hash,ev=table.unpack(lab.expected[i][source])
    if seek then
      local start=read(base+4+bar)
      if start<6 or start>=7 then return 'Unexpected seek position '..start end
      count,hash=0,0
      for _,v in ipairs(ev) do
        if v[1]+4>=start and v[3]>0 then
          count,hash=count+1,(hash*131+v[2])%1000003
        end
      end
    end
    if read(p+1)~=col or read(p+2)~=bar or read(p+3)~=count or read(p+4)~=hash then
      return ('Bar %d lane %d: clip %d/%d, notes %d/%d, hash %d/%d'):format(
        j,i,read(p+1),col,read(p+3),count,read(p+4),hash)
    end
  end
end
-- Hold a test note on each channel-1 lane until a seek or a stop.
local function heldTest()
  for i=1,3 do
    local base=i*lab.bank.stride
    local p=base+72
    local dir=read(base+15)
    write(dir,1)
    write(dir+1,p+1) write(dir+2,2)
    write(p+1,0) write(p+2,60) write(p+3,60)
    write(p+4,4) write(p+5,60) write(p+6,0)
    write(base,1)
  end
end
local function monitor(held,state)
  for i=1,3 do
    local b=i*lab.bank.stride
    if read(b+8)==0 or read(b+9)~=held or read(b+11)~=state then
      return ('%s lane %d: received %d, held %d, state %d'):format(
        phase,i,read(b+8),read(b+9),read(b+11))
    end
  end
end
local function tick()
  if r.EnumProjects(-1,'')~=lab.project then return end
  if phase=='stop' then
    local err=monitor(0,0)
    if not err or r.time_precise()>deadline then return report(err) end
  elseif r.GetPlayState()~=1 then return end
  local q=r.TimeMap2_timeToQN(0,r.GetPlayPosition())
  if phase then
    if r.time_precise()>deadline then return report(phase..' timeout') end
    if phase=='seek' and q>=8.2 and q<12 then
      local err=check(done,true)
      if err then return report(err) end
      advance('late')
    elseif phase=='late' and q>11.83 then
      if q>=12 then return report('Missed the request window') end
      if read(lab.bank.stride+46)==3 then return report('Already rendered at request') end
      late=(12-q)*600
      write(lab.bank.stride,0)
      advance('wrap')
    elseif phase=='wrap' and q<2 then
      if read(lab.bank.stride+45)~=0 or read(lab.bank.stride+33)~=0 then return report('Late request failed') end
      heldTest()
      advance('hold')
    elseif phase=='hold' and q>4.6 then
      local err=monitor(1,1)
      if err then return report(err) end
      for i=1,3 do write(i*lab.bank.stride,0) end
      r.SetEditCurPos(r.TimeMap2_QNToTime(0,9),false,true)
      advance('silence')
    elseif phase=='silence' and q>9.5 then
      local err=monitor(0,1)
      if err then return report(err) end
      for i=1,3 do write(i*lab.bank.stride,1) end
      advance('release')
    elseif phase=='release' and q>12.6 then
      local err=monitor(1,1)
      if err then return report(err) end
      r.OnStopButtonEx(lab.project)
      advance('stop')
    end
  else
    if r.time_precise()>nextBoundary then return report('Boundary timeout') end
    local bar=math.floor(q/4)
    if bar~=last and q%4>.1 then
      if bar~=(last+1)%4 then return report('Unexpected transport position') end
      for i=1,3 do
        if read(i*lab.bank.stride+2)~=done+2 then return report('Unexpected boundary count lane '..i) end
      end
      local err=check(done+1)
      if err then return report(err) end
      nextBoundary=r.time_precise()+8
      done,last,requested=done+1,bar,false
      if done==#plan then
        advance('seek')
        write(lab.bank.stride+46,-1)
        write(lab.bank.stride+45,-1)
        r.SetEditCurPos(r.TimeMap2_QNToTime(0,6.17),false,true)
      end
    end
    if not requested and q%4>1 and bar==last and plan[done+2] then
      for i,col in ipairs(plan[done+2]) do write(i*lab.bank.stride,col) end
      requested=true
    end
  end
  r.defer(tick)
end
lab.start(true)
r.defer(tick)
