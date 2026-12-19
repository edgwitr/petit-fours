local r=reaper
local root=r.GetResourcePath()..'/'
if not root:match('/tmp/PFHost%.[^/]+/$') or not r.file_exists(root..'PF-LAB-ONLY') then return end
local out=root..'pantry/'
local function phase(s)
  local f=assert(io.open(out..'phase','w'))
  f:write(s)
  f:close()
end
local f=assert(io.open(out..'phase'))
local stage=f:read('l')
f:close()
if stage~='build' and stage~='cold' and stage~='reuse' then return end
phase('running')
local log=assert(io.open(out..stage..'.txt','w'))
local function note(s) log:write(s,'\n') log:flush() end
local function open(name)
  r.Main_OnCommand(40859,0)
  r.Main_openProject('noprompt:'..out..name..'.RPP')
  local p,path=r.EnumProjects(-1,'')
  assert(path==out..name..'.RPP')
  return p
end
local function render(name)
  note(name)
  r.GetSetProjectInfo_String(0,'RENDER_FILE',out,true)
  r.GetSetProjectInfo_String(0,'RENDER_PATTERN',stage..name,true)
  r.Main_OnCommand(42230,0)
end
local function save(name)
  r.Main_SaveProjectEx(0,out..name..'.RPP',0)
end
local function run()
  assert(r.CountTracks(0)==0 and r.IsProjectDirty(0)==0)
  if stage=='build' then
    local m=dofile(out..'pantry.lua')
    assert(not pcall(m.read,out..'blank.RPP'))
    for i=1,3 do
      local body=m.read(out..i..'/tone.wav')
      note('read '..#body)
      open('blank')
      r.Undo_BeginBlock2(0)
      local t,record=m.add(body,true,2)
      r.Undo_EndBlock2(0,"Import",-1)
      save('shared'..i)
      render('shared'..i)
      if i==1 then
        r.Undo_BeginBlock2(0)
        local _,again=m.add(body,true,2)
        assert(again==record and r.CountTracks(0)==3)
        r.Undo_EndBlock2(0,'Add reader',-1)
        r.Undo_DoUndo2(0)
        assert(r.CountTracks(0)==2)
        r.Undo_DoRedo2(0)
        assert(r.CountTracks(0)==3)
        r.Undo_DoUndo2(0)
        r.TrackFX_SetParam(r.GetTrack(0,1),0,4,1)
        render('conv')
        open('blank')
        m.add(body,false,1)
        save('direct')
        render('direct')
        open('blank')
        m.reader(record,2)
        save('clone')
        render('clone')
        open('blank')
        m.reader(string.pack('<ffff',1,2,3,4),2)
        save('missing')
        render('missing')
      end
    end
    for i=1,3 do assert(os.rename(out..i..'/tone.wav',out..i..'/hidden.bin')) end
    phase('cold')
  elseif stage=='cold' then
    for _,name in ipairs({'clone','shared2','missing','shared1','shared3','direct'}) do
      open(name)
      render(name)
    end
    local m=dofile(out..'pantry.lua')
    for _,name in ipairs({'shared1','shared3','direct'}) do
      open(name)
      local rec=assert(m.record(r.GetTrack(0,0)))
      local dest=out..name..'-export.wav'
      m.export(rec,dest)
      assert(m.read(dest)==rec:sub(17))
    end
    phase('reuse')
  else
    local m=dofile(out..'pantry.lua')
    assert(loadfile(out..'Pantry Lab.lua'))
    assert(not pcall(m.fromProject,out..'clone.RPP'))
    assert(not pcall(m.fromProject,out..'direct.RPP',2))
    for _,name in ipairs({'direct','shared3'}) do
      local body=m.fromProject(out..name..'.RPP')
      assert(body==m.read(out..name..'-export.wav'))
      open('blank')
      m.add(body,false,2)
      render(name)
    end
    phase('done')
  end
  note('done')
end
local start=r.time_precise()
local function wait()
  if r.time_precise()-start<8 then r.defer(wait)
  else
    local ok,err=xpcall(run,debug.traceback)
    if not ok then note(err) end
    log:close()
  end
end
r.defer(wait)
