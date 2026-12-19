local r=reaper
local root=r.GetResourcePath()..'/'
if not root:match('/tmp/PFHost%.[^/]+/$') or not r.file_exists(root..'PF-LAB-ONLY') then return end
local out=root..'embedded/'
local function phase(s)
  local f=assert(io.open(out..'phase','w'))
  f:write(s)
  f:close()
end
local f=assert(io.open(out..'phase'))
local stage=f:read('l')
f:close()
if stage~='build' and stage~='cold' and stage~='render' then return end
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
  if stage=='render' then
    for _,name in ipairs({'stereo','mono','double'}) do
      open(name)
      render(name)
    end
    phase('rendered')
    return
  end
  for _,host in ipairs({'ganache','assort','charlotte'}) do
    open(host..(stage=='build' and '-empty' or ''))
    render(host)
    save(host..(stage=='build' and '' or '-cold'))
  end
  if stage=='build' then
    assert(os.rename(out..'origin.wav',out..'offline.bin'))
    phase('cold')
  else
    local m=assert(loadfile(out..'Pantry.lua'))('test')
    r.Main_OnCommand(40859,0)
    for _,host in ipairs({'ganache','assort','charlotte'}) do
      local count=0
      m.scan(out..host..'-cold.RPP',function(asset)
        count=count+1
        note(host..' / '..asset.fx)
        if host=='charlotte' then
          m.insert(asset)
          if asset.fx=='ganache' then m.export(asset,out..'export.wav') end
        end
      end)
      assert(count==(host=='charlotte' and 2 or 1))
    end
    assert(r.CountTracks(0)==2)
    save('reuse')
    r.Undo_DoUndo2(0)
    assert(r.CountTracks(0)==1)
    r.Undo_DoRedo2(0)
    assert(r.CountTracks(0)==2)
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
