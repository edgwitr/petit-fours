-- Run from the project root with Lua 5.4. Mock the track and menu boundaries.
local chunk
local function noop() end
reaper={
  CountTracks=function() return 0 end, GetTrack=function() return {} end,
  Undo_BeginBlock2=noop, Undo_EndBlock2=noop, InsertTrackAtIndex=noop,
  TrackList_AdjustWindows=noop, SetOnlyTrackSelected=noop, DeleteTrack=noop,
  SetTrackStateChunk=function(_,s) chunk=s return true end,
  GetTrackStateChunk=function() return true,chunk end,
  TrackFX_GetFXName=function() return true,'Petit Fours' end,
  file_exists=function(path) return io.open(path,'rb')~=nil end,
}
local pf=dofile('Actions/init.lua')
local m=pf.media()
local function record(host,state)
  m.insert({fx=host,state=state})
  return chunk
end
local path=os.tmpname()
local function scan(s)
  local f=assert(io.open(path,'wb'))
  f:write(s)
  f:close()
  local found={}
  m.scan(path,function(a) found[#found+1]=a end)
  return found
end
local function floats(...) return string.pack('<'..('f'):rep(select('#',...)),...) end
local function zeros(n) return ('\0'):rep(n*4) end
local mono=floats(.25,-.5)
local stereo=mono..mono
local rack=floats(-1801,1,3,1)..zeros(61)..floats(2,48000,1)..mono..floats(2,32000,2)..stereo
local wave=floats(1)..zeros(64)
local ir=floats(7341021,2,44100,1,0)..mono..floats(2,7341021)
local bank=floats(4)..zeros(833)..floats(-2,48000,1)..string.pack('<I4',8)..'link.wav'..
  zeros(1)..floats(2,32000,2)..string.pack('<I4',7)..'音.wav\0'..stereo..zeros(4)
local a=scan(record('sweets',rack..wave..ir)..record('patisserie',rack)..
  record('rocky-road',bank)..record('truffle',floats(-1))..record('rice-pudding',floats(2,48000)..mono))
assert(#a==8 and a[1].state==ir and a[2].pcm==mono and a[3].pcm==stereo)
assert(a[4].state==floats(1)..wave and a[5].pcm==mono and a[6].pcm==stereo)
assert(a[7].label:find('Slot 4 音.wav',1,true) and a[8].pcm==mono)
-- Run the registered action through both menus. Pick the first bank as Rice Pudding.
reaper.GetUserFileNameForRead=function() return true,path end
reaper.ShowMessageBox=error
local menus=0
gfx={init=noop,quit=noop,showmenu=function(labels)
  menus=menus+1
  assert(labels:find(menus==1 and 'Sweets' or 'New Rice Pudding track'))
  return 2
end}
pf.extract()
assert(menus==2 and chunk:find('rice-pudding.jsfx',1,true) and scan(chunk)[1].pcm==mono)
for _,target in ipairs{'truffle','rice-pudding','rocky-road'} do
  m.insert(a[2],target)
  assert(scan(chunk)[1].pcm==mono)
end
m.insert(a[7],'rocky-road')
assert(scan(chunk)[1].pcm==stereo)
assert(not pcall(m.insert,a[7],'truffle'))
assert(not pcall(scan,record('rocky-road',bank:sub(1,-5))))
assert(not pcall(scan,record('truffle',floats(2,48000,0,0/0))))
assert(not pcall(scan,chunk:gsub('<JS_SER','<JS_SER\n====')))
assert(not pcall(m.export,a[7],path))
os.remove(path)
m.export(a[7],path)
local f=assert(io.open(path,'rb'))
local wav=f:read('a')
f:close()
os.remove(path)
assert(wav:sub(45)==stereo and string.unpack('<I4',wav,25)==32000)
print('Media audio OK')

local link='Pantry/PF-0123456789abcdef.wav'
local suffix=floats(7341022,0)..string.pack('<s4',link)..'\0\0'..floats(#link,7341022)
local linked=scan(record('sweets',rack..wave..suffix))
assert(#linked==3 and linked[1].pcm==mono and linked[2].pcm==stereo and linked[3].state==floats(1)..wave)
os.remove(path)
