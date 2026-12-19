-- Optional loader for REAPER's Scripts directory.
local path = reaper.GetResourcePath() .. "/Scripts/petit-fours/Theme.lua"
if reaper.file_exists(path) then dofile(path) end
