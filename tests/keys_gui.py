"""Measure real REAPER links and inspect each standalone panel on muted copies."""
from pathlib import Path
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
probe=root/'Effects/keys-check.jsfx'
header='desc:Sugar Keys QA'
if '--clean' in sys.argv:
    if probe.exists() and probe.read_text().startswith(header):
        probe.unlink()
    sys.exit()
with probe.open('x') as f:
    f.write(header+'''
slider1:0<0,100,0.0001>Pitch
slider2:0<-24,24,1>Tune
slider3:0<0,100,1>Clock
slider4:0<0,100,1>Gate
@init
lo=100; hi=-100;
@block
play_state&1 ? (
  lo=min(lo,slider2); hi=max(hi,slider2);
  bad+=abs(slider1*1.27-60-slider2)>0.01;
  clocks+=slider3 && !last_clock; last_clock=slider3;
  gates+=slider4 && !last_gate; last_gate=slider4;
);
@sample
peak=max(peak,abs(spl0));
spl0=spl1=0;
@gfx 540 180
gfx_setfont(1,"Arial",19); gfx_set(1,1,1);
gfx_x=20; gfx_y=32; gfx_printf("Tune %d .. %d st    Pitch mismatches %d",lo,hi,bad);
gfx_x=20; gfx_y=78; gfx_printf("Whisk %d    Cutter %d    Peak %.5f",clocks,gates,peak);
gfx_x=20; gfx_y=124;
gfx_printf(!bad && lo<hi && gates>0 && clocks>gates && peak>0 ? "PASS" : "Check playback");
''')
project=(root/'Examples/SugarKeys.RPP').read_text().replace('MAINSEND 1','MAINSEND 0')
extra='      BYPASS 0 0 0\n      <JS "petit-fours/keys-check.jsfx" ""\n        -\n      >\n'
for dst,(src,param) in enumerate([(1,6),(1,7),(2,4),(3,5)]):
    extra+=f'      <PROGRAMENV {dst} 0\n        PARAMBASE {-24 if dst==1 else 0}\n        PLINK 1 {src}:{src-6} {param} 0\n      >\n'
s=project.replace('SHOW 2\n      LASTSEL 1','SHOW 7\n      LASTSEL 6')
s=s.replace('    >\n    <ITEM',extra+'      WAK 0 0\n    >\n    <ITEM',1)
with tempfile.NamedTemporaryFile(mode='w',prefix='KeysQA',suffix='.RPP',delete=False) as f:
    f.write(s)
    print(f.name)
