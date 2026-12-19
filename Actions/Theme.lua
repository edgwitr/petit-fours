-- Follow the selected REAPER theme without touching any project or FX parameter.
local r = reaper
r.gmem_attach("PetitFoursTheme")
-- New invocations replace older listeners, including a manual start after startup.
local owner = r.gmem_read(1) + 1
r.gmem_write(1, owner)
r.atexit(function()
  if r.gmem_read(1) == owner then r.gmem_write(0, 0) end
end)

local next_check = 0
local function follow()
  local now = r.time_precise()
  if now >= next_check then
    if r.gmem_read(1) ~= owner then return end
    next_check = now + 0.25
    local path = r.GetLastColorThemeFile() or ""
    local name = (path:match("[^/\\]+$") or ""):lower()
    local light = name == "petit fours - whipped cream.reapertheme"
               or name == "petit fours - whipped cream.reaperthemezip"
    -- 0 = no listener, 1 = Chocolat, 2 = Whipped Cream.
    r.gmem_write(0, light and 2 or 1)
  end
  r.defer(follow)
end
follow()
