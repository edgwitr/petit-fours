"""Verify actual REAPER parameter links in a muted project, not DSP copies."""
import sys
from native_source import fx
from probe_project import LocalProject

trial = LocalProject("LinkQA")
header='desc:Source links QA'
trial.effect("sources-check.jsfx", header+'''
slider1:0<0,100,0.01>Butter
slider2:0<0,100,0.01>Piping Bag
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
gfx_printf("Butter      %.2f .. %.2f     now %.2f",lo1,hi1,slider1);
gfx_x=30; gfx_y=100;
gfx_printf("Piping Bag    %.2f .. %.2f     now %.2f",lo2,hi2,slider2);
gfx_x=30; gfx_y=150;
gfx_printf("Audio peak %.5f",peak);
''')
project=(fx.parent/'Examples/Sesame.RPP').read_text().replace('Muffin Tin / Position + Whisk / Blend','Source links QA')
chain='''      SHOW 3
      LASTSEL 2
      BYPASS 0 0 0
      <JS "petit-fours/butter.jsfx" ""
        -
      >
      WAK 0 0
      BYPASS 0 0 0
      <JS "petit-fours/piping-bag.jsfx" ""
        -
      >
      WAK 0 0
      BYPASS 0 0 0
      <JS "sources-check.jsfx" ""
        -
      >
      <PROGRAMENV 0 0
        PARAMBASE 0
        PLINK 1 0:-2 4 0
      >
      <PROGRAMENV 1 0
        PARAMBASE 0
        PLINK 1 1:-1 4 0
      >
      WAK 0 0
    >
'''
if '--audio' in sys.argv:
    chain=chain.replace('        -','        0 220 -30 1',1)
s = project[:project.index('      SHOW')].replace('MAINSEND 1','MAINSEND 0')+chain+project[project.index('    <ITEM'):]
path = trial.folder/"LinkQA.RPP"
path.write_text(s)
print(path)
