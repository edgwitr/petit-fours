-- Import saved Petit Fours material without opening the source project.
local r,M=reaper,{}
local alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
local enc,dec={},{}
for i=0,63 do
  enc[i]=alphabet:sub(i+1,i+1)
  dec[alphabet:byte(i+1)]=i
end
dec[61]=0
local function encode(s)
  local lines,parts={},{}
  for i=1,#s,3 do
    local a,b,c=s:byte(i,i+2)
    local v=a<<16 | (b or 0)<<8 | (c or 0)
    parts[#parts+1]=enc[v>>18]..enc[v>>12&63]..(b and enc[v>>6&63] or '=')..(c and enc[v&63] or '=')
    if #parts==32 or i+2>=#s then
      lines[#lines+1]=table.concat(parts)
      parts={}
    end
  end
  return table.concat(lines,'\n')
end
local function decode(s)
  local parts={}
  s=s:gsub('%s','')
  assert(#s%4==0 and #s<=14000000,'Invalid record size')
  for i=1,#s,4 do
    local a,b,c,d=s:byte(i,i+3)
    local v=dec[a]<<18 | dec[b]<<12 | dec[c]<<6 | dec[d]
    parts[#parts+1]=string.char(v>>16,v>>8&255,v&255):sub(1,d~=61 and 3 or c~=61 and 2 or 1)
  end
  return table.concat(parts)
end

local function wave(s)
  if #s<260 then return end
  local n=string.unpack('<f',s)
  if n<1 or n>25 or n%1~=0 or #s~=4+256*n then return end
  for i=5,#s,4 do
    if not (math.abs((string.unpack('<f',s,i)))<=1) then return end
  end
  return {fx='cinnamon',state=string.pack('<f',1)..s,label=('%d cycles'):format(n)}
end

-- In racks the shared clip records precede the table. Require an exact
-- parse through the end so a sample resembling the marker cannot select it.
local function rackWave(s)
  local marker=string.pack('<f',-1801)
  local pos=1
  while true do
    local start=s:find(marker,pos,true)
    if not start or start+519>#s then return end
    pos=start+4
    local used,ok={},true
    for i=pos,pos+252,4 do
      local ref=string.unpack('<f',s,i)
      if not (ref>=0 and ref<=4 and ref%1==0) then ok=false break end
      used[ref]=true
    end
    local p=pos+256
    for id=1,4 do
      if ok and used[id] then
        if p+11>#s then ok=false break end
        local n,hz,ch=string.unpack('<fff',s,p)
        ok=n>=2 and n<=192000 and n%1==0 and hz>=8000 and hz<=768000 and (ch==1 or ch==2)
        if ok then p=p+12+4*n*ch end
      end
    end
    if ok and #s-p<6404 then
      local asset=wave(s:sub(p))
      if asset then return asset end
    end
  end
end

local function impulse(s)
  if #s<32 then return end
  local count,tag=string.unpack('<ff',s,-8)
  if tag~=7341021 then return end
  assert(count>=1 and count<=786432 and count%1==0 and #s>=28+4*count,'Invalid IR size')
  local start=#s-27-4*count
  local magic,n,hz,ch,cut=string.unpack('<fffff',s,start)
  assert(magic==tag and n>=1 and n<=393216 and n%1==0 and hz>=8000 and hz<=768000 and
    hz%1==0 and (ch==1 or ch==2) and n*ch==count and (cut==0 or cut==1),'Invalid IR header')
  for i=start+20,#s-8,4 do
    assert(math.abs((string.unpack('<f',s,i)))<math.huge,'Invalid IR sample')
  end
  return {fx='ganache',state=s:sub(start),hz=hz,ch=ch,
    label=('%d ch, %d Hz, %.3f s'):format(ch,hz,n/hz)},s:sub(1,start-1)
end

local function payload(file)
  local rows,size={},0
  for line in file:lines() do
    if line:match('^%s*>') then return decode(table.concat(rows)) end
    size=size+#line
    assert(size<=16000000,'FX state too large')
    rows[#rows+1]=line
  end
  error('Incomplete project')
end

function M.scan(path,visit)
  local f <close> = assert(io.open(path,'rb'))
  local number=0
  for line in f:lines() do
    local host=line:gsub('\\','/'):match('^%s*<JS "?petit%-fours/(%a+)%.jsfx"?%s')
    if host=='ganache' or host=='assort' or host=='charlotte' or host=='cinnamon' or host=='patisserie' then
      number=number+1
      f:read('l')
      if (f:read('l') or ''):match('^%s*>') and (f:read('l') or ''):match('^%s*<JS_SER%s*$') then
        local data=payload(f)
        if host~='cinnamon' and host~='patisserie' then
          local ir,rest=impulse(data)
          if ir then
            if visit(ir,host,number) then return end
            data=rest
          end
        end
        local w
        if host=='cinnamon' then w=wave(data:sub(5))
        elseif host=='charlotte' or host=='patisserie' then w=rackWave(data) end
        if w and visit(w,host,number) then return end
      end
    end
  end
end

function M.export(asset,path)
  assert(asset.fx=='ganache' and not r.file_exists(path),'Choose a new WAV filename')
  local ch,hz=asset.ch,asset.hz
  local pcm=asset.state:sub(21,-9)
  local f=assert(io.open(path,'wb'))
  local ok,err=f:write(string.pack('<c4I4c4c4I4I2I2I4I4I2I2c4I4',
    'RIFF',36+#pcm,'WAVE','fmt ',16,3,ch,hz,hz*ch*4,ch*4,32,'data',#pcm),pcm)
  assert(f:close())
  assert(ok,err)
end

function M.insert(asset)
  local name=asset.fx
  local state=('<TRACK\nNAME "%s"\n<FXCHAIN\nSHOW 0\nBYPASS 0 0 0\n'..
    '<JS petit-fours/%s.jsfx ""\n%s\n>\n<JS_SER\n%s\n>\nWAK 0 0\n>\n>\n')
    :format(name,name,name=='ganache' and '1 -6 100' or '-',encode(asset.state))
  local idx=r.CountTracks(0)
  r.Undo_BeginBlock2(0)
  r.InsertTrackAtIndex(idx,true)
  local t=r.GetTrack(0,idx)
  local ok,err=pcall(function()
    assert(t and r.SetTrackStateChunk(t,state,false),'Could not create track')
    local valid,chunk=r.GetTrackStateChunk(t,'',false)
    local data=valid and chunk:match('<JS_SER%s+([^>]+)>')
    local _,title=r.TrackFX_GetFXName(t,0,'')
    assert(title:find('Petit Fours',1,true) and data and decode(data)==asset.state,
      'Check Effects/petit-fours installation')
    r.SetOnlyTrackSelected(t)
  end)
  if not ok and t then r.DeleteTrack(t) end
  r.TrackList_AdjustWindows(false)
  r.Undo_EndBlock2(0,'Petit Fours - Import '..name,-1)
  assert(ok,err)
end

local function run()
  local ok,path=r.GetUserFileNameForRead('','Petit Fours - Source project','RPP')
  if not ok then return end
  local labels={}
  M.scan(path,function(asset,host,i)
    labels[#labels+1]=('%d. %s / %s / %s'):format(i,host,asset.fx,asset.label)
  end)
  assert(#labels>0,'No embedded Ganache IR or Cinnamon table found')
  gfx.init('Petit Fours - Pantry',1,1)
  gfx.x,gfx.y=0,0
  local choice=gfx.showmenu(table.concat(labels,'|'))
  gfx.quit()
  if choice==0 then return end
  local i=0
  M.scan(path,function(asset)
    i=i+1
    if i~=choice then return end
    if asset.fx=='ganache' then
      local action=r.ShowMessageBox('Yes = new Ganache track\nNo = export float WAV','Petit Fours',3)
      if action==7 then
        local accepted,dest=r.GetUserInputs('Export IR',1,'New WAV path,extrawidth=320',path..'.wav')
        if accepted then M.export(asset,dest) end
        return true
      elseif action~=6 then return true end
    end
    M.insert(asset)
    return true
  end)
end
if ...=='test' or ...=='module' then return M end
local ok,err=pcall(run)
if not ok then r.ShowMessageBox(tostring(err),'Petit Fours - Pantry',0) end
