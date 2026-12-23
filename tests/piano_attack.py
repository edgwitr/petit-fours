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

# Keep the shipping instrument and its presets unchanged.
def replace(code, old, new):
    assert code.count(old) == 1, old
    return code.replace(old, new)


def variant(impact, prompt, solo):
    if not (impact or prompt):
        return src
    code = replace(src, 'pf_layer_init(slider6,26);', '''pf_layer_init(slider6,31);
frame=pf_reserve(15);
memset(frame,0,15);
pf_body_mode(frame,96,0.092,0.80);
pf_body_mode(frame+5,172,0.070,0.56);
pf_body_mode(frame+10,307,0.041,0.38);
shock_rate=pf_lowpass(520);
shock_state=0;''')
    code = replace(code, 'p[25]=0.56*bass;', '''p[25]=0.56*bass;
    p[26]=0;
    p[27]=ceil(srate*(0.012-0.007*p[4]));
    p[28]=0;
    p[29]=1-pf_slew((0.165-0.090*treble)*(220/hz)^0.17);
    p[30]=min(1.8,max(0.55,(hz/200)^0.32));''')
    code = replace(code, 'p[19]+=impulse;', '''p[19]+=impulse;
    p[26]+=impulse;
    p[28]+=impulse;''')
    code = replace(code, 'p=sum=send=raised=0;', 'shock=p=sum=send=raised=0;')
    # A short force pulse precedes the main transverse peak. The key
    # bottom excites the frame again. No extra noise or MIDI latency.
    if impact:
        code = replace(code, '    sum+=voice;', '''    shock+=p[26]*p[4];
    p[26]=0;
    p[27]>0 && (p[27]-=1)==0 ? shock+=0.32*p[4]^2;
    sum+=voice;''')
        code = replace(code, 'mechanism=piano_action();', '''mechanism=piano_action();
shock_state+=shock_rate*(shock*srate/48000-shock_state);
impact=210*pf_body_radiate(frame,3,shock_state);''')
        code = replace(code, 'sum+resonance+mechanism',
                       'impact' if solo else 'sum+resonance+mechanism+impact')
    if prompt:
        # Read the same strings, with their actual pitch, bend and unison
        # beating. Only the early transfer to the bridge changes.
        code = replace(code, '    sum+=voice;', '''    qcore=modes; core=0;
    loop(min(p[16],p[18]),
      core+=qcore[3];
      p[18]>=2*p[16] ? core+=0.26*qcore[3+4*p[16]];
      qcore+=4;
    );
    p[28]*=p[29];
    voice+=core*p[17]*p[28]*p[30]*level;
    sum+=voice;''')
    return code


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
cases = [('A Original', False, False, False, 0),
         ('B Impact', True, False, False, 0),
         ('C Pitched', False, True, False, -2.0),
         ('D Both', True, True, False, -2.0),
         ('E Impact solo', True, False, True, 10)]
for index, (label, impact, prompt, solo, db) in enumerate(cases):
    name = f'PF-Attack-{label[0]}.jsfx'
    code = variant(impact, prompt, solo)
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
        42 35 4.2 15 205 -12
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
path = folder / 'Attack.RPP'
path.write_text(rpp+'>\n')
print(path)
