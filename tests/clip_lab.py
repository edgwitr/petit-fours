"""Build a disposable three-track project."""
from pathlib import Path
from probe_project import project
import sys
song=project('cream-horn.jsfx',send=1)
for effect in ('madeleine','macaron'):
    song=song[:-2]+ '  <TRACK'+project(effect+'.jsfx',send=1).split('  <TRACK')[1]
parts=song.split('    <FXCHAIN\n')
assert len(parts)==4
with Path(sys.argv[1]).open('x') as out:
    out.write(parts[0])
    for i,part in enumerate(parts[1:],1):
        out.write('    <FXCHAIN\n'+part.replace('      BYPASS',f'''      BYPASS 0 0 0
      <JS "petit-fours/waffle/clip_player" ""
        {i}
      >
      WAK 0 0
      BYPASS 0 0 0
      <JS "petit-fours/waffle/clip_monitor" ""
        {i}
      >
      WAK 0 0
      BYPASS''',1))
