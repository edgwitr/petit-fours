-- Draft in quarter notes. Keep imported timing until a note is edited.
local R={}
R.__index=R
local function clamp(x,a,b) return math.max(a,math.min(b,x)) end
function R.new(clip,title)
  local first=clip[1] or {0,0,0,60}
  local d=setmetatable({title=title,bars=clip.bars or 1,ppq=clip.ppq or 960,
    bar=1,ch=first[3],pitch=first[4],step=0,len=1,vel=100},R)
  -- Use a multiple of the original resolution for exact sixteenths where possible.
  while d.ppq%4~=0 and d.ppq<16384 do d.ppq=d.ppq*2 end
  for i,n in ipairs(clip) do d[i]={table.unpack(n)} end
  gfx.mouse_wheel=0
  return d
end

local function delta(t)
  local s=string.char(t&127)
  while t>=128 do
    t=t>>7
    s=string.char(128|(t&127))..s
  end
  return s
end
function R:encode()
  assert(#self>0,'Add a note or use Clear cell in the launcher')
  local events={}
  local function event(q,status,n,v)
    events[#events+1]={math.floor(q*self.ppq+.5),string.char(status+n[3],n[4],v)}
  end
  for _,n in ipairs(self) do
    event(n[1],144,n,n[5])
    event(n[2],128,n,0)
  end
  -- At a retrigger release the previous note first.
  table.sort(events,function(a,b) return a[1]<b[1] or a[1]==b[1] and a[2]<b[2] end)
  local parts,last={},0
  for i,e in ipairs(events) do
    parts[i]=delta(e[1]-last)..e[2]
    last=e[1]
  end
  local body=table.concat(parts)..delta(math.max(0,4*self.bars*self.ppq-last))..'\xff\x2f\0'
  return string.pack('>c4I4I2I2I2c4I4','MThd',6,0,1,self.ppq,'MTrk',#body)..body
end

function R:current()
  local q=(self.bar-1)*4+self.step/4
  for i,n in ipairs(self) do
    if n[3]==self.ch and n[4]==self.pitch and n[1]<q+.25 and n[2]>q then return n,i end
  end
end
function R:finish(q)
  local last=math.min(self.bars*4,q+self.len/4)
  for _,n in ipairs(self) do
    if n[3]==self.ch and n[4]==self.pitch and n[1]>q then last=math.min(last,n[1]) end
  end
  return last
end
function R:toggle()
  local n,i=self:current()
  if n then table.remove(self,i) return end
  local q=(self.bar-1)*4+self.step/4
  self[#self+1]={q,self:finish(q),self.ch,self.pitch,self.vel}
end

local keys={'C','C#','D','D#','E','F','F#','G','G#','A','A#','B'}
function R:frame(ui,k,enabled,right)
  local g=gfx
  if k==27 then return 'cancel' end
  if k==13 and enabled then return 'apply' end
  if g.w<202 or g.h<282 then ui.text(0,0,g.w,'Widen · Esc',5,13,true) return end
  local w=g.w-16
  local result
  ui.text(8,3,w-136,self.title,4,14)
  ui.button(g.w-140,4,64,'Cancel',function() result='cancel' end)
  ui.button(g.w-72,4,64,enabled and 'Apply' or 'Busy',enabled and function() result='apply' end,enabled and 6)
  local function pair(x,y,label,change)
    local width=w//2-2
    ui.button(x,y,24,'-',function() change(-1) end)
    ui.text(x+24,y,width-48,label,4,12,true)
    ui.button(x+width-24,y,24,'+',function() change(1) end)
  end
  local rows=math.min(24,(g.h-174)//18)
  local h=(g.h-174)//rows
  local function move(d) self.pitch=clamp(self.pitch+d,0,127) end
  if g.mouse_wheel~=0 then move(g.mouse_wheel>0 and 2 or -2) g.mouse_wheel=0 end
  if k==30064 then move(1) elseif k==1685026670 then move(-1)
  elseif k==1818584692 then self.step=(self.step-1)%16
  elseif k==1919379572 then self.step=(self.step+1)%16
  elseif k==32 then self:toggle() end
  pair(8,40,('%d/%d'):format(self.bar,self.bars),function(d) self.bar=clamp(self.bar+d,1,self.bars) end)
  pair(10+w//2,40,'Ch '..(self.ch+1),function(d) self.ch=(self.ch+d)%16 end)
  local x,y=42,94
  local dx=(g.w-x-8)/16
  local function pos(s) return x+math.floor(s*dx) end
  for b=0,3 do ui.text(pos(b*4),67,4*dx,b+1,5,12,true) end
  local top=clamp(self.top or self.pitch+rows//2,rows-1,127)
  self.top=clamp(top,self.pitch,self.pitch+rows-1)
  for j=0,rows-1 do
    local p=self.top-j
    local name=keys[p%12+1]
    local yy=y+j*h
    ui.text(2,yy+(h-30)//2,38,name..(p//12-1),p==self.pitch and 6 or 5,12,true)
    for s=0,15 do
      local a,b=pos(s),pos(s+1)
      local over=g.mouse_x>=a and g.mouse_x<b and g.mouse_y>=yy and g.mouse_y<yy+h
      local focus=p==self.pitch and s==self.step
      ui.box(a,yy,b-a-1,h-2,over and 5 or focus and 8 or s%4==0 and 3 or 2)
      if over and (ui.clicked or right) then
        self.pitch,self.step=p,s
        if not right then self:toggle() end
      end
    end
  end
  local note=self:current()
  local start=(self.bar-1)*4
  for _,n in ipairs(self) do
    local j=self.top-n[4]
    if j>=0 and j<rows and n[3]==self.ch and n[1]<start+4 and n[2]>start then
      local a,b=pos(math.max(0,(n[1]-start)*4)),pos(math.min(16,(n[2]-start)*4))
      ui.box(a+1,y+j*h+3,math.max(2,b-a-3),h-8,n==note and 7 or 6)
    end
  end
  local footer=g.h-72
  pair(8,footer,'Oct',function(d) move(d*12) self.top=nil end)
  pair(10+w//2,footer,'Vel '..(note and note[5] or self.vel),function(d)
    self.vel=clamp((note and note[5] or self.vel)+d*5,1,127)
    if note then note[5]=self.vel end
  end)
  local len=note and math.ceil((note[2]-note[1])*4) or self.len
  pair(8,footer+36,len..'/16',function(d)
    self.len=clamp(len+d,1,16)
    if note then note[2]=self:finish(note[1]) end
  end)
  ui.text(10+w//2,footer+36,w//2-2,'Space ± note',5,12,true)
  if ui.pending then ui.pending() ui.pending=nil end
  return result
end
return R
