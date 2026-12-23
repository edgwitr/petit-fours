local r,g=reaper,gfx
local M={fonts={}}
local themes = {
  dark = {0x1c1518,0x2b2225,0x47373d,0xfff2de,0xd1bdb5,0x6debc0,0xff8099,0xffb46f},
  light = {0xfff8eb,0xfffdfc,0xf2e4d1,0x392520,0x695249,0x08694f,0xac2345,0x964414},
}
function M.theme()
  if not M.nextTheme or r.time_precise()>M.nextTheme then
    local path=(r.GetLastColorThemeFile() or ''):lower():gsub('zip$','')
    M.colors=path:find('petit fours %- whipped cream%.reapertheme$') and themes.light or themes.dark
    M.nextTheme=r.time_precise()+.25
  end
end
local function color(i)
  local c = M.colors[i]
  g.set((c>>16)/255, ((c>>8)&255)/255, (c&255)/255, 1)
end
function M.box(x,y,w,h,c)
  color(c)
  if w<6 or h<6 then g.rect(x,y,w,h) return end
  local d = math.min(5,w//2,h//2)
  g.rect(x+d,y,w-2*d,h)
  g.rect(x,y+d,w,h-2*d)
  for _,dx in ipairs{d,w-d-1} do
    for _,dy in ipairs{d,h-d-1} do g.circle(x+dx,y+dy,d,1,1) end
  end
end
local function font(size)
  if size~=M.size then
    if M.fonts[size] then g.setfont(size) else
      g.setfont(size,'Arial Rounded MT Bold',size)
      M.fonts[size]=true
    end
    M.size=size
  end
end
function M.text(x,y,w,s,c,size,center)
  font(size or 15)
  color(c or 4)
  g.x,g.y=x,y
  s=tostring(s)
  if g.measurestr(s)>w-6 then
    local n=0
    for pos in utf8.codes(s) do
      if g.measurestr(s:sub(1,pos-1)..'…')>w-6 then break end
      n=pos-1
    end
    s=s:sub(1,n)..'…'
  end
  g.drawstr(s,center and 5 or 4,x+w,y+30)
end
function M.button(x,y,w,title,fn,active,h)
  h=h or 30
  local over=g.mouse_x>=x and g.mouse_x<x+w and g.mouse_y>=y and g.mouse_y<y+h
  M.box(x,y,w,h,active or (over and fn and 5 or 3))
  if w>10 then M.text(x,y+(h-30)//2,w,title,(active or (over and fn)) and 1 or 4,14,true) end
  if over and M.clicked and fn then M.pending=fn end
end
function M.edit(label,fn,project)
  local proj=project or r.EnumProjects(-1,'')
  r.Undo_BeginBlock2(proj)
  local ok,err=pcall(fn)
  r.Undo_EndBlock2(proj,'Waffle - '..label,-1)
  r.UpdateArrange()
  if not ok then error(err) end
end
function M.name(t)
  local _,s=r.GetTrackName(t)
  return s
end
return M
