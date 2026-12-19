-- Standalone keyboard experiment. No changes to the arrangement.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local lab=assert(loadfile(dir..'waffle/lab.lua'))(...)
local keys={'12340','qwert','asdfg'}
local names=lab.audio and {'Bells','Bass','Drums'} or {'Lead','Bass','Drums'}
local bells={'Up','Down','Pair','Run'}
local function text(x,y,str,accent)
  if accent then gfx.set(.42,.92,.75,1) else gfx.set(1,.94,.86,1) end
  gfx.x,gfx.y=x,y
  gfx.drawstr(str)
end
local function frame()
  local k=gfx.getchar()
  if k<0 or k==27 or k==32 or r.EnumProjects(-1,'')~=lab.project or r.GetPlayState()~=1 then
    gfx.quit()
    return
  end
  local q=r.TimeMap2_timeToQN(0,r.GetPlayPosition())
  local bar=math.floor(q/4)
  gfx.set(.11,.08,.09,1)
  gfx.rect(0,0,gfx.w,gfx.h)
  text(18,12,'CLIP LAB     /     BAR '..(bar+1)..'     /     SPACE TO STOP',true)
  for i,line in ipairs(keys) do
    local base=i*16384
    local y=i*49
    local key=k>0 and k<128 and line:find(string.char(k):lower(),1,true)
    if key then r.gmem_write(base,key%5) end
    local addr=base+32+4*(bar%4)
    local active=r.gmem_read(addr+2)==bar and r.gmem_read(addr+1)
    local target=r.gmem_read(base)
    local phase=r.gmem_read(base+24+bar%4)
    local length=lab.lengths[i][active] or 1
    text(18,y+5,names[i])
    if active and active>0 then text(74,y+5,('%d/%d'):format(phase+1,length)) end
    for j=1,5 do
      local x=109+94*(j-1)
      local on=active==j%5
      gfx.set(.28,.21,.24,1)
      gfx.rect(x,y,84,32)
      local label=j==5 and 'Rest' or lab.lengths[i][j]..'b'
      if lab.audio and i==1 and j<5 then label=bells[j] end
      text(x+8,y+5,line:sub(j,j):upper()..'  '..label,on)
      if on and j<5 then gfx.rect(x,y+30,84*(phase+q%4/4)/length,2) end
      if target==j%5 and not on then gfx.set(1,.7,.38,1) gfx.rect(x,y+30,84,2) end
    end
  end
  text(18,201,'b = bars    /    Mint = playing    /    Orange = queued    /    Items '..r.CountMediaItems(0))
  gfx.update()
  r.defer(frame)
end
gfx.init('Petit Fours - Clip Lab',590,242)
gfx.setfont(1,'Arial Rounded MT Bold',16)
lab.start(true)
r.defer(frame)
