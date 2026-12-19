local dir = debug.getinfo(1, 'S').source:match('^@(.+[/\\])')
local waffle = dofile(dir .. 'waffle/init.lua')
waffle.setup {
  dock = 1, title = 'Device Rack', panels = { 'rack' },
  keys = { [' '] = 'play', u = 'undo', m = 'mute', s = 'solo' },
}
