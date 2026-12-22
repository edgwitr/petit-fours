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
-- Decode in rows so a full seven-slot bank never needs a second Base64 copy.
local function decode(lines)
  local blocks,parts,tail,size,done={},{},'',0,false
  for line in lines do
    if line:match('^%s*>') then
      assert(tail=='','Invalid record size')
      blocks[#blocks+1]=table.concat(parts)
      return table.concat(blocks)
    end
    local s=tail..line:gsub('%s','')
    size=size+#s-#tail
    assert(size<=44000000,'FX state too large')
    local last=#s-#s%4
    tail=s:sub(last+1)
    assert(not done or #s==0,'Unexpected Base64 data')
    for i=1,last,4 do
      local a,b,c,d=s:byte(i,i+3)
      if d==61 then
        assert(i+3==#s,'Invalid Base64 padding')
        done=true
      end
      assert(a~=61 and b~=61 and (c~=61 or done) and dec[a] and dec[b] and dec[c] and dec[d],'Invalid Base64')
      local v=dec[a]<<18 | dec[b]<<12 | dec[c]<<6 | dec[d]
      local bytes=string.char(v>>16,v>>8&255,v&255)
      parts[#parts+1]=done and bytes:sub(1,c~=61 and 2 or 1) or bytes
      if #parts==1024 then
        blocks[#blocks+1]=table.concat(parts)
        parts={}
      end
    end
  end
  error('Incomplete project')
end

M.decode=decode

local function wave(s)
  if #s<260 then return end
  local n=string.unpack('<f',s)
  if n<1 or n>25 or n%1~=0 or #s~=4+256*n then return end
  for i=5,#s,4 do
    if not (math.abs((string.unpack('<f',s,i)))<=1) then return end
  end
  return {fx='cinnamon',state=string.pack('<f',1)..s,label=(n==1 and '1 cycle' or ('%d cycles'):format(n))}
end

local function dimensions(n,hz,ch,limit)
  return n>=2 and n<=limit and n%1==0 and hz>=8000 and hz<=768000 and hz%1==0 and (ch==1 or ch==2)
end

local function sample(s,p,n,hz,ch,name)
  local last=p+4*n*ch-1
  assert(last<=#s,'Truncated sample')
  for i=p,last,4 do
    assert(math.abs((string.unpack('<f',s,i)))<math.huge,'Invalid audio sample')
  end
  return {fx='sample',pcm=s:sub(p,last),n=n,hz=hz,ch=ch,
    label=('%s / %d ch, %d Hz, %.3f s'):format(name,ch,hz,n/hz)}
end

local function tape(s)
  if #s<8 then return end
  local n,hz=string.unpack('<ff',s)
  if n==-1 or n==0 then return end
  assert(dimensions(n,hz,1,768000) and #s==8+4*n,'Invalid recording')
  return {sample(s,9,n,hz,1,'Tape')}
end

-- Tiramisu v4: map, seven sparse user slots. file_string is byte counted
-- and padded to whole 32-bit cells. Never open a link from another project.
local prefix=2+32*(8+3)
local mapSize=prefix+32*15
local function multisample(s)
  if #s<4*mapSize or string.unpack('<f',s)~=4 then return end
  local assets,p={},4*mapSize+1
  for id=2,8 do
    local n,hz,ch,size
    n,p=string.unpack('<f',s,p)
    if n~=0 then
      hz,ch,size,p=string.unpack('<ffI4',s,p)
      assert(dimensions(math.abs(n),hz,ch,576000) and size<=16384,'Invalid tape header')
      local name=s:sub(p,p+size-1)
      p=p+((size+3)//4)*4
      if n>0 then
        name=name:gsub('.*[/\\]',''):gsub('[%c|]',' ')
        assets[#assets+1]=sample(s,p,n,hz,ch,('Slot %d %s'):format(id,name))
        p=p+4*n*ch
      end
    end
  end
  assert(p==#s+1,'Invalid tape bank')
  return assets
end

-- A rack writes each referenced tape once, then an optional table.
-- Validate the complete suffix before returning any candidate.
local function rack(s)
  local marker=string.pack('<f',-1801)
  local pos=1
  while true do
    local start=s:find(marker,pos,true)
    if not start or start+259>#s then return end
    pos=start+4
    local used,ok={},start%4==1
    for i=pos,pos+252,4 do
      local ref=string.unpack('<f',s,i)
      if not (ref>=0 and ref<=4 and ref%1==0) then ok=false break end
      used[ref]=true
    end
    local p,assets=pos+256,{}
    for id=1,4 do
      if ok and used[id] then
        if p+11>#s then ok=false break end
        local n,hz,ch=string.unpack('<fff',s,p)
        ok=dimensions(n,hz,ch,192000) and p+11+4*n*ch<=#s
        if ok then
          assets[#assets+1]={p+12,n,hz,ch,'Bank '..id}
          p=p+12+4*n*ch
        end
      end
    end
    if ok and #s-p<6404 then
      local w=wave(s:sub(p))
      if w or p==#s+1 or (#s-p==3 and string.unpack('<f',s,p)==0) then
        for i,args in ipairs(assets) do assets[i]=sample(s,table.unpack(args)) end
        assets[#assets+1]=w
        return assets
      end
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

local readers={slice=tape,granita=tape,tiramisu=multisample,
  charlotte=rack,patisserie=rack,cinnamon=function(s) return {wave(s:sub(5))} end}
local irHosts={ganache=true,assort=true,charlotte=true}
local names={charlotte='Charlotte',patisserie='Patisserie',assort='Assort',
  slice='Tart',granita='Granita',tiramisu='Tiramisu',cinnamon='Churro',ganache='Ganache'}
function M.scan(path,visit)
  local f <close> = assert(io.open(path,'rb'))
  local number=0
  for line in f:lines() do
    local host=line:gsub('\\','/'):match('^%s*<JS "?petit%-fours/(%a+)%.jsfx"?%s')
    local reader=readers[host]
    if reader or irHosts[host] then
      number=number+1
      f:read('l')
      if (f:read('l') or ''):match('^%s*>') and (f:read('l') or ''):match('^%s*<JS_SER%s*$') then
        local data=decode(f:lines())
        if irHosts[host] then
          local ir,rest=impulse(data)
          if ir then
            if visit(ir,host,number) then return end
            data=rest
          end
        end
        if reader then
          for _,asset in ipairs(reader(data) or {}) do
            if visit(asset,host,number) then return end
          end
        end
      end
    end
  end
end

function M.export(asset,path)
  assert(asset.ch and not r.file_exists(path),'Choose a new WAV filename')
  local ch,hz=asset.ch,asset.hz
  local pcm=asset.pcm or asset.state:sub(21,-9)
  local f=assert(io.open(path,'wb'))
  local ok,err=f:write(string.pack('<c4I4c4c4I4I2I2I4I4I2I2c4I4',
    'RIFF',36+#pcm,'WAVE','fmt ',16,3,ch,hz,hz*ch*4,ch*4,32,'data',#pcm),pcm)
  assert(f:close())
  assert(ok,err)
end

-- New instruments get one full-range zone, without the source patch or path.
local function instrument(asset,name)
  if name=='slice' or name=='granita' then
    assert(asset.ch==1,'Choose Tiramisu for stereo')
    return string.pack('<ff',asset.n,asset.hz)..asset.pcm
  end
  assert(name=='tiramisu' and asset.n<=576000,'Tape exceeds Tiramisu capacity')
  local map=string.pack('<ffffffffff',4,1,2,0,127,1,127,60,0,0)..
    string.rep('\0',4*(prefix-10))..string.pack('<f',1)..string.rep('\0',4*(mapSize-prefix-1))
  return map..string.pack('<fffI4',asset.n,asset.hz,asset.ch,10)..'Pantry.wav\0\0'..asset.pcm..string.rep('\0',24)
end

function M.insert(asset,target)
  local name=target or (asset.pcm and (asset.ch==1 and 'slice' or 'tiramisu') or asset.fx)
  local data=asset.pcm and instrument(asset,name) or asset.state
  local state=('<TRACK\nNAME "%s"\n<FXCHAIN\nSHOW 0\nBYPASS 0 0 0\n'..
    '<JS petit-fours/%s.jsfx ""\n%s\n>\n<JS_SER\n%s\n>\nWAK 0 0\n>\n>\n')
    :format(names[name],name,name=='ganache' and '1 -6 100' or '-',encode(data))
  local idx=r.CountTracks(0)
  r.Undo_BeginBlock2(0)
  r.InsertTrackAtIndex(idx,true)
  local t=r.GetTrack(0,idx)
  local ok,err=pcall(function()
    assert(t and r.SetTrackStateChunk(t,state,false),'Could not create track')
    local valid,chunk=r.GetTrackStateChunk(t,'',false)
    local saved=valid and chunk:match('<JS_SER%s+()')
    local _,title=r.TrackFX_GetFXName(t,0,'')
    assert(title:find('Petit Fours',1,true) and saved and decode(chunk:gmatch('[^\r\n]+',saved))==data,
      'Check Effects/petit-fours installation')
    r.SetOnlyTrackSelected(t)
  end)
  if not ok and t then r.DeleteTrack(t) end
  r.TrackList_AdjustWindows(false)
  r.Undo_EndBlock2(0,'Petit Fours - Import '..name,-1)
  assert(ok,err)
end

function M.fromClip(clip,target)
  assert(clip.mono and (target=='slice' or target=='granita'),'Choose a WAV cell and a mono instrument')
  assert(clip.count<=768000,'Trim WAV (M) to 768000 frames or less')
  assert(dimensions(clip.count,clip.hz,1,768000),'Unsupported WAV duration or sample rate')
  return M.insert({pcm=clip.mono(),ch=1,n=clip.count,hz=clip.hz},target)
end

function M.title(asset,host,i)
  local source=names[host] or host
  return ('%d. %s / %s%s'):format(i,source,asset.fx=='ganache' and 'IR / ' or '',asset.label)
end

function M.use(asset,path)
  if not asset.ch then return M.insert(asset) end
  local targets,labels={},{}
  local function add(id)
    targets[#targets+1]=id
    labels[#labels+1]='New '..names[id]..' track'
  end
  if asset.pcm then
    if asset.ch==1 then add('slice') add('granita') end
    if asset.n<=576000 then add('tiramisu') end
  else add('ganache') end
  labels[#labels+1]='Export float WAV...'
  gfx.x,gfx.y=gfx.mouse_x,gfx.mouse_y
  local choice=gfx.showmenu(table.concat(labels,'|'))
  if targets[choice] then M.insert(asset,targets[choice])
  elseif choice==#labels then
    local accepted,dest=r.GetUserInputs('Export audio',1,'New WAV path,extrawidth=320',path..'.wav')
    if accepted then M.export(asset,dest) end
  end
end

function M.pick(path,choice,title)
  local picked=false
  M.scan(path,function(asset,host,i)
    choice=choice-1
    if choice==0 and title==M.title(asset,host,i) then
      picked=true
      M.use(asset,path)
      return true
    end
  end)
  assert(picked,'Source changed. Reopen the project in Pantry.')
end

local function run()
  local ok,path=r.GetUserFileNameForRead('','Petit Fours - Source project','RPP')
  if not ok then return end
  local labels={}
  M.scan(path,function(...) labels[#labels+1]=M.title(...) end)
  assert(#labels>0,'No embedded Petit Fours samples, IRs or wavetables found')
  gfx.init('Petit Fours - Pantry',1,1)
  gfx.x,gfx.y=0,0
  local choice=gfx.showmenu(table.concat(labels,'|'))
  if choice>0 then M.pick(path,choice,labels[choice]) end
  gfx.quit()
end
if ...=='test' or ...=='module' then return M end
local ok,err=pcall(run)
if not ok then r.ShowMessageBox(tostring(err),'Petit Fours - Pantry',0) end
