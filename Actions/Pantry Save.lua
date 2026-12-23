-- Optional one-shot save for handoff or immediate shutdown. Leave native shortcuts alone.
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local ok,result=pcall(dofile(dir..'pantry.lua').save)
if not ok then reaper.ShowMessageBox(tostring(result),'Pantry • Collection incomplete',0) end
