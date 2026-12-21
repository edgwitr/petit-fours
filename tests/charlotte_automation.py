"""Play the temporary muted project from zero. Inspect the footer after 8 s.
Save, close and --check the RPP, then --clean the generated JSFX.
"""
from pathlib import Path
from native_source import probe_source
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
    assert '<PARMENV 5' in text
    assert len(text.split('<PARMENV 5',1)[1].split('>',1)[0].split('PT '))==10
    states=[s for s in charlotte.read_states(text) if len(s)>160]
    state,=states
    assert state[0]==16 and state[charlotte.LANE:charlotte.LANE+3]==[1,2,0]
    assert state[charlotte.LINKS]==1
    sys.exit()

src=probe_source(native_source.host_sections(fx/'charlotte.jsfx'), header)
src=src.replace('@block\n','''@block
play_state&1 && play_position<8 ? (
  qa_i=floor(play_position/2); qa_time=play_position-2*qa_i;
  qa_ok=qa_i==0 || qa_i==3 ? lane[1]==2 : qa_i==1 ? lane[0]==2 : lane[0]==1 && !lane[1];
  qa_ok && qa_time>0.25 && qa_time<1.8 ? (
    qa_time<0.32 && slider6<40 ? qa_low|=1<<qa_i;
    qa_time>0.91 && qa_time<1.08 && slider6>70 ? qa_high|=1<<qa_i;
  );
);
''')
src=src.replace('charlotte_lane();','''!lane[0] ? (charlotte_add(1); charlotte_add(3); pf_stack_links(lane,1)[0]=1; pf_stack_links(lane,1)[1]=0.5;);
play_state&1 ? (
  play_position>=2 && !qa_move ? (ui_x=210; ui_y=136; ui_click=qa_move=1;);
  play_position>=4 && !qa_drop ? (ui_x=286; ui_y=103; ui_click=qa_drop=1;);
  play_position>=6 && !qa_add ? (gen_sel=0; charlotte_add(3); qa_add=1;);
);
charlotte_lane();''')
src+='''\nui_ink(); sprintf(#auto_status,"Macro   /   low %d/15   high %d/15    M1 %.0f    rows %d %d %d",qa_low,qa_high,slider6,lane[0],lane[1],lane[2]);
ui_text(512,813,#auto_status,3,1);
'''
points=''.join(f'        PT {t} {0 if t%2==0 else 100} 0\n' for t in range(9))
env='''      <PARMENV 5 0 100 0
        ACT 1 -1
        VIS 1 1 1
        ARM 0
'''+points+'      >\n'
with fixture.open('x') as f:
    f.write(src)
from probe_project import project as make_project
project=make_project(fixture.name).replace('      WAK',env+'      WAK',1)
with tempfile.NamedTemporaryFile(mode='w',prefix='MacroAutomation',suffix='.RPP',delete=False) as f:
    f.write(project)
    print(f.name)
