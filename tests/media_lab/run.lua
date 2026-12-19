-- This is a disposable portable install's startup script, not a user action.
local r=reaper
local root=r.GetResourcePath()..'/'
if not root:match('/tmp/PFHost%.[^/]+/$') or not r.file_exists(root..'PF-LAB-ONLY') then return end
local phaseFile=io.open(root..'phase','r')
if not phaseFile then return end
local phase=phaseFile:read('l')
phaseFile:close()
if phase~='warm' and phase~='cold' and phase~='bare' then return end
local results=root..'results/'..phase..'/'
r.RecursiveCreateDirectory(results,0)
local log=assert(io.open(results..'run.log','w'))
local function note(...)
  local args={...}
  for i,v in ipairs(args) do args[i]=tostring(v) end
  log:write(table.concat(args,' '),'\n')
  log:flush()
end
local function read(path)
  local f=assert(io.open(path,'rb'))
  local b=f:read('a')
  f:close()
  return b
end
local function write(path,data)
  local f=assert(io.open(path,'wb'))
  f:write(data)
  f:close()
end
local modes={'embedded','lua','folder','bank','bus','hybrid','file'}
if phase=='cold' then modes={'embedded','lua','folder','bus','hybrid','bay','collected','bank'} end
if phase=='bare' then modes={'embedded','lua','folder','bank'} end
local function run()
  local _,initial=r.EnumProjects(-1,'')
  assert(initial=='' and r.CountTracks(0)==0 and r.IsProjectDirty(0)==0,'expect empty tab')
  r.gmem_attach('PF_LAB_BUS')
  for _,mode in ipairs(modes) do
    note('open',mode)
    for _,n in ipairs({0,50001,50002}) do r.gmem_write(n,0) end
    local path=root..(phase=='warm' and 'cases/' or 'moved/'..mode..'/')..mode..'.RPP'
    if mode=='bay' or mode=='collected' then os.remove(root..'Data/pflab-file.wav') end
    r.Main_openProject('noprompt:'..path)
    local proj,name=r.EnumProjects(-1,'')
    assert(name==path,name)
    local track=r.GetTrack(proj,0)
    assert(track and r.TrackFX_GetCount(track)==2)
    if mode=='bus' then
      for i=0,99 do
        local hex=r.GetExtState('PF_LAB',tostring(i))
        assert(#hex==1920,'missing native transfer')
        local block=hex:gsub('..',function(x) return string.char(tonumber(x,16)) end)
        for j=1,480 do r.gmem_write(i*480+j,string.unpack('<i2',block,2*j-1)/32768) end
        r.DeleteExtState('PF_LAB',tostring(i),false)
      end
      r.gmem_write(0,73)
    elseif mode=='lua' or mode=='folder' then
      if mode=='lua' then
        if phase=='warm' then
          local hex=read(root..'source/tone.wav'):gsub('.',function(b) return ('%02x'):format(b:byte()) end)
          for i=0,100 do r.SetProjExtState(proj,'PF_LUA',tostring(i),hex:sub(i*1920+1,i*1920+1920)) end
        end
        local blocks={}
        for i=0,100 do
          local ok,hex=r.GetProjExtState(proj,'PF_LUA',tostring(i))
          assert(ok>0)
          blocks[#blocks+1]=hex
        end
        local wav=table.concat(blocks):gsub('..',function(x) return string.char(tonumber(x,16)) end)
        assert(#wav==96044)
        for i=1,48000 do r.gmem_write(i,string.unpack('<i2',wav,43+2*i)/32768) end
        r.gmem_write(0,71)
      else
        write(root..'Data/pflab-lua.wav',read(name:match('^(.*/)')..'Library/tone.wav'))
      end
    end
    local start=r.time_precise()
    repeat coroutine.yield() until (r.gmem_read(50001)~=0 and r.gmem_read(50002)~=0) or r.time_precise()-start>1
    note(mode,'samples',r.gmem_read(50001),r.gmem_read(50002),'status',r.gmem_read(0))
    for j=1,5 do
      r.Undo_BeginBlock2(proj)
      r.TrackFX_SetParam(track,0,1,j)
      r.Undo_EndBlock2(proj,'PF edit '..j,2)
    end
    r.Undo_DoUndo2(proj)
    local before=r.TrackFX_GetParam(track,0,1)
    r.Undo_DoRedo2(proj)
    local after=r.TrackFX_GetParam(track,0,1)
    note(mode,'undo/redo',before,after)
    r.GetSetProjectInfo(proj,'RENDER_BOUNDSFLAG',0,true)
    r.GetSetProjectInfo(proj,'RENDER_STARTPOS',0,true)
    r.GetSetProjectInfo(proj,'RENDER_ENDPOS',1,true)
    r.GetSetProjectInfo(proj,'RENDER_SRATE',48000,true)
    r.GetSetProjectInfo_String(proj,'RENDER_FILE',results,true)
    r.GetSetProjectInfo_String(proj,'RENDER_PATTERN',mode,true)
    if phase=='warm' then r.Main_SaveProject(proj,false) end
    if phase=='bare' and mode=='bank' then
      r.Main_SaveProjectEx(proj,results..'resaved.RPP',0)
    end
    if not r.file_exists(results..mode..'.wav') then
      r.Main_OnCommand(42230,0)
    end
    coroutine.yield()
  end
  write(root..'phase','done')
  note('done')
  log:close()
end
local co=coroutine.create(run)
local function step()
  local ok,err=coroutine.resume(co)
  if not ok then note('ERROR',err) elseif coroutine.status(co)~='dead' then r.defer(step) end
end
local startTime=r.time_precise()
local function startup()
  if r.time_precise()-startTime<9 then r.defer(startup) else step() end
end
r.defer(startup)
