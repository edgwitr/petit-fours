-- No relay, preparation loop, FX window, edits or save between load and render.
local r=reaper
local root=r.GetResourcePath()..'/'
if not root:match('/tmp/PFHost%.[^/]+/$') or not r.file_exists(root..'PF-LAB-ONLY') then return end
local phase=io.open(root..'phase','r')
if not phase then return end
local active=phase:read('l')=='immediate'
phase:close()
if not active then return end
local out=root..'results/immediate/'
r.RecursiveCreateDirectory(out,0)
local function run()
  local _,name=r.EnumProjects(-1,'')
  assert(name=='' and r.CountTracks(0)==0 and r.IsProjectDirty(0)==0)
  for _,mode in ipairs({'lua','folder','bank','collected','hybrid','bus','embedded'}) do
    local path=root..'moved/'..mode..'/'..mode..'.RPP'
    r.Main_openProject('noprompt:'..path)
    local proj,loaded=r.EnumProjects(-1,'')
    assert(loaded==path)
    r.GetSetProjectInfo_String(proj,'RENDER_FILE',out,true)
    r.GetSetProjectInfo_String(proj,'RENDER_PATTERN',mode,true)
    r.Main_OnCommand(42230,0)
  end
  local f=assert(io.open(root..'phase','w'))
  f:write('done')
  f:close()
end
local start=r.time_precise()
local function startup()
  if r.time_precise()-start<10 then r.defer(startup) else run() end
end
r.defer(startup)
