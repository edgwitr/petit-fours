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
