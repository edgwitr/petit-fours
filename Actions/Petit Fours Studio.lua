-- Petit Fours Studio. Standalone Lua ReaScript for REAPER 7.
local r,g = reaper,gfx
-- BEGIN MODULES
-- Keep these entries in sync with the Studio lines in the JSFX headers.
local catalog,roles,controls,ports={},{},{},{}
local function register(item,role,count,spec)
  catalog[#catalog+1]=item
  roles[item[3]],controls[item[3]],ports[item[3]]=role,count,spec
end
register({"Sprout","Poly synth","sprout","1"},"instrument",nil,{})
register({"Mint","Stereo synth","mint","2"},"instrument",nil,{})
register({"Patisserie","Modular synth","patisserie","J"},"instrument",nil,{})
register({"Flour","Noise layer","flour","i"},"layer",7,{input={sustain=4}})
register({"Crumb","Bitcrusher","crumb","3"},"fx",3,{input={bits=0,mix=2}})
register({"Caramel","Drive","caramel","4"},"fx",5,{input={drive=0,mix=3}})
register({"Twist","Phaser","twist","5"},"fx",4,{input={rate=0,center=1,sweep=2,mix=3}})
register({"Turntable","Pan + tremolo","turntable","6"},"fx",4,{input={depth=0,cycle=3}})
register({"Ripple","Chorus","ripple","7"},"fx",3,{input={rate=0,depth=1,mix=2}})
register({"Popcorn","Sync delay","popcorn","8"},"fx",5,{input={feedback=1,tone=2,mix=4}})
register({"Mousse","Reverb","mousse","9"},"fx",4,{input={decay=1,mix=3}})
register({"Pinch","Gain","pinch","0"},"fx",1,{input={gain=0}})
register({"Spatula","Stereo + meter","spatula","-"},"fx",7,{input={gain=0,width=1}})
register({"Glaze","Macro source","glaze","g"},"source",4,{out={A=0,B=1,C=2,D=3}})
register({"Sift","Stereo filter","sift","f"},"fx",4,{input={cutoff=0,resonance=1}})
register({"Press","Compressor","press","c"},"fx",7,{input={ratio=1,mix=5}})
register({"Swirl","Stereo rotation","swirl","w"},"fx",2,{input={mix=1}})
register({"Bonbon","Ring modulation","bonbon","m"},"fx",2,{input={frequency=0,mix=1}})
register({"Milk","LFO source","milk","v"},"source",4,{out={Out=5}})
register({"Cinnamon","Wavetable","cinnamon","o"},"layer",7,{input={position=0,sustain=4,tune=1}})
register({"Salt","VCA","salt","a"},"fx",1,{input={gain=0}})
register({"Flake","Split","flake","p"},"bus",1,{input={copy=0}})
register({"Batter","Mixer","batter","e"},"bus",2,{input={a=0,b=1}})
register({"Fold","Crossfade","fold","x"},"bus",1,{input={blend=0}})
register({"Yeast","MIDI ADSR","yeast","h"},"source",4,{out={Out=5}})
register({"Sprinkle","Random / hold","sprinkle","z"},"source",3,{input={input=1},out={Out=4}})
register({"Wafer","Step","wafer","q"},"source",1,{out={Out=2}})
register({"Icing","Draw LFO","icing","="},"source",1,{out={Out=2}})
register({"Ratio","Mod math","ratio",","},"source",3,{input={a=0,b=1},out={Out=4}})
register({"Bloom","Stereo FM synth","bloom","."},"instrument",nil,{input={cutoff=12,output=15,drive=32,chorus=33,delay=34}})
register({"Syrup","Follower","syrup","["},"source",3,{out={Out=4}})
register({"Peel","MIDI MSEG","peel","]"},"source",8,{out={Out=9}})
register({"Slice","SAMPLER","slice","/"},"sample",3,{input={start=0,position=4,level=2}})
register({"Granita","Grain sampler","granita",";"},"sample",4,{input={position=0,level=2}})
register({"Assort","Stereo FX rack","assort","'"},"rack",nil,{input={mix=2}})
register({"Charlotte","Rack synth","charlotte","`"},"instrument",nil,{})
register({"Coulis","Single-band EQ","coulis","!"},"fx",4,{input={frequency=0,gain=1,q=2}})
register({"Shell","Gate / Expander","shell","@"},"fx",7,{input={threshold=0,range=1,attack=3,release=5}})
register({"Crown","Peak Limiter","crown","#"},"fx",3,{input={input=0,ceiling=1,release=2}})
register({"Shard","Clipper","shard","$"},"fx",3,{input={input=0,ceiling=1,softness=2}})
register({"Flan","Flanger","flan","%"},"fx",4,{input={rate=0,depth=1,mix=2,feedback=3}})
register({"Jelly","Vibrato","jelly","^"},"fx",3,{input={rate=0,depth=1,mix=2}})
register({"Honeycomb","Comb","honeycomb","&"},"fx",3,{input={frequency=0,feedback=1,mix=2}})
register({"Palmier","Wavefolder","palmier","*"},"fx",4,{input={drive=0,round=1,mix=2,tone=3}})
register({"Cassata","Wow + Flutter","cassata","("},"fx",4,{input={rate=0,wow=1,mix=2,flutter=3}})
register({"Toffee","Tape","toffee",")"},"fx",4,{input={drive=0,emphasis=1,mix=2,tone=3}})
register({"Biscuit","Drum machine","biscuit","+"},"instrument",nil,{input={kick=0,snare=1,clap=2,tune=11,level=12}})
register({"Strudel","Crossover","strudel","_"},"fx",3,{input={split=0,low=1,high=2}})
register({"Nougat","Two-band comp","nougat",":"},"fx",5,{input={split=0,bass=1,treble=2,ratio=3,release=4}})
register({"Quince","Dynamic EQ","quince","<"},"fx",4,{input={frequency=0,threshold=1,range=2,q=3}})
register({"Sherbet","De-esser","sherbet",">"},"fx",3,{input={split=0,threshold=1,range=2}})
register({"Brittle","Transient","brittle","?"},"fx",3,{input={attack=0,sustain=1,mix=2}})
register({"Domino","M/S matrix","domino","{"},"fx",2,{input={first=0,second=1}})
register({"Fondant","Mono bass","fondant","}"},"fx",2,{input={split=0,amount=1}})
register({"Taffy","Stereo delay","taffy","~"},"fx",2,{input={left=0,right=1}})
register({"Madeleine","ms delay","madeleine","M"},"fx",3,{input={time=0,feedback=1,mix=2}})
register({"Millefeuille","Multi tap","millefeuille","L"},"fx",6,{input={early=0,feedback=1,mix=2,middle=3,late=4,spread=5}})
register({"Tatin","Reverse","tatin","T"},"fx",3,{input={slice=0,feedback=1,mix=2}})
register({"Macaron","Pitch shift","macaron","A"},"fx",3,{input={pitch=0,window=1,mix=2}})
register({"Fizz","Freq shift","fizz","F"},"fx",2,{input={shift=0,mix=1}})
register({"Opera","Harmony","opera","D"},"fx",5,{input={voicea=0,voiceb=1,mix=2,window=3,balance=4}})
register({"Pralinette","Repeat","pralinette","P"},"fx",3,{input={length=0,hold=1,mix=2}})
register({"Gelato","Freeze","gelato","G"},"fx",4,{input={slice=0,hold=1,mix=2,pitch=3}})
register({"Confetti","Live grains","confetti","C"},"fx",5,{input={size=0,pitch=1,mix=2,lookback=3,scatter=4}})
register({"Chime","Resonator","chime","H"},"fx",3,{input={root=0,focus=1,mix=2}})
register({"Eclair","Formant","eclair","E"},"fx",4,{input={vowel=0,focus=1,mix=2,shift=3}})
register({"Roulade","Rotary","roulade","R"},"fx",4,{input={speed=0,depth=1,mix=2,split=3}})
register({"Brioche","Amp","brioche","B"},"fx",5,{input={drive=0,tone=1,mix=2,bias=3,output=4}})
register({"Chantilly","Vocoder","chantilly","V"},"fx",5,{input={pitch=0,release=1,mix=2,key=3,output=4}})
register({"Ganache","Convolution","ganache","O"},"fx",3,{input={model=0,trim=1,mix=2}})
register({"Skim","DC cut","skim","S"},"fx",2,{input={cutoff=0,mix=1}})
register({"Decaf","Hum removal","decaf","K"},"fx",4,{input={mains=0,focus=1,mix=2,harmonics=3}})
register({"Clarify","Noise reduction","clarify","Q"},"fx",4,{input={threshold=0,range=1,mix=2,release=3}})
register({"Parfait","Spectrum","parfait","I"},"meter",2,{input={floor=0}})
register({"Meringue","LUFS + true peak","meringue","U"},"meter",1,{input={target=0}})
register({"Sugar","Oscillator","sugar","y"},"source",4,{out={Out=5}})
register({"Pearl","Quantizer","pearl","Y"},"source",5,{input={input=0,center=1,span=2},out={Out=6,Tune=7}})
register({"Whisk","Clock","whisk","W"},"source",3,{input={cycle=0,width=1},out={Out=4}})
register({"Cutter","Comparator","cutter","X"},"source",4,{input={signal=0,ref=1,threshold=2},out={Out=5}})
register({"Tiramisu","Multisampler","tiramisu","Z"},"instrument",nil,{input={output=0}})
-- END MODULES
local names={}
for i,item in ipairs(catalog) do
  names[i]="JS: petit-fours/"..item[3]..".jsfx"
end
local dark={0x20191b,0x30262a,0xffefe0,0xcbb6ac,0x72e9c4,0xffb766,0x48383c}
local light={0xfff8ec,0xf4e7d8,0x382524,0x715956,0x0c6754,0x9f4915,0xe4cebd}
local theme=r.GetExtState("PetitFoursStudio","theme")=="cream" and light or dark
local status,untilTime="",0
local function message(text)
  status,untilTime=text,r.time_precise()+3
end
local function toggleTheme()
  theme=theme==dark and light or dark
  r.SetExtState("PetitFoursStudio","theme",theme==light and "cream" or "cocoa",true)
end

-- Resolve targets every frame. Never carry track pointers through defer.
local function target()
  local n=r.CountSelectedTracks(0)
  if n~=1 then return nil,n==0 and "Select a track" or "Select just one track" end
  local t=r.GetSelectedTrack(0,0)
  local _,name=r.GetTrackName(t)
  return t,string.format("%02d   %s",r.GetMediaTrackInfo_Value(t,"IP_TRACKNUMBER"),name)
end
local function change(label,fn)
  r.Undo_BeginBlock2(0)
  local ok,result=pcall(fn)
  r.Undo_EndBlock2(0,"Petit Fours - "..label,-1)
  if not ok then message(tostring(result)); return end
  return result
end
local function newTrack()
  change("Create track",function()
    local index=r.CountTracks(0)
    r.InsertTrackAtIndex(index,true)
    local t=r.GetTrack(0,index)
    if t then r.SetOnlyTrackSelected(t); r.TrackList_AdjustWindows(false) end
  end)
end
local function show(t,i)
  r.TrackFX_Show(t,i,3)
end
local function ensureChannels(t,kind)
  if roles[kind]=="bus" and r.GetMediaTrackInfo_Value(t,"I_NCHAN")<4 then
    assert(r.SetMediaTrackInfo_Value(t,"I_NCHAN",4),"Cannot enable channels 3/4")
  end
end
local function insert(t,i)
  if not t then return end
  local item=catalog[i]
  local instrument=roles[item[3]]=="instrument"
  if instrument and r.TrackFX_GetInstrument(t)>=0 then
    message("Instrument already present. Choose a new track.")
    return
  end
  local ix=change("Add "..item[1],function()
    local index=r.TrackFX_AddByName(t,names[i],false,instrument and -1000 or -1)
    if index>=0 then ensureChannels(t,item[3]) end
    return index
  end)
  if not ix then return end
  if ix<0 then message("FX not found: "..item[1]); return end
  show(t,ix)
  return ix
end
local function node(id,kind) return {id=id,kind=kind} end
local function wire(from,output,to,input,scale)
  return {from=from,output=output,to=to,input=input,scale=scale}
end
local function plan(graph)
  local index,used,links={},{},{}
  assert(#graph.nodes>0,"Empty rack")
  local split=false
  for i,n in ipairs(graph.nodes) do
    assert(type(n.id)=="string" and n.id~="" and not index[n.id],"Invalid node ID")
    assert(ports[n.kind],"Unknown module")
    if n.kind=="flake" then split=true end
    if n.laneB then assert(split and roles[n.kind]=="fx","Invalid lane B") end
    if n.kind=="fold" or n.kind=="batter" then split=false end
    index[n.id]=i
    used[n.id]={}
  end
  for _,w in ipairs(graph.links) do
    local a,b=index[w.from],index[w.to]
    assert(a and b,"Missing node")
    assert(a<b,"Only forward links supported")
    local src,dst=ports[graph.nodes[a].kind].out,ports[graph.nodes[b].kind].input
    assert(src and src[w.output] and dst and dst[w.input],"Unknown port")
    assert(not used[w.to][w.input],"Input already linked")
    assert(type(w.scale)=="number" and w.scale>=0 and w.scale<=1,"Invalid depth")
    used[w.to][w.input]=true
    links[#links+1]={source=a-1,output=src[w.output],target=b-1,input=dst[w.input],scale=w.scale}
  end
  return links
end
local lagoon={name="Lagoon",nodes={node("m","glaze"),node("wave","ripple"),node("room","mousse")},
  links={wire("m","A","wave","mix",0.8),wire("m","A","room","mix",0.6),
    wire("m","B","wave","depth",1),wire("m","C","room","decay",1),wire("m","D","wave","rate",1)}}
local silk={name="Silk",nodes={node("m","glaze"),node("tone","sift"),node("wave","ripple")},
  links={wire("m","A","tone","cutoff",0.5),wire("m","A","wave","mix",0.65),
    wire("m","B","tone","resonance",0.75),wire("m","C","wave","depth",1),wire("m","D","wave","rate",1)}}
local fudge={name="Fudge",nodes={node("m","glaze"),node("comp","press"),node("color","caramel")},
  links={wire("m","A","comp","ratio",0.6),wire("m","B","comp","mix",1),
    wire("m","C","color","drive",0.5),wire("m","D","color","mix",1)}}
local racks={{lagoon,"R"},{silk,"S"},{fudge,"D"}}
local ids={}
for i,item in ipairs(catalog) do ids[item[3]]=i end
local function kindAt(t,i)
  local _,ident=r.TrackFX_GetNamedConfigParm(t,i,"fx_ident")
  local path=(ident or ""):lower():gsub("\\","/"):gsub("^js:%s*","")
  return ("/"..path):match("/petit%-fours/([%w_]+)%.jsfx$")
end
local function portName(map,index)
  for name,id in pairs(map or {}) do if id==index then return name end end
end
-- Compile the two lists into the same nodes used by saved and factory racks.
-- A parallel pair owns 3/4 between Flake and Fold. Empty lanes pass dry audio.
local function compileLanes(lanes,parallel)
  local graph={name=parallel and "Parallel" or "Serial",nodes={},links={}}
  local function append(kind,b)
    local n=node(tostring(#graph.nodes+1),kind)
    n.laneB=b
    graph.nodes[#graph.nodes+1]=n
    return n
  end
  append("glaze")
  if parallel then append("flake") end
  for index,list in ipairs(lanes) do
    for _,kind in ipairs(list) do
      assert(roles[kind]=="fx","Stereo effects only")
      append(kind,parallel and index==2)
    end
  end
  if parallel then append("fold").values={0.5} end
  return graph
end
local function onLaneB(t,i)
  if not r.TrackFX_GetPinMappings then return false end
  local onB
  for side=0,1 do
    for pin=0,1 do
      local low,high=r.TrackFX_GetPinMappings(t,i,side,pin)
      if onB==nil then onB=low==4 end
      assert(high==0 and low==(onB and 4 or 1)*2^pin,"Unsupported pin routing")
    end
  end
  return onB
end
local function routeB(t,i)
  for side=0,1 do
    for pin=0,1 do
      assert(r.TrackFX_SetPinMappings(t,i,side,pin,4*2^pin,0),"Cannot route lane B")
    end
  end
  assert(onLaneB(t,i),"Lane B mapping failed")
end

local function capture(t,focus)
  local start=focus
  local sourceIndex
  while start>=0 and kindAt(t,start)~="glaze" do
    local spec=ports[kindAt(t,start)]
    if spec and spec.out then sourceIndex=start end
    start=start-1
  end
  if start<0 and sourceIndex then start=sourceIndex end
  assert(start>=0,"Select a modulation source or following effect")
  local data={}
  for i=start,r.TrackFX_GetCount(t)-1 do
    local kind=kindAt(t,i)
    if i>start and kind=="glaze" then break end
    assert(controls[kind],"Unsupported FX at "..(i+1)..". Nothing saved")
    local laneB=roles[kind]=="fx" and onLaneB(t,i)
    local fields={kind..(laneB and "@B" or ""),r.TrackFX_GetEnabled(t,i) and "1" or "0"}
    for p=0,controls[kind]-1 do
      local function read(key)
        local ok,v=r.TrackFX_GetNamedConfigParm(t,i,"param."..p.."."..key)
        if ok then return tonumber(v) end
      end
      assert(read("lfo.active")~=1 and read("acs.active")~=1,"External modulation")
      local value=string.format("%.12g",r.TrackFX_GetParamNormalized(t,i,p))
      if read("plink.active")==1 then
        local source=read("plink.effect")
        assert(source and source>=start and source<i,"External link")
        local output=portName(ports[kindAt(t,source)].out,read("plink.param"))
        assert(output and portName(ports[kind].input,p)
          and read("plink.offset")==0 and read("mod.baseline")==0,"External link")
        value=value..":"..(source-start+1)..output..":"..assert(read("plink.scale"))
      end
      fields[#fields+1]=value
    end
    data[#data+1]=table.concat(fields,",")
  end
  assert(#data>1,"Add an effect after the source")
  return table.concat(data,";")
end
-- ExtState holds data only. Decode and validate before touching the track.
local function decode(data)
  local graph={name="User",nodes={},links={}}
  for line in data:gmatch("[^;]+") do
    local tag,on,values=line:match("^([^,]+),([01]),(.+)$")
    local kind=tag:match("^(%w+)@B$") or tag
    local laneB=kind~=tag
    local id=tostring(#graph.nodes+1)
    assert(controls[kind] and (id=="1" and ports[kind].out or id~="1" and kind~="glaze"),"Invalid rack module")
    local n=node(id,kind)
    n.laneB=laneB
    n.enabled,n.values=on=="1",{}
    for field in values:gmatch("[^,]+") do
      local raw,source,output,scale=field:match("^([^:]+):(%d*)(%a+):([^:]+)$")
      local value=tonumber(raw or field)
      assert(value and value>=0 and value<=1,"Invalid control")
      if output then
        local input=portName(ports[kind].input,#n.values)
        graph.links[#graph.links+1]=wire(source=="" and "1" or source,output,id,input,tonumber(scale))
      end
      n.values[#n.values+1]=value
    end
    assert(#n.values==controls[kind],"Incomplete module")
    graph.nodes[#graph.nodes+1]=n
  end
  assert(#graph.nodes>1,"Empty rack")
  plan(graph)
  return graph
end
local function userRack(t,focus)
  local menu,slots={},{}
  for i=1,4 do
    local data=r.GetExtState("PetitFoursStudio","rack"..i)
    slots[i]=data
    local title=data:match("^([^|]+)|")
    menu[i]=(title and "Load " or "#Empty ")..i.."  "..(title or "")
    menu[i+4]="Save to "..i.."  "..(title or "")
  end
  g.x,g.y=260,48
  local choice=g.showmenu(table.concat(menu,"|"))
  if choice==0 then return end
  if choice<=4 then return decode(assert(slots[choice]:match("|(.+)"))) end
  local slot=choice-4
  local data=capture(t,focus)
  decode(data)
  local old=slots[slot]:match("^([^|]+)|")
  local ok,title=r.GetUserInputs((old and "Replace " or "Save ").."rack "..slot,1,"Name",old or "My rack")
  if not ok then return end
  assert(title:find("%S") and not title:find("[|<>#!%c]") and #title<=48,"Invalid name")
  local text=title.."|"..data
  assert(#text<3500,"Rack too large")
  r.SetExtState("PetitFoursStudio","rack"..slot,text,true)
  message("Saved "..title)
end
local function addRack(t,recipe)
  local valid,links=pcall(plan,recipe)
  if not valid then message(links); return end
  local start=r.TrackFX_GetCount(t)
  local channels=r.GetMediaTrackInfo_Value(t,"I_NCHAN")
  for _,n in ipairs(recipe.nodes) do
    if roles[n.kind]=="bus" and channels>2 then
      message("Use a stereo track. Channels 3/4 may already be in use.")
      return
    end
  end
  local function build()
    for _,n in ipairs(recipe.nodes) do
      local i=ids[n.kind]
      local fx=r.TrackFX_AddByName(t,names[i],false,-1)
      if fx<0 then
        error("Missing "..catalog[i][1],0)
      end
      ensureChannels(t,n.kind)
      if n.laneB then routeB(t,fx) end
      if n.values then
        for p,value in ipairs(n.values) do
          assert(r.TrackFX_SetParamNormalized(t,fx,p-1,value),"Cannot restore control")
        end
        if n.enabled~=nil then r.TrackFX_SetEnabled(t,fx,n.enabled) end
      end
    end
    for _,route in ipairs(links) do
      local fx,param=start+route.target,route.input
      local function set(k,v)
        assert(r.TrackFX_SetNamedConfigParm(t,fx,"param."..param.."."..k,tostring(v)),
          "Cannot link "..k)
      end
      set("mod.baseline",0)
      set("plink.effect",start+route.source)
      set("plink.param",route.output)
      set("plink.scale",route.scale)
      set("plink.active",1)
    end
  end
  local ix=change("Add "..recipe.name.." rack",function()
    local ok,err=pcall(build)
    if not ok then
      for i=r.TrackFX_GetCount(t)-1,start,-1 do r.TrackFX_Delete(t,i) end
      if channels==2 and r.GetMediaTrackInfo_Value(t,"I_NCHAN")==4 then
        r.SetMediaTrackInfo_Value(t,"I_NCHAN",channels)
      end
      error(err,0)
    end
    return start
  end)
  if ix then show(t,ix) end
  return ix
end
local function bypass(t,i)
  change("Toggle FX bypass",function()
    r.TrackFX_SetEnabled(t,i,not r.TrackFX_GetEnabled(t,i))
  end)
end

local function color(n)
  local c=theme[n]
  g.set(math.floor(c/65536)/255,math.floor(c/256)%256/255,c%256/255,1)
end
local function box(x,y,w,h,c)
  color(c); g.rect(x,y,w,h,1)
end
local function label(x,y,s,font,c,width)
  g.setfont(font); color(c); g.x=x; g.y=y
  if width then g.drawstr(s,0,x+width,y+32) else g.drawstr(s) end
end
local function hit(x,y,w,h)
  return g.mouse_x>=x and g.mouse_x<x+w and g.mouse_y>=y and g.mouse_y<y+h
end
local catalogOffset=0
local previous,first,focus,last=false,0,0,""
-- Stage all fields before writing. A failed edit must not undo unrelated
-- project changes or replace the whole track state.
local function applyLink(t,fx,prefix,fields)
  -- REAPER creates the modulation record lazily on first write.
  if fields[1][1]=="mod.baseline" and
     not r.TrackFX_GetNamedConfigParm(t,fx,prefix.."mod.baseline") and
     not r.TrackFX_GetNamedConfigParm(t,fx,prefix.."plink.active") then
    assert(r.TrackFX_SetNamedConfigParm(t,fx,prefix.."plink.active","0"),
      "Cannot initialize link")
  end
  local before={}
  for i,field in ipairs(fields) do
    local ok,v=r.TrackFX_GetNamedConfigParm(t,fx,prefix..field[1])
    if not ok or not tonumber(v) then
      error("Cannot read "..field[1]..". Link unchanged.",0)
    end
    before[i]=v
  end
  local function write(i,value)
    local ok,result=pcall(r.TrackFX_SetNamedConfigParm,t,fx,prefix..fields[i][1],tostring(value))
    return ok and result
  end
  for i,field in ipairs(fields) do
    if not write(i,field[2]) then
      local restored=true
      for j=i-1,1,-1 do
        if not write(j,before[j]) then restored=false end
      end
      if not restored then error("Incomplete link edit. Check REAPER Undo.",0) end
      error("Cannot edit "..field[1]..". Previous settings restored.",0)
    end
  end
end
local editing,cursor=false,1
local function linkList(t,key,click,w,h)
  local sources,rows={},{}
  for i=0,r.TrackFX_GetCount(t)-1 do
    local kind=kindAt(t,i)
    local spec=ports[kind]
    local previousSources=#sources
    if spec and spec.out then
      for j=0,r.TrackFX_GetNumParams(t,i)-1 do
        local port=portName(spec.out,j)
        if port then sources[#sources+1]={fx=i,param=j,name=(i+1).." "..catalog[ids[kind]][1].." "..port} end
      end
    end
    if spec and spec.input then
      local inputs={}
      for name,param in pairs(spec.input) do inputs[param]=name end
      for param=0,r.TrackFX_GetNumParams(t,i)-1 do
        if inputs[param] then
          rows[#rows+1]={fx=i,param=param,count=previousSources,
            name=(i+1).." "..catalog[ids[kind]][1].." / "..inputs[param]}
        end
      end
    end
  end
  label(26,118,"SOURCE",3,4)
  label(192,118,"DESTINATION",3,4)
  label(w-198,118,"DEPTH",3,4)
  if #rows==0 then label(26,162,"Add a source and a destination such as Sift.",1,4) end
  local n=math.floor((h-190)/42)
  local step=key==106 and 1 or key==107 and -1 or 0
  if g.mouse_wheel~=0 then step=g.mouse_wheel>0 and -1 or 1; g.mouse_wheel=0 end
  cursor=math.max(1,math.min(#rows,cursor+step))
  local top=1+math.floor((cursor-1)/n)*n
  for j=top,math.min(top+n-1,#rows) do
    local row=rows[j]
    local prefix="param."..row.param.."."
    local function get(k)
      local ok,v=r.TrackFX_GetNamedConfigParm(t,row.fx,prefix..k)
      if ok then return tonumber(v) end
    end
    local active=get("plink.active")==1
    local src,depth=0,get("plink.scale") or 1
    if active then
      local fx,param=get("plink.effect"),get("plink.param")
      for a=1,row.count do
        if sources[a].fx==fx and sources[a].param==param then src=a end
      end
    end
    local y=143+(j-top)*42
    local hot=hit(18,y,w-36,38)
    local pressed=hot and click
    if pressed then cursor=j end
    box(18,y,w-36,38,hot and 7 or 2)
    if cursor==j then box(18,y,3,38,5) end
    local locked=(active and (src==0 or depth<0 or depth>1))
      or get("lfo.active")==1 or get("acs.active")==1
    if locked then src=0 end
    local title=locked and "External" or src>0 and sources[src].name or row.count>0 and "+ Source" or "No source"
    label(26,y+10,title,1,src>0 and 5 or 4)
    label(192,y+10,row.name,1,3,w-407)
    if src>0 then
      label(w-204,y+10,"-",1,6)
      label(w-180,y+10,string.format("%.0f%%",100*depth),1,6)
      label(w-126,y+10,"+",1,6)
      label(w-86,y+11,"Unlink",3,4)
    end
    local cmd=cursor==j and key or 0
    if pressed then
      local x=g.mouse_x
      cmd=x<185 and 97 or x>=w-98 and 120 or x>=w-138 and 43 or x>=w-212 and x<w-174 and 45 or 0
    end
    local nextSrc
    if cmd==97 and row.count>0 and not locked then
      nextSrc=sources[src%row.count+1]
    end
    local adjust=cmd==43 or cmd==61 or cmd==45
    if nextSrc or src>0 and (adjust or cmd==120) then
      change("Edit macro link",function()
        local fields={}
        local function set(k,v) fields[#fields+1]={k,v} end
        if nextSrc then
          if not active then
            set("mod.baseline",0)
            set("plink.offset",0)
            set("plink.scale",0.5)
          end
          set("plink.effect",nextSrc.fx)
          set("plink.param",nextSrc.param)
          if not active then set("plink.active",1) end
        elseif adjust then
          set("plink.scale",math.max(0,math.min(1,depth+(cmd==45 and -0.05 or 0.05))))
        else set("plink.active",0) end
        applyLink(t,row.fx,prefix,fields)
      end)
      break
    end
  end
  label(18,h-48,string.format("%d / %d     J K   Select     A   Cycle source     - +   Depth     X   Unlink",math.min(cursor,#rows),#rows),3,4)
  if r.time_precise()<untilTime then label(18,h-26,status,3,6,w-32) end
end
local designing,parallel=false,true
local lanes={{"sift","ripple"},{"mousse"}}
local function laneEditor(t,key,click,w,h)
  local function button(x,y,width,title,active)
    local hover=hit(x,y,width,34)
    box(x,y,width,34,hover and 7 or 2)
    label(x+10,y+7,title,1,active and 5 or 3,width-16)
    return hover and click
  end
  if button(18,119,100,"Serial",not parallel) then parallel=false end
  if button(124,119,120,"Parallel",parallel) then parallel=true end
  if button(w-131,119,112,"Clear",false) then lanes={{},{}} end
  local width=math.floor((w-48)/2)
  local choices,kinds={},{}
  for _,item in ipairs(catalog) do
    if roles[item[3]]=="fx" then
      choices[#choices+1]=item[1].."   /   "..item[2]
      kinds[#kinds+1]=item[3]
    end
  end
  for lane,list in ipairs(lanes) do
    local x=18+(lane-1)*(width+12)
    label(x,177,lane==1 and "LANE A" or "LANE B",2,lane==1 and 5 or 6)
    label(x+105,183,parallel and (lane==1 and "1 / 2" or "3 / 4") or (lane==1 and "First" or "After A"),3,4)
    for j,kind in ipairs(list) do
      local y=218+(j-1)*47
      if button(x,y,width,("%02d    %s     /     %s"):format(j,catalog[ids[kind]][1],catalog[ids[kind]][2]),false) then
        g.x,g.y=x,y+34
        local cmd=g.showmenu("Move up|Move down|Send to other lane|Remove")
        if cmd==1 and j>1 then list[j],list[j-1]=list[j-1],kind
        elseif cmd==2 and j<#list then list[j],list[j+1]=list[j+1],kind
        elseif cmd==3 and #lanes[3-lane]<6 then
          table.insert(lanes[3-lane],table.remove(list,j))
        elseif cmd==4 then table.remove(list,j) end
        return
      end
    end
    local y=218+#list*47
    if #list<6 and button(x,y,width,"+ Add effect",true) then
      g.x,g.y=x,y+34
      local kind=kinds[g.showmenu(table.concat(choices,"|"))]
      if kind then list[#list+1]=kind end
      return
    end
  end
  label(18,h-133,parallel and "Glaze   /   Flake splits A + B   /   Fold blends both lanes at 50%" or
    "Glaze   /   Lane A   /   Lane B",1,3,w-36)
  label(18,h-104,"Click a row to reorder, switch lanes or remove. Empty lanes pass dry audio.",3,4,w-36)
  if button(18,h-75,142,"Back    Tab",false) then designing=false end
  if button(w-221,h-75,203,"Insert rack    Enter",true) or key==13 then
    if #lanes[1]+#lanes[2]==0 then message("Add at least one effect")
    else
      local ix=addRack(t,compileLanes(lanes,parallel))
      if ix then designing=false; focus,first=ix,ix end
    end
  end
  if r.time_precise()<untilTime then label(18,h-30,status,3,6,w-36) end
end

local function frame()
  local key=g.getchar()
  if key<0 or key==27 then return end
  local down=g.mouse_cap%2==1
  local click=down and not previous
  previous=down
  local t,name=target()
  local id=t and r.GetTrackGUID(t) or ""
  if id~=last then first,focus,last,cursor=0,0,id,1 end
  local w,h=g.w,g.h
  box(0,0,w,h,1)
  local minHeight=197+26*math.min(20,math.ceil(#catalog/2))
  if w<590 or h<minHeight then
    label(16,16,"Resize to 590 x "..minHeight.." or larger",1,3)
    g.update(); r.defer(frame); return
  end
  label(20,13,"PETIT FOURS",2,5)
  label(189,21,"STUDIO",3,4)
  local hot=hit(w-142,11,124,33)
  box(w-142,11,124,33,hot and 7 or 2)
  label(w-131,19,theme==dark and "Whipped Cream" or "Chocolat",3,3)
  if hot and click or key==116 then toggleTheme() end
  box(18,56,w-36,46,2)
  label(30,68,name,1,t and 3 or 6,w-185)
  hot=hit(w-152,56,134,46)
  label(w-141,71,"+  New track   N",3,hot and 6 or 5)
  if hot and click or key==110 then newTrack(); return r.defer(frame) end

  hot=hit(269,11,148,33)
  box(269,11,148,33,hot and 7 or 2)
  label(282,19,editing and "Back to Studio   L" or "Mod links   L",3,5)
  if key==108 or hot and click then editing=not editing; designing=false end
  if t and not editing and (key==9 or click and hit(151,106,122,30) and not designing) then designing=not designing end
  if designing and t then
    laneEditor(t,key,click,w,h)
    g.update(); r.defer(frame); return
  end
  if editing and t then
    linkList(t,key,click,w,h)
    g.update(); r.defer(frame); return
  end
  local split=math.floor(w*0.5)
  local cw=math.floor((split-26)/2)
  local lines=math.ceil(#catalog/2)
  local visible=math.min(lines,math.floor((h-197)/26))
  local rh=math.floor((h-197)/visible)
  local overflow=lines-visible
  if overflow>0 then
    local top=139+2*rh
    if g.mouse_wheel~=0 and hit(18,top,split-26,h-top) then
      catalogOffset=catalogOffset+(g.mouse_wheel>0 and -1 or 1)
      g.mouse_wheel=0
    end
    for i,arrow in ipairs({"Up","Down"}) do
      local x=split-96+(i-1)*43
      local hover=hit(x,top,40,23)
      box(x,top,40,23,hover and 7 or 2)
      label(x+4,top+4,arrow,3,5)
      if hover and click then catalogOffset=catalogOffset+(i==1 and -1 or 1) end
    end
  end
  catalogOffset=math.max(0,math.min(overflow,catalogOffset))
  label(19,117,"INSTRUMENTS",3,4)
  label(155,117,"+ Lanes   Tab",3,5)
  label(19,143+2*rh,"EFFECTS & MODULES",3,4)
  local rack
  hot=hit(w-116,106,98,30)
  label(w-110,117,"My racks  U",3,t and (hot and 6 or 5) or 4)
  if t and (key==117 or hot and click) then
    local ok,result=pcall(userRack,t,focus)
    if ok then rack=result else message(tostring(result):match("[^:]+$")) end
  end
  local rw=math.floor((w-split-28)/#racks)
  for i,pair in ipairs(racks) do
    local rx=split+10+(i-1)*rw
    hot=hit(rx,139,rw-4,32)
    box(rx,139,rw-4,32,hot and t and 7 or 2)
    label(rx+5,147,pair[1].name.."  "..pair[2],3,t and 5 or 4)
    if t and (hot and click or key==pair[2]:lower():byte()) then rack=pair[1] end
  end
  local action,description
  for i,item in ipairs(catalog) do
    local x=18+((i-1)%2)*cw
    local row=math.floor((i-1)/2)-(i>4 and catalogOffset or 0)
    if t and key==item[4]:byte() then action=i end
    if i<=4 or row>=2 and row<visible then
      local y=139+row*rh+(i>4 and 26 or 0)
      hot=hit(x,y,cw-6,rh-5)
      box(x,y,cw-6,rh-5,hot and t and 7 or 2)
      label(x+9,y+5,item[1],1,t and 3 or 4,cw-35)
      label(x+cw-26,y+8,item[4],3,i<=4 and 5 or 6)
      if rh>=50 then label(x+10,y+26,item[2],3,4,cw-15) end
      if hot then description=item[1].."   /   "..item[2] end
      if t and hot and click then action=i end
    end
  end
  local count=t and r.TrackFX_GetCount(t) or 0
  local rows=math.floor((h-212)/41)
  local x=split+10
  label(x,117,"FX CHAIN   /   "..count.."      + RACK",3,4)
  if count==0 then label(x,190,t and "No effects yet" or "No single target",1,4) end
  if g.mouse_wheel~=0 then
    first=first+(g.mouse_wheel>0 and -1 or 1)
    first=math.max(0,math.min(count-rows,first))
    focus=math.max(first,math.min(first+rows-1,focus))
    g.mouse_wheel=0
  end
  local delta=key==106 and 1 or key==107 and -1 or 0
  focus=math.max(0,math.min(count-1,focus+delta))
  if delta~=0 then first=math.min(focus,math.max(first,focus-rows+1)) end
  first=math.max(0,math.min(count-rows,first))
  if count>0 and key==13 then show(t,focus) end
  if count>0 and key==98 then bypass(t,focus) end
  for i=first,math.min(first+rows,count)-1 do
    local y=178+(i-first)*41
    local enabled=r.TrackFX_GetEnabled(t,i)
    local _,fx=r.TrackFX_GetFXName(t,i,"")
    fx=fx:gsub("^JS: Petit Fours %- ","")
    hot=hit(x,y,w-18-x,37)
    box(x,y,w-18-x,37,hot and 7 or 2)
    if i==focus then box(x,y,3,37,5) end
    label(x+10,y+11,string.format("%02d",i+1),3,4)
    label(x+39,y+8,fx,1,enabled and 3 or 4,w-x-118)
    label(w-69,y+11,enabled and "ON" or "OFF",3,enabled and 5 or 6)
    if hot and click then
      focus=i
      if g.mouse_x>=w-80 then bypass(t,i) else show(t,i) end
    end
  end
  if rack or action then
    local ix
    if rack then ix=addRack(t,rack) else ix=insert(t,action) end
    if ix then focus,first=ix,math.max(0,ix-rows+1) end
  end
  if r.time_precise()<untilTime then label(18,h-27,status,3,6,w-32)
  elseif description then label(18,h-27,description,3,5,w-32)
  else label(18,h-27,"J / K   Select      Enter   Open      B   Bypass      T   Theme      Esc   Close",3,4) end
  g.update(); r.defer(frame)
end
g.init("Petit Fours Studio",720,750)
g.setfont(1,"Arial",17)
g.setfont(2,"Arial",23,98)
g.setfont(3,"Arial",13)
frame()
return plan,racks,ports,catalog,controls,compileLanes
