-- Recover one embedded asset from a saved project.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
local media=dofile(dir..'media.lua')

local function title(asset,host,i)
  local source=media.names[host] or host
  return ('%d. %s / %s%s'):format(i,source,asset.fx=='baked-alaska' and 'IR / ' or '',asset.label)
end

local function use(asset,path)
  if not asset.ch then return media.insert(asset) end
  local targets,labels={},{}
  local function add(id)
    targets[#targets+1]=id
    labels[#labels+1]='New '..media.names[id]..' track'
  end
  if asset.pcm then
    if asset.ch==1 then add('truffle') add('rice-pudding') end
    if asset.n<=576000 then add('rocky-road') end
  else add('baked-alaska') end
  labels[#labels+1]='Export float WAV...'
  gfx.x,gfx.y=gfx.mouse_x,gfx.mouse_y
  local choice=gfx.showmenu(table.concat(labels,'|'))
  if targets[choice] then media.insert(asset,targets[choice])
  elseif choice==#labels then
    local accepted,dest=r.GetUserInputs('Export audio',1,'New WAV path,extrawidth=320',path..'.wav')
    if accepted then media.export(asset,dest) end
  end
end

local function pick(path,choice,label)
  local picked=false
  media.scan(path,function(asset,host,i)
    choice=choice-1
    if choice==0 and label==title(asset,host,i) then
      picked=true
      use(asset,path)
      return true
    end
  end)
  assert(picked,'Source changed. Reopen the project in Extract Media.')
end

local function run()
  local ok,path=r.GetUserFileNameForRead('','Petit Fours - Source project','RPP')
  if not ok then return end
  local labels={}
  media.scan(path,function(...) labels[#labels+1]=title(...) end)
  assert(#labels>0,'No embedded Petit Fours samples, IRs or wavetables found')
  gfx.init('Petit Fours - Extract Media',1,1)
  gfx.x,gfx.y=0,0
  local choice=gfx.showmenu(table.concat(labels,'|'))
  if choice>0 then pick(path,choice,labels[choice]) end
  gfx.quit()
end
local ok,err=pcall(run)
if not ok then r.ShowMessageBox(tostring(err),'Petit Fours - Extract Media',0) end
