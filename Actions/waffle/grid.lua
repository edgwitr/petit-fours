local r=reaper
local drafts=setmetatable({},{__mode='k'})
local function commit(w,t,notes)
  assert(r.GetPlayState()==0,'Stop before inserting a pattern')
  assert(next(notes),'Add some notes first')
  local start=r.GetCursorPosition()
  local q=r.TimeMap2_timeToQN(0,start)
  local function time(step) return r.TimeMap2_QNToTime(0,q+step/4) end
  local finish=time(64)
  for i=0,r.CountTrackMediaItems(t)-1 do
    local item=r.GetTrackMediaItem(t,i)
    local a=r.GetMediaItemInfo_Value(item,'D_POSITION')
    local b=a+r.GetMediaItemInfo_Value(item,'D_LENGTH')
    assert(a>=finish-1e-8 or b<=start+1e-8,'Occupied: move the edit cursor to an empty range')
  end
  w.edit('Insert 64 steps',function()
    local item=assert(r.CreateNewMIDIItemInProj(t,start,finish))
    local ok,err=pcall(function()
      local take=assert(r.GetActiveTake(item))
      local function ppq(step) return r.MIDI_GetPPQPosFromProjTime(take,time(step)) end
      for k,v in pairs(notes) do
        local step=k%64
        assert(r.MIDI_InsertNote(take,false,false,ppq(step),ppq(step+.9),0,k//64,v,true))
      end
      r.MIDI_Sort(take)
    end)
    if not ok then r.DeleteTrackMediaItem(t,item) error(err) end
  end)
  w.message='Placed 64 steps on '..w.name(t)
end
return function(w)
  local pitches=w.config.pitches or {60,48,42,38,36}
  local t=w.track
  if not t then return end
  local id=r.GetTrackGUID(t)
  drafts[w.project]=drafts[w.project] or {}
  local tracks=drafts[w.project]
  tracks[id]=tracks[id] or {bar=0,notes={}}
  local draft=tracks[id]
  local notes,bar=draft.notes,draft.bar
  for j=0,3 do
    w.button(30+65*j,116,58,'Bar '..(j+1),function() draft.bar=j end,bar==j and 6)
  end
  w.button(308,116,126,'Copy to next',function()
    local dest=(bar+1)%4
    for _,p in ipairs(pitches) do
      for s=0,15 do notes[p*64+dest*16+s]=notes[p*64+bar*16+s] end
    end
    draft.bar=dest
  end)
  w.button(gfx.w-225,116,194,'Insert at cursor',function() commit(w,t,notes) end,7)
  local dx,dy=(gfx.w-97)//16,(gfx.h-300)//#pitches
  for j,p in ipairs(pitches) do
    local y=160+(j-1)*dy
    w.text(32,y+(dy-30)//2,42,p,5,14)
    for s=0,15 do
      local k=p*64+bar*16+s
      local v=notes[k]
      w.button(71+s*dx,y,dx-5,v and tostring(v) or (s%4==0 and '+' or ''),function()
        notes[k]=not v and 88 or v==88 and 116 or nil
      end,v and (v==88 and 6 or 8),dy-4)
    end
  end
  w.text(32,gfx.h-139,gfx.w-64,'Draft   /   off > 88 > 116 > off      •      4 x 4/4      •      New MIDI item only',5,14)
end
