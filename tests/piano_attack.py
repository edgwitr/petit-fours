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

# D is the existing sound. Compare a harder hammer against a broader
# transfer of string motion, keeping the same impact and initial pitch.
start = src.index('  core=0;', src.index('function piano_prompt'))
end = src.index('  p[27]*=', start)
broad = src[:start]+"""  core=0; n=1;
  loop(min(6,floor(p[18]/p[16])),
    group=0;
    loop(p[16], group+=q[3]; q+=4;);
    core+=group*(n==1 ? 1 : 0.88*(7-n)/5);
    n+=1;
  );
"""+src[end:]
broad = broad.replace('local(core)', 'local(core,n,group)')


# All four passes use the same note lengths, dynamics and rests.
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
cases = [('D Reference', src, 42, 0),
         ('E Harder', src, 74, 0),
         ('F Broader', broad, 42, -1.9),
         ('G Combined', broad, 74, -2.0)]
for index, (label, code, hammer, db) in enumerate(cases):
    name = f'PF-Felt-{label[0]}.jsfx'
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
path = folder / 'Felt.RPP'
path.write_text(rpp+'>\n')
print(path)
