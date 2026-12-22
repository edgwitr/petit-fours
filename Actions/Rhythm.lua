-- One selected track. Destination 0 means the edit cursor, 1 and up a Clips scene.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'waffle/'
local function run(pitch,steps,hits,shift,scene)
  assert(r.CountSelectedTracks(0)==1,'Select exactly one track')
  local track=r.GetSelectedTrack(0,0)
  local notes=dofile(dir..'rhythm.lua').notes(pitch,steps,hits,shift)
  return dofile(dir..'put_rhythm.lua')(track,notes,scene)
end

if ... then return run(...) end
r.defer(function() end)
local ok,s=r.GetUserInputs('Euclidean rhythm',5,'MIDI note,Steps,Hits,Rotation,Scene (0 = arrange),extrawidth=80','36,8,3,0,0')
if not ok then return end
local args={}
for v in (s..','):gmatch('([^,]*),') do
  if not tonumber(v) then return r.ShowMessageBox('Enter five integers.','Rhythm',0) end
  args[#args+1]=tonumber(v)
end
local done,err=pcall(run,table.unpack(args))
if not done then r.ShowMessageBox(tostring(err):gsub('^.-%.lua:%d+: ',''),'Rhythm',0) end
