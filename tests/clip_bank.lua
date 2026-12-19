-- Run with Lua 5.4 after tests/empty_clips.py <folder>.
local dir=assert(arg[1])
local mem={}
reaper={
  file_exists=function(path)
    local f=io.open(path,'rb')
    if f then f:close() return true end
    return false
  end,
  TimeMap2_QNToTime=function() return 2.4 end,
  gmem_write=function(k,v) mem[k]=v end,
  CountTrackMediaItems=function() return 0 end,
  GetMediaTrackInfo_Value=function(t,k) assert(k=='IP_TRACKNUMBER') return t end,
  GetTrackGUID=function(t) return tostring(t) end
}
local bank=dofile('Actions/waffle/bank.lua')
local clips=dofile('Actions/waffle/clips.lua')
local rows=clips.read({3,1},dir,bank)
assert(rows[1].kind=='mid' and rows[2].kind=='wav')
assert(not pcall(clips.read,{4},dir,bank))
bank.load(rows[1],1)
for _,notes in ipairs(rows[1]) do
  assert(#notes>=16 and notes[1][1]==0 and notes[1][2]==.25 and notes[1][3]==9)
end
local at=65536+2000000
rows[2][2]={}
mem[at+230400]=1
bank.load(rows[2],2)
assert(mem[32769]==115200 and mem[at+230400]==0)
assert(mem[at+500]~=0 and math.abs(mem[at+501]/mem[at+500]-.65)<.02)
assert(not mem[at-1] and not mem[at+921600])
assert(not pcall(bank.load,{kind='mid',rows[2][1]},1))
print('Empty arrangement: reordered MIDI and stereo WAV lanes, missing slots and malformed input OK')
