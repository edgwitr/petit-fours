-- Assignments belong to the track, independently of its arrangement.
local r,C=reaper,{}
function C.read(tracks,folder,bank)
  local rows,samples={},{}
  for i,t in ipairs(tracks) do
    local row=folder and bank.row(folder,r.GetMediaTrackInfo_Value(t,'IP_TRACKNUMBER'),t,samples)
      or {track=t,{},{},{},{}}
    row.bypass=not folder or r.GetMediaTrackInfo_Value(t,'I_FXEN')==0
    rows[i]=row
  end
  return rows
end
return C
