-- Run after tests/empty_clips.py <folder>. Temporary files are removed after parsing.
local folder=assert(arg[1])
local bank=dofile('Actions/waffle/bank.lua')
local mem={}
reaper={
  TimeMap2_QNToTime=function() return 2.4 end,
  gmem_write=function(i,v) assert(i>=0 and i<bank.capacity) mem[i]=v end,
  GetSetMediaTrackInfo_String=function() return false,'' end,
  EnumerateFiles=function() end,
  file_exists=function() return false end,
  RecursiveCreateDirectory=function() end,
  genGuid=function() return '{capacity-test-'..math.random(10000000)..'}' end,
}
local empty=bank.row(folder,1,1)
local function parse(ext,data)
  local row=bank.edit(empty,1,'test.'..ext,nil,data)
  assert(os.remove(folder..'/'..row[1].file))
  return row
end
local function midi(notes)
  notes.ppq,notes.bars=960,128
  return bank.encode(notes)
end
local function merge(a,b)
  return a:sub(1,8)..string.pack('>I2I2',1,2)..a:sub(13)..b:sub(15)
end
local notes={}
for i=0,2047 do notes[i+1]={i/4,(i+1)/4,9,42,99} end
local single=midi(notes)
local longest=parse('mid',bank.encode({{0,1,0,60,120},ppq=32767,bars=2048}))
assert(longest[1].bars==2048 and not pcall(bank.edit,longest,1,nil,2049))
local other=midi({{0,.25,0,61,87}})
local merged=merge(single,other)
local row=parse('mid',merged)
assert(#row[1]==2049 and row[1].bars==128)
assert(not pcall(parse,'mid',merge(single,single)))
assert(not pcall(parse,'mid',merged:sub(1,-2)))
assert(not pcall(parse,'mid',merged:sub(1,9)..'\2'..merged:sub(11)))
local function wav(format,data)
  local fmt=string.pack('<I2I2I4I4I2I2',format,2,48000,384000,8,32)
  return 'RIFF'..string.pack('<I4',36+#data)..'WAVEfmt '..string.pack('<I4',16)..fmt..'data'..string.pack('<I4',#data)..data
end
assert(bank.printFrames*8+44<=bank.maxBytes and (bank.printFrames+1)*8+44>bank.maxBytes)
local limit=bank.maxBytes
bank.maxBytes=52
local tiny=wav(3,string.pack('<ff',.5,-.75))
assert(parse('wav',tiny)[1].count==1 and not pcall(parse,'wav',tiny..'x'))
local src=folder..'/Clips/Media/'..reaper.genGuid()..'.wav'
local file=assert(io.open(src,'wb'))
assert(file:write(wav(3,string.pack('<ff',.5,-.75):rep(95)..string.pack('<ff',.25,-.75))))
assert(file:close())
local disk=bank.edit(empty,1,src,2)
assert(os.remove(src))
local clip=disk[1]
assert(clip.page(1,2,300)==48 and mem[300]==.5 and mem[395]==-.75)
assert(clip.page(1.5,2,300)==48 and mem[346]==.25 and mem[348]==.5)
assert(clip.sample(0)==.5 and not pcall(clip.trim,0,1))
bank.maxBytes=limit
assert(#clip.trim(0,1)==44+48*8)
assert(os.remove(folder..'/'..clip.file))
local stall,calls=false,0
reaper.time_precise=function() return 0 end
reaper.gmem_read=function(i) return mem[i] or 0 end
local function transfer(phase,bars,addr)
  calls=calls+1
  if stall then mem[157]=23.99 end
  return 4
end
local lab={bank=bank,lanes={1},dirs={},versions={},rows={{{page=transfer,bars=4}}},buffers={{1000,1010,1020}}}
dofile('Actions/waffle/stream.lua')(lab)
lab.queue({1},1)
assert(mem[1]==3 and mem[155]==1000)
mem[114],mem[157],mem[97]=5,20.3,4/2.4
mem[0],mem[82],mem[144],mem[145],mem[113]=99,1,1000,1,1
lab.pump()
assert(mem[1]==2 and mem[154]==1010 and mem[1010]==1)
lab.queue({1},1)
lab.pump()
assert(calls==2 and mem[1]==3 and mem[155]==1010)
lab.queue({1},2)
stall=true
lab.pump()
assert(calls==3 and mem[1]==3 and mem[1010]==1 and mem[1000]==0)
mem[82],mem[144],mem[118],mem[157],stall=2,1010,6,24.2,false
lab.pump()
assert(mem[1]==4 and mem[154]~=1010 and mem[mem[154]]==0)
mem={}
local floats=parse('wav',wav(3,string.pack('<ff',.5,-.75):rep(16)))
local pcm=parse('wav',wav(1,string.pack('<i4i4',-1073741824,536870912)))
assert(pcm[1].sample(0)==-.5 and select(2,pcm[1].sample(0))==.25)
assert(not pcall(parse,'wav',wav(3,string.pack('<ff',0/0,0))))
assert(not pcall(parse,'wav',wav(3,string.pack('<ff',0,math.huge))))
local rows={floats,empty,row,pcm}
local lanes,at,scale=bank.layout(rows,true)
assert(table.concat(lanes,',')=='1,3,4' and scale==1)
local first=at
local headers=3*4*3
for lane,i in ipairs(lanes) do at=bank.load(rows[i],lane,at,scale) end
local base=bank.stride*2
assert(mem[first+12]==.5 and mem[first+13]==-.75 and mem[mem[base+15]+1]==first+56)
assert(mem[mem[base+15]+2]==4098 and mem[mem[base+15]+5]==0)
assert(mem[at-2]==-.5 and mem[at-1]==.25 and at==first+headers+34+2049*6)
local cells=dofile('Actions/waffle/cells.lua')
local drawn=0
local ui={box=function(x,y,w,h) assert(x>=0 and x+w<=48 and y>=0 and y+h<=24) drawn=drawn+1 end}
cells.draw(ui,row[1],0,0,48,24,1,128)
assert(drawn==49)
cells.draw(ui,row[1],0,0,48,24,1,1)
assert(drawn==66)
assert(select(3,bank.layout({{{count=2000000}}},true))==1)
local many={}
for i=1,600 do many[i]=pcm end
assert(#bank.layout(many,true)==600)
bank.capacity=first+headers+2049*6+17
local _,_,ratio=bank.layout(rows,true)
assert(ratio==.5)
bank.capacity=first+headers+2049*6-1
assert(not pcall(bank.layout,rows,true))
print('Clips: SMF1, 2049 notes, 128 bars, PCM32/float32, packed addresses, 600 lanes, capacity checks OK')

-- No cache space must leave the source pointer valid. Failed reads must
-- release the accessor, UI lock and scratch track before propagating.
local tr,locks,closed=0,0,0
local clip={count=48000,hz=48000,bars=1,sample=function() end,file='tone.wav'}
local lab={bank=bank,lanes={1},rows={{folder=folder,clip}},versions={},dirs={}}
local new=dofile('Actions/waffle/stretch.lua')
reaper.GetPlayState=function() return 0 end
reaper.GetCursorPosition=function() return 0 end
reaper.TimeMap_GetTimeSigAtTime=function() return 4,4,120 end
reaper.gmem_read=function() return 0 end
local full=new(lab,function() return nil end)
assert(full.register(clip,lab.rows[1],300,{200,-48000})==-48000)
full.select({1})
assert(full.warning and full.renders==0)
local function yes() return true end
reaper.CountTracks=function() return tr end
reaper.InsertTrackAtIndex=function() tr=tr+1 end
reaper.DeleteTrack=function() tr=tr-1 end
reaper.PreventUIRefresh=function(n) locks=locks+n end
reaper.GetTrack=yes
reaper.SetMediaTrackInfo_Value=yes
reaper.AddMediaItemToTrack=yes
reaper.SetMediaItemInfo_Value=yes
reaper.AddTakeToMediaItem=yes
reaper.PCM_Source_CreateFromFile=yes
reaper.SetMediaItemTake_Source=yes
reaper.SetMediaItemTakeInfo_Value=yes
reaper.GetMediaSourceLength=function() return 1 end
reaper.UpdateItemInProject=yes
reaper.CreateTakeAudioAccessor=yes
reaper.GetAudioAccessorStartTime=function() return 0 end
reaper.new_array=function() return {} end
reaper.GetAudioAccessorSamples=function() return -1 end
reaper.DestroyAudioAccessor=function() closed=closed+1 end
local bad=new(lab,function() return 500 end)
bad.register(clip,lab.rows[1],300,{200,-48000})
assert(not pcall(bad.select,{1}) and locks==0 and tr==0 and closed==1 and bad.renders==0)
print('Pitch cache: capacity fallback and failed native read cleanup OK')

-- The tail of a batch must not publish stale samples from the preceding read.
reaper.new_array=function(size)
  local b={}
  function b.table(first,n)
    assert(first==1 and n<=size)
    return {table.unpack(b,1,n)}
  end
  return b
end
reaper.GetAudioAccessorSamples=function(_,hz,ch,t,n,b)
  for j=1,n*ch do b[j]=t*hz*ch+j end
  return 1
end
local copied=0
bank.readTake(true,48000,11,function(buf,i)
  assert(i==copied and #buf==math.min(8,22-i))
  for j,v in ipairs(buf) do assert(v==i+j) end
  copied=copied+#buf
end,4)
assert(copied==22 and closed==2)
print('Pitch cache: interleaved batches and partial final read OK')

-- Limit preroll at both ends of the file and discard exactly the prefix.
local startOffset,muted,writes
reaper.SetMediaTrackInfo_Value=function(_,key,v)
  if key=='B_MUTE' then muted=v end
  return true
end
reaper.SetMediaItemTakeInfo_Value=function(_,key,v)
  if key=='D_STARTOFFS' then startOffset=v end
  return true
end
local page={disk={path='tone.wav'},count=48000,hz=48000,bars=1,preserve=true}
for _,pair in ipairs{{0,0},{0.01,480},{0.5,1920},{0.9,0}} do
  local phase,skip=table.unpack(pair)
  writes=0
  reaper.GetAudioAccessorSamples=function(_,hz,ch,t,n,b)
    for j=1,n*ch do b[j]=(math.floor(t*hz+.5)*ch+j)/100000 end
    return 1
  end
  reaper.gmem_write=function(i,v)
    assert(i==500+writes and v==(skip*2+writes+1)/100000)
    writes=writes+1
  end
  local frames,period,rate=bad.page(page,phase,500,240,nil,.25)
  assert(rate==48000 and period==-48000 and frames==12000)
  assert(math.abs(startOffset-(phase-skip/rate)%1)<1e-9)
  assert(muted==1 and writes==2*(frames+bank.pageTail) and locks==0 and tr==0)
end
print('WAV page: muted take, bounded preroll and exact output bounds OK')
