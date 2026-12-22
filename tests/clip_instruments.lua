-- Run in REAPER. Simulate only the print buffer and popup choice in a fresh tab.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'../Actions/'
local path=os.tmpname()
os.remove(path)
assert(r.RecursiveCreateDirectory(path,0)>0)
local file=path..'/ClipInstruments.RPP'
r.Main_OnCommand(40859,0)
assert(r.CountTracks(0)==0 and r.GetPlayState()==0)
r.InsertTrackAtIndex(0,false)
r.Main_SaveProjectEx(0,file,0)
r.Main_openProject('noprompt:'..file)
assert(select(2,r.EnumProjects(-1,''))==file)
local lab=dofile(dir..'waffle/lab.lua')
local ui=dofile(dir..'waffle/init.lua')
local pantry=assert(loadfile(dir..'Pantry.lua'))('module')
local choice
local function module(name,env)
  return assert(loadfile(dir..'waffle/'..name..'.lua','t',setmetatable(env,{__index=_G})))(lab.bank)
end
local cells=module('cells',{gfx={showmenu=function(menu)
  assert(menu:find('New Tart') and menu:find('New Granita'))
  return choice
end}})
local n,hz=96000,48000
local printFX=module('performance',{reaper={gmem_read=function(i)
  if i==2 then return 100 elseif i==3 then return n elseif i==4 then return hz end
  return ({1.25,-.5,-.25,.25})[i%4+1]
end}})
cells.edit(ui,lab.bank,lab.rows,1,1,{wav=printFX.wav()})
local clip=lab.rows[1][1]
local expected=string.rep(string.pack('<ff',.375,0),n//2)
assert(clip.sample(0)==1 and clip.mono()==expected)
local ok,err=pcall(pantry.fromClip,{count=768001,hz=hz,mono=error},'slice')
assert(not ok and err:find('Trim WAV') and r.CountTracks(0)==1)
local hosts={'slice','granita'}
for i,name in ipairs(hosts) do
  choice=i+7
  local target=cells.edit(ui,lab.bank,lab.rows,1,1,'menu')
  assert(target==name)
  pantry.fromClip(clip,target)
  assert(r.CountTracks(0)==i+1)
  r.Undo_DoUndo2(0)
  assert(r.CountTracks(0)==i)
  r.Undo_DoRedo2(0)
  assert(r.CountTracks(0)==i+1)
end
r.Main_SaveProject(0,false)
r.Main_openProject('noprompt:'..file)
local saved=dofile(dir..'waffle/lab.lua').rows[1][1]
assert(saved.file==clip.file and saved.mono()==expected)
r.Main_SaveProject(0,false)
local count=0
pantry.scan(file,function(asset,host)
  count=count+1
  assert(host==hosts[count] and asset.ch==1 and asset.n==n and asset.hz==hz and asset.pcm==expected)
end)
assert(count==2)
