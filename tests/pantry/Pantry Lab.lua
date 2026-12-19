-- Load this file in the Actions list. Keep pantry.lua beside it.
local r=reaper
local m=dofile(debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'pantry.lua')
local function run()
  local ok,choice=r.GetUserInputs('Pantry Lab',1,'1 WAV  2 RPP  3 Export  4 Shared WAV,extrawidth=160','1')
  if not ok then return end
  if choice=='3' then
    local t=assert(r.GetSelectedTrack(0,0),'Select a direct IR or bank track')
    local record=assert(m.record(t),'No embedded audio on this track')
    local accept,path=r.GetUserInputs('Float WAV',1,'New absolute path,extrawidth=300','')
    if accept then
      assert(path:match('^/') or path:match('^%a:[/\\]'),'Absolute path required')
      m.export(record,path)
    end
    return
  end
  assert(choice=='1' or choice=='2' or choice=='4','Choose 1 to 4')
  local accept,path=r.GetUserFileNameForRead('','Pantry Lab',choice=='2' and 'RPP' or 'wav')
  if not accept then return end
  local body
  if choice=='2' then
    local yes,index=r.GetUserInputs('Pantry RPP',1,'Embedded asset number','1')
    if not yes then return end
    body=m.fromProject(path,assert(tonumber(index)))
  else
    body=m.read(path)
  end
  local hz=string.unpack('<f',body,5)
  assert(hz==r.GetSetProjectInfo(0,'PROJECT_SRATE',0,false)
    or r.ShowMessageBox(('Requires %d Hz for playback. Continue?'):format(hz),'Pantry',4)==6,'Import cancelled')
  r.Undo_BeginBlock2(0)
  local success,result=pcall(m.add,body,choice=='4')
  r.Undo_EndBlock2(0,'Pantry Lab import',-1)
  assert(success,result)
  r.SetOnlyTrackSelected(result)
  r.TrackList_AdjustWindows(false)
end
local ok,err=pcall(run)
if not ok then r.ShowMessageBox(tostring(err),'Pantry Lab',0) end
