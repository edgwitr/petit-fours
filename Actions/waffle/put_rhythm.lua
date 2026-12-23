-- Shared one-bar destination checks and undo semantics.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
return function(track,notes,scene)
  assert(r.GetPlayState()==0,'Stop playback first')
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
    local meter=dofile(dir..'meter.lua')
    local stop=meter.time(meter.at(pos)+4)
    for j=0,r.CountTrackMediaItems(track)-1 do
      local item=r.GetTrackMediaItem(track,j)
      local start=r.GetMediaItemInfo_Value(item,'D_POSITION')
      assert(start>=stop-1e-8 or start+r.GetMediaItemInfo_Value(item,'D_LENGTH')<=pos+1e-8,
             'Choose an empty bar at the edit cursor')
    end
    local performance=assert(loadfile(dir..'performance.lua'))(bank)
    performance.insert(ui,notes,track,pos)
  end
  return #notes
end
