-- 7/8 at 120, 5/4 at 150, then 3/8 at 180. QN, seconds and beats differ.
local r={}
reaper=r
local starts={0,3.5,8.5,10}
local times={0,1.75,3.75,4.25}
local function index(list,x)
  return x<list[2] and 1 or x<list[3] and 2 or 3
end
function r.TimeMap_QNToMeasures(_,q)
  local i=index(starts,q)
  return i,starts[i],starts[i+1]
end
function r.TimeMap_GetMeasureInfo(_,i)
  return times[i+1],starts[i+1],starts[i+2] or 11.5
end
function r.TimeMap2_QNToTime(_,q)
  local i=index(starts,q)
  return times[i]+(q-starts[i])*60/(90+30*i)
end
function r.TimeMap2_timeToQN(_,t)
  local i=index(times,t)
  return starts[i]+(t-times[i])*(90+30*i)/60
end
local meter=dofile('Actions/waffle/meter.lua')
for i=1,3 do
  for j=0,63 do
    local x=4*(i-1)+j/16
    assert(math.abs(meter.at(meter.time(x))-x)<1e-8)
  end
end
function r.TimeMap_GetTimeSigAtTime(_,time)
  if time<1.75 then return 7,8 elseif time<3.75 then return 5,4 else return 3,8 end
end
local t,events=0,{}
function r.GetMediaTrackInfo_Value() return 4096+63*32 end
function r.GetAudioDeviceInfo() return true,'48000' end
function r.GetCursorPosition() return 0 end
function r.GetPlayPositionEx() return t end
function r.GetSetRepeatEx() return 0 end
function r.ValidatePtr2() return true end
function r.time_precise() return t end
function r.MIDI_GetRecentInputEvent(i)
  if i>=#events then return 0 end
  return #events-i,string.char(144,60+#events-i,90),0,0,events[#events-i]
end
gfx={w=360}
local record=dofile('Actions/waffle/record.lua')
local ui={text=function() end}
for _,live in ipairs{false,true} do
  t,events=0,{}
  local rec=record(0,1,'Odd',live and 2 or 3,live)
  local result
  for i=0,85 do
    t=i/20
    if i==0 or i==35 or i==55 or i==75 then events[#events+1]=t end
    result=rec:frame(ui,0,true)
    if i<85 then assert(not result) end
  end
  assert(result[1][1]==0 and result[#result][1]==(live and 5 or 8.5))
  assert(result[#result-1][1]==(live and 2.5 or 6))
end
print('Meter: measure/QN/time round trips, stopped and live recording across tempo and meter changes OK')

-- Untagged SMF ends exactly on the seventh eighth. A saved cell must not
-- be converted a second time when the file is opened again.
local bank=dofile('Actions/waffle/bank.lua')
local body=string.char(0,144,64,90,0x82,0x50,128,64,0,0,255,47,0)
local midi=string.pack('>c4I4I2I2I2c4I4','MThd',6,0,1,96,'MTrk',#body)..body
local data=midi
function r.GetSetMediaTrackInfo_String() return true,'v2|1:1:Clips/test.mid|' end
function r.file_exists() return true end
local open=io.open
io.open=function() return {read=function() return data end,close=function() end} end
local clip=bank.row('/test',1,1)[1]
assert(clip[1][2]==3.5)
data=bank.encode(clip)
assert(bank.row('/test',1,1)[1][1][2]==3.5)
local row={track=1,folder='/test',clip}
local ui={stage=function(changes) row=changes[1] end}
local cells=dofile('Actions/waffle/cells.lua')
local input='7/8,'
r.GetUserInputs=function() return true,input end
local function change() cells.edit(ui,bank,{row},1,1,'length') end
change()
assert(row[1].bars==.875 and row[1].signature=='7/8')
input='5/4,3.5'
change()
assert(row[1].bars==.875 and row[1][1][2]==3.5 and bank.identity(row[1])==clip)
local saved
function r.GetSetMediaTrackInfo_String(_,_,s,set)
  if set then saved=s end
  return true,saved
end
bank.save(row)
local reload=bank.row('/test',1,1)[1]
assert(reload.bars==.875 and reload.signature=='5/4')
io.open=open
print('Meter: seven eighths imported, encoded and reloaded without stretching twice')
