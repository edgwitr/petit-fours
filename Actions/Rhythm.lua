-- One selected track. Destination 0 means the edit cursor, 1 and up a Clips scene.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'waffle/'
local function run(pitch,steps,hits,shift,scene)
  assert(r.CountSelectedTracks(0)==1,'Select exactly one track')
  local track=r.GetSelectedTrack(0,0)
  local notes=dofile(dir..'rhythm.lua').notes(pitch,steps,hits,shift)
  assert(#notes>0,'Choose at least one hit')
  local ui=dofile(dir..'init.lua')
  local lab=dofile(dir..'lab.lua')
  local bank=lab.bank
  assert(math.tointeger(scene) and scene>=0 and scene<=bank.maxCols,'Invalid scene')
  local i=r.GetMediaTrackInfo_Value(track,'IP_TRACKNUMBER')
  local row=lab.rows[i]
  if scene>0 then
    assert(row.folder,'Save the project before creating a cell')
    local cell=row[scene]
    assert(not cell or not (cell.kind or cell.file),'Choose an empty cell')
    dofile(dir..'cells.lua').edit(ui,bank,lab.rows,i,scene,notes)
  else
    local pos=r.GetCursorPosition()
    local stop=r.TimeMap2_QNToTime(0,r.TimeMap2_timeToQN(0,pos)+4)
    for j=0,r.CountTrackMediaItems(track)-1 do
      local item=r.GetTrackMediaItem(track,j)
      local start=r.GetMediaItemInfo_Value(item,'D_POSITION')
      assert(start>=stop-1e-8 or start+r.GetMediaItemInfo_Value(item,'D_LENGTH')<=pos+1e-8,
             'Choose an empty bar at the edit cursor')
    end
    local performance=assert(loadfile(dir..'performance.lua'))(bank)
    performance.insert(ui,lab.rows,notes,track,pos,bank)
  end
  return #notes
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
