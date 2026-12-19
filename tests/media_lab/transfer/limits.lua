local r=reaper
local root=r.GetResourcePath()..'/'
if not root:match('/tmp/PFHost%.[^/]+/$') or not r.file_exists(root..'PF-LAB-ONLY') then return end
local phase=root..'transfer-phase'
local f=assert(io.open(phase))
local active=f:read('l')=='limits'
f:close()
if not active then return end
local dir=root..'transfer/'
local out=dir..'limits/'
r.RecursiveCreateDirectory(out,0)
local function test(name,file,trackIndex)
  r.Main_OnCommand(40859,0)
  r.Main_openProject('noprompt:'..file)
  local proj,loaded=r.EnumProjects(-1,'')
  assert(loaded==file)
  r.GetSetProjectInfo_String(proj,'RENDER_FILE',out,true)
  r.GetSetProjectInfo_String(proj,'RENDER_PATTERN',name,true)
  r.Main_OnCommand(42230,0)
  if trackIndex then
    local t=r.GetTrack(proj,trackIndex)
    local fx=1-trackIndex
    assert(r.TrackFX_GetCount(t)==fx+1)
    for i=1,10 do
      r.Undo_BeginBlock2(proj)
      assert(r.TrackFX_SetParam(t,fx,2,i))
      r.Undo_EndBlock2(proj,name..' edit '..i,2)
    end
  end
end
local start=r.time_precise()
local function run()
  if r.time_precise()-start<10 then r.defer(run) return end
  local _,path=r.EnumProjects(-1,'')
  assert(path=='' and r.CountTracks(0)==0 and r.IsProjectDirty(0)==0)
  for _,mode in ipairs({'global','wrapper','helper'}) do
    for i=1,2 do test(mode..i,dir..mode..i..'/song.RPP') end
  end
  test('separate1',dir..'separate.RPP',1)
  test('joined1',dir..'joined.RPP',0)
  local done=assert(io.open(phase,'w'))
  done:write('done')
  done:close()
end
r.defer(run)
