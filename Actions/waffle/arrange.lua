-- Overview only. Leave item edits, fades and overlaps to REAPER.
local r=reaper
-- Cache note locations in project time. Rebuild after edits, never on play ticks.
local cache,project,version={}
local function preview(take)
  if cache[take] then return cache[take] end
  local _,count=r.MIDI_CountEvts(take)
  local lines={}
  for n=0,count-1,math.max(1,math.ceil(count/384)) do
    local ok,_,muted,a,b,_,pitch=r.MIDI_GetNote(take,n)
    if ok and not muted then
      lines[#lines+1]={r.MIDI_GetProjTimeFromPPQPos(take,a),r.MIDI_GetProjTimeFromPPQPos(take,b),pitch}
    end
  end
  cache[take]=lines
  return lines
end
return function(w)
  if project~=w.project or version~=w.changed then
    project,version,cache=w.project,w.changed,{}
  end
  local first,last=w.page(r.CountTracks(0),(gfx.h-235)//51)
  local x,width=232,gfx.w-266
  local duration=math.max(1,r.GetProjectLength(0))
  local pos=r.GetPlayState()&1~=0 and r.GetPlayPosition() or r.GetCursorPosition()
  for i=first,last do
    local t=r.GetTrack(0,i)
    local y=118+51*(i-first)
    w.button(30,y,192,w.name(t),function() r.SetOnlyTrackSelected(t) end,t==w.track and 6,40)
    w.box(x,y,width,40,1)
    for j=0,r.CountTrackMediaItems(t)-1 do
      local item=r.GetTrackMediaItem(t,j)
      local start=r.GetMediaItemInfo_Value(item,'D_POSITION')
      local len=r.GetMediaItemInfo_Value(item,'D_LENGTH')
      local a,b=math.floor(start/duration*width),math.floor((start+len)/duration*width)
      local take=r.GetActiveTake(item)
      local midi=take and r.TakeIsMIDI(take)
      local title=take and not midi and r.GetTakeName(take) or ''
      local size=math.max(2,b-a-2)
      w.button(x+a,y,size,size>50 and title or '',function()
        r.SetOnlyTrackSelected(t)
        r.SetEditCurPos(start,true,false)
      end,r.IsMediaItemSelected(item) and 7 or (i%2==0 and 6 or 8),40)
      if midi and size>8 then
        for _,note in ipairs(preview(take)) do
          local left=math.max(a+2,math.floor(note[1]*width/duration))
          local right=math.min(a+size-2,math.ceil(note[2]*width/duration))
          if right>left then
            w.box(x+left,y+35-math.min(31,math.max(0,(note[3]-30)//2)),right-left,2,1)
          end
        end
      end
    end
    local cursor=x+math.floor(pos/duration*width)
    if cursor>=x and cursor<x+width then w.box(cursor,y,3,40,4) end
  end
end
