-- Explicit source for the disposable three-track projects only.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
return function(lengths)
  return function(project,path,bank)
    local audio=path:match('PetitAudioLab%.RPP$')
    assert(audio or path:match('PetitClipLab%.RPP$'),'Open the generated Clip Lab project')
    assert(r.CountTracks(0)==3 and r.CountMediaItems(0)==3)
    local tracks={r.GetTrack(0,0),r.GetTrack(0,1),r.GetTrack(0,2)}
    local rows=dofile(dir..'../Actions/waffle/clips.lua').read()
    if audio then rows={false,false,assert(rows[1])} end
    assert(#rows==3)
    local spans=lengths or {audio and {1,1,1,1} or {3,2,1,1},{1,2,1,1},{1,1,1,4}}
    local players,expected={},{}
    local frames=audio and math.floor(r.TimeMap2_QNToTime(0,4)*48000+.5)
    for i,t in ipairs(tracks) do
      local row=rows[i]
      local _,name=r.TrackFX_GetFXName(t,0,'')
      assert(name:find('Clip Lab') and r.TrackFX_GetParam(t,0,0)==i,'Check player on track '..i..' '..name)
      if audio then assert((not row)==(name:find('stereo test')~=nil),'Check audio lane') end
      local _,param=r.TrackFX_GetParamName(t,0,1,'')
      assert(param=='Session','Reload the updated Clip Lab player')
      local _,probe=r.TrackFX_GetFXName(t,1,'')
      for fx=0,probe:find('Clip Monitor') and 1 or 0 do
        players[#players+1]={t,fx,r.TrackFX_GetParam(t,fx,1)}
      end
    end
    local function load(i,lane,at,scale)
      expected[i]={[0]={0,0}}
      if rows[i] then return bank.load(rows[i],lane,at,scale,expected[i],spans[i]) end
      local start=bank.directory(lane,at,4,spans[i])
      return dofile(dir..'clip_audio.lua')(tracks[i],start,expected[i],at,frames)
    end
    return {rows=rows,tracks=tracks,players=players,audio=audio,expected=expected,
            lengths=spans,reserve=frames and frames*16,load=load}
  end
end
