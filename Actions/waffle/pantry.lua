local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local pantry=assert(loadfile(dir..'../Pantry.lua'))('module')
local r,items=reaper,{}
return function(w)
  w.button(30,116,156,'Open RPP...',function()
    local ok,path=r.GetUserFileNameForRead('','Waffle - Pantry','RPP')
    if not ok then return end
    items={}
    w.pages.pantry=0
    pantry.scan(path,function(a,host)
      items[#items+1]={asset=a,title=(host==a.fx and host or host..'   /   '..a.fx)..'   /   '..a.label}
    end)
    w.message=path
  end,6)
  w.text(202,116,gfx.w-235,#items..' embedded IRs and wavetables',5)
  local first,last=w.page(#items,(gfx.h-270)//42)
  for i=first,last do
    local it=items[i+1]
    local y=162+42*(i-first)
    w.text(32,y,gfx.w-240,it.title)
    w.button(gfx.w-180,y,146,'+  New track',function() pantry.insert(it.asset) end)
  end
end
