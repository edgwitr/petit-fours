local r=reaper
local base=r.GetResourcePath()..'/'
if not base:match('/tmp/PFHost%.[^/]+/$') or not r.file_exists(base..'PF-LAB-ONLY') then return end
local phase=base..'transfer-phase'
local f=io.open(phase,'r')
if not f then return end
local stage=f:read('l')
f:close()
if stage~='run' and stage~='bare' then return end
local dir=base..'transfer/'
local out=dir..stage..'/'
r.RecursiveCreateDirectory(out,0)
local log=assert(io.open(out..'log.txt','w'))
local function note(x) log:write(x,'\n') log:flush() end
local function render(proj,name)
  r.SelectProjectInstance(proj)
  r.GetSetProjectInfo_String(proj,'RENDER_FILE',out,true)
  r.GetSetProjectInfo_String(proj,'RENDER_PATTERN',name,true)
  note(name)
  r.Main_OnCommand(42230,0)
end
local function run()
  local _,path=r.EnumProjects(-1,'')
  assert(path=='' and r.CountTracks(0)==0 and r.IsProjectDirty(0)==0)
  local modes=stage=='run' and {'bank','reverse','local','relative','cache','eel'} or {'bank','reverse','local','relative'}
  if stage=='bare' then
    -- Start with no resident slots. Never run a relay or wait for audio.
    for _,case in ipairs({'empty1','saved1','reverse2'}) do
      r.Main_OnCommand(40859,0)
      local file=case=='saved1' and dir..'run/copy.RPP' or dir..case..'/song.RPP'
      r.Main_openProject('noprompt:'..file)
      local tab,loaded=r.EnumProjects(-1,'')
      assert(loaded==file)
      render(tab,case=='reverse2' and 'cold2' or case)
    end
  end
  for _,mode in ipairs(modes) do
    local tabs={}
    for id=1,2 do
      r.Main_OnCommand(40859,0)
      local file=dir..mode..id..'/song.RPP'
      note('open '..file)
      r.Main_openProject('noprompt:'..file)
      local proj,loaded=r.EnumProjects(-1,'')
      assert(loaded==file,loaded)
      tabs[id]=proj
      render(proj,mode..id)
    end
    assert(tabs[1]~=tabs[2])
    for id,tab in ipairs(tabs) do
      render(tab,mode..id..'-again')
    end
    if mode=='bank' then
      r.SelectProjectInstance(tabs[1])
      local t=r.GetTrack(tabs[1],1)
      r.Undo_BeginBlock2(tabs[1])
      r.TrackFX_SetParam(t,0,0,2)
      r.Undo_EndBlock2(tabs[1],'Change asset',2)
      render(tabs[1],'swap2')
      r.Undo_DoUndo2(tabs[1])
      render(tabs[1],'undo1')
      r.Undo_DoRedo2(tabs[1])
      render(tabs[1],'redo2')
      r.Undo_DoUndo2(tabs[1])
      r.Main_SaveProjectEx(tabs[1],out..'copy.RPP',0)
    end
  end
  if stage=='bare' then
    r.Main_OnCommand(40859,0)
    r.Main_openProject('noprompt:'..dir..'empty1/song.RPP')
    render(r.EnumProjects(-1,''),'orphan1')
    r.Main_OnCommand(40859,0)
    r.Main_openProject('noprompt:'..dir..'bank1/song.RPP')
    local proj=r.EnumProjects(-1,'')
    local track=r.GetTrack(proj,1)
    for i=1,10 do
      r.Undo_BeginBlock2(proj)
      r.TrackFX_SetParam(track,0,2,i)
      r.Undo_EndBlock2(proj,'Consumer edit '..i,2)
    end
    render(proj,'edited1')
  end
  note('done')
  log:close()
  local mark=assert(io.open(phase,'w'))
  mark:write('done')
  mark:close()
end
local t=r.time_precise()
local function start()
  if r.time_precise()-t<10 then r.defer(start) else run() end
end
r.defer(start)
