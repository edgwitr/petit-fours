local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local pantry=assert(loadfile(dir..'../Pantry.lua'))('module')
local r,items,path=reaper,{}
return function(w)
  w.button(30,116,156,'Open RPP...',function()
    local ok,source=r.GetUserFileNameForRead('','Waffle - Pantry','RPP')
    if not ok then return end
    local found={}
    pantry.scan(source,function(...) found[#found+1]=pantry.title(...) end)
    path,items=source,found
    w.pages.pantry=0
    w.message=path
  end,6)
  w.text(202,116,gfx.w-235,#items..' embedded samples, IRs and wavetables',5)
  local first,last=w.page(#items,(gfx.h-(w.short and 166 or 270))//42)
  for i=first,last do
    local y=162+42*(i-first)
    w.text(32,y,gfx.w-240,items[i+1])
    w.button(gfx.w-180,y,146,'Use...',function() pantry.pick(path,i+1,items[i+1]) end)
  end
end
