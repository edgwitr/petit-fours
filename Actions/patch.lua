-- Patisserie patches as Lua tables. No UI on load.
-- Names, ports and ranges come from the instrument's own recipe.
local r,M=reaper,{}
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local media=dofile(dir..'media.lua')
local header='-- Patisserie patch\n'
local reserved={out=true,cv=true,gate=true,mix=true,macros=true,macro=true,level=true,mode=true,order=true,
  bowl=true,keyboard=true}
local extras={{'cv',2},{'gate',4}}

local function key(label) return (label:lower():gsub('[^%w]+','_'):gsub('^_+',''):gsub('_+$','')) end
local function narrow(v) return (string.unpack('<f',string.pack('<f',v))) end
local function sorted(t)
  local keys={}
  for k in pairs(t) do keys[#keys+1]=k end
  table.sort(keys,function(a,b) return tostring(a)<tostring(b) end)
  return keys
end

local function read(name)
  for _,path in ipairs{r.GetResourcePath()..'/Effects/petit-fours/'..name,dir..'../Effects/'..name} do
    local f=io.open(path,'rb')
    if f then
      local s=f:read('a')
      f:close()
      return s
    end
  end
  error('Missing Effects/petit-fours/'..name,0)
end

-- Replay the declarations once per call. Kinds 4 and 5 are Bowl and Keyboard.
local function load()
  local fields,tables={},{}
  for id,label,def,lo,hi in read('recipe-voice.jsfx-inc'):gmatch(
      'voice_field%((%w[%w_]*),"([^"]+)","[^"]*",([-%d.]+),([-%d.]+),([-%d.]+),') do
    fields[id]={key(label),tonumber(def),tonumber(lo),tonumber(hi)}
  end
  for id,label in read('recipe-tables.jsfx-inc'):gmatch('table_entry%((%d+),"([^"]+)"%)') do tables[tonumber(id)]=label end
  local kinds,names,node,field={},{}
  local function dial(cell,name,def,lo,hi,fixed)
    cell=tonumber(cell)
    assert(not node.dials[name],'Duplicate dial '..name)
    node.dials[name]={cell=cell,lo=lo,hi=hi,fixed=fixed}
    node.cells[cell]=name
    node.defaults[cell]=def
  end
  for line in read('recipe-pastry.jsfx-inc'):gmatch('[^\r\n]+') do
    local id,name=line:match('^node%((%d+),"([^"]+)"')
    if id then
      node={kind=tonumber(id),name=name,inlets={},outlets={},dials={},cells={},flags={},choices={},defaults={[4]=75}}
      kinds[node.kind]=node
      names[key(name)]=node
    end
    local port,label,mask,src=line:match('^inlet%((%d+),"([^"]+)",(%d+),([%w_]+)%)')
    if port then
      node.inlets[tonumber(port)]={name=key(label),mask=tonumber(mask),midi=src=='midi_source'}
    end
    port,label,mask=line:match('^outlet%((%d+),"([^"]+)",(%d+)%)')
    if port then node.outlets[tonumber(port)]={name=key(label),mask=tonumber(mask)} end
    local cell,which=line:match('^voice_dial%((%d+),([%w_]+)%)')
    if cell then dial(cell,table.unpack((assert(fields[which],which)))) end
    local def,lo,hi
    cell,label,def,lo,hi=line:match('^dial%((%d+),"([^"]+)","[^"]*",([-%d.]+),([-%d.]+),([-%d.]+),')
    if cell then dial(cell,key(label),tonumber(def),tonumber(lo),tonumber(hi)) end
    -- Sugar and Filo pack two three-way menus into one code.
    if line:find('pf_ingredient_valid(r[9])',1,true) then dial(9,'timbre',0,0,8,true) end
    cell,def=line:match('^choice%((%d+),(%d+)%)')
    if cell then
      field={cell=tonumber(cell),size=0}
      node.choices[#node.choices+1]=field
      node.defaults[field.cell]=tonumber(def)
    end
    label=line:match('^item%("([^"]+)"%)')
    if label then
      assert(not node.flags[label:lower()],'Ambiguous choice '..label)
      node.flags[label:lower()]={cell=field.cell,value=field.size}
      field[field.size]=label
      field.size=field.size+1
    end
  end
  -- Cream stores its bank outside the dial cells.
  for i=0,#tables do kinds[8].flags[tables[i]:lower()]={bank=i} end
  kinds[8].flags.user={bank=#tables+1}
  tables[#tables+1]='User'
  local slots=read('patisserie-catalog.jsfx-inc'):match('pastry_slots=(%d+)')
  return {kinds=kinds,names=names,tables=tables,slots=tonumber(slots)}
end

local function patterned(k) return k==11 or k==12 end
local function pattern(k,points)
  local limit=k==11 and 16 or 64
  local out={}
  if type(points)=='function' then
    assert(k==12,'Muffin Tin needs a list of steps')
    for i=0,63 do out[i+1]=points(i/64) end
  elseif points then
    assert(type(points)=='table','points needs a list')
    for i,v in ipairs(points) do out[i]=v end
  elseif k==11 then
    for i,v in ipairs{1,.2,.65,.2,.85,.2,.55,.35} do out[i]=2*v-1 end
  else
    for i=0,63 do out[i+1]=1-2*math.abs(i/32-1) end
  end
  assert(#out>=1 and #out<=limit and (k==11 or #out==64),
    k==11 and 'Muffin Tin needs 1 to 16 points' or 'Pastry Brush needs 64 points or a function')
  for i,v in ipairs(out) do assert(type(v)=='number' and v>=-1 and v<=1,'Point '..i..' must be -1 to 1') end
  return out
end

-- Return the serialized graph, the kinds in display order, and slider values.
function M.build(spec)
  assert(type(spec)=='table','A patch needs a table')
  local lib=load()
  local nodes={}
  for _,name in ipairs(sorted(spec)) do
    if not reserved[name] then
      local row=spec[name]
      assert(type(name)=='string' and name:match('^[%a_][%w_]*$'),'Invalid name: '..tostring(name))
      assert(type(row)=='table' and type(row[1])=='string',name..' needs { "Module", ... }')
      local kind=lib.names[key(row[1])]
      assert(kind and (kind.kind<4 or kind.kind>6),name..': unknown module '..row[1])
      nodes[name]={name=name,kind=kind,cells={},wires={},amounts={},bank=0}
    end
  end
  local function source(text,where,mask)
    assert(type(text)=='string',where..' needs the name of a source')
    local owner,port=text:match('^([%w_]+)%.?([%w_]*)$')
    local node=nodes[owner]
    local kind=owner=='bowl' and lib.kinds[4] or owner=='keyboard' and lib.kinds[5] or node and node.kind
    assert(kind,where..': unknown source '..text)
    for i,outlet in ipairs(kind.outlets) do
      if port==outlet.name or port=='' and i==1 then
        assert(outlet.mask&mask~=0,where..': '..text..' has the wrong signal type')
        return {owner=owner,port=i}
      end
    end
    error(where..': '..kind.name..' has no output '..port,0)
  end
  local function number(v,where,lo,hi)
    assert(type(v)=='number' and v>=lo and v<=hi,('%s must be %g to %g'):format(where,lo,hi))
    -- Stored as float32. Step inward if rounding crossed the limit.
    local f=narrow(v)
    if f>hi then f=narrow(v-math.abs(v)*1e-7) end
    return f
  end
  for _,name in ipairs(sorted(nodes)) do
    local node,row=nodes[name],spec[name]
    local kind=node.kind
    for cell=4,11 do node.cells[cell]=kind.defaults[cell] or 0 end
    for i,inlet in ipairs(kind.inlets) do
      if inlet.midi then node.wires[i]={owner='keyboard',port=1} end
    end
    local points
    for _,field in ipairs(sorted(row)) do
      local v,where=row[field],name..'.'..tostring(field)
      if field=='points' and patterned(kind.kind) then points=v
      elseif math.type(field)=='integer' then
        if field>1 then
          local flag=type(v)=='string' and kind.flags[v:lower()]
          assert(flag,name..': '..kind.name..' has no choice '..tostring(v))
          if flag.bank then node.bank=flag.bank else node.cells[flag.cell]=flag.value end
        end
      else
        local port
        for i,inlet in ipairs(kind.inlets) do if inlet.name==field then port=i end end
        local dial=kind.dials[field]
        assert(port or dial,name..': '..kind.name..' has no '..tostring(field))
        -- One name can label both an input and its dial: { source, amount }.
        local wire,amount=v,nil
        if type(v)=='table' then wire,amount=v[1],v[2]
        elseif type(v)=='number' then wire,amount=nil,v end
        if wire~=nil then
          assert(port,where..' is not an input')
          node.wires[port]=wire and source(wire,where,kind.inlets[port].mask) or nil
        end
        if amount~=nil then
          assert(dial,where..' is not a dial')
          node.cells[dial.cell]=number(amount,where,dial.lo,dial.hi)
          assert(not dial.fixed or amount%1==0,where..' needs a whole number')
        end
      end
    end
    if patterned(kind.kind) then node.points=pattern(kind.kind,points) end
  end
  local mix=spec.mix or {}
  if type(mix)=='string' then mix={mix} end
  for _,name in ipairs(mix) do
    source(name,'mix',1)
    assert(nodes[name],'mix: use the main output of a module')
    nodes[name].send=true
  end
  local plate={spec.out==nil and #mix>0 and 'bowl' or spec.out,spec.cv,spec.gate}
  for i,label in ipairs{'out','cv','gate'} do
    if plate[i] then plate[i]=source(plate[i],label,i==1 and 1 or extras[i-1][2]) end
  end
  for target,link in pairs(spec.macros or {}) do
    local name,field=tostring(target):match('^([%w_]+)%.([%w_]+)$')
    local dial=nodes[name] and nodes[name].kind.dials[field]
    assert(dial and not dial.fixed,'macros: unknown dial '..tostring(target))
    assert(type(link)=='table' and math.type(link[1])=='integer' and link[1]>=1 and link[1]<=8,
      target..' needs { macro 1 to 8, amount }')
    nodes[name].amounts[dial.cell]={link[1],number(link[2],target,-100,100)}
  end

  -- Sources first, from the outputs back. Loops cannot be compiled.
  local order,state={},{}
  local function visit(name)
    if name=='keyboard' or state[name]==2 then return end
    assert(state[name]~=1,'Feedback loop at '..name)
    state[name]=1
    if name=='bowl' then
      for _,k in ipairs(sorted(nodes)) do if nodes[k].send then visit(k) end end
    else
      for i=1,#nodes[name].kind.inlets do
        local wire=nodes[name].wires[i]
        if wire then visit(wire.owner) end
      end
      order[#order+1]=name
    end
    state[name]=2
  end
  for i=1,3 do if plate[i] then visit(plate[i].owner) end end
  visit('bowl')
  for _,name in ipairs(sorted(nodes)) do visit(name) end
  if spec.order then
    local seen={}
    for _,name in ipairs(spec.order) do
      assert(nodes[name] and not seen[name],'order: unknown or repeated '..tostring(name))
      seen[name]=true
    end
    assert(#spec.order==#order,'order must list every module')
    order=spec.order
  end
  assert(#order<=lib.slots,('Patisserie holds %d modules'):format(lib.slots))

  local position,kinds={bowl=-1,keyboard=-2},{}
  for i,name in ipairs(order) do position[name]=i kinds[i]=nodes[name].kind.kind end
  local out={6,#order}
  local function add(...) for _,v in ipairs{...} do out[#out+1]=v end end
  local function wire(w) add(w and position[w.owner] or 0,w and w.port or 1) end
  for i=1,#order do add(i) end
  for i=1,3 do wire(plate[i]) end
  for _,name in ipairs(order) do
    local node=nodes[name]
    add(node.kind.kind,node.send and 1 or 0)
    for cell=4,11 do add(node.cells[cell]) end
    for i=1,#node.kind.inlets do wire(node.wires[i]) end
    if node.points then
      add(node.kind.kind-9,0,0,#node.points)
      for i=1,64 do add(node.points[i] or 0) end
    end
    if node.kind.kind==8 then add(node.bank) end
    local mask=0
    for cell in pairs(node.amounts) do mask=mask|1<<(cell-4) end
    add(mask)
    for cell=4,11 do if node.amounts[cell] then add(table.unpack(node.amounts[cell])) end end
  end
  add(-2)
  local bytes={}
  for i,v in ipairs(out) do bytes[i]=string.pack('<f',v) end

  local sliders={}
  if spec.level then sliders[1]=number(spec.level,'level',-60,-9) end
  if spec.mode then
    sliders[3]=({midi=0,auto=1})[key(spec.mode)]
    assert(sliders[3],'mode must be MIDI or Auto')
  end
  for i,v in pairs(spec.macro or {}) do
    assert(math.type(i)=='integer' and i>=1 and i<=8,'macro needs up to 8 values')
    sliders[3+i]=number(v,'macro '..i,0,100)
  end
  return table.concat(bytes),kinds,sliders
end

-- Read a v6 graph. Anything after the terminator belongs to samples and waves.
local function parse(data,lib)
  local pos=1
  local function get()
    assert(pos+3<=#data,'Incomplete patch')
    local v
    v,pos=string.unpack('<f',data,pos)
    return v%1==0 and math.tointeger(v) or v
  end
  assert(get()==6,'Only Patisserie v6 patches are supported')
  local g={rows={},plate={}}
  local n=get()
  assert(math.type(n)=='integer' and n>=0 and n<=64,'Invalid patch size')
  for i=1,n do g.rows[i]={id=get()} end
  for i=1,3 do g.plate[i]={get(),get()} end
  for _,row in ipairs(g.rows) do
    row.kind=assert(lib.kinds[get()],'Unknown module')
    row.send=get()==1
    row.cells,row.wires,row.links={},{},{}
    for cell=4,11 do row.cells[cell]=get() end
    for i=1,#row.kind.inlets do row.wires[i]={get(),get()} end
    if patterned(row.kind.kind) then
      get() get() get()
      row.points={}
      local size=get()
      for i=1,64 do
        local v=get()
        if i<=size then row.points[i]=v end
      end
    end
    if row.kind.kind==8 then row.bank=get() end
    local mask=get()
    for cell=4,11 do if mask&1<<(cell-4)~=0 then row.links[cell]={get(),get()} end end
  end
  assert(get()==-2,'Invalid patch ending')
  g.tail=data:sub(pos)
  return g
end

local function decimal(v)
  if v==math.huge or v~=v then error('Invalid number',0) end
  for digits=6,9 do
    local s=('%.'..digits..'g'):format(v)
    if narrow(tonumber(s))==narrow(v) then return s end
  end
end

-- Write only what differs from a newly added module.
function M.source(data,sliders)
  local lib=load()
  local g=parse(data,lib)
  local names,count={},{}
  for i,row in ipairs(g.rows) do
    local base=key(row.kind.name)
    count[base]=(count[base] or 0)+1
    names[i]=count[base]>1 and base..'_'..count[base] or base
  end
  local function source(wire)
    if wire[1]==0 then return end
    local kind=wire[1]==-1 and lib.kinds[4] or wire[1]==-2 and lib.kinds[5] or g.rows[wire[1]].kind
    local name=wire[1]==-1 and 'bowl' or wire[1]==-2 and 'keyboard' or names[wire[1]]
    return ('%q'):format(wire[2]==1 and name or name..'.'..kind.outlets[wire[2]].name)
  end
  local out,mix,macros={header..'return {'},{},{}
  local function line(s) out[#out+1]='  '..s..',' end
  for i,row in ipairs(g.rows) do
    local kind,args=row.kind,{('%q'):format(row.kind.name)}
    if row.bank and row.bank>0 then args[#args+1]=('%q'):format(lib.tables[row.bank]) end
    for _,choice in ipairs(kind.choices) do
      local v=row.cells[choice.cell]
      if v~=kind.defaults[choice.cell] then args[#args+1]=('%q'):format(choice[v]) end
    end
    local done={}
    for p,inlet in ipairs(kind.inlets) do
      local wire,dial=row.wires[p],kind.dials[inlet.name]
      local midi=wire[1]==-2 and wire[2]==1
      local text=source(wire)
      if midi and inlet.midi then text=nil elseif not text and inlet.midi then text='false' end
      if dial then
        done[inlet.name]=true
        local v=row.cells[dial.cell]
        local changed=v~=narrow(kind.defaults[dial.cell])
        if text and changed then text=('{ %s, %s }'):format(text,decimal(v))
        elseif changed then text=decimal(v) end
      end
      if text then args[#args+1]=inlet.name..' = '..text end
    end
    for cell=4,11 do
      local name=kind.cells[cell]
      if name and not done[name] and row.cells[cell]~=narrow(kind.defaults[cell]) then
        args[#args+1]=(name=='in' and '["in"]' or name)..' = '..decimal(row.cells[cell])
      end
      if row.links[cell] and name then
        macros[#macros+1]=('    [%q] = { %d, %s },'):format(names[i]..'.'..name,row.links[cell][1],decimal(row.links[cell][2]))
      end
    end
    if row.points then
      local points={}
      for j,v in ipairs(row.points) do points[j]=decimal(v) end
      args[#args+1]='points = { '..table.concat(points,', ')..' }'
    end
    line(names[i]..' = { '..table.concat(args,', ')..' }')
    if row.send then mix[#mix+1]=('%q'):format(names[i]) end
  end
  if #mix>0 then line('mix = { '..table.concat(mix,', ')..' }') end
  for i,label in ipairs{'out','cv','gate'} do
    local text=source(g.plate[i])
    if text then line(label..' = '..text)
    elseif i==1 and #mix>0 then line('out = false') end
  end
  if #macros>0 then line('macros = {\n'..table.concat(macros,'\n')..'\n  }') end
  if #names>1 then
    local quoted={}
    for i,name in ipairs(names) do quoted[i]=('%q'):format(name) end
    line('order = { '..table.concat(quoted,', ')..' }')
  end
  if sliders then
    line('level = '..decimal(sliders[1]))
    line(('mode = %q'):format(sliders[3]==1 and 'Auto' or 'MIDI'))
    local values,used={},false
    for i=1,8 do values[i]=decimal(sliders[3+i]) used=used or sliders[3+i]~=0 end
    if used then line('macro = { '..table.concat(values,', ')..' }') end
  end
  out[#out+1]='}\n'
  return table.concat(out,'\n')
end

-- Samples follow the first, second... player of the same kind.
local function carry(tail,rows,kinds)
  if #tail<260 then return tail end
  local tag=string.unpack('<f',tail)
  assert(tag==-1801,'Unknown sample data')
  local refs,seen={},{}
  for i=1,64 do refs[i]=0 end
  for _,row in ipairs(rows) do
    local k=row.kind.kind
    seen[k]=(seen[k] or 0)+1
    local ref=string.unpack('<f',tail,1+4*row.id)
    if ref>0 then
      local left,found=seen[k]
      for i,kind in ipairs(kinds) do
        if kind==k then
          left=left-1
          if left==0 then found=i end
        end
      end
      assert(found,'The new patch has no '..row.kind.name..' for an existing sample')
      refs[found]=ref
    end
  end
  return string.pack('<f'..('f'):rep(64),tag,table.unpack(refs))..tail:sub(261)
end

-- Direct track FX only. Containers, input FX and take FX are left alone.
local function locate(chunk)
  local lines,depth,chain,found={},0,false
  for line in chunk:gmatch('[^\r\n]+') do lines[#lines+1]=line end
  for i,line in ipairs(lines) do
    if line:match('^%s*>') then
      depth=depth-1
      if depth==1 then chain=false end
    elseif line:match('^%s*<') then
      depth=depth+1
      if depth==2 then chain=line:match('^%s*<FXCHAIN%s*$')~=nil
      elseif depth==3 and chain and line:gsub('\\','/'):match('^%s*<JS "?petit%-fours/patisserie%.jsfx"?%s') then
        assert(not found,'Use a track with only one Patisserie')
        found=i
      end
    end
  end
  if not found then return end
  local values,first,last={},found+3,nil
  for v in lines[found+1]:gmatch('%S+') do values[#values+1]=v end
  assert(#values>=3 and (lines[found+2] or ''):match('^%s*>'),'Cannot read Patisserie parameters')
  assert((lines[first] or ''):match('^%s*<JS_SER%s*$'),'Cannot read the Patisserie patch')
  last=first+1
  while lines[last] and not lines[last]:match('^%s*>') do last=last+1 end
  local at=first
  local data=media.decode(function() at=at+1 return lines[at] end)
  return {lines=lines,row=found+1,values=values,first=first,last=last,data=data}
end
M.locate=locate

local function chunk(track)
  local ok,s=r.GetTrackStateChunk(track,'',false)
  assert(ok,'Cannot read track')
  return s
end

local function replace(at,data,sliders)
  for i=1,11 do at.values[i]=at.values[i] or '-' end
  for i,v in pairs(sliders) do at.values[i]=decimal(v) end
  local out={}
  for i,line in ipairs(at.lines) do
    if i==at.row then out[#out+1]=table.concat(at.values,' ')
    elseif i==at.first then out[#out+1]='<JS_SER\n'..media.encode(data)..'\n>'
    elseif i<at.first or i>at.last then out[#out+1]=line end
  end
  return table.concat(out,'\n')..'\n'
end

-- Update the Patisserie on the selected track, or add a track when there is none.
function M.apply(spec,track)
  local graph,kinds,sliders=M.build(spec)
  if not track then
    assert(r.CountSelectedTracks(0)<=1,'Select one track')
    track=r.GetSelectedTrack(0,0)
  end
  local old=track and chunk(track)
  local at=old and locate(old)
  local state
  if at then
    local g=parse(at.data,load())
    state=replace(at,graph..carry(g.tail,g.rows,kinds),sliders)
  else
    local values={}
    for i=1,11 do values[i]=sliders[i] and decimal(sliders[i]) or i==1 and '-18' or i==2 and '-' or '0' end
    state='<TRACK\nNAME "Patisserie"\n<FXCHAIN\nSHOW 0\nBYPASS 0 0 0\n<JS petit-fours/patisserie.jsfx ""\n'..
      table.concat(values,' ')..'\n>\n<JS_SER\n'..media.encode(graph)..'\n>\nWAK 0 0\n>\n>\n'
  end
  r.Undo_BeginBlock2(0)
  local target=at and track
  local ok,err=pcall(function()
    if not target then
      local i=r.CountTracks(0)
      r.InsertTrackAtIndex(i,true)
      target=r.GetTrack(0,i)
    end
    assert(target and r.SetTrackStateChunk(target,state,false),'Could not write the patch')
    -- The instrument clears a graph it cannot read, so compare what it kept.
    local now=locate(chunk(target))
    assert(now and now.data:sub(1,#graph)==graph,'Patisserie did not accept the patch')
    r.SetOnlyTrackSelected(target)
  end)
  if not ok then
    if at then r.SetTrackStateChunk(track,old,false) elseif target then r.DeleteTrack(target) end
  end
  r.TrackList_AdjustWindows(false)
  r.Undo_EndBlock2(0,'Patisserie patch',-1)
  assert(ok,err)
  return target
end

-- Lua source for the Patisserie on the selected track.
function M.text(track)
  track=track or r.CountSelectedTracks(0)==1 and r.GetSelectedTrack(0,0)
  local at=assert(track and locate(chunk(track)),'Select one track with Patisserie')
  local defaults,sliders={-18,0,0},{}
  for i=1,11 do sliders[i]=tonumber(at.values[i]) or defaults[i] or 0 end
  return M.source(at.data,sliders)
end

-- Overwrite only files written by this function.
function M.save(path,track)
  local s=M.text(track)
  local f=io.open(path,'rb')
  if f then
    local first=f:read(#header)
    f:close()
    assert(first==header,'Not a saved Patisserie patch: '..path)
  end
  f=assert(io.open(path,'wb'))
  local ok,err=f:write(s)
  assert(f:close())
  assert(ok,err)
  return path
end
return M
