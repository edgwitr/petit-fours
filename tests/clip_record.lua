local now,input,events,seq,errors=0,4096+62*32+2,{},0,0
local function send(status,pitch,vel,id,offset,pos)
  seq=seq+1
  table.insert(events,1,{seq,string.char(status,pitch,vel),offset or 0,id or 62,pos})
end
gfx={w=350}
reaper={
  GetMediaTrackInfo_Value=function() return input end,
  GetAudioDeviceInfo=function() return true,'48000' end,
  MIDI_GetRecentInputEvent=function(i)
    if not events[i+1] then return 0 end
    return table.unpack(events[i+1])
  end,
  time_precise=function() return now end,
  TimeMap2_QNToTime=function(_,q) return q/2 end,
  TimeMap2_timeToQN=function(_,t) return t*2 end,
  ValidatePtr2=function() return true end,
  ShowMessageBox=function() errors=errors+1 end
}
local capture=dofile('Actions/waffle/record.lua')
local ui={text=function() end}
send(145,40,90) -- held before opening
local rec=capture(0,1,'Lead')
send(144,61,95) -- wrong channel
send(145,60,90,3) -- wrong device
send(145,60,90,65536+62) -- control only
assert(not rec:frame(ui,0,true))
now=5
assert(not rec:frame(ui,0,true))
send(145,60,110,62,-12000)
send(145,64,88,62,-12000)
send(145,60,0)
assert(not rec:frame(ui,0,true))
now=5.5
send(145,64,78)
send(129,64,0)
send(145,64,79)
send(129,64,0)
assert(not rec:frame(ui,0,true))
now=7
send(145,71,80)
local notes=rec:frame(ui,0,true)
assert(#notes==3 and notes[1][1]==0 and notes[1][2]==.5 and notes[1][3]==1 and notes[1][5]==110)
assert(notes[2][2]==1.5 and notes[3][2]>notes[3][1] and notes[3][5]==79)
assert(dofile('Actions/waffle/bank.lua').encode(notes):sub(1,4)=='MThd')
rec=capture(0,1,'Lead')
assert(rec:frame(ui,27,true)=='cancel' and rec:frame(ui,0,false)=='cancel')
input=4096+63*32
assert(rec:frame(ui,0,true)=='cancel')
rec=capture(0,1,'Lead')
send(144,71,80,2)
assert(not rec:frame(ui,0,true))
now=9
assert(rec:frame(ui,0,true)[1][2]==4)
rec=capture(0,1,'Lead')
events={}
send(144,72,88)
assert(rec:frame(ui,0,true)=='cancel' and errors==1)
input=-1
assert(not pcall(capture,0,1,'Lead'))
print('MIDI cell: input/channel, timestamps, velocity, chord, retrigger, release, cancel, overflow OK')

input=4096+63*32
local pos=0
reaper.GetSetRepeatEx=function() return 1 end
reaper.GetSet_LoopTimeRange2=function() return 0,8 end
reaper.GetPlayPositionEx=function() return pos end
local function frame(time)
  pos=time%8
  return rec:frame(ui,0,true)
end
for _,bars in ipairs{1,2,4,8,16} do
  pos=7.25
  rec=capture(0,1,'Lead',bars,true)
  send(144,50,91,62,0,7.9) -- before the downbeat
  send(144,51,91,62,0,-1) -- input while stopped
  for i=0,bars-1 do
    local t=8+i*2
    send(144,60+i,93,62,0,t%8)
    assert(not frame(t+.1))
    if i<bars-1 then send(128,60+i,0,62,0,(t+.5)%8) end
    assert(not frame(t+1))
  end
  send(144,90,93,62,0,(8+bars*2)%8)
  local take=frame(8+bars*2+.01)
  assert(take.bars==bars and #take==bars and take[1][4]==60)
  assert(take[bars][1]==4*(bars-1) and take[bars][2]==4*bars)
  if bars>1 then assert(take[1][2]==1) end
end
pos=5
rec=capture(0,1,'Lead',2,true)
for i=6,9 do assert(not frame(i)) end
assert(frame(10)=='cancel') -- no material
pos=5
rec=capture(0,1,'Lead',2,true)
assert(frame(4)=='cancel' and errors==2) -- seek
rec=capture(0,1,'Lead',4)
send(144,70,99)
assert(not rec:frame(ui,0,true))
now=now+7
assert(not rec:frame(ui,0,true))
now=now+1
assert(rec:frame(ui,0,true)[1][2]==16)
print('MIDI cell: stopped 4 bars, live 1/2/4/8/16, multiple wraps, silence and seek OK')

-- A two-bar cell in its first bar must wait through the second before capture.
pos=5
local original={bars=2,ppq=480,kind='mid',{0,3,0,60,80},{1,2,1,60,75},{4,5,0,64,55}}
rec=capture(0,1,'Lead',2,true,.5,original)
send(144,70,90,62,0,5.5)
assert(not frame(6) and not frame(7))
send(144,60,98,62,0,.5)
assert(not frame(8.6))
send(128,60,0,62,0,1)
assert(not frame(9.2))
send(144,64,88,62,0,2)
assert(not frame(10.1) and not frame(11))
local take=frame(12)
assert(#take==2 and take[1][1]==1 and take[2][1]==4)
-- No repeat: a take spans the old forced wrap point.
reaper.GetSetRepeatEx=function() return 0 end
pos=7.9
rec=capture(0,1,'Lead',1,true)
send(144,71,90,62,0,8.25)
pos=8.5
assert(not rec:frame(ui,0,true))
pos=10.1
local linear=rec:frame(ui,0,true)
assert(linear[1][1]==.5 and linear[1][4]==71)
-- A one-bar repeat at measure six must not reset a two-bar recording.
reaper.GetSetRepeatEx=function() return 1 end
reaper.GetSet_LoopTimeRange2=function() return 10,12 end
pos=11.9
rec=capture(0,1,'Lead',2,true)
for i=1,2 do
  send(144,70+i,90,62,0,10.1)
  for _,t in ipairs{10.2,11,11.8} do pos=t assert(not rec:frame(ui,0,true)) end
end
pos=10.2
local repeated=rec:frame(ui,0,true)
assert(#repeated==2 and repeated[2][1]-repeated[1][1]==4)
-- One clip bar spans several native repeats. Arm after the first wrap.
reaper.GetSet_LoopTimeRange2=function() return .625,1.875 end
local q,serial=6.5,0
local function position() return q,serial end
pos=.75
rec=capture(0,1,'Lead',1,true,0,nil,position)
for i=1,12 do
  q=6.5+i*.5
  pos=.625+(q/2-.625)%1.25
  if q==8 or q==11 then send(144,q+50,93,62,0,pos) end
  local result=rec:frame(ui,0,true)
  if q==12 then assert(#result==2 and result[1][1]==0 and result[2][1]==3) break end
  assert(not result)
end
rec=capture(0,1,'Lead',1,true,0,nil,position)
serial=1
assert(rec:frame(ui,0,true)=='cancel')
print('Fractional repeats: clip downbeat, timestamp alignment and seek cancellation OK')
local bank=dofile('Actions/waffle/bank.lua')
local mix=bank.overdub(original,take)
assert(mix.bars==2 and #mix==4 and mix[1][2]==1 and mix[4][5]==88)
assert(original[1][2]==3 and original[3][5]==55 and #original==3)
local active={}
for _,event in ipairs(bank.events(mix,mix.ppq)) do
  local k,v=event[2],event[3]
  if v==0 then assert(active[k]) active[k]=nil else assert(not active[k]) active[k]=true end
end
assert(not next(active))
local menu=dofile('Actions/waffle/cells.lua')
gfx.showmenu=function(s) assert(s:find('Overdub MIDI')) return 11 end
assert(menu.edit({stage=true},bank,{{original}},1,1,'menu')=='overdub')
gfx.showmenu=function(s) assert(s:find('Overdub MIDI')) return 8 end
assert(menu.edit({},bank,{{original}},1,1,'menu')=='overdub')
print('Overdub: loop head, overlapping notes, separate channels, simultaneous retrigger and immutable original OK')
