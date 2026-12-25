-- Called by handoff.py, only in a fresh fixture.
local dir=assert(arg[1])..'/'
local function read(path)
  local f <close> = io.open(path,'rb')
  if f then return f:read('a') end
end
reaper={file_exists=function(path) return read(path)~=nil end}
local m=dofile('Actions/pantry.lua')
local function check(src,dest,want,pack)
  assert(m.convert(dir..src..'.rpl',dir..dest..'.rpl',dir,'Pantry',pack,dir..'Pool')==4)
  assert(read(dir..dest..'.rpl')==read(dir..want..'.rpl'))
end
-- Embedded data has no stem. Simulate EnumerateFiles for the known fixture entries.
local media=dofile('Actions/media.lua')
local f <close> = assert(io.open(dir..'Light.rpl'))
f:read('l') f:read('l')
local data=media.decode(f:lines())
local leaves={}
for folder,leaf in data:gmatch('Pantry/(%a+)/([^%z]-%.wav)') do leaves[folder]=leaf end
function reaper.EnumerateFiles(base,i)
  if i==0 then return leaves[base:match('/(%a+)$')] end
end
check('Mixed','Packed','Portable',true)
check('Mixed','Extracted','Light',false)
check('Extracted','Repacked','Portable',true)
check('Packed','Reextracted','Light',false)
print('Four sample/IR combinations, both directions and round trips byte-identical')
