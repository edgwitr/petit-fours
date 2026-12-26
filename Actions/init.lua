-- Load once per ReaScript. No windows, listeners or project changes on import.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local function action(name)
  return function(...) return assert(loadfile(dir..name..'.lua'))(...) end
end
local favorites=dofile(dir..'fx/init.lua').favorites
local pf={fx={},tracks={select=action('TrackSearch'),sets=action('TrackSets')}}
pf.rhythm=action('Rhythm')
pf.fx.flow=action('FXFlow')
pf.fx.assign=action('Petit Fours Touch and Assign')
pf.media=action('media')
pf.pantry=action('pantry')
-- pf.patch { ... } applies a patch. pf.patch.save(path) writes one.
pf.patch=setmetatable({},{
  __index=function(_,name) return action('patch')()[name] end,
  __call=function(_,...) return action('patch')().apply(...) end,
})
pf.extract=action('Extract Media')
pf.clips=dofile(dir..'waffle/launcher.lua')
pf.clips.open=action('Waffle')
-- Use the registered action for EEL and windows that need their own gfx context.
function pf.command(id)
  return function()
    local cmd=reaper.NamedCommandLookup(id)
    assert(cmd~=0,'Action unavailable: '..id)
    reaper.Main_OnCommand(cmd,0)
  end
end
local add,set=action('FavoriteFX'),action('SetFX')
function pf.fx.add(key,accept) return add(key,favorites,accept) end
function pf.fx.set(key,param,value) return set(key,param,value,favorites) end
function pf.setup(opts)
  for key,name in pairs(opts.favorites or {}) do favorites[key]=name end
  if opts.pantry==false then
    -- Let the watcher release its own gmem attachment on its next tick.
    reaper.SetExtState('PetitFours','PantryOwner','',false)
  elseif opts.pantry then
    -- Separate ReaScript so Waffle and other clients keep their gmem attachment.
    local folder=opts.pantry==true and '' or opts.pantry.path
    assert(type(folder)=='string' and (folder=='' or folder:match('^/') or folder:match('^%a:[/\\]'))
      and #folder<=900,'Pantry needs an absolute directory')
    reaper.SetExtState('PetitFours','PantryPath',folder,false)
    local id=reaper.AddRemoveReaScript(true,0,dir..'Pantry Sync.lua',true)
    assert(id~=0,'Could not register Pantry Sync')
    reaper.Main_OnCommand(id,0)
  end
  if opts.waffle then
    assert(not opts.waffle.panels,'Panel setup retired. Use pf.clips.open { modal = true }.')
    return pf.clips.open(opts.waffle)
  end
end
return pf
