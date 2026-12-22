-- Run once from the Actions list. Theme.lua must be beside this file at setup time.
local r = reaper
local title = "Petit Fours • Theme"
local first = "-- BEGIN Petit Fours theme sync"
local last = "-- END Petit Fours theme sync"

local function read(path, optional)
  local f, err, code = io.open(path, "rb")
  if not f and optional and code == 2 then return nil end
  assert(f, err)
  local data, failure = f:read("*a")
  f:close()
  return assert(data, failure)
end

local function save(path, old, data)
  -- Stage and verify before moving the original. Windows rename cannot overwrite.
  local temp = path .. ".petit-fours.tmp"
  local backup = path .. ".petit-fours.bak"
  assert(not read(temp, true), "Check existing temporary file: " .. temp)
  local f = assert(io.open(temp, "wb"))
  local ok, err = f:write(data)
  assert(f:close())
  assert(ok, err)
  assert(read(temp) == data and read(path, true) == old, "File changed during setup")
  if old then
    local i = 0
    while read(backup, true) do
      i = i + 1
      backup = path .. ".petit-fours.bak." .. i
    end
    assert(os.rename(path, backup))
  end
  local moved, failure = os.rename(temp, path)
  if not moved and old then assert(os.rename(backup, path)) end
  assert(moved, failure)
  return old and ("\nBackup: " .. backup) or ""
end

local function setup()
  local _, script = r.get_action_context()
  local dir = assert(script:match("^.*[/\\]"))
  local scripts = r.GetResourcePath() .. "/Scripts"
  local path = scripts .. "/__startup.lua"
  local original = read(path, true)
  local body = original or ""
  local bom = body:match("^\239\187\191") or ""
  body = body:sub(#bom+1)
  local start = body:find(first, 1, true)
  local finish = body:find(last, 1, true)
  if start or finish then
    assert(start == 1 and finish and not body:find(first, 2, true)
           and not body:find(last, finish+1, true), "Check theme markers in " .. path)
    body = body:sub(finish+#last):gsub("^\r?\n", "", 1)
  elseif body:find("/Scripts/petit-fours/Theme.lua", 1, true) then
    -- Only strip the exact legacy prefix. Preserve any appended startup actions.
    local legacy = read(dir .. "__startup.lua")
    assert(body:sub(1,#legacy) == legacy, "Remove the old Theme.lua loader first: " .. path)
    body = body:sub(#legacy+1)
    start = 1
  end
  local prompt = start and "Yes: update theme sync.\nNo: remove theme sync.\nCancel: keep current settings."
                        or "Enable automatic theme sync for Petit Fours JSFX?"
  local answer = r.ShowMessageBox(prompt .. "\n\n" .. path, title, start and 3 or 4)
  if answer ~= 6 and not (start and answer == 7) then return end
  local result = bom
  if answer == 6 then
    local source = read(dir .. "Theme.lua")
    assert(load(source, "Theme.lua", "t"))
    result = result .. first .. "\ndo\n" .. source .. "\nend\n" .. last .. "\n"
  end
  result = result .. body
  assert(load(result:sub(#bom+1), path, "t"))
  local message = "Already up to date."
  if result ~= original then
    r.RecursiveCreateDirectory(scripts, 0)
    message = "Restart REAPER to apply changes." .. save(path, original, result)
  end
  r.ShowMessageBox(message, title, 0)
end

local ok, err = pcall(setup)
if not ok then r.ShowMessageBox(tostring(err), title, 0) end
