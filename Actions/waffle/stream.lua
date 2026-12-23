-- Per audio lane: playing, queued, and scratch. Publish the whole scene only
-- after every lane is ready. A missed deadline leaves the previous request intact.
return function(lab)
  local r,read,write=reaper,reaper.gmem_read,reaper.gmem_write
  local wanted,scene,job,done,prepared
  local meter=dofile(debug.getinfo(1,'S').source:match('^@(.+[/\\])')..'meter.lua')
  local function nextTempo(n)
    local t=r.GetPlayState()==1 and r.GetPlayPosition() or r.GetCursorPosition()
    if n>0 then
      local grid=read(lab.bank.stride+77)
      local edge=read(lab.bank.stride+78)+4-grid%4
      local a,b=read(7),read(8)
      if b>a and edge>=b then edge=a+(edge-b)%(b-a) end
      t=meter.time(edge)
    else
      t=meter.time(4*math.floor(meter.at(t)/4))
    end
    local num,den,bpm=r.TimeMap_GetTimeSigAtTime(lab.project,t+1e-6)
    local width=num/den
    local finish=r.TimeMap2_QNToTime(lab.project,r.TimeMap2_timeToQN(lab.project,t)+4*width)
    local _,_,last=r.TimeMap_GetTimeSigAtTime(lab.project,finish-1e-6)
    if math.abs(last-bpm)>.01 and r.FindTempoTimeSigMarker(lab.project,t+1e-6)==r.FindTempoTimeSigMarker(lab.project,finish-1e-6) then
      return (bpm+last)/2,(last-bpm)/(last+bpm),width
    end
    return bpm,nil,width
  end
  local function count()
    local n=read(lab.bank.stride+2)
    for lane=2,#lab.lanes do
      if read(lane*lab.bank.stride+2)~=n then return end
    end
    return n
  end
  local function late(n)
    if n==0 then return false end
    local pos=read(lab.bank.stride+77)
    local speed=read(lab.bank.stride+17)
    return count()~=n or read(lab.bank.stride+34+4*((n-1)%4))~=math.floor(pos/4) or 4-pos%4<speed*.05
  end
  local function prepare(i,base,n,page)
    local row=lab.versions[lab.dirs[i]] or lab.rows[i]
    local col=wanted[i] or 0
    local clip=row[col]
    local block=0
    local width=read(base+18)
    if width==0 then width=1 end
    if clip and clip.page then
      local playing=read(base+64)
      local queued=read(base+74+1-page)
      local phase=0
      local previous=lab.versions[read(base+56+(n-1)%4)] or lab.rows[i]
      if n>0 and read(base+65)==scene and read(base+33+4*((n-1)%4))==col and
         previous[col] and previous[col].sample==clip.sample and previous[col].bars==clip.bars then
        phase=(read(base+24+(n-1)%4)+width)%clip.bars
      end
      if not clip.preserve and queued>0 and read(queued)==phase and read(base+71-page)==col and
         read(base+73-page)==(lab.dirs[i] or 0) then
        block=queued
      else
        for _,addr in ipairs(lab.buffers[i]) do
          if addr~=playing and addr~=queued then block=addr break end
        end
        assert(block>0,'No free WAV buffer')
        local frames,period,slope,rate
        if clip.preserve then
          if not job.bpm then job.bpm,job.slope,job.width=nextTempo(n) end
          slope=clip.bars>=job.width and job.slope
          frames,period,rate=lab.stretch.page(clip,phase,block+5,job.bpm,slope,job.width)
        else
          frames=clip.page(phase,clip.bars,block+5,lab.bank.maxMeasure)
        end
        write(block+2,period or clip.count)
        write(block+3,slope or 0)
        write(block+4,rate or 0)
        write(block,phase)
        write(block+1,frames)
      end
    end
    write(base+74+page,block)
    write(base+70+page,col)
    write(base+72+page,lab.dirs[i] or 0)
  end
  function lab.pump()
    local n=count()
    if not n or late(n) then return end
    if done==n then
      if not prepared or n==0 or math.abs(prepared-nextTempo(n))<.01 then return end
      done=nil
    end
    if not job or job.n~=n then job={n=n,lane=1,page=1-(read(1)&1)} end
    local t=r.time_precise()
    repeat
      local lane=job.lane
      prepare(lab.lanes[lane],lane*lab.bank.stride,n,job.page)
      if late(n) then job=nil return end
      job.lane=lane+1
      if lane==#lab.lanes then
        write(1,2*scene+job.page)
        prepared,done,job=job.bpm,n,nil
        return
      end
    until n>0 and r.time_precise()-t>.005
  end
  function lab.queue(choices,id)
    wanted,scene,job,done=choices,id,nil,nil
    if read(0)==0 then lab.pump() end
  end
end
