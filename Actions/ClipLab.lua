-- Exercise wraparound, rests and a mid-bar seek on the disposable fixture.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local lab=dofile(dir..'waffle/lab.lua')
local read,write=r.gmem_read,r.gmem_write
local plan={{1,2,3},{4,2,3},{4,2,3},{4,0,3},
            {1,3,0},{0,3,4},{2,1,4},{2,4,1},
            {3,4,1},{0,0,0},{1,2,3},{4,2,3}}
local done,last,requested=0,0,false
local function report(err)
  lab.stop()
  local items=r.CountMediaItems(0)
  if items~=3 then err='Item count changed' end
  r.ShowMessageBox(('%d bars / %d items\n%s'):format(done,items,err or 'Seek OK'),
    err and 'Clip Lab FAIL' or 'Clip Lab PASS',0)
end
local function check(j,seek)
  for i,col in ipairs(plan[j]) do
    local base=i*16384
    local bar=seek and 1 or (j-1)%4
    local p=base+32+4*bar
    local count,hash,ev=table.unpack(lab.expected[i][col])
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
local seeking=false
local function tick()
  if r.EnumProjects(-1,'')~=lab.project or r.GetPlayState()~=1 then return end
  local q=r.TimeMap2_timeToQN(0,r.GetPlayPosition())
  if seeking then
    if q>=8.2 and q<12 then return report(check(done,true)) end
    if r.time_precise()>seeking then return report('Seek timeout') end
  else
    local bar=math.floor(q/4)
    if bar~=last and q%4>.1 then
      if bar~=(last+1)%4 then return report('Unexpected transport position') end
      for i=1,3 do
        if read(i*16384+2)~=done+2 then return report('Unexpected boundary count lane '..i) end
      end
      local err=check(done+1)
      if err then return report(err) end
      done,last,requested=done+1,bar,false
      if done==#plan then
        seeking=r.time_precise()+6
        r.SetEditCurPos(r.TimeMap2_QNToTime(0,6.17),false,true)
      end
    end
    if not requested and q%4>1 and bar==last and plan[done+2] then
      for i,col in ipairs(plan[done+2]) do write(i*16384,col) end
      requested=true
    end
  end
  r.defer(tick)
end
lab.start(true)
r.defer(tick)
