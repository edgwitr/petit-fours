-- Register this file, or copy it beside the original and edit the recipe.
local dir = debug.getinfo(1, 'S').source:match('^@(.+[/\\])')
local waffle = dofile(dir .. 'waffle/init.lua')
waffle.setup {
  panels = { 'tracks', 'mixer', 'routing', 'automation', 'pantry', 'grid', 'arrange', 'launcher' },
  transport = { 'home', 'play', 'stop', 'repeat', 'undo' },
  keys = { [' '] = 'play', t = 'tracks', x = 'mixer', r = 'routing',
           a = 'automation', p = 'pantry', g = 'grid', v = 'arrange', m = 'mute',
           l = 'launcher', c = 'launch', ['1'] = 'scene1', ['2'] = 'scene2', ['3'] = 'scene3', ['4'] = 'scene4',
           s = { 'solo', 'mixer' }, u = 'undo' },
  pitches = { 67, 64, 60, 48, 42, 38, 36 },
}
