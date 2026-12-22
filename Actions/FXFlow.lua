-- Run directly for a report, or call with a track to read its normal FX chain.
local r=reaper
local function scan(track,topOnly)
  local rows={}
  local function number(fx,key)
    local ok,value=r.TrackFX_GetNamedConfigParm(track,fx,key)
    if ok then return tonumber(value) end
  end
  local function chain(parent,count,prefix,depth)
    for slot=0,count-1 do
      local fx=slot
      if parent then
        fx=number(parent,'container_item.'..slot)
        if not fx then return false,'Cannot read container '..prefix end
      end
      local ok,name=r.TrackFX_GetFXName(track,fx,'')
      if not ok then return false,'Cannot read FX '..prefix..(slot+1) end
      local children=number(fx,'container_count')
      local path=prefix..(slot+1)
      rows[#rows+1]={index=fx,path=path,depth=depth,name=name,children=children,
        parallel=slot>0 and number(fx,'parallel') or 0,enabled=r.TrackFX_GetEnabled(track,fx)}
      if children and not topOnly then
        local done,err=chain(fx,children,path..'.',depth+1)
        if not done then return false,err end
      end
    end
    return rows
  end
  return chain(nil,r.TrackFX_GetCount(track),'',0)
end

if select('#',...)>0 then
  if not (...) then return false,'Select a track' end
  return scan(...)
end
r.defer(function() end)
local lines={}
for i=0,r.CountSelectedTracks(0)-1 do
  local t=r.GetSelectedTrack(0,i)
  local _,title=r.GetTrackName(t,'')
  lines[#lines+1]=('#%d  %s'):format(r.GetMediaTrackInfo_Value(t,'IP_TRACKNUMBER'),title)
  local rows,err=scan(t)
  if not rows or #rows==0 then lines[#lines+1]='  '..(err or 'No FX') end
  for _,fx in ipairs(rows or {}) do
    local link=fx.parallel==2 and 'parallel + MIDI' or fx.parallel==1 and 'parallel' or 'serial'
    lines[#lines+1]=('  %s%s  %s  %s%s%s'):format(('  '):rep(fx.depth),fx.path,link,
      fx.enabled and '' or '[bypass] ',fx.name,fx.children==0 and ' [empty]' or '')
  end
end
if #lines==0 then lines[1]='Select one or more tracks.' end
r.ShowConsoleMsg('FX Flow\n'..table.concat(lines,'\n')..'\n')
