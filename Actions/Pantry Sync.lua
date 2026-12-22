-- Run once per session, or start with pf.setup { pantry = true }.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
dofile(dir..'pantry.lua').watch()
