local dir = debug.getinfo(1, 'S').source:match('^@(.+[/\\])')
local waffle = dofile(dir .. 'waffle/init.lua')
waffle.setup {
  dock = 0,
  title = 'Clip Capture',
  panels = { 'launcher' },
  transport = { 'undo' },
  keys = { [' '] = 'audition', c = 'launch', u = 'undo',
           ['1'] = 'scene1', ['2'] = 'scene2', ['3'] = 'scene3', ['4'] = 'scene4' },
}
