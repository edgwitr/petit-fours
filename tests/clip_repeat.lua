-- Run from REAPER with two independently generated PetitClipLab.RPP tabs.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local active=r.EnumProjects(-1,'')
local other
for i=0,math.huge do
  local p,path=r.EnumProjects(i,'')
  if not p then break end
  if p~=active and path:match('[/\\]PetitClipLab%.RPP$') then other=p break end
end
assert(other and r.GetPlayStateEx(other)==0,'Open a second stopped fixture in another tab')
local function check(p,id)
  for i=0,2 do
    local track=assert(r.GetTrack(p,i))
    for fx=0,1 do
      local _,name=r.TrackFX_GetParamName(track,fx,1,'')
      assert(name=='Session' and r.TrackFX_GetParam(track,fx,1)==id,'Unexpected session')
    end
  end
end
check(other,0)
check(active,0)
assert(loadfile(dir..'../Actions/ClipLab.lua'))(5)
local session=r.gmem_read(0)
assert(session>0)
check(active,session)
check(other,0)
