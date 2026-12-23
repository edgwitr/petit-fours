-- The editor needs a real take. Only remove the item we created.
local r=reaper
local meter=dofile(debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'meter.lua')
local N={}
N.__index=N
function N:valid()
  return r.ValidatePtr(self.project,'ReaProject*') and
    r.ValidatePtr2(self.project,self.item,'MediaItem*') and
    r.GetMediaItemTrack(self.item)==self.track and
    select(2,r.GetSetMediaItemInfo_String(self.item,'P_EXT:PetitFoursDraft','',false))==self.id
end

function N:close()
  if self.item and self:valid() then
    r.DeleteTrackMediaItem(self.track,self.item)
    r.UpdateArrange()
  end
  self.item=nil
end

function N:show()
  assert(self:valid() and r.GetActiveTake(self.item)==self.take,'Draft replaced or removed')
  local project=self.project
  local selected={}
  for i=0,r.CountSelectedMediaItems(project)-1 do selected[i+1]=r.GetSelectedMediaItem(project,i) end
  local ok,err=pcall(function()
    r.SelectAllMediaItems(project,false)
    r.SetMediaItemSelected(self.item,true)
    r.UpdateArrange()
    r.Main_OnCommand(40153,0)
    local window=r.MIDIEditor_GetActive()
    assert(window and r.MIDIEditor_GetTake(window)==self.take,'Could not open the MIDI editor for this cell')
    self.window=window
    self.failed=false
  end)
  for _,it in ipairs(selected) do
    if r.ValidatePtr2(project,it,'MediaItem*') then r.SetMediaItemSelected(it,true) end
  end
  if not ok then error(err) end
end

function N.open(project,track,draft,title,live)
  local signature,unit=meter.signature(r.GetCursorPosition and r.GetCursorPosition() or 0)
  local self=setmetatable({project=project,track=track,id=r.genGuid(),title=title,
    bars=draft.bars or unit,signature=draft.signature or signature},N)
  local ok,err=pcall(function()
    -- Never overlap an existing arrangement, even on tracks with later items.
    local origin=0
    if r.CountTrackMediaItems(track)>0 then
      origin=meter.toQN(4*math.ceil(meter.at(r.GetProjectLength(project))/4))
    end
    self.origin=origin
    local item=assert(r.CreateNewMIDIItemInProj(track,origin,origin+self.bars*4,true))
    self.item=item
    if live then r.SetMediaItemInfo_Value(item,"B_MUTE",1) end
    if not r.GetSetMediaItemInfo_String(item,'P_EXT:PetitFoursDraft',self.id,true) then
      r.DeleteTrackMediaItem(track,item)
      error('Could not mark MIDI draft')
    end
    local take=assert(r.GetActiveTake(item))
    self.take=take
    r.GetSetMediaItemTakeInfo_String(take,'P_NAME','Waffle · '..title,true)
    local function tick(q) return r.MIDI_GetPPQPosFromProjQN(take,origin+q) end
    for _,n in ipairs(draft) do
      assert(r.MIDI_InsertNote(take,false,false,tick(n[1]),tick(n[2]),n[3],n[4],n[5],true))
    end
    r.MIDI_Sort(take)
    local hashed,hash=r.MIDI_GetHash(take,false)
    assert(hashed,'Could not check MIDI contents')
    self.initial=hash
    self:show()
  end)
  if not ok then self:close() error(err) end
  return self
end

function N:read(maxBars)
  assert(self:valid() and r.GetActiveTake(self.item)==self.take,'Draft replaced or removed')
  local take=self.take
  local hashed,hash=r.MIDI_GetHash(take,false)
  if hashed and hash==self.initial then return nil end
  local ok,count,cc,text=r.MIDI_CountEvts(take)
  assert(cc==0 and text==0,'Only notes can be saved. Remove controllers and text or cancel.')
  assert(ok,'Cannot read notes')
  local function q(tick) return r.MIDI_GetProjQNFromPPQPos(take,tick)-self.origin end
  local draft={bars=self.bars,signature=self.signature,ppq=math.floor(r.MIDI_GetPPQPosFromProjQN(take,self.origin+1)-
    r.MIDI_GetPPQPosFromProjQN(take,self.origin)+.5)}
  for i=0,count-1 do
    local found,_,muted,a,b,ch,p,v=r.MIDI_GetNote(take,i)
    assert(found and not muted and q(a)>=-1e-7 and q(b)<=4*maxBars+1e-7,'Use unmuted notes within '..maxBars..' bars')
    draft[i+1]={math.max(0,q(a)),math.min(4*maxBars,q(b)),ch,p,v}
  end
  return draft
end

function N:frame(ui,k,enabled)
  if not self:valid() or k==27 then return 'cancel' end
  -- Focus can move to another editor or the dock without closing our window.
  local closed=r.MIDIEditor_GetMode(self.window)==-1
  if closed and enabled and not self.failed then return 'apply' end
  local hint=self.failed and 'Fix notes and close again' or closed and 'Stop playback to save' or 'Close MIDI editor to save'
  ui.text(6,4,gfx.w-12,self.title,4,16,true)
  ui.text(6,38,gfx.w-12,'REAPER MIDI · Notes only',5,13,true)
  ui.text(6,66,gfx.w-12,hint,8,13,true)
  local result
  local w=self.failed and (gfx.w-20)//2 or gfx.w-16
  ui.button(8,104,w,'Cancel',function() result='cancel' end)
  if self.failed then
    ui.button(12+w,104,w,'Reopen',function() result='reopen' end,6)
    if k==109 then result='reopen' end
  end
  if ui.pending then ui.pending() ui.pending=nil end
  return result
end
return N
