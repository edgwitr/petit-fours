-- Run from the repository root with lua tests/studio.lua.
local frame,key,selected,opened,theme,blocks=nil,0,0,nil,"",0
local chain={}
local function noop() end
gfx={w=720,h=720,mouse_x=0,mouse_y=0,mouse_cap=0,mouse_wheel=0,
  init=noop,setfont=noop,rect=noop,drawstr=noop,set=noop,update=noop,
  getchar=function() return key end}
reaper={
  defer=function(f) frame=f end, time_precise=os.clock,
  GetExtState=function() return theme end,SetExtState=function(_,_,v) theme=v end,
  CountSelectedTracks=function() return selected end,GetSelectedTrack=function() return chain end,
  GetTrackGUID=tostring,GetTrackName=function() return true,"Test" end,
  GetMediaTrackInfo_Value=function() return 1 end,
  Undo_BeginBlock2=function() blocks=blocks+1 end,
  Undo_EndBlock2=function() blocks=blocks-1 end,
  TrackFX_GetCount=function(t) return #t end,
  TrackFX_GetInstrument=function(t) return t[1] and t[1].instrument and 0 or -1 end,
  TrackFX_AddByName=function(t,name,_,mode)
    local i=mode==-1000 and 1 or #t+1
    table.insert(t,i,{name=name,instrument=mode==-1000,on=true})
    return i-1
  end,
  TrackFX_Show=function(t,i) opened=t[i+1].name end,
  TrackFX_GetFXName=function(t,i) return true,t[i+1].name end,
  TrackFX_GetEnabled=function(t,i) return t[i+1].on end,
  TrackFX_SetEnabled=function(t,i,on) t[i+1].on=on end
}
local plan,racks,ports,catalog,controls,compileLanes=dofile("Actions/Petit Fours Studio.lua")
local function tick(k)
  key=k and k:byte() or 0
  frame()
  assert(blocks==0)
end
tick("1")
selected=2
tick("9")
assert(#chain==0)
selected=1
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=77,175+5*math.max(26,math.floor((gfx.h-197)/math.ceil(#catalog/2))),1
tick()
tick()
assert(#chain==1 and opened=="JS: petit-fours/mousse.jsfx")
gfx.mouse_cap=0
tick("1")
tick("2")
assert(#chain==2 and opened=="JS: petit-fours/sprout.jsfx")
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=663,198,1
tick()
assert(not chain[1].on and chain[2].on)
gfx.mouse_cap=0
tick("b")
assert(chain[1].on)
tick("8")
tick("b")
assert(not chain[3].on)
tick("t")
assert(theme=="cream")
print("Studio OK")

local links={}
reaper.TrackFX_Delete=function(t,i) table.remove(t,i+1) end
reaper.TrackFX_SetNamedConfigParm=function() return false end
tick("r")
assert(#chain==3)
reaper.TrackFX_SetNamedConfigParm=function(t,i,key,value)
  links[i.."."..key]=value
  return true
end
tick("r")
assert(#chain==6 and opened=="JS: petit-fours/glaze.jsfx")
for _,key in ipairs({"4.param.2.","5.param.3."}) do
  assert(links[key.."plink.effect"]=="3")
  assert(links[key.."plink.param"]=="0")
  assert(links[key.."plink.active"]=="1")
end
print("Lagoon OK")
tick("s")
assert(#chain==9 and chain[8].name=="JS: petit-fours/sift.jsfx")
assert(links["7.param.0.plink.effect"]=="6")
assert(links["8.param.2.plink.effect"]=="6")
tick("f")
assert(#chain==10 and opened==chain[8].name)
print("Silk OK")
tick("d")
assert(#chain==13 and chain[12].name=="JS: petit-fours/press.jsfx")
assert(links["11.param.1.plink.effect"]=="10")
assert(links["12.param.0.plink.param"]=="2")
tick("c")
assert(#chain==14 and opened==chain[12].name)
print("Fudge OK")

local graph=racks[1][1]
-- Insert a second copy before both destinations. Existing wires follow IDs.
table.insert(graph.nodes,2,{id="other",kind="ripple"})
local routes=plan(graph)
assert(routes[1].target==2 and routes[2].target==3)
table.insert(graph.nodes,2,{id="second",kind="glaze"})
graph.links[1].from="second"
assert(plan(graph)[1].source==1)
local function reject(obj,key,value)
  local prev=obj[key]
  obj[key]=value
  assert(not pcall(plan,graph))
  obj[key]=prev
end
reject(graph.nodes[2],"id","m")
reject(graph.nodes[3],"kind","unknown")
reject(graph.links[1],"to","missing")
reject(graph.links[1],"input","missing")
reject(graph.links[1],"scale",0/0)
reject(graph.links[1],"from","room")
reject(graph.links,2,graph.links[1])
print("Rack graph OK")
reaper.TrackFX_GetNumParams=function() return 40 end
reaper.TrackFX_GetNamedConfigParm=function(t,i,key)
  if key=="fx_ident" then return true,t[i+1].name end
  return true,links[i.."."..key] or "0"
end
tick("l")
tick("a")
assert(links["1.param.1.plink.active"]==nil)
-- Skip Popcorn feedback, tone and mix before the first linked rack.
tick("j"); tick("j"); tick("j")
tick("j")
tick("j")
tick("a")
assert(links["4.param.0.plink.param"]=="0")
tick("-")
assert(tonumber(links["4.param.0.plink.scale"])==0.95)
tick("x")
assert(links["4.param.0.plink.active"]=="0")
tick("a")
assert(links["4.param.0.plink.scale"]=="0.5")
print("Links OK")
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=598,363,1
tick()
assert(tonumber(links["4.param.0.plink.scale"])==0.55)

-- Failed writes must preserve the exact values present before the edit.
gfx.mouse_cap=0
local prefix="4.param.0."
local write=reaper.TrackFX_SetNamedConfigParm
local original={["mod.baseline"]="0.23",["plink.offset"]="0.12",["plink.scale"]="0.72",
  ["plink.effect"]="1",["plink.param"]="3",["plink.active"]="0"}
for field,value in pairs(original) do links[prefix..field]=value end
for fail=1,6 do
  local calls=0
  reaper.TrackFX_SetNamedConfigParm=function(...)
    calls=calls+1
    if calls==fail then
      if fail%2==0 then error("host failure") end
      return false
    end
    return write(...)
  end
  tick("a")
  assert(calls==2*fail-1)
  for field,value in pairs(original) do assert(links[prefix..field]==value,field) end
end
local reads=reaper.TrackFX_GetNamedConfigParm
local writes=0
reaper.TrackFX_SetNamedConfigParm=function(...) writes=writes+1; return write(...) end
reaper.TrackFX_GetNamedConfigParm=function(t,i,key)
  if key=="param.0.plink.offset" then return false,"" end
  return reads(t,i,key)
end
tick("a")
assert(writes==0)
reaper.TrackFX_GetNamedConfigParm=reads
links[prefix.."plink.active"]="1"
for _,field in ipairs({"lfo.active","acs.active","plink.scale","plink.effect"}) do
  links[prefix.."plink.effect"]="3"
  links[prefix..field]=field=="plink.scale" and "-0.5" or "1"
  tick("a"); tick("-"); tick("x")
  assert(writes==0,field)
  links[prefix..field]=original[field]
end
print("Link rollback and external modulation OK")

-- Verify the actual JSFX headers, independently of mocked REAPER calls.
local shortcuts={u=true,n=true,t=true,l=true,j=true,k=true,b=true}
for _,pair in ipairs(racks) do
  local key=pair[2]:lower()
  assert(not shortcuts[key],key)
  shortcuts[key]=true
end
local seen={}
for _,item in ipairs(catalog) do
  local name,kind,key=item[1],item[3],item[4]
  assert(not seen[kind] and not shortcuts[key],kind)
  seen[kind],shortcuts[key]=true,true
  local path="Effects/"..kind..".jsfx"
  local params,desc={},nil
  local function readControl(line)
    local id,label=line:match('^control%((%d+),"([^"]+)"')
    if not id then id,label=line:match('^voice_slider%((%d+),[%w_]+,"([^"]+)"') end
    if id then params[tonumber(id)-1]=label:match("^(%S+)") end
    local theme=line:match("^theme%((%d+)%)")
    if theme then params[tonumber(theme)-1]="Theme" end
  end
  for line in io.lines(path) do
    desc=desc or line:match("^desc:Petit Fours %- (.+)")
    readControl(line)
    local lib=line:match('include%("(recipe%-[^"]+)"')
    if lib=="recipe-"..kind..".jsfx-inc" then for row in io.lines("Effects/"..lib) do readControl(row) end end
  end
  assert(desc==name,path)
  if controls[kind] then assert(params[controls[kind]]=="Theme",kind) end
  local spec=ports[kind]
  if spec then
    local taken={}
    for port,index in pairs(spec.input or spec.out or {}) do
      assert(not taken[index],kind.." duplicate port")
      taken[index]=true
      assert(params[index] and params[index]:lower()==port:lower(),kind.." / "..port)
    end
  end
end
for id in pairs(ports) do assert(seen[id],id) end
print("JSFX ports and Studio shortcuts OK")
tick("l")
tick("w")
assert(opened=="JS: petit-fours/swirl.jsfx")
tick("m")
assert(opened=="JS: petit-fours/bonbon.jsfx")

-- Third-party files with matching names must never become link targets.
local function probe(source,dest)
  chain={{name=source,on=true},{name=dest,on=true}}
  selected=0; tick()
  selected=1; tick()
  writes=0
  tick("a")
  return writes
end
tick("l")
assert(probe("other/glaze.jsfx","petit-fours/sift.jsfx")==0)
assert(probe("petit-fours/glaze.jsfx","other/sift.jsfx")==0)
assert(probe("petit-fours/glaze.jsfx","not-petit-fours/sift.jsfx")==0)
assert(probe("petit-fours/glaze.jsfx","petit-fours/sift.jsfx")>0)
print("Module namespace OK")

tick("l")
local storage,choice={},5
gfx.showmenu=function() return choice end
reaper.GetUserInputs=function() return true,"試作" end
reaper.GetExtState=function(_,key) return storage[key] or "" end
reaper.SetExtState=function(_,key,v) storage[key]=v end
reaper.TrackFX_GetParamNormalized=function(t,i,p) return (i+p+1)/10 end
reaper.TrackFX_SetParamNormalized=function(t,i,p,v) t[i+1][p]=v; return true end
chain,links={},{}
tick("g"); tick("f"); tick("b")
tick("l"); tick("a"); tick("-"); tick("l")
tick("u")
assert(storage.rack1 and storage.rack1:match("試作"))
choice=1
tick("u")
assert(#chain==4 and not chain[4].on and chain[4][0]==0.2)
assert(links["3.param.0.plink.effect"]=="2")
assert(tonumber(links["3.param.0.plink.scale"])==0.45)
local saved=storage.rack1
choice=5
links["3.param.0.lfo.active"]="1"
tick("u")
assert(storage.rack1==saved)
storage.rack1=saved:sub(1,-5)
choice=1
tick("u")
assert(#chain==4)
print("User rack round trip OK")

-- A fresh REAPER parameter has no readable modulation fields yet.
chain,links={},{}
local originalRead=reaper.TrackFX_GetNamedConfigParm
reaper.TrackFX_GetNamedConfigParm=function(t,i,key)
  if key:match("^param%.0%.") and not links[i..".param.0.plink.active"] then return false,"" end
  return originalRead(t,i,key)
end
tick("v"); tick("f"); tick("l"); tick("a"); tick("l")
assert(links["1.param.0.plink.param"]=="5")
choice=6; tick("u")
assert(storage.rack2:match("1Out"))
choice=2; tick("u")
assert(#chain==4 and links["3.param.0.plink.effect"]=="2" and links["3.param.0.plink.param"]=="5")
print("Milk first link and recall OK")

chain,links={},{}
tick("o"); tick("i")
assert(chain[1].name=="JS: petit-fours/cinnamon.jsfx")
assert(chain[2].name=="JS: petit-fours/flour.jsfx")
print("Generator stacking OK")
chain,links={},{}
tick("v"); tick("o")
assert(opened=="JS: petit-fours/cinnamon.jsfx")
tick("l"); tick("a"); tick("l")
assert(links["1.param.0.plink.param"]=="5")
print("Milk to Cinnamon OK")

local channels=2
reaper.GetMediaTrackInfo_Value=function(_,key) return key=="I_NCHAN" and channels or 1 end
reaper.SetMediaTrackInfo_Value=function(_,key,n) assert(key=="I_NCHAN"); channels=n; return true end
chain,links={},{}
tick("v"); tick("p"); assert(channels==4)
channels=8; tick("e"); tick("x"); tick("a"); assert(channels==8)
assert(chain[5].name=="JS: petit-fours/salt.jsfx")
print("Parallel routing channels OK")
for _,item in ipairs({{"y",5},{"h",5},{"q",2},{"=",2}}) do
  chain,links={},{}
  tick(item[1]); tick("a"); tick("l"); tick("a"); tick("l")
  assert(links["1.param.0.plink.param"]==tostring(item[2]))
end
chain,links={},{}
tick("v"); tick("z"); tick(","); tick("a"); tick("l")
tick("a"); tick("j"); tick("a"); tick("a")
assert(links["1.param.1.plink.effect"]=="0" and links["2.param.0.plink.effect"]=="1")
tick("l")
print("Standalone oscillator, envelope, steps, curves and chained modulators OK")

chain,links={},{}
tick("."); tick("1")
assert(#chain==1 and chain[1].name=="JS: petit-fours/bloom.jsfx")
print("Bloom instrument OK")

for _,pair in ipairs({{"[",4},{"]",9}}) do
  chain,links={},{}
  tick(pair[1]); tick("f"); tick("l"); tick("a"); tick("l")
  assert(links["1.param.0.plink.param"]==tostring(pair[2]))
end
print("Follower and MSEG ports OK")

local function pins(t,i,side,pin,low,high)
  local slot=side*2+pin+1
  local fx=t[i+1]
  fx.maps=fx.maps or {1,2,1,2}
  if low then fx.maps[slot]=low; return true end
  return fx.maps[slot],0
end
reaper.TrackFX_GetPinMappings=pins
reaper.TrackFX_SetPinMappings=pins
local graph2=compileLanes({{"sift","ripple"},{"mousse"}},false)
assert(#graph2.nodes==4 and not graph2.nodes[4].laneB)
graph2.nodes[4].laneB=true
assert(not pcall(plan,graph2))
assert(not pcall(compileLanes,{{"bloom"},{}},true))
chain,links,channels={},{},2
local function enter() tick(string.char(13)) end
tick("\t"); enter()
assert(channels==4 and #chain==6 and chain[6][0]==0.5)
assert(#chain[5].maps==4)
for i,mask in ipairs({4,8,4,8}) do assert(chain[5].maps[i]==mask) end
choice=7; tick("u")
assert(storage.rack3 and storage.rack3:find("mousse@B"))
chain,links,channels={},{},2
choice=3; tick("u")
assert(channels==4 and #chain==6 and chain[5].maps[2]==8)
tick("\t"); enter()
assert(#chain==6 and channels==4)
chain,links,channels={},{},2
reaper.TrackFX_SetPinMappings=function() return false end
enter()
assert(#chain==0 and channels==2)
local function press(x,y)
  gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=x,y,1
  tick(); gfx.mouse_cap=0; tick()
end
press(45,134); enter()
assert(#chain==4 and channels==2)
print("Lane routing, recall, channel protection and rollback OK")
chain,links,channels={},{},2
tick("\t")
choice=2; press(35,230) -- move Sift below Ripple
choice=3; press(35,230) -- move Ripple to B after Mousse
choice=4; press(425,230) -- remove Mousse
choice=1; press(35,275) -- add first effect after Sift
enter()
assert(#chain==4 and chain[2].name:find("sift") and chain[3].name:find("crumb") and chain[4].name:find("ripple"))
print("Lane editing OK")

-- The last catalog row must be reachable without enlarging a 720px window.
chain={}
gfx.mouse_x,gfx.mouse_y=80,420
for i=1,3 do gfx.mouse_wheel=-120; tick() end
press(230,669)
assert(opened=="JS: petit-fours/toffee.jsfx",opened)
press(270,200)
press(230,669)
assert(opened=="JS: petit-fours/palmier.jsfx",opened)
print("Catalog scrolling OK")
chain={}
gfx.mouse_x,gfx.mouse_y,gfx.mouse_wheel=80,420,-120
tick(); gfx.mouse_wheel=-120; tick()
press(77,669)
assert(#chain==1 and opened=="JS: petit-fours/biscuit.jsfx",opened)
print("Biscuit instrument OK")

chain={}
for i=1,#catalog do gfx.mouse_wheel=-120; tick() end
press(77,669)
assert(opened=="JS: petit-fours/cutter.jsfx",opened)
for i=1,2 do gfx.mouse_wheel=120; tick() end
press(77,669)
assert(opened=="JS: petit-fours/meringue.jsfx",opened)
press(230,642)
assert(opened=="JS: petit-fours/parfait.jsfx",opened)
print("Both meters reachable")

local hint
gfx.drawstr=function(text) if gfx.y==gfx.h-27 then hint=text end end
reaper.time_precise=function() return 1e6 end
gfx.mouse_x,gfx.mouse_y=77,669
tick()
assert(hint=="Meringue   /   LUFS + true peak",hint)
print("Compact catalog hover hint OK")
chain={}
tick("J")
assert(#chain==1 and opened=="JS: petit-fours/patisserie.jsfx" and chain[1].instrument)
tick("J")
assert(#chain==1)
print("Patisserie insertion and instrument guard OK")

local lines=plan({
  nodes={{id="p",kind="pearl"},{id="w",kind="whisk"},{id="c",kind="cutter"},{id="o",kind="cinnamon"},{id="a",kind="salt"}},
  links={{from="p",output="Tune",to="o",input="tune",scale=1},
         {from="w",output="Out",to="c",input="signal",scale=1},
         {from="c",output="Out",to="a",input="gain",scale=1}}})
assert(lines[1].output==7 and lines[1].input==1)
assert(lines[2].output==4 and lines[2].input==0)
assert(lines[3].output==5 and lines[3].input==0)
print("Standalone pitch and gate links OK")
