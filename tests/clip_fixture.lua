-- Explicit source for the disposable three-track projects only.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
return function(lengths)
  return function(project,path,bank)
    local audio=path:match('PetitAudioLab%.RPP$')
    assert(audio or path:match('PetitClipLab%.RPP$'),'Open the generated Clip Lab project')
    assert(r.CountTracks(0)==3 and r.CountMediaItems(0)==3)
    local tracks={r.GetTrack(0,0),r.GetTrack(0,1),r.GetTrack(0,2)}
    local rows=dofile(dir..'../Actions/waffle/clips.lua').read(nil,nil,bank)
    if audio then rows={{{},{},{},{}},{{},{},{},{}},assert(rows[1])} end
    assert(#rows==3)
    local spans=lengths or {audio and {1,1,1,1} or {3,2,1,1},{1,2,1,1},{1,1,1,4}}
    local players,expected={},{}
    local frames=audio and math.floor(r.TimeMap2_QNToTime(0,4)*48000+.5)
    for i,t in ipairs(tracks) do
      local row=rows[i]
      for j,clip in ipairs(row) do
        local bars=spans[i][j]
        assert(math.type(bars)=='integer' and bars>=1 and bars<=4,'Invalid fixture length')
        clip.bars=bars
      end
      local _,name=r.TrackFX_GetFXName(t,0,'')
      assert(name:find('Clip Lab') and r.TrackFX_GetParam(t,0,0)==i,'Check player on track '..i..' '..name)
      if audio then assert((i<=2)==(name:find('stereo test')~=nil),'Check audio lane') end
      local _,param=r.TrackFX_GetParamName(t,0,1,'')
      assert(param=='Session','Reload the updated Clip Lab player')
      local _,probe=r.TrackFX_GetFXName(t,1,'')
      for fx=0,probe:find('Clip Monitor') and 1 or 0 do
        players[#players+1]={t,fx,r.TrackFX_GetParam(t,fx,1)}
      end
    end
    local function load(i,lane,at,scale)
      expected[i]={[0]={0,0}}
      if audio and i<=2 then
        local start=bank.directory(lane,at,rows[i])
        return dofile(dir..'clip_audio.lua')(tracks[i],start,expected[i],at,frames)
      end
      for col,clip in ipairs(rows[i]) do
        local ev,hash=bank.events(clip),0
        for _,v in ipairs(ev) do if v[3]>0 then hash=(hash*131+v[2])%1000003 end end
        expected[i][col]={#ev//2,hash,ev}
      end
      return bank.load(rows[i],lane,at,scale)
    end
    return {rows=rows,tracks=tracks,players=players,audio=audio,expected=expected,
            reserve=frames and frames*16,load=load}
  end
end
