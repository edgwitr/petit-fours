-- Check both output channels against time-weighted source magnitudes.
return function(lab)
  local r=reaper
  local read=r.gmem_read
  local plan={{1,2,3},{2,2,3},{0,2,3},{3,2,3},{3,0,3},{4,1,3},{0,0,0},{1,2,3}}
  local bass={2,3,2,3,0,1,0,2}
  local done,queued,timeout=0,false,r.time_precise()+25
  local function finish(err)
    lab.stop()
    if r.CountMediaItems(0)~=3 then err='Item count changed' end
    r.ShowMessageBox(err or '8 bars / stereo bells + bass / MIDI drums / 3 items',
      err and 'Audio Lab FAIL' or 'Audio Lab PASS',0)
  end
  local function tick()
    if r.EnumProjects(-1,'')~=lab.project or r.GetPlayState()~=1 then return end
    if r.time_precise()>timeout then return finish('Timeout') end
    local q=r.TimeMap2_timeToQN(0,r.GetPlayPosition())
    if math.floor(q/4)~=done%4 and q%4>.1 then
      for i,col in ipairs(plan[done+1]) do
        local base=i*lab.bank.stride
        local p=base+32+4*(done%4)
        if read(base+2)~=done+2 or read(p+1)~=col or read(p+2)~=done%4 then
          return finish(('Bar %d lane %d: boundaries %d, cell %d, bar %d, sum %.2f'):format(done+1,i,read(base+2),read(p+1),read(p+2),read(p+3)))
        end
        local ref=lab.expected[i][i==2 and bass[done+1] or col]
        -- Ascending and descending bells have similar levels but different first notes.
        if i==1 and math.abs(read(base+52+done%4)-(ref[3] or 0))>1 then
          return finish(('Bar %d: unexpected first bell pitch'):format(done+1))
        end
        for k=1,2 do
          local actual=read(p+2+k)
          local tolerance=i==3 and 0 or ref[k]*.002
          if math.abs(actual-ref[k])>tolerance then
            return finish(('Bar %d lane %d field %d: %.3f / %.3f'):format(done+1,i,k,actual,ref[k]))
          end
        end
      end
      done,queued=done+1,false
      if done==#plan then return finish() end
    end
    if not queued and q%4>1 and plan[done+2] then
      for i,col in ipairs(plan[done+2]) do r.gmem_write(i*lab.bank.stride,col) end
      queued=true
    end
    r.defer(tick)
  end
  lab.start(true)
  r.defer(tick)
end
