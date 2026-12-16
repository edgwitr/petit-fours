"""Verify actual REAPER parameter links in a muted project, not DSP copies."""
from pathlib import Path
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
probe=root/'Effects/sources-check.jsfx'
header='desc:Source links QA'
if '--clean' in sys.argv:
    if probe.exists() and probe.read_text().startswith(header):
        probe.unlink()
    sys.exit()
with probe.open('x') as f:
    f.write(header+'''
slider1:0<0,100,0.01>Sugar
slider2:0<0,100,0.01>Souffle
@init
lo1=lo2=100;
hi1=hi2=peak=0;
@block
lo1=min(lo1,slider1); hi1=max(hi1,slider1);
lo2=min(lo2,slider2); hi2=max(hi2,slider2);
@sample
peak=max(peak,max(abs(spl0),abs(spl1)));
spl0=spl1=0;
@gfx 600 280
gfx_setfont(1,"Arial",20);
gfx_set(1,1,1);
gfx_x=30; gfx_y=50;
gfx_printf("Sugar      %.2f .. %.2f     now %.2f",lo1,hi1,slider1);
gfx_x=30; gfx_y=100;
gfx_printf("Souffle    %.2f .. %.2f     now %.2f",lo2,hi2,slider2);
gfx_x=30; gfx_y=150;
gfx_printf("Audio peak %.5f",peak);
''')
project=(root/'Examples/Wafer.RPP').read_text().replace('Wafer / Position + Whisk / Blend','Source links QA')
chain='''      SHOW 3
      LASTSEL 2
      BYPASS 0 0 0
      <JS "petit-fours/sugar.jsfx" ""
        -
      >
      WAK 0 0
      BYPASS 0 0 0
      <JS "petit-fours/souffle.jsfx" ""
        -
      >
      WAK 0 0
      BYPASS 0 0 0
      <JS "petit-fours/sources-check.jsfx" ""
        -
      >
      <PROGRAMENV 0 0
        PARAMBASE 0
        PLINK 1 0:-2 5 0
      >
      <PROGRAMENV 1 0
        PARAMBASE 0
        PLINK 1 1:-1 5 0
      >
      WAK 0 0
    >
'''
if '--audio' in sys.argv:
    chain=chain.replace('        -','        0 220 -30 1',1)
with tempfile.NamedTemporaryFile(mode='w',prefix='LinkQA',suffix='.RPP',delete=False) as f:
    f.write(project[:project.index('      SHOW')].replace('MAINSEND 1','MAINSEND 0')+chain+project[project.index('    <ITEM'):])
    print(f.name)
