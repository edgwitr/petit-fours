-- Optional one-shot save for handoff or immediate shutdown. Leave native shortcuts alone.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
dofile(dir..'pantry.lua').saveAction(false)
