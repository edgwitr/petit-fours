-- Run from the project root with Lua 5.4. Use only a newly created test directory.
local dir = assert(arg[1])
local path = dir .. "/Scripts/__startup.lua"
assert(dir:match("/pf%-theme%.[%w]+$") and not io.open(path, "rb"))
local function read(file)
  local f = assert(io.open(file, "rb"))
  local bytes = f:read("*a")
  f:close()
  return bytes
end
local function write(bytes)
  local f = assert(io.open(path,"wb"))
  assert(f:write(bytes))
  assert(f:close())
end

local installer = "Actions/Theme Setup.lua"
local answer, status, theme, tick, stop
local memory = {[0]=0,[1]=0}
reaper = {
  get_action_context = function() return false,installer end,
  GetResourcePath = function() return dir end,
  RecursiveCreateDirectory = function(folder) assert(folder == dir .. "/Scripts") end,
  ShowMessageBox = function(msg,_,buttons)
    if buttons == 0 then status = msg else return answer end
  end,
  gmem_attach = function(name) assert(name=="PetitFoursTheme") end,
  gmem_read = function(i) return memory[i] end,
  gmem_write = function(i,v) memory[i]=v end,
  GetLastColorThemeFile = function() return theme end,
  time_precise = function() return memory[1]+os.clock() end,
  defer = function(fn) tick = fn end,
  atexit = function(fn) stop = fn end
}
local function setup(choice)
  answer,status = choice,nil
  dofile(installer)
  return status
end
assert(not setup(7) and not io.open(path,"rb"))
assert(setup(6):match("Restart"))
local fresh = read(path)
assert(not fresh:find(dir,1,true) and not fresh:find("dofile",1,true))
assert(setup(6):match("Already") and read(path)==fresh)
assert(not setup(2) and read(path)==fresh)
local prior = "\239\187\191-- user\r\nreturn 123"
write(prior)
assert(setup(6):match("Restart"))
assert(read(path..".petit-fours.bak")==prior)
theme = [[C:\音楽\ColorThemes\Petit Fours - Chocolat.ReaperThemeZip]]
assert(dofile(path)==123 and memory[0]==1)
local old_tick, old_stop = tick, stop
assert(dofile(path)==123)
old_tick()
old_stop()
assert(memory[0]==1)
theme = "/tmp/Petit Fours - Whipped Cream.ReaperTheme"
reaper.time_precise = function() return 100 end
tick()
assert(memory[0]==2)
theme = "/tmp/Default_7.0.ReaperThemeZip"
reaper.time_precise = function() return 101 end
tick()
assert(memory[0]==1)
theme = [[C:\音楽\ColorThemes\PETIT FOURS - WHIPPED CREAM.REAPERTHEMEZIP]]
reaper.time_precise = function() return 102 end
tick()
assert(memory[0]==2)
stop()
assert(memory[0]==0)
assert(setup(7):match("Restart") and read(path)==prior)
write(read("Actions/__startup.lua"))
assert(setup(6):match("Restart") and read(path)==fresh)
write(read("Actions/__startup.lua").."-- Pantry\n")
assert(setup(6):match("Restart") and read(path)==fresh.."-- Pantry\n")
assert(setup(7):match("Restart") and read(path)=="-- Pantry\n")
for _,invalid in ipairs({"-- BEGIN Petit Fours theme sync","if then"}) do
  write(invalid)
  assert(setup(6) and read(path)==invalid)
end
print("Theme startup: install, cancel, repeated setup, legacy migration, backup, theme switching and removal OK")
