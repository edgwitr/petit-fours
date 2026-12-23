-- Explicit source for the disposable three-track projects only.
local r=reaper
local dir=debug.getinfo(1,'S').source:match('^@(.+[/\\])')
return function(lengths)
  return function(project,path,bank)
    local audio=path:match('PetitAudioLab%.RPP$')
    assert(audio or path:match('PetitClipLab%.RPP$'),'Open the generated Clip Lab project')
    assert(r.CountTracks(0)==3 and r.CountMediaItems(0)==3)
    local tracks={r.GetTrack(0,0),r.GetTrack(0,1),r.GetTrack(0,2)}
    local rows={}
    for i,t in ipairs(tracks) do
      local row={{},{},{},{}}
      rows[i]=row
      if not audio or i==3 then
        local item=r.GetTrackMediaItem(t,0)
        assert(bank.notes(item,r.GetActiveTake(item),0,16,function(a,b,ch,p,v)
          local col=1+math.floor(a/4)
          local base=4*(col-1)
          table.insert(row[col],{a-base,math.min(4,b-base),ch,p,v})
        end))
      end
    end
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
    -- Only the disposable four-column fixture needs a fixed transport loop.
    local function range(set,a,b)
      return r.GetSet_LoopTimeRange2(project,set,true,a or 0,b or 0,false)
    end
    local left,right=range(false)
    local cursor,rep=r.GetCursorPosition(),r.GetSetRepeatEx(project,-1)
    local function prepare()
      range(true,0,r.TimeMap2_QNToTime(project,16))
      r.GetSetRepeatEx(project,1)
      r.SetEditCurPos(0,false,false)
    end
    local function restore()
      range(true,left,right)
      r.GetSetRepeatEx(project,rep)
      r.SetEditCurPos2(project,cursor,false,false)
    end
    return {prepare=prepare,restore=restore,rows=rows,tracks=tracks,players=players,audio=audio,expected=expected,
            reserve=frames and frames*16,load=load}
  end
end
