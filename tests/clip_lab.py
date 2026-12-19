"""Build a disposable project without modifying Glasshouse."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
parts=(root/'Examples/Glasshouse.RPP').read_text().split('    <FXCHAIN\n')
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
