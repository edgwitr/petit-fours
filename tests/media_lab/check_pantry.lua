-- Lua 5.4, repository root. Supply a fresh directory containing Pantry/ and Media/.
local dir=assert(arg[1])..'/'
local function read(path)
  local f <close> = assert(io.open(path,'rb'))
  return f:read('a')
end
reaper={file_exists=function(path)
  local f <close> = io.open(path,'rb')
  return f~=nil
end}
local function write(path,bytes)
  assert(not reaper.file_exists(path))
  local f <close> = assert(io.open(path,'wb'))
  assert(f:write(bytes))
end
function reaper.RecursiveCreateDirectory(path)
  assert(path:sub(1,#dir)==dir and not path:find("'",1,true))
  assert(os.execute("mkdir -p '"..path.."'"))
end
local media=dofile('Actions/media.lua')
local m=dofile('Actions/pantry.lua')
local function convert(a,b,pack) return m.convert(dir..a,dir..b,dir,'Pantry',pack) end
local data=string.pack('<ffff',2,48000,0.125,-0.75)
local file='Samples/'..m.name(data)
local wav=dir..'Pantry/'..file
local header=('0 60 -15 '..('- '):rep(61)..'"QA"\0')
local title='<REAPER_PRESET_LIBRARY "JS: Petit Fours Sampler - Truffle"\n'
local function bank(payload)
  return title..'  <PRESET `QA`\n    '..media.encode(header..payload):gsub('\n','\n    ')..'\n  >\n>\n'
end
write(dir..'bad',bank(data):sub(1,-3)..'invalid\n')
assert(not pcall(convert,'bad','out') and not reaper.file_exists(wav))
write(dir..'source',bank(data))
assert(convert('source','mini')==1 and convert('mini','full',true)==1)
assert(read(dir..'full')==read(dir..'source'))
assert(not pcall(convert,'source','source') and read(dir..'source')==bank(data))
local path='Pantry/'..file
local link=string.pack('<fs4',-1,path)..string.rep('\0',-#path%4)
local function block(fx)
  return '<JS petit-fours/'..fx..'.jsfx ""\n-\n>\n<JS_SER\n'..media.encode(link)..'\n>\n'
end
local rpp=dir..'song.RPP'
write(rpp,block('truffle')..block('rice-pudding'))
local function sync(restore) return m.sync(rpp,dir,'Pantry',dir..'Media',restore) end
assert(sync(false)==1 and sync(false)==1)
local bytes=read(wav)
assert(os.remove(wav))
assert(sync(true)==1 and read(wav)==bytes)
assert(os.remove(wav))
write(wav,'existing')
assert(not pcall(sync,true) and read(wav)=='existing')
assert(not pcall(convert,'mini','broken',true))
assert(not reaper.file_exists(dir..'broken'))
assert(not pcall(m.sync,'',dir,'Pantry',dir..'Media',false))
print('Pantry round trip, rollback, duplicate references, conflicts and missing RPP OK')

-- Automatic direction and host polling. Only committed RPP paths participate.
assert(os.remove(wav))
local n,recovered=sync(nil)
assert(n==1 and recovered==1 and read(wav)==bytes)
assert(os.remove(dir..'Media/'..file))
n,recovered=sync(nil)
assert(n==1 and recovered==0 and read(dir..'Media/'..file)==bytes)
local now,owner,scheduled,checks=0,nil,nil,{}
local tabs={{path='',dirty=0,rev=0},{path='b.RPP',dirty=0,rev=1}}
function reaper.genGuid() return 'qa' end
function reaper.SetExtState(_,_,v) owner=v end
function reaper.GetExtState(_,key) return key=='PantryOwner' and owner or '' end
local shared={}
function reaper.gmem_attach() end
function reaper.gmem_write(i,x) shared[i]=x end
function reaper.gmem_read(i) return shared[i] or 0 end
function reaper.atexit() end
function reaper.EnumProjects(i) local t=tabs[i+1];if t then return t,t.path end end
function reaper.GetProjectStateChangeCount(t) return t.rev end
function reaper.IsProjectDirty(t) return t.dirty end
function reaper.GetPlayStateEx(t) return t.play or 0 end
function reaper.time_precise() return now end
function reaper.defer(fn) scheduled=fn end
function m.project(path) checks[#checks+1]=path end
local function tick() now=now+1;scheduled() end
m.watch()
tick()
assert(#checks==1 and checks[1]=='b.RPP')
local a=tabs[1]
a.path='a.rpp';tick()
a.dirty=1;a.rev=2;tick()
assert(#checks==2)
a.play=1;a.dirty=0;tick()
assert(#checks==2)
a.play=0;tick()
assert(#checks==3)
a.path='copy.RPP';tick()
assert(#checks==4 and checks[4]==a.path)
owner='replacement';a.rev=3;tick()
assert(#checks==4)
print('Automatic restore, collection, tabs, first save, playback deferral, Save As and replacement OK')

-- A custom root must not leak into a bank. Stereo slot 3, all other slots empty.
local custom=dir..'Media'
local pcm=string.pack('<ffff',0.1,-0.2,0.3,-0.4)
local stereo=m.name(string.pack('<ff',2,48000)..pcm,2)
local function tirBank(data)
  local bankText=bank(data):gsub('Sampler %- Truffle','Multisampler - Rocky Road')
  return bankText
end
local function map(n,path,audio)
  return string.pack('<f',4)..string.rep('\0',834*4)..
    string.pack('<fffs4',n,48000,2,path)..string.rep('\0',-#path%4)..audio..string.rep('\0',20)
end
local mini=map(-2,'Pantry/Samples/'..stereo,'')
write(dir..'tir',tirBank(map(2,stereo,pcm)))
assert(m.convert(dir..'tir',dir..'tir-mini',dir,'Pantry',false,custom)==1)
assert(read(dir..'tir-mini')==tirBank(mini))
assert(m.convert(dir..'tir-mini',dir..'tir-pack',dir,'Pantry',true,custom)==1)
assert(read(dir..'tir-pack')==read(dir..'tir'))
local song=dir..'multi.rpp'
write(song,'<JS petit-fours/rocky-road.jsfx ""\n-\n>\n<JS_SER\n'..media.encode(mini)..'\n>\n')
assert(m.sync(song,dir,'Pantry',custom,true)==1)
assert(read(dir..'Pantry/Samples/'..stereo)==read(custom..'/Samples/'..stereo))
local warning
function reaper.GetExtState(_,key) return key=='PantryOwner' and owner or custom end
function reaper.ShowConsoleMsg(msg) warning=msg end
m.watch()
shared[4],shared[5],shared[6],shared[7],shared[8],shared[9]=1,1,2,48000,2,now+5
shared[1024],shared[1025],shared[1026],shared[1027]=0.1,-0.2,0.3,-0.4
tick()
assert(shared[5]==2 and shared[40]==#custom)
for i=1,23 do assert(shared[1153023+i]==stereo:byte(i)) end
custom=dir..'unmounted'
shared[4],shared[5]=2,1
tick()
assert(shared[5]==-1 and warning:find('keeping original link',1,true))
print('Custom path, stereo drops, Rocky Road bank and recovery, offline root OK')

local pf=dofile('Actions/init.lua')
pf.setup{}
assert(owner=='qa' and shared[3]==1)
pf.setup{pantry=false}
tick()
assert(shared[3]==0 and shared[40]==#(dir..'Media'))
print('Explicit false stops the watcher and preserves session lookup OK')

local function irBank(payload)
  return (bank(payload):gsub('Sampler %- Truffle','Convolution Reverb / IR - Baked Alaska'))
end
local ir=string.pack('<fffff',7341021,2,48000,2,1)..pcm..string.pack('<ff',4,7341021)
local ref='Pantry/IR/'..stereo
local tail=string.pack('<ffs4',7341022,1,ref)..string.rep('\0',-#ref%4)..string.pack('<ff',#ref,7341022)
write(dir..'ir',irBank(ir))
assert(convert('ir','ir-mini')==1 and read(dir..'ir-mini')==irBank(tail))
assert(convert('ir-mini','ir-pack',true)==1 and read(dir..'ir-pack')==irBank(ir))
for _,host in ipairs({'baked-alaska','dobos-torte','sweets'}) do
  local path=dir..host..'.RPP'
  local body=host=='baked-alaska' and '' or string.rep('\0',132)
  write(path,'<JS petit-fours/'..host..'.jsfx ""\n-\n>\n<JS_SER\n'..media.encode(body..tail)..'\n>\n')
  assert(m.sync(path,dir,'Pantry',dir..'Media',false)==1)
end
assert(not pcall(media.irLink,tail:sub(1,-9)..string.pack('<ff',4096,7341022)))
print('Shared rack and standalone IR, truncated stereo bank round trip and invalid footer OK')

-- Independent presets in the same library can use different storage modes.
local function pair(product,x,y)
  local second=media.encode(header:gsub('"QA"','"QB"')..y)
  return (bank(x):sub(1,-3)..'  <PRESET `QB`\n    '..second:gsub('\n','\n    ')..'\n  >\n>\n')
    :gsub('Sampler %- Truffle',product)
end
for _,case in ipairs{
  {'Sampler - Truffle',data,link},
  {'Granular Sampler - Rice Pudding',data,link},
  {'Convolution Reverb / IR - Baked Alaska',ir,tail},
} do
  local product,full,light=table.unpack(case)
  local key=product:match("^%a+").."-mixed"
  write(dir..key,pair(product,full,light))
  assert(convert(key,key..'-packed',true)==2 and read(dir..key..'-packed')==pair(product,full,full))
  assert(convert(key,key..'-light')==2 and read(dir..key..'-light')==pair(product,light,light))
end
local function two(first,second)
  return tirBank(first:sub(1,-21)..second:sub(835*4+1,-5))
end
local embedded=map(2,stereo,pcm)
write(dir..'zones',two(embedded,mini))
assert(m.convert(dir..'zones',dir..'zones-light',dir,'Pantry',false,dir..'Media')==1)
assert(read(dir..'zones-light')==two(mini,mini))
assert(m.convert(dir..'zones',dir..'zones-full',dir,'Pantry',true,dir..'Media')==1)
assert(read(dir..'zones-full')==two(embedded,embedded))
print('Mixed standalone presets and two Rocky Road storage modes in one map OK')

-- Same PCM, two purposes. A shared rack slot appears once alongside an embedded slot.
local function rack(path)
  local body=string.pack('<ffff',-1801,1,3,1)..string.rep('\0',61*4)
    ..string.pack('<fffs4',-2,48000,2,path)..string.rep('\0',-#path%4)
    ..string.pack('<fff',2,48000,2)..pcm..string.pack('<f',1)..string.rep('\0',64*4)
  local assets=media.rack(body)
  assert(#assets==2 and assets[1].pcm==pcm and assets[2].fx=='cream-horn')
  return body
end
local function rackSong(host,path,extra,label)
  local file=dir..(label or host)..'-rack.RPP'
  write(file,'<JS petit-fours/'..host..'.jsfx ""\n-\n>\n<JS_SER\n'..media.encode(rack(path)..extra)..'\n>\n')
  return file
end
local sample='Samples/'..stereo
local charlotte=rackSong('sweets','Pantry/'..sample,tail)
local patisserie=rackSong('patisserie','Pantry/'..sample,'')
assert(m.sync(charlotte,dir,'Pantry',dir..'Media',false)==2)
assert(m.sync(patisserie,dir,'Pantry',dir..'Media',false)==1)
assert(os.remove(dir..'Pantry/'..sample) and os.remove(dir..'Pantry/IR/'..stereo))
local total,restored=m.sync(charlotte,dir,'Pantry',dir..'Media')
assert(total==2 and restored==2)
assert(read(dir..'Pantry/'..sample)==read(dir..'Pantry/IR/'..stereo))
local flat=rackSong('patisserie','Pantry/'..stereo,'','legacy')
write(dir..'Pantry/'..stereo,read(dir..'Pantry/'..sample))
assert(m.sync(flat,dir,'Pantry',dir..'Media',false)==1)
assert(read(dir..'Media/'..stereo)==read(dir..'Pantry/'..sample))
local bad=rackSong('patisserie','Pantry/../'..stereo,'','bad')
assert(m.sync(bad,dir,'Pantry',dir..'Media',false)==0)
print('Rack links, mixed slots, wave and IR, flat paths, recovery and invalid subdirectory OK')

local function rackBank(product,state,selector)
  local s=bank(state):gsub('Sampler %- Truffle',product)
  if selector then
    local row=('- '):rep(selector-1)..'"Room One.wav" '..('- '):rep(64-selector)
    s=s:gsub('  <PRESET.*','  <PRESET `QA`\n    '..media.encode(row..'"QA"\0'..state):gsub('\n','\n    ')..'\n  >\n>\n')
  end
  return s
end
local body=rack('Pantry/'..sample)
for _,case in ipairs{
  {'Rack Synth - Sweets',body..tail,15},
  {'Modular synth - Patisserie',body},
  {'Stereo FX rack - Dobos Torte',string.rep('\0',132)..tail,12},
} do
  local key=case[1]
  write(dir..key,rackBank(table.unpack(case)))
  assert(convert(key,key..'-portable',true)==1)
  assert(convert(key..'-portable',key..'-light')==1)
  assert(convert(key..'-light',key..'-again',true)==1)
  assert(read(dir..key..'-portable')==read(dir..key..'-again'))
end
write(dir..'external',rackBank('Rack Synth - Sweets',rack('/tmp/outside.wav')..tail,15))
assert(not pcall(convert,'external','unsafe',true) and not reaper.file_exists(dir..'unsafe'))
print('Rack libraries, mixed sample storage, quoted selector and external path rejection OK')

custom=dir..'Pantry'
m.watch()
local function drop(source,value)
  shared[9]=now+5
  shared[4],shared[5],shared[34],shared[1024]=shared[4]+1,1,#source,value
  for i=1,#source do shared[1153023+i]=source:byte(i) end
  tick()
  assert(shared[5]==2,warning)
  return string.char(table.unpack(shared,1153024,1153023+shared[34]))
end
local first=drop('ベル Room 01.wav',0.45)
assert(first:match('^ベル Room 01 %- PF%-%x+%.wav$'))
function reaper.EnumerateFiles(_,i) if i==0 then return first end end
assert(drop('別名.aiff',0.45)==first)
assert(drop('ベル Room 01.wav',0.6)~=first)
local long=drop('../'..('音'):rep(60)..'.wav',0.7)
assert(utf8.len(long) and #long<=114 and not long:find('/'))
local named=rackSong('patisserie','Pantry/Samples/'..first,'','named')
assert(m.sync(named,dir,'Pantry',dir..'Media',false)==1)
assert(os.remove(custom..'/Samples/'..first))
assert(m.sync(named,dir,'Pantry',dir..'Media',true)==1)
assert(read(custom..'/Samples/'..first)==read(dir..'Media/Samples/'..first))
print('UTF-8 names, collisions, deduplication, length limit and named restore OK')

-- Six simultaneously published requests. A failing transfer cannot block its neighbours.
local stride=1154048
for i=0,5 do
  local b=i*stride
  shared[b+4],shared[b+5],shared[b+6],shared[b+7],shared[b+8]=i+1,1,2,48000,1
  shared[b+9]=now+10
  shared[b+33],shared[b+34]=i%2,0
  shared[b+1024],shared[b+1025]=i/8,-0.25
end
shared[stride+8]=3
for i=1,6 do tick() end
for i=0,5 do
  local b=i*stride
  assert(shared[b+5]==(i==1 and -1 or 2))
  if i~=1 then
    local leaf=string.char(table.unpack(shared,b+1153024,b+1153023+shared[b+34]))
    local wav=read(custom..(i%2==0 and '/Samples/' or '/IR/')..leaf)
    assert(wav:sub(45)==string.pack('<ff',i/8,-0.25))
  end
  shared[b+4]=0
end
-- Interrupted, recycled and concurrent transfers. Compare every byte with
-- the original ID algorithm, including a short last batch and a negative zero.
local function request(b,ticket,n)
  shared[b+4],shared[b+5],shared[b+6]=ticket,1,n
  shared[b+7],shared[b+8],shared[b+33],shared[b+34]=48000.0,2.0,1,0
  shared[b+9]=now+5
  for i=1,n do shared[b+1022+i*2],shared[b+1023+i*2]=ticket/32,-0.0 end
end
local function wanted(t,n)
  local data=string.pack('<ff',t/32,-0.0):rep(n)
  local raw=string.pack('<ff',n,48000)..data
  local id=1
  for i=1,#raw do id=id*31+raw:byte(i) end
  return custom..'/IR/'..('PF-%016x.wav'):format(id),data
end
request(0,16,16385)
tick()
now=now+6
tick()
assert(shared[9]<now and shared[5]==1 and not reaper.file_exists((wanted(16,16385))))
request(0,17,32769)
tick()
assert(shared[5]==1 and shared[9]==now+5 and not reaper.file_exists((wanted(17,32769))))
request(0,18,16385)
request(stride,19,16385)
for i=1,4 do tick() end
for i=0,1 do
  local path,data=wanted(18+i,16385)
  assert(shared[i*stride+5]==2 and read(path):sub(45)==data)
  shared[i*stride+4]=0
end
assert(not reaper.file_exists((wanted(17,32769))))
request(0,20,16385)
tick()
shared[4],shared[5]=0,0
tick()
assert(not reaper.file_exists((wanted(20,16385))))
for _,bad in ipairs({0/0,math.huge,-math.huge,1e100}) do
  request(0,21,16385)
  shared[1024+32769]=bad
  tick()
  assert(shared[5]==1)
  tick()
  assert(shared[5]==-1 and warning:find('Invalid PCM'))
end
shared[4]=0
print('Sliced transfer, new ticket, cancellation, final batch, float overflow and original IDs OK')

local finish
function reaper.atexit(fn) finish=fn end
function reaper.EnumProjects(i)
  local t=tabs[i==-1 and 1 or i+1]
  if t then return t,t.path end
end
local saves=0
function reaper.Main_SaveProject(t) saves=saves+1;t.dirty=0 end
m.watch()
local before=#checks
shared[4],shared[9]=9,now+1
assert(not pcall(m.save) and saves==0)
shared[4]=0
m.save()
assert(saves==1 and #checks==before+1 and checks[#checks]==a.path)
a.path='final.RPP'
finish()
assert(shared[3]==0 and #checks==before+4)
assert(checks[before+2]=='final.RPP' and checks[before+3]=='b.RPP' and checks[before+4]=='copy.RPP')
print('Concurrent transfers, isolated failure, guarded save and final project sweep OK')

-- A failed read remains pending even if editing resumes. A new path replaces
-- the old timer. Permanent conflicts stop after three retries.
local tries,warnings,fail={},0,true
function reaper.ShowConsoleMsg(msg)
  assert(msg:find('unreadable',1,true))
  warnings=warnings+1
end
function m.project(path)
  tries[#tries+1]=path
  if fail then error('unreadable') end
end
tabs={a}
a.path='first.RPP'
m.watch()
assert(#tries==1 and warnings==1)
a.play=1
a.dirty=1
a.rev=a.rev+1
tick()
assert(#tries==1)
fail=false
a.play=0
tick()
assert(#tries==2 and tries[2]==a.path)
tick()
assert(#tries==2)
fail=true
a.path='other.RPP'
tick()
tick()
assert(#tries==4)
now=now+2
tick()
assert(#tries==4)
tick()
assert(#tries==5)
now=now+15
tick()
assert(#tries==6 and warnings==3)
now=now+60
tick()
assert(#tries==6)
a.dirty=0
tick()
assert(#tries==7)
a.path='new.RPP'
fail=false
tick()
now=now+30
tick()
assert(#tries==8 and tries[8]==a.path)
print('Bounded retries, dirty project recovery, playback deferral and Save As timer replacement OK')

-- Save As returns synchronously. Cancel, a different tab and unsaved edits
-- must never route collection to the previously active project.
local command
function reaper.Main_OnCommand(id) assert(id==40022) command() end
tabs={a}
a.dirty=0
local prior=#tries
command=function() end
m.save(true)
assert(#tries==prior)
command=function() tabs={{path='different.RPP',dirty=0}} end
m.save(true)
assert(#tries==prior)
tabs={a}
command=function() a.path='dirty.RPP' a.dirty=1 end
m.save(true)
assert(#tries==prior)
command=function() a.path='handoff.RPP' a.dirty=0 end
m.saveAction(true)
assert(#tries==prior+1 and tries[#tries]=='handoff.RPP')
print('Save As cancellation, changed tab, dirty file and immediate collection OK')
