-- One normalized bar. Return ascending zero-based step numbers, independent of MIDI.
local R={}
function R.euclid(steps,hits,shift)
  shift=shift or 0
  assert(math.tointeger(steps) and steps>=1 and steps<=128,'Expected 1–128 steps')
  assert(math.tointeger(hits) and hits>=0 and hits<=steps,'Invalid hit count')
  assert(math.tointeger(shift),'Expected an integer rotation')
  shift=shift%steps
  local out={}
  for i=0,steps-1 do
    if ((i-shift)*hits)%steps<hits then out[#out+1]=i end
  end
  return out
end

-- Clips stores positions in quarter notes. Leave half a step for release.
function R.notes(pitch,steps,hits,shift)
  assert(math.tointeger(pitch) and pitch>=0 and pitch<=127,'Invalid MIDI pitch')
  local notes={bars=1,ppq=960}
  for _,i in ipairs(R.euclid(steps,hits,shift)) do
    notes[#notes+1]={4*i/steps,(4*i+2)/steps,0,pitch,100}
  end
  return notes
end
return R
