-- Run in REAPER. Uses new project tabs and a temporary folder.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/'
local patch=dofile(dir..'patch.lua')
local folder=os.tmpname()
os.remove(folder)
assert(r.RecursiveCreateDirectory(folder,0)>0)
r.Main_OnCommand(40859,0)
assert(r.CountTracks(0)==0 and r.GetPlayState()==0)
local spec={
  osc={'Butter','Saw'},
  env={'Piping Bag',release=330},
  filter={'Chiffon Cake',audio='osc',cutoff={'env',600}},
  vca={'Cream Puff',audio='filter',control='env'},
  out='vca',macros={['filter.cutoff']={1,40}},level=-20,macro={25},
}
local function data(t) return patch.locate(select(2,r.GetTrackStateChunk(t,'',false))).data end
local function holds(t,graph,what) assert(data(t):sub(1,#graph)==graph,what) end
local graph=patch.build(spec)
local track=patch.apply(spec)
assert(r.CountTracks(0)==1 and r.TrackFX_GetCount(track)==1)
holds(track,graph,'New track')
assert(math.abs(r.TrackFX_GetParam(track,0,0)+20)<1e-6,'Level')
r.Undo_DoUndo2(0)
assert(r.CountTracks(0)==0,'Undo track')
r.Undo_DoRedo2(0)
track=r.GetTrack(0,0)
holds(track,graph,'Redo track')

r.SetOnlyTrackSelected(track)
spec.osc[2],spec.level='Pulse',nil
local changed=patch.build(spec)
assert(patch.apply(spec)==track and r.CountTracks(0)==1)
holds(track,changed,'Update')
assert(math.abs(r.TrackFX_GetParam(track,0,0)+20)<1e-6,'Keep level')
r.Undo_DoUndo2(0)
holds(r.GetTrack(0,0),graph,'Undo update')
r.Undo_DoRedo2(0)

-- Every module, and the limits that float32 rounds outwards.
for i,one in ipairs{
  {a={'Chocolate',['in']=99.9},b={'Rice'},c={'Sugar',timbre=8},d={'Filo'},e={'Cream','Odd Harmonics'},f={'Coconut'},
    g={'Hand Mixer'},h={'Decorating Pen'},i={'Thermometer'},j={'Butter',rate=0.01},mix={'a','b'}},
  {a={'Kitchen Timer'},b={'Pie Divider',clock='a'},c={'Muffin Tin',points={1,-0.3,0.7}},d={'Pastry Brush'},
    e={'Kitchen Scale','A - B'},f={'Cookie Cutter'},g={'Measuring Spoon'},h={'Cookie Scoop'},i={'Sieve'},j={'Spatula'},k={'Funnel'}},
} do
  r.SetOnlyTrackSelected(r.GetTrack(0,0))
  holds(patch.apply(one),(patch.build(one)),'Modules '..i)
end
r.SetOnlyTrackSelected(r.GetTrack(0,0))
patch.apply(spec)
local file=folder..'/Patch.RPP'
r.Main_SaveProjectEx(0,file,0)
r.Main_OnCommand(40859,0)
r.Main_openProject('noprompt:'..file)
assert(select(2,r.EnumProjects(-1,''))==file,'Open the saved file')
track=r.GetTrack(0,0)
holds(track,changed,'Reload')
r.SetOnlyTrackSelected(track)
local lua=patch.save(folder..'/lead.lua')
assert(patch.build(dofile(lua))==changed,'Export')

-- A value above its limit must be refused, or the checks above prove nothing.
local media=dofile(dir..'media.lua')
local bad=changed:gsub(string.pack('<f',330):gsub('%W','%%%0'),(string.pack('<f',9000):gsub('%%','%%%%')),1)
assert(bad~=changed)
local state=select(2,r.GetTrackStateChunk(track,'',false)):gsub('<JS_SER\r?\n[^>]*>',function()
  return '<JS_SER\n'..media.encode(bad)..'\n>'
end)
r.SetTrackStateChunk(track,state,false)
assert(data(track):sub(1,#bad)~=bad,'The instrument accepted an invalid patch')
r.ShowConsoleMsg('Patch PASS: '..file..'\n')
