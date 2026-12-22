-- Load once per ReaScript. No windows, listeners or project changes on import.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local function action(name)
  return function(...) return assert(loadfile(dir..name..'.lua'))(...) end
end
local favorites=dofile(dir..'fx/init.lua').favorites
local pf={fx={},tracks={select=action('TrackSearch'),sets=action('TrackSets')}}
pf.rhythm=action('Rhythm')
pf.biscuit=action('Biscuit')
pf.fx.flow=action('FXFlow')
pf.fx.assign=action('Petit Fours Touch and Assign')
pf.pantry=function() return action('Pantry')('module') end
pf.clips=dofile(dir..'waffle/launcher.lua')
pf.clips.open=action('Clips')
-- A Waffle key passes its panel as argument. Interactive actions take none.
function pf.run(fn)
  return function() return fn() end
end
-- Use the registered action for EEL and windows that need their own gfx context.
function pf.command(id)
  return function()
    local cmd=reaper.NamedCommandLookup(id)
    assert(cmd~=0,'Action unavailable: '..id)
    reaper.Main_OnCommand(cmd,0)
  end
end
function pf.clips.dock(id)
  local open=pf.command(id)
  return function(w)
    if not w.clips.forward(w.project,0) then open() end
    w.forward,w.message=true,'Clips keys   /   Tab → Waffle'
  end
end
local add,set=action('FavoriteFX'),action('SetFX')
function pf.fx.add(key,accept) return add(key,favorites,accept) end
function pf.fx.set(key,param,value) return set(key,param,value,favorites) end
function pf.prompt(fn)
  return function(w)
    local n, err = fn(false)
    w.message = err or (n and ('Count: ' .. n))
    return n or false
  end
end
function pf.setup(opts)
  for key,name in pairs(opts.favorites or {}) do favorites[key]=name end
  if opts.waffle then
    local w=dofile(dir..'waffle/init.lua')
    w.setup(opts.waffle)
    return w
  end
end
return pf
