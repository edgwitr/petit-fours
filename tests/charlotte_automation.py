"""Play the temporary muted project from zero. Inspect the footer after 8 s.
Save, close and --check the RPP, then --clean the generated JSFX.
"""
from pathlib import Path
import math
import sys
import tempfile

import native_source

root=Path(__file__).resolve().parents[1]
fx=root/'Effects'
fixture=fx/'charlotte-automation-check.jsfx'
header='desc:Charlotte Automation QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()

if '--check' in sys.argv:
    import charlotte
    text=Path(sys.argv[sys.argv.index('--check')+1]).read_text()
    assert '<PARMENV 12' in text
    assert len(text.split('<PARMENV 12',1)[1].split('>',1)[0].split('PT '))==10
    states=[s for s in charlotte.read_states(text) if len(s)>160]
    assert len(states)==4
    for state,name in zip(states,('Duo','Sorbet','Ribbon','Glaze')):
        original,=charlotte.read_states((root/f'Examples/Charlotte{name}.RPP').read_text())
        expected=charlotte.current_state(original)
        if name=="Duo":
            expected[1397+16+3*8+7]+=1  # Re-inserting Sift advances its generation.
        assert state==expected,(name,[i for i,(a,b) in enumerate(zip(state,expected)) if a!=b])
        print(name,'restored')
    sys.exit()

# A two-second ramp repeats for the original, moved, absent and replaced Sift.
# Check the actual host parameter, including while its generator is absent.
src=native_source.host_sections(fx/'charlotte.jsfx').replace('desc:Petit Fours - Charlotte',header)
src=src.replace('@block\n','''@block
play_state&1 && play_position<8 ? (
  qa_i=floor(play_position/2); qa_time=play_position-2*qa_i;
  qa_ok=qa_i==0 || qa_i==3 ? lane[1]==4 : qa_i==1 ? lane[0]==4 : lane[0]==6 && lane[1]==7 && !lane[2];
  qa_ok && qa_time>0.25 && qa_time<1.8 ? (
    qa_time<0.32 && slider13<5000 ? qa_low|=1<<qa_i;
    qa_time>0.91 && qa_time<1.08 && slider13>6000 ? qa_high|=1<<qa_i;
  );
);
''')
src=src.replace('charlotte_lane();','''play_state&1 ? (
  play_position>=2 && !qa_move ? (ui_x=210; ui_y=136; ui_click=qa_move=1;);
  play_position>=4 && !qa_drop ? (ui_x=286; ui_y=103; ui_click=qa_drop=1;);
  play_position>=6 && !qa_add ? (gen_sel=0; charlotte_add(3); qa_add=1;);
);
charlotte_lane();''')
src+='''\nui_ink(); sprintf(#auto_status,"Duo   /   low %d/15   high %d/15    Cutoff %.0f Hz    rows %d %d %d",qa_low,qa_high,slider13,lane[0],lane[1],lane[2]);
ui_text(512,813,#auto_status,3,1);
'''
points=''.join(f'        PT {t} {math.log(400 if t%2==0 else 12000)} 0\n' for t in range(9))
env='''      <PARMENV 12 3.401197 9.798127 6.599662
        ACT 1 -1
        VIS 1 1 1
        ARM 0
'''+points+'      >\n'
with fixture.open('x') as f:
    f.write(src)
def song(name):
    return (root/f'Examples/Charlotte{name}.RPP').read_text().replace('MAINSEND 1','MAINSEND 0')
project=song('Duo').replace('charlotte.jsfx',fixture.name).replace('      WAK',env+'      WAK',1)
for name in ('Sorbet','Ribbon','Glaze'):
    project=project.removesuffix('>\n')+'  <TRACK\n'+song(name).split('  <TRACK\n',1)[1].replace('SHOW 1','SHOW 0')
with tempfile.NamedTemporaryFile(mode='w',prefix='DuoAutomation',suffix='.RPP',delete=False) as f:
    f.write(project)
    print(f.name)
