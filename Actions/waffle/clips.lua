-- Note snapshots in project quarter notes. No source items are edited.
local r,C=reaper,{}

function C.read(tracks,folder,bank,origin)
  origin=origin or 0
  local left,right=r.TimeMap2_QNToTime(0,origin),r.TimeMap2_QNToTime(0,origin+16)
  local rows,samples={},{}
  for i=1,tracks and #tracks or r.CountTracks(0) do
    local t=tracks and tracks[i] or r.GetTrack(0,i-1)
    local row={{},{},{},{}}
    local found,unsupported,audio=false,false,false
    for j=0,r.CountTrackMediaItems(t)-1 do
      local it=r.GetTrackMediaItem(t,j)
      local start=r.GetMediaItemInfo_Value(it,'D_POSITION')
      local stop=start+r.GetMediaItemInfo_Value(it,'D_LENGTH')
      local take=r.GetActiveTake(it)
      if take and start<right and stop>left and r.GetMediaItemInfo_Value(it,'B_MUTE')==0 then
        if not r.TakeIsMIDI(take) then audio=true
        else
          local first,last=r.TimeMap2_timeToQN(0,math.max(start,left)),r.TimeMap2_timeToQN(0,math.min(stop,right))
          local ok=bank.notes(it,take,first,last,false,function(q,finish,ch,p,v)
            local col=1+math.floor((q-origin+1e-8)/4)
            local base=origin+(col-1)*4
            local x,y=math.max(0,q-base),math.min(4,finish-base)
            if row[col] and y>x then
              table.insert(row[col],{x,y,ch,p,v})
              found=true
            end
          end)
          if not ok then unsupported=true end
        end
      end
    end
    if tracks then
      if folder then
        row=bank.row(folder,r.GetMediaTrackInfo_Value(t,'IP_TRACKNUMBER'),t,audio and {} or found and not unsupported and row or nil,samples)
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
return C
