"""Save and reopen every product in REAPER with its knobs moved, and compare what comes back.

python3 -B tests/reopen.py             all of them
python3 -B tests/reopen.py lamington   only these
Close REAPER first. Set REAPER to the executable when it is not on PATH. Nothing is installed: the
products are read from a folder beside a temporary project, and nobody needs to look at the screen.
Whether the code can run at all is for lint.py to say.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
SCRIPT = r'''
local dir = [[FOLDER]]
local out, r = io.open(dir..'/result', 'w'), reaper
local function knobs(track)
  local list = {}
  for i = 0, r.TrackFX_GetNumParams(track, 0)-1 do
    local value, low, high = r.TrackFX_GetParam(track, 0, i)
    list[#list+1] = {value, low, high}
  end
  return list
end
local function state(track)
  local _, chunk = r.GetTrackStateChunk(track, '', false)
  return chunk:match('<JS .-\n(.*)WAK') or ''
end
local function wait(count, act)
  if count == 0 then act() else r.defer(function() wait(count-1, act) end) end
end
r.Main_openProject('noprompt:'..dir..'/All.RPP')
wait(10, function()
  local moved = {}
  for t = 0, r.CountTracks(0)-1 do
    local track = r.GetTrack(0, t)
    -- Every knob goes a third of the way up, or down if it is there already.
    for i, knob in ipairs(knobs(track)) do
      local value, low, high = table.unpack(knob)
      local goal = low+(high-low)/3
      r.TrackFX_SetParam(track, 0, i-1, math.abs(goal-value) < (high-low)/20 and low or goal)
    end
  end
  wait(30, function()
    for t = 0, r.CountTracks(0)-1 do
      moved[t] = {knobs(r.GetTrack(0, t)), state(r.GetTrack(0, t))}
    end
    r.Main_SaveProjectEx(0, dir..'/Saved.RPP', 0)
    r.Main_openProject('noprompt:'..dir..'/Saved.RPP')
    wait(30, function()
      for t = 0, r.CountTracks(0)-1 do
        local track = r.GetTrack(0, t)
        local _, name = r.GetTrackName(track)
        local now, was, worst = knobs(track), moved[t][1], 0
        for i, knob in ipairs(now) do
          if was[i] then worst = math.max(worst, math.abs(knob[1]-was[i][1])/math.max(1e-9, knob[3]-knob[2])) end
        end
        out:write(name, '\t', #was, '\t', #now, '\t', worst, '\t', state(track) == moved[t][2] and 'same' or 'other', '\n')
      end
      out:write('end\n') out:close()
      r.Main_SaveProjectEx(0, dir..'/Saved.RPP', 0)
      r.Main_OnCommand(40004, 0)
    end)
  end)
end)
'''

names = sys.argv[1:] or sorted(path.stem for path in (root/'Effects').glob('*.jsfx'))
tracks = '\n'.join(f'''  <TRACK
    NAME {name}
    MAINSEND 0 0
    <FXCHAIN
      BYPASS 0 0 0
      <JS "<Project>/{name}.jsfx" ""
      >
      WAK 0 0
    >
  >''' for name in names)
with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder).resolve()
    shutil.copytree(root/'Effects', folder/'Effects')
    (folder/'All.RPP').write_text(f'<REAPER_PROJECT 0.1 "7.0" 0\n  SAMPLERATE 48000 1 0\n{tracks}\n>\n')
    (folder/'reopen.lua').write_text(SCRIPT.replace('FOLDER', str(folder)))
    reaper = os.environ.get('REAPER') or shutil.which('reaper') or '/Applications/REAPER.app/Contents/MacOS/REAPER'
    try:
        subprocess.run([reaper, '-nosplash', '-new', str(folder/'reopen.lua')], capture_output=True, timeout=100)
    except subprocess.TimeoutExpired:
        pass
    lines = (folder/'result').read_text().splitlines() if (folder/'result').is_file() else []
assert lines and lines.pop() == 'end' and len(lines) == len(names), f'REAPER did not finish, {len(lines)} of {len(names)} read'
bad = 0
for line in lines:
    name, was, now, worst, state = line.split('\t')
    wrong = []
    if was != now:
        wrong.append(f'{was} knobs became {now}')
    if float(worst) > 0.000001:
        wrong.append(f'a knob moved by {100*float(worst):.3f}%')
    if state == 'other':
        wrong.append('the saved state differs')
    if wrong:
        bad += 1
        print(f'FAIL {name}: '+'; '.join(wrong))
print(f'{len(names)} products saved and reopened, {bad} failed')
sys.exit(bool(bad))
