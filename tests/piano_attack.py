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

# Route each voice to two shared board responses. Each keeps its own
# bridge motion, so a chord spanning the transition does not retune it.
def change(code, old, new):
    assert code.count(old) == 1, old
    return code.replace(old, new)


def shorten(match):
    return match[1] + str(round(float(match[2])/1.65, 6)) + ','


board = src[src.index('board=pf_reserve'):src.index('// Two octaves')]
wide, count = re.subn(r'(pf_body_mode\(board[^,]*,\d+,)([0-9.]+),', shorten, board)
assert count == 14
wide = re.sub(r'\b(board|bridge|board_dc|piano_board)\b', r'wide_\1', wide)
split = change(src, board, board+'wide_bridge=wide_board_dc=0;\n'+wide)
split = change(split, 'slider6,30', 'slider6,31')
split = change(split, '    strike=0.047+0.23*position;', """    p[30]=min(1,max(0,(p[1]-60)/16));
    p[30]=p[30]^2*(3-2*p[30]);
    strike=0.047+0.23*position;""")
split = change(split, '(1.4-hard)/1400', '(1.4-hard)/pf_fade(3200,1400,p[30])')
split = change(split, 'bridge*level', 'pf_fade(bridge,wide_bridge,p[30])*level')
split = change(split, 'shock=p=sum=', 'wide_sum=wide_shock=shock=p=sum=')
split = change(split, '    tone=p[9]', '    before=shock;\n    tone=p[9]')
split = change(split, '    sum+=voice;', """    wide_shock+=p[30]*(shock-before);
    wide_sum+=p[30]*voice;
    sum+=(1-p[30])*voice;""")
split = change(split, 'shock_state=0;', """shock_state=wide_state=0;
wide_frame=pf_reserve(15);
memcpy(wide_frame,frame,15);""")
split = change(split, 'shock*srate', '(shock-wide_shock)*srate')
split = change(split, 'impact=210*', """wide_state+=shock_rate*(wide_shock*srate/48000-wide_state);
wide_sum+=210*pf_body_radiate(wide_frame,3,wide_state);
impact=210*""")
split = change(split, '0.50837*piano_board(sum+resonance+mechanism+impact)',
               '0.50837*(piano_board(sum+resonance+mechanism+impact)+0.7295*wide_piano_board(wide_sum))')

# Two independent alternatives around the same midrange anchor.
def shape(code, expression):
    code = change(change(code, 'local(bass,treble', 'local(edge,trim,bass,treble'),
                  '    strike=0.047+0.23*position;', """    strike=0.047+0.23*position;
    edge=min(1,abs(p[1]-60)/6);
    edge=edge^2*(3-2*edge);
    """ + expression)
    return change(code, 'p[17]=(0.71', 'p[17]=trim*(0.71')


attack = shape(split, """strike*=1-0.35*edge*(1-p[30]);
    p[9]/=1+0.56*edge*(1-p[30]^4);
    trim=1+edge*(1-p[30])*(0.19+0.48*p[30]);""")
body = shape(split, """p[9]=min(0.2,p[9]*(1+0.24*edge*(1-p[30]^4)));
    trim=1-edge*(1-p[30])*(0.15+0.12*p[30]);
    strike*=1+0.44*edge*(1-p[30]);""")

# Repeat the same phrase with uniform solo velocity in the second half.
phrase = [(0, 48, 45, 96), (60, 42, 57, 83), (108, 48, 60, 104),
          (168, 60, 69, 93), (240, 34, 76, 85),
          (288, 68, 45, 78), (288, 68, 60, 83), (288, 68, 64, 73),
          (288, 68, 71, 71)]


def midi(flat):
    events = []
    for start, length, key, velocity in phrase:
        if flat and start < 288:
            velocity = 104
        events.extend([(start, 144, key, velocity), (start+length, 128, key, 0)])
    events.append((384, 176, 123, 0))
    notes = ''
    last = 0
    for tick, status, key, velocity in sorted(events):
        notes += f'        E {tick-last} {status:02x} {key:02x} {velocity:02x}\n'
        last = tick
    return notes


rpp = '<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n'
cases = [('L Split', split, 0),
         ('M Longer', attack, 0),
         ('N Shorter', body, 0),
         ('L 104', split, 0),
         ('M 104', attack, 0),
         ('N 104', body, 0)]
for index, (label, code, db) in enumerate(cases):
    notes = midi(index >= 3)
    name = f'PF-Range-{index}.jsfx'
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
path = folder / 'Range.RPP'
path.write_text(rpp+'>\n')
print(path)
