-- Numerical checks of the arithmetic subset used by Swirl and Bonbon.
-- Execute the actual section expressions under Lua, not a JSFX host.
local function compile(section,env)
  local src=section:gsub("//[^\n]*",""):gsub("%$pi","pi")
  src=src:gsub("(%w+)([+*/%-])=([^;]+);","%1=%1%2(%3);")
  if setfenv then return setfenv(assert(loadstring(src)),env) end
  return assert(load(src,"dsp","t",env))
end
local function effect(name,rate,a,b)
  local file=assert(io.open("Effects/"..name..".jsfx"))
  local text=file:read("*a")
  file:close()
  local env={srate=rate,slider1=a,slider2=b,cos=math.cos,sin=math.sin,
    pi=math.pi,floor=math.floor,pf_slew=function(t) return 1-math.exp(-1/(rate*t)) end}
  compile(text:match("@init(.-)@block"),env)()
  local block=compile(text:match("@block(.-)@sample"),env)
  local sample=compile(text:match("@sample(.-)@gfx"),env)
  block()
  return function(l,r)
    env.spl0,env.spl1=l,r
    sample()
    return env.spl0,env.spl1
  end,function(x,y) env.slider1,env.slider2=x,y; block() end
end
local function near(a,b) assert(math.abs(a-b)<1e-8,tostring(a).." vs "..b) end
for _,rate in ipairs({44100,48000,96000}) do
  local rotate,set=effect("swirl",rate,45,100)
  local l,r=rotate(0.5,0.5)
  near(l,0); near(r,math.sqrt(0.5))
  set(-45,100)
  for i=1,rate/4 do
    l,r=rotate(0.6,-0.2)
    near(l*l+r*r,0.4)
  end
  near(l,0.4/math.sqrt(2))
  local dry=effect("swirl",rate,-45,0)
  l,r=dry(0.2,0.7)
  near(l,0.2); near(r,0.7)
  local ring,adjust=effect("bonbon",rate,220,100)
  local bins={[780]=0,[1000]=0,[1220]=0}
  for i=0,rate/10-1 do
    local t=2*math.pi*i/rate
    l,r=ring(math.cos(1000*t),-math.cos(1000*t))
    near(l,-r)
    assert(math.abs(l)<=1.000001)
    for f,sum in pairs(bins) do bins[f]=sum+l*math.cos(f*t)*20/rate end
  end
  near(bins[780],0.5); near(bins[1220],0.5); near(bins[1000],0)
  adjust(2000,0)
  for i=1,rate/4 do l,r=ring(0.5,-0.25) end
  near(l,0.5); near(r,-0.25)
  print(rate,"Swirl and Bonbon OK")
end
