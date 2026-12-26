-- Lua 5.4. Build disposable comparison projects only, never edit a user's RPP.
-- Run from the repository root with a new empty directory as argument.
local root=assert(arg[1],'Pass an empty test directory')..'/'
local function read(path)
  local f <close> = assert(io.open(path,'rb'))
  return f:read('a')
end
reaper={file_exists=function(path)
  local f=io.open(path,'rb')
  if f then f:close() return true end
  return false
end}
local media=dofile('Actions/media.lua')
local function write(path,data)
  assert(not reaper.file_exists(root..path),path..' exists')
  local f=assert(io.open(root..path,'wb'))
  assert(f:write(data))
  assert(f:close())
end

-- Only these two products use this exact preprocessor and @init layout.
local function standalone(fx)
  local function source(file) return read('Effects/'..file) end
  local code=source(fx..'.jsfx')
  local parts={}
  code=code:gsub('\nimport ([%w%-]+%.jsfx%-inc)',function(file)
    local body,n=source(file):gsub('\n@init\n','\n')
    assert(n==1 and not body:match('\n@%w'))
    parts[#parts+1]=body
    return '\n'
  end)
  assert(not code:find('\nimport '))
  code=code:gsub('<%? include%("([%w%-]+%.jsfx%-inc)"%); %?>',source)
  local result,n=code:gsub('@init\n',function()return '@init\n'..table.concat(parts,'\n')..'\n'end)
  assert(n==1 and not result:find('include(',1,true))
  return result
end

local function project(fx,state)
  return ([[<REAPER_PROJECT 0.1 "7.86" 0
  SAMPLERATE 48000 1 0
  TEMPO 120 4 4
  RENDER_RANGE 0 0 1 0 1000
  RENDER_FMT 0 2 48000
  <RENDER_CFG
    ZXZhdxgAAQ==
  >
  <TRACK
    NAME QA
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS %s.jsfx ""
        -
      >
      <JS_SER
%s
      >
      WAK 0 0
      BYPASS 0 0 0
      <JS petit-fours/peanut-brittle.jsfx ""
        -
      >
      WAK 0 0
    >
    <ITEM
      POSITION 0
      LENGTH 1
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        E 240 90 3c 60
        E 900 80 3c 00
        E 780 b0 7b 00
      >
    >
  >
>
]]):format(fx,media.encode(state))
end

local frames=768000
local parts={}
for i=0,frames-1 do
  parts[i+1]=string.pack('<f',math.floor(12000*math.sin(i*.045)*math.exp(-i/300000)+.5)/32768)
end
local pcm=table.concat(parts)
local sample='Samples/Test.wav'
local embedded=string.pack('<ff',frames,48000)..pcm
local linked=string.pack('<fI4',-1,#sample)..sample..string.rep('\0',-#sample%4)
media.export({n=frames,hz=48000,ch=1,pcm=pcm},root..'Effects/'..sample)
for fx,name in pairs{truffle='Truffle',['rice-pudding']='Rice Pudding'} do
  local localfx='PFTest'..name
  write('Effects/'..localfx..'.jsfx',standalone(fx))
  write('U'..name..'Full.RPP',project('petit-fours/'..fx,embedded))
  write('U'..name..'Local.RPP',project(localfx,linked))
end
