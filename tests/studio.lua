-- Run from the repository root with lua tests/studio.lua.
local frame,key,selected,opened,theme,blocks=nil,0,0,nil,"",0
local chain={}
local function noop() end
gfx={w=720,h=668,mouse_x=0,mouse_y=0,mouse_cap=0,mouse_wheel=0,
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
local plan,racks,ports,catalog=dofile("Actions/Petit Fours Studio.lua")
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
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=77,421,1
tick()
tick()
assert(#chain==1 and opened=="JS: petit-fours/halo.jsfx")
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
reaper.TrackFX_GetNumParams=function() return 10 end
reaper.TrackFX_GetNamedConfigParm=function(t,i,key)
  if key=="fx_ident" then return true,t[i+1].name end
  return true,links[i.."."..key] or "0"
end
tick("l")
tick("a")
assert(links["1.param.1.plink.active"]==nil)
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
gfx.mouse_x,gfx.mouse_y,gfx.mouse_cap=598,237,1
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
local shortcuts={n=true,t=true,l=true,j=true,k=true,b=true}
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
  for line in io.lines(path) do
    desc=desc or line:match("^desc:Petit Fours %- (.+)")
    local id,label=line:match("^slider(%d+):.*>%-?([^%(]+)")
    if id then params[tonumber(id)-1]=label:match("^(%S+)") end
  end
  assert(desc==name,path)
  local spec=ports[kind]
  if spec then
    local taken={}
    for port,index in pairs(spec.input or spec.out) do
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
assert(opened=="JS: petit-fours/chime.jsfx")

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
