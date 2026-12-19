-- Note snapshots in project quarter notes. No source items are edited.
local r,C=reaper,{}
function C.read(tracks,folder,bank)
  local rows={}
  for i=1,tracks and #tracks or r.CountTracks(0) do
    local t=tracks and tracks[i] or r.GetTrack(0,i-1)
    local row={guid=r.GetTrackGUID(t),{},{},{},{}}
    local found,unsupported,audio=false,false,false
    for j=0,r.CountTrackMediaItems(t)-1 do
      local it=r.GetTrackMediaItem(t,j)
      local start=r.GetMediaItemInfo_Value(it,'D_POSITION')
      local stop=start+r.GetMediaItemInfo_Value(it,'D_LENGTH')
      local take=r.GetActiveTake(it)
      if tracks and take and r.GetMediaItemInfo_Value(it,'B_MUTE')==0 and start<r.TimeMap2_QNToTime(0,16) then
        if not r.TakeIsMIDI(take) then audio=true
        elseif r.GetMediaItemInfo_Value(it,'B_LOOPSRC')~=0 then
          local length,qn=r.GetMediaSourceLength(r.GetMediaItemTake_Source(take))
          local span=r.TimeMap2_timeToQN(0,stop)-r.TimeMap2_timeToQN(0,start)
          if not qn or r.GetMediaItemTakeInfo_Value(take,'D_STARTOFFS')~=0 or
             span*r.GetMediaItemTakeInfo_Value(take,'D_PLAYRATE')>length+1e-6 then unsupported=true end
        end
      end
      if start<r.TimeMap2_QNToTime(0,16) and take and r.TakeIsMIDI(take) and r.GetMediaItemInfo_Value(it,'B_MUTE')==0 then
        local _,count=r.MIDI_CountEvts(take)
        for n=0,count-1 do
          local ok,_,muted,a,b,ch,pitch,vel=r.MIDI_GetNote(take,n)
          local at=r.MIDI_GetProjTimeFromPPQPos(take,a)
          if ok and not muted and at>=start-1e-8 and at<stop then
            local q=r.TimeMap2_timeToQN(0,at)
            local col=1+math.floor((q+1e-8)/4)
            if row[col] then
              local last=math.min(stop,r.MIDI_GetProjTimeFromPPQPos(take,b))
              local base=(col-1)*4
              local x,y=math.max(0,q-base),math.min(4,r.TimeMap2_timeToQN(0,last)-base)
              if y>x then
                table.insert(row[col],{x,y,ch,pitch,vel})
                found=true
              end
            end
          end
        end
      end
    end
    if tracks then
      if folder then
        row=bank.row(folder,r.GetMediaTrackInfo_Value(t,'IP_TRACKNUMBER'),t,audio and {} or found and not unsupported and row or nil)
      elseif not found or unsupported then
        row={{},{},{},{}}
      end
      row.arrangement=audio
      row.bypass=unsupported or audio and not folder or r.GetMediaTrackInfo_Value(t,'I_FXEN')==0
      found=true
    end
    if found then rows[#rows+1]=row end
  end
  return rows
end

function C.write(w,rows,choices,q)
  local function time(x) return r.TimeMap2_QNToTime(0,q+x) end
  local start,stop=time(0),time(4)
  assert(start>=r.GetProjectLength(0)-1e-6,'Project changed. Stop and relaunch.')
  local tracks={}
  for i=0,r.CountTracks(0)-1 do
    local t=r.GetTrack(0,i)
    tracks[r.GetTrackGUID(t)]=t
  end
  local total=0
  for i,row in ipairs(rows) do
    assert(tracks[row.guid],'Track removed. Reload clips.')
    total=total+#(row[choices[i]] or {})
  end
  assert(total>0,'Select at least one non-empty clip')
  local added={}
  w.edit('Capture one bar',function()
    local ok,err=pcall(function()
      for i,row in ipairs(rows) do
        local notes=row[choices[i]] or {}
        if #notes>0 then
          local t=tracks[row.guid]
          local it=assert(r.CreateNewMIDIItemInProj(t,start,stop))
          added[it]=t
          local take=assert(r.GetActiveTake(it))
          local function ppq(x) return r.MIDI_GetPPQPosFromProjTime(take,time(x)) end
          for _,v in ipairs(notes) do
            assert(r.MIDI_InsertNote(take,false,false,ppq(v[1]),ppq(v[2]),v[3],v[4],v[5],true))
          end
          r.MIDI_Sort(take)
          r.GetSetMediaItemTakeInfo_String(take,'P_NAME','Waffle '..choices[i],true)
        end
      end
    end)
    if not ok then
      for it,t in pairs(added) do r.DeleteTrackMediaItem(t,it) end
      error(err)
    end
  end)
  return start,stop,added
end
return C
