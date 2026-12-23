"""Generate an isolated REAPER listening test using project-local JSFX."""
from pathlib import Path
import re
import shutil
import tempfile

fx = Path(__file__).resolve().parents[1] / 'Effects'
src = (fx / 'financier.jsfx').read_text()
folder = Path(tempfile.mkdtemp(prefix='PianoAttack-'))
local = folder / 'Effects'
local.mkdir()
for inc in re.findall(r'(?:import |include\(")([\w.-]+\.jsfx-inc)', src):
    shutil.copy(fx / inc, local / inc)

# Isolate low-cut, felt width and gaps between board resonances.
def change(code, old, new):
    assert code.count(old) == 1, old
    return code.replace(old, new)


low = change(src, 'board_rate=pf_lowpass(112)', 'board_rate=pf_lowpass(42)')
bright = change(src, '(1.4-hard)/1400', '(1.4-hard)/3200')


def wider(code):
    # Broaden the resonances by shortening their decay at fixed peak gain.
    def shorten(match):
        return match[1] + str(round(float(match[2])/1.65, 6)) + ','
    result, count = re.subn(r'(pf_body_mode\(board[^,]*,\d+,)([0-9.]+),', shorten, code)
    assert count == 14
    return result


# All five passes use the same note lengths, dynamics and rests.
phrase = [(0, 48, 45, 96), (60, 42, 57, 83), (108, 48, 60, 104),
          (168, 60, 69, 93), (240, 34, 76, 85),
          (288, 68, 45, 78), (288, 68, 60, 83), (288, 68, 64, 73),
          (288, 68, 71, 71)]
events = []
for start, length, key, velocity in phrase:
    events.extend([(start, 144, key, velocity), (start+length, 128, key, 0)])
events.append((384, 176, 123, 0))
notes = ''
last = 0
for tick, status, key, velocity in sorted(events):
    notes += f'        E {tick-last} {status:02x} {key:02x} {velocity:02x}\n'
    last = tick

rpp = '<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n'
cases = [('E Reference', src, 0),
         ('H Less low cut', low, -0.63),
         ('I More treble', bright, 0),
         ('J Wider board', wider(src), -2.74),
         ('K Treble + board', wider(bright), -2.74)]
for index, (label, code, db) in enumerate(cases):
    name = f'PF-Board-{label[0]}.jsfx'
    (local / name).write_text('desc:'+label+'\n'+code.split('\n',1)[1])
    rpp += f'''  MARKER {index+1} {4*index} "{label}" 0 0 1 B 0
  <TRACK
    NAME "{label}"
    TRACKHEIGHT 80 0 0 0 0 0
    VOLPAN {10**(db/20):.7f} 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "{name}" ""
        74 35 4.2 15 205 -12
      >
      WAK 0 0
    >
    <ITEM
      POSITION {4*index}
      LENGTH 4
      LOOP 0
      NAME "{label}"
      <SOURCE MIDI
        HASDATA 1 48 QN
{notes}      >
    >
  >
'''
path = folder / 'Board.RPP'
path.write_text(rpp+'>\n')
print(path)
