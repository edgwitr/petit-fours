-- Load once per ReaScript. No windows, listeners or project changes on import.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local function action(name) return assert(loadfile(dir..name..'.lua')) end
local favorites=dofile(dir..'fx/init.lua').favorites
local pf={fx={},tracks={select=action('TrackSearch'),sets=action('TrackSets')}}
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
