-- Run in REAPER. Uses new temporary project tabs, never starts transport.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/'
local rhythm=assert(loadfile(dir..'Rhythm.lua'))
local path=os.tmpname()
os.remove(path)
assert(r.RecursiveCreateDirectory(path,0)>0)
local file=path..'/Rhythm.RPP'
r.Main_OnCommand(40859,0)
assert(r.CountTracks(0)==0 and r.GetPlayState()==0)
r.InsertTrackAtIndex(0,false)
local function track() return r.GetTrack(0,0) end
r.SetOnlyTrackSelected(track())
r.SetMediaTrackInfo_Value(track(),'B_MAINSEND',0)
assert(r.TrackFX_AddByName(track(),'JS: petit-fours/macaron.jsfx',false,-1)>=0,'Install Macaron')
r.Main_SaveProjectEx(0,file,0)
r.Main_openProject("noprompt:"..file)
assert(select(2,r.EnumProjects(-1,''))==file)
r.SetOnlyTrackSelected(track())
local function read() return dofile(dir..'waffle/lab.lua').rows[1] end
local function add(scene) return rhythm(36,13,5,-1,scene) end
r.SetEditCurPos(0,false,false)
assert(add(5)==5)
local original=read()[5].file
assert(original and not pcall(add,5) and read()[5].file==original)
r.Undo_DoUndo2(0)
assert(not read()[5] or not read()[5].file,'Cell Undo')
r.Undo_DoRedo2(0)
assert(read()[5].file==original,'Cell Redo')
assert(add(0)==5 and r.CountMediaItems(0)==1)
assert(not pcall(add,0) and not read()[1].kind,'Protect item without populating a cell')
r.Undo_DoUndo2(0)
assert(r.CountMediaItems(0)==0 and read()[5].file==original,'Item Undo')
r.Undo_DoRedo2(0)
local perf=assert(loadfile(dir..'waffle/performance.lua'))(dofile(dir..'waffle/bank.lua'))
local function item(i) return perf.item(r.GetTrackMediaItem(track(),i)) end
local function check()
  local row=read()
  local notes=item(0)
  assert(not row[1].kind and #notes==5 and #row[5]==5 and row[5].file==original)
  for i,v in ipairs(notes) do
    for j=1,5 do assert(math.abs(v[j]-row[5][i][j])<1e-6,'Note mismatch '..i..'/'..j..' '..v[j]..' vs '..row[5][i][j]) end
  end
end
check()
r.Main_SaveProject(0,false)
r.Main_OnCommand(40859,0)
r.Main_openProject('noprompt:'..file)
check()
local copy=assert(loadfile(dir..'Macaron.lua'))
r.SetOnlyTrackSelected(track())
r.SetEditCurPos(r.TimeMap2_QNToTime(0,4),false,false)
assert(r.TrackFX_SetParam(track(),0,13,1) and r.TrackFX_SetParam(track(),0,14,25))
local count=copy(6)
assert(count>10 and not pcall(copy,6))
r.Undo_DoUndo2(0)
assert(not read()[6] or not read()[6].file)
r.Undo_DoRedo2(0)
assert(copy(0)==count and not pcall(copy,0))
assert(r.TrackFX_GetParam(track(),0,13)==1,'Source changed')
r.Undo_DoUndo2(0)
assert(r.CountMediaItems(0)==1)
r.Undo_DoRedo2(0)
local function verify()
  local row=read()
  local function events(cell)
    assert(#cell==count)
    local out={}
    for _,v in ipairs(cell) do
      local tick=math.floor(v[1]*960+0.5)
      out[tick..'/'..v[4]]=v[5]
    end
    assert(out['0/36']==112 and out['1740/38']==45 and out['780/42']==48,'Swing or velocities')
    return out
  end
  assert(not row[2].kind)
  local a,b=events(item(1)),events(row[6])
  for k,v in pairs(a) do assert(b[k]==v,k) end
end
verify()
r.Main_SaveProject(0,false)
r.Main_openProject('noprompt:'..file)
verify()
r.ShowConsoleMsg('Rhythm PASS: Macaron, protected cells, MIDI item, Undo/Redo, reload\n')
