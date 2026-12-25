-- Lua 5.4, from the repository root. Optionally write a new audition file.
local rhythm=dofile('Actions/waffle/rhythm.lua')
local bank=dofile('Actions/waffle/bank.lua')
local pattern=rhythm.euclid
assert(table.concat(pattern(13,5,-1),',')=='2,5,7,10,12')
assert(table.concat(pattern(8,3),',')=='0,3,6')
assert(table.concat(pattern(8,3,-1),',')=='2,5,7')
assert(not pcall(pattern,0,0) and not pcall(pattern,4,5) and not pcall(pattern,4,2,.5))
assert(not pcall(rhythm.notes,128,4,1))
for n=1,128 do
  for k=0,n do
    local a=pattern(n,k)
    assert(#a==k and (k==0 or a[1]==0))
    local b=pattern(n,k,n+1)
    assert(#b==k)
    for j,i in ipairs(a) do
      local gap=(a[j+1] or n)-i
      assert(gap==n//k or gap==math.ceil(n/k))
      assert(b[(j-1+(a[k]==n-1 and 1 or 0))%k+1]==(i+1)%n)
    end
  end
end
local beat=rhythm.notes(36,8,3)
for _,part in ipairs({rhythm.notes(38,4,2,1),rhythm.notes(42,16,7)}) do
  for _,v in ipairs(part) do beat[#beat+1]=v end
end
local bytes=bank.encode(beat)
-- Exercise the actual Clips reader without opening REAPER or writing a project.
local open=io.open
local buffer=assert(io.tmpfile())
buffer:write(bytes)
buffer:seek('set')
io.open=function(path) assert(path=='./Clips/beat.mid') return buffer end
reaper={file_exists=function() return true end,GetSetMediaTrackInfo_String=function() return true,'v2|1:1:Clips/beat.mid|' end}
local clip=bank.row('.',1,1)[1]
io.open=open
assert(clip.bars==1 and #clip==12 and bank.encode(clip)==bytes)
print('Euclidean rhythm: 8384 patterns, rotations and Clips MIDI round trip OK')
if arg[1] then
  assert(not open(arg[1],'rb'),'Choose a new file')
  local file=assert(open(arg[1],'wb'))
  assert(file:write(bytes))
  assert(file:close())
end
local hits={}
for i=1,160 do hits[i]=0 end
for i=0,9 do hits[1+16*i+i]=40+i end
hits[16]=116
local data=string.pack('<'..('f'):rep(160),table.unpack(hits))
local kit=rhythm.biscuit(data,40)
assert(#kit==11 and kit[11][1]==3.85 and kit[11][2]<4 and kit[11][5]==116)
for i,n in ipairs({36,38,39,42,46,41,47,37,56,49}) do
  assert(kit[i][4]==n and kit[i][5]==39+i)
end
assert(not pcall(rhythm.biscuit,data,41) and not pcall(rhythm.biscuit,data:sub(2),0))
assert(not pcall(rhythm.biscuit,string.pack('<f',128)..data:sub(5),0))
print('Macaron: ten pads, swing, velocities and malformed state OK')
