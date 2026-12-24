"""Generate an isolated REAPER listening test using project-local JSFX."""
from pathlib import Path
import sys
from native_source import fx, probe_source
from probe_project import LocalProject

src = (fx/'financier.jsfx').read_text()
trial = LocalProject('PianoAttack')

# Pass the 71b84df JSFX to audition the full range at the same hardness.
versions = []
compare_tail = sys.argv[1:] == ['--tail']
compare_strike = sys.argv[1:] == ['--strike']
if not (compare_tail or compare_strike) and len(sys.argv)>1:
    versions.append(('T Strings', Path(sys.argv[1]).read_text()))
versions.append(('W Strings', src))
edges = [(48*i, 40, key, 90) for i, key in enumerate((31,32,33,34,43,44,45,46))]
phrase = [(0, 48, 45, 96), (60, 42, 57, 83), (108, 48, 60, 104),
          (168, 60, 69, 93), (240, 34, 76, 85),
          (288, 68, 45, 78), (288, 68, 60, 83), (288, 68, 64, 73),
          (288, 68, 71, 71)]


def midi(sequence, length):
    events = []
    for start, duration, key, velocity in sequence:
        events.extend([(start, 144, key, velocity), (start+duration, 128, key, 0)])
    events.append((96*length, 176, 123, 0))
    notes = ''
    last = 0
    for tick, status, key, velocity in sorted(events):
        notes += f'        E {tick-last} {status:02x} {key:02x} {velocity:02x}\n'
        last = tick
    return notes


rpp = '<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n'
cases = []
normal = [(t, length, key, 90) for t, length, key, _ in phrase]
wound = [(96*i, 88, key, 90) for i, key in enumerate((33,34,43,44))]
registers = [(48*i, 40, key, 90) for i, key in enumerate((21,36,48,60,72,84,96,108))]
treble = [(48*i, 36, key, 90) for i, key in enumerate((76,81,84,88,93,96,100,108))]
# A fresh instrument per held key keeps undamped treble notes isolated.
if compare_strike:
    # Y narrows the treble excitation. Keep the fundamental weight unchanged.
    term = 'weight/=1+32*bright*(n-1)^2;'
    assert src.count(term) == 1
    narrow = src.replace(term, 'weight/=1+96*bright*(n-1)^2;')
    # Z also sends the same brief felt noise to the existing upper board.
    # Reuse the random draw and its envelope, with no extra pitched modes.
    noise = 'p[19]*knock_gain*(knock[p/stride]+4*bite)*pf_noise()*level'
    assert narrow.count('voice+='+noise+';') == 1
    sharp = narrow.replace('voice+='+noise+';', f"""transfer={noise};
    voice+=transfer;
    upper_sum+=1.5*bite*transfer;""")
    versions = [('W', src), ('Y', narrow), ('Z', sharp)]
    keys = (84, 88, 93, 96, 100)
    sections = []
elif compare_tail:
    # Extend only the fundamental/second-partial send in piano_prompt.
    # Use the existing smooth treble transition. No change at either end.
    term = '(1-0.46*bright+1.45*bloom)'
    assert src.count(term) == 1
    candidate = src.replace(term, term+'*(1+2*bright*(1-bright))')
    versions = [('W', src), ('X', candidate)]
    keys = (84, 81, 86, 88, 90, 93, 76, 94)
    sections = []
else:
    keys = (60, 69, 72, 45, 48, 57, 81, 84, 24, 33, 36, 93, 96, 100, 88, 108)
    neighbors = [(36*i, 32, 89+i, 90) for i in range(9)]
    sections = [('F6-C#7', neighbors), ('Treble', treble), ('V90', normal), ('Registers', registers),
                ('Breaks', edges), ('Wound', wound), ('Phrase', phrase)]
for key in keys:
    for label, code in versions:
        cases.append((f'{label} {key}', code, [(0, 168, key, 90)]))
held = len(cases)
for section, sequence in sections:
    for label, code in versions:
        cases.append((label+' '+section, code, sequence))
for index, (label, code, sequence) in enumerate(cases):
    length = 2 if index < held else 4
    position = 2*min(index, held)+4*max(0, index-held)
    notes = midi(sequence, length)
    name = f'PF-Sustain-{index}.jsfx'
    trial.effect(name, probe_source(code, 'desc:'+label))
    rpp += f'''  MARKER {index+1} {position} "{label}" 0 0 1 B 0
  <TRACK
    NAME "{label}"
    TRACKHEIGHT 42 0 0 0 0 0
    VOLPAN 1 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "{name}" ""
        88 35 4.2 15 205 -12
      >
      WAK 0 0
    >
    <ITEM
      POSITION {position}
      LENGTH {length}
      LOOP 0
      NAME "{label}"
      <SOURCE MIDI
        HASDATA 1 48 QN
{notes}      >
    >
  >
'''
filename = 'Piano-WYZ.RPP' if compare_strike else 'Piano-WX.RPP' if compare_tail else 'Sustain.RPP'
path = trial.folder / filename
path.write_text(rpp+'>\n')
print(path)
