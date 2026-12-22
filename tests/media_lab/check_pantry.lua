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
local media=dofile('Actions/media.lua')
local m=dofile('tests/media_lab/pantry.lua')
local function convert(a,b,pack) return m.convert(dir..a,dir..b,dir,'Pantry',pack) end
local data=string.pack('<ffff',2,48000,0.125,-0.75)
local file=m.name(data)
local wav=dir..'Pantry/'..file
local header=('0 60 -15 '..('- '):rep(61)..'"QA"\0')
local title='<REAPER_PRESET_LIBRARY "JS: Petit Fours - Tart (Sampler)"\n'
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
write(rpp,block('slice')..block('granita'))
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
