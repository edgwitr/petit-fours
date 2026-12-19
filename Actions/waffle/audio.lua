-- Snapshot the four source bars once, before starting transport.
local r=reaper
return function(track,at,expected,dir,frames)
  local item=assert(r.GetTrackMediaItem(track,0))
  local take=assert(r.GetActiveTake(item))
  assert(not r.TakeIsMIDI(take) and r.GetMediaItemInfo_Value(item,'D_POSITION')==0)
  assert(frames>192,'Clip Lab buffer limit')
  local acc=assert(r.CreateTakeAudioAccessor(take))
  local buf=r.new_array(8192)
  local ok,err=pcall(function()
    for col=1,4 do
      local p=dir+3*(col-1)
      r.gmem_write(p+1,at)
      r.gmem_write(p+2,-frames)
      local left,right,rises,prev=0,0,0,0
      for offset=0,frames-1,4096 do
        local count=math.min(4096,frames-offset)
        local time=((col-1)*frames+offset)/48000
        assert(r.GetAudioAccessorSamples(acc,48000,2,time,count,buf)==1,'Missing audio')
        for i=0,count-1 do
          local l,h=buf[2*i+1],buf[2*i+2]
          r.gmem_write(at,l)
          r.gmem_write(at+1,h)
          at=at+2
          local x=offset+i
          local weight=math.min(1,x/96,(frames-1-x)/96)*(1+x/frames)
          if x<frames/4 and prev<=0 and l>0 then rises=rises+1 end
          prev=l
          left=left+math.abs(l)*weight
          right=right+math.abs(h)*weight
        end
      end
      expected[col]={left,right,rises}
    end
  end)
  r.DestroyAudioAccessor(acc)
  assert(ok,err)
  return at
end
