-- Standalone keyboard experiment. No changes to the arrangement.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local lab=dofile(dir..'waffle/lab.lua')
local keys={'12340','qwert','asdfg'}
local names={'Lead','Bass','Drums'}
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
    text(18,y+5,names[i])
    for j=1,5 do
      local x=109+94*(j-1)
      local on=active==j%5
      gfx.set(.28,.21,.24,1)
      gfx.rect(x,y,84,32)
      text(x+8,y+5,line:sub(j,j):upper()..'  '..(j==5 and 'Rest' or j),on)
      if on then gfx.rect(x,y+30,84*(q%4)/4,2) end
      if target==j%5 and not on then gfx.set(1,.7,.38,1) gfx.rect(x,y+30,84,2) end
    end
  end
  text(18,201,'Mint = playing     /     Orange = pending     /     Items '..r.CountMediaItems(0))
  gfx.update()
  r.defer(frame)
end
gfx.init('Petit Fours - Clip Lab',590,242)
gfx.setfont(1,'Arial Rounded MT Bold',16)
lab.start(true)
r.defer(frame)
