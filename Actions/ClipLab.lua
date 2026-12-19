-- Isolated playback test. Only for the generated PetitClipLab project.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local lab=dofile(dir..'waffle/lab.lua')
local project,stop,expected=lab.project,lab.stop,lab.expected
local read,write=r.gmem_read,r.gmem_write
local results={}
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
lab.start(false)
r.defer(tick)
