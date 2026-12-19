local r=reaper
local root=r.GetResourcePath()..'/'
if not root:match('/tmp/PFHost%.[^/]+/$') or not r.file_exists(root..'PF-LAB-ONLY') then return end
local phase=root..'transfer-phase'
local f=assert(io.open(phase))
local stage=f:read('l')
f:close()
if stage~='switch' and stage~='reload' then return end
local work=root..'transfer/'
local dir=work..'switch/'
r.RecursiveCreateDirectory(dir,0)
local function run()
  local _,path=r.EnumProjects(-1,'')
  assert(path=='' and r.CountTracks(0)==0 and r.IsProjectDirty(0)==0)
  local file=stage=='switch' and work..'switch.RPP' or dir..'independent.RPP'
  r.Main_openProject('noprompt:'..file)
  local p,loaded=r.EnumProjects(-1,'')
  assert(loaded==file and r.CountTracks(p)==3)
  local t=r.GetTrack(p,2)
  local function render(name)
    r.GetSetProjectInfo_String(p,'RENDER_FILE',dir,true)
    r.GetSetProjectInfo_String(p,'RENDER_PATTERN',name,true)
    r.Main_OnCommand(42230,0)
  end
  local function choose(id)
    r.Undo_BeginBlock2(p)
    assert(r.TrackFX_SetParam(t,0,0,id))
    r.Undo_EndBlock2(p,'Switch bank asset',2)
  end
  if stage=='switch' then
    render('initial1')
    choose(2)
    render('selected2')
    r.Undo_DoUndo2(p)
    render('undo1')
    r.Undo_DoRedo2(p)
    render('redo2')
    r.Main_SaveProjectEx(p,dir..'independent.RPP',0)
  else
    render('reloaded2')
    choose(1)
    render('recalled1')
  end
  local marker=assert(io.open(phase,'w'))
  marker:write(stage=='switch' and 'reload' or 'done')
  marker:close()
end
local start=r.time_precise()
local function step()
  if r.time_precise()-start<10 then r.defer(step) else run() end
end
r.defer(step)
