-- Copy one current pattern. Leave kit, Source and automation untouched.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local function run(scene)
  assert(r.CountSelectedTracks(0)==1,'Select one track with Biscuit')
  local track=r.GetSelectedTrack(0,0)
  local ok,chunk=r.GetTrackStateChunk(track,'',false)
  assert(ok,'Cannot read track')
  local decode=assert(loadfile(dir..'Pantry.lua'))('module').decode
  local data,swing
  -- Only a direct track FX. Ignore input FX, containers and item takes.
  local lines=chunk:gmatch('[^\r\n]+')
  local depth,chain=0,false
  for line in lines do
    if line:match('^%s*>') then
      depth=depth-1
      if depth==1 then chain=false end
    elseif line:match('^%s*<') then
      if depth==1 then chain=line:match('^%s*<FXCHAIN%s*$') end
      if chain and depth==2 and line:gsub('\\','/'):match('^%s*<JS "?petit%-fours/biscuit%.jsfx"?%s') then
        assert(not data,'Use a track with only one Biscuit')
        local fields=(lines() or ''):gmatch('%S+')
        for i=1,15 do fields() end
        swing=assert(tonumber(fields()),'Cannot read Biscuit swing')
        assert((lines() or ''):match('^%s*>') and (lines() or ''):match('^%s*<JS_SER%s*$'),'Missing Biscuit pattern')
        data=decode(lines)
      else depth=depth+1 end
    end
  end
  assert(data,'Add Biscuit to the track FX chain')
  local notes=dofile(dir..'waffle/rhythm.lua').biscuit(data,swing)
  return dofile(dir..'waffle/put_rhythm.lua')(track,notes,scene)
end

if ... then return run(...) end
r.defer(function() end)
local ok,value=r.GetUserInputs('Copy Biscuit pattern',1,'Scene (0 = arrange)','0')
if not ok then return end
local done,err=pcall(run,tonumber(value))
if not done then r.ShowMessageBox(tostring(err):gsub('^.-%.lua:%d+: ',''),'Biscuit',0) end
