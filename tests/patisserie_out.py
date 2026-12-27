"""Build a silent REAPER link test from the Clocked Steps graph. Run patisserie_out.lua on it."""
from patisserie import honey_steps,patch
import tempfile
# Keep Spatula (6) and Pie Divider (2) active but disconnect Plate audio.
graph=honey_steps.copy()
graph[9:15]=[0,1,6,1,2,1]
with tempfile.NamedTemporaryFile(mode='w',prefix='PlateOut',suffix='.RPP',delete=False) as f:
    f.write('''<REAPER_PROJECT 0.1 "7.86" 0
  TEMPO 120 4 4
  <TRACK
    NAME "Plate link QA"
    MAINSEND 0 0
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "petit-fours/patisserie.jsfx" ""
'''+patch(graph,True)+'''      WAK 0 0
      BYPASS 0 0 0
      <JS "petit-fours/angel-cake.jsfx" ""
        24 1.4 5600 10
      >
      <PROGRAMENV 1 0
        PARAMBASE 0.2
        PLINK 1 0:-1 10 0
      >
      <PROGRAMENV 3 0
        PARAMBASE 0
        PLINK 1 0:-1 11 0
      >
      WAK 0 0
    >
  >
>
''')
    print(f.name)
