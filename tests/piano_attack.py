"""Generate an isolated REAPER listening test using project-local JSFX."""
from pathlib import Path
import re
import shutil
import tempfile
import sys

fx = Path(__file__).resolve().parents[1] / 'Effects'
src = (fx / 'financier.jsfx').read_text()
folder = Path(tempfile.mkdtemp(prefix='PianoAttack-'))
local = folder / 'Effects'
local.mkdir()
for inc in re.findall(r'(?:import |include\(")([\w.-]+\.jsfx-inc)', src):
    shutil.copy(fx / inc, local / inc)

# Pass the previous JSFX (5ef94c8) to compare the two hammer settings
# on the old board, then switch only the board.
versions = []
if len(sys.argv)>1:
    old = Path(sys.argv[1]).read_text()
    versions = [('A Previous', old, 74), ('B Hammer', old, 88)]
versions.append(('C Board', src, 88))
edges = [(48*i, 40, key, 90) for i, key in enumerate((31,32,33,34,43,44,45,46))]
phrase = [(0, 48, 45, 96), (60, 42, 57, 83), (108, 48, 60, 104),
          (168, 60, 69, 93), (240, 34, 76, 85),
          (288, 68, 45, 78), (288, 68, 60, 83), (288, 68, 64, 73),
          (288, 68, 71, 71)]


def midi(sequence):
    events = []
    for start, length, key, velocity in sequence:
        events.extend([(start, 144, key, velocity), (start+length, 128, key, 0)])
    events.append((384, 176, 123, 0))
    notes = ''
    last = 0
    for tick, status, key, velocity in sorted(events):
        notes += f'        E {tick-last} {status:02x} {key:02x} {velocity:02x}\n'
        last = tick
    return notes


rpp = '<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n'
cases = []
normal = [(t, length, key, 90) for t, length, key, _ in phrase]
for section, sequence in [('V90', normal), ('Phrase', phrase), ('Breaks', edges)]:
    for label, code, hammer in versions:
        cases.append((label+' '+section, code, hammer, sequence))
for index, (label, code, hammer, sequence) in enumerate(cases):
    notes = midi(sequence)
    name = f'PF-Voicing-{index}.jsfx'
    (local / name).write_text('desc:'+label+'\n'+code.split('\n',1)[1])
    rpp += f'''  MARKER {index+1} {4*index} "{label}" 0 0 1 B 0
  <TRACK
    NAME "{label}"
    TRACKHEIGHT 80 0 0 0 0 0
    VOLPAN 1 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "{name}" ""
        {hammer} 35 4.2 15 205 -12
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
path = folder / 'Voicing.RPP'
path.write_text(rpp+'>\n')
print(path)
