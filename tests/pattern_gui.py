"""Run the standalone editor with deterministic mouse input in a muted REAPER tab."""
from pathlib import Path
from native_source import probe_source
import sys,tempfile

fx=Path(__file__).resolve().parents[1]/'Effects'
fixture=fx/'pattern-check.jsfx'
header='desc:Pattern QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()
src=probe_source((fx/'icing.jsfx').read_text(), header)
for name in ('pattern-source','pattern-panel','panel'):
    part=name+'.jsfx-inc'
    src=src.replace('import '+part,'').replace('@init',(fx/part).read_text()+'\n',1)
src=src.replace('gfx_showmenu(items)','qa_menu')
for key in ('x','y','cap'):
    src=src.replace('mouse_'+key,'qa_'+key)
actions=[
    (0,0,0,0,'pf_pattern_valid(1,3) && 1[36]==1'),
    (425,88,1,0,'!1[4] && !1[36]'),
    (21,192,1,0,'1[4]==1'),
    (499,288,1,0,'1[67]==-1 && abs(1[36]+1/63)<0.0001'),
    (499,288,2,0,'1[67]==-1'),
    (499,288,1,0,'1[67]==-1'),
    (499,288,1,0,'!1[67]'),
    (260,20,1,2,'slider1==4 && 1[4]==-1 && 1[67]==1'),
    (260,20,1,3,'slider1==1 && 1[35]==1 && 1[36]==-1'),
    (260,20,1,1,'slider1==2 && 1[36]==1'),
    (250,88,1,1,'slider6==0 && 1[36]==1'),
    (401,88,1,0,'slider6==5 && 1[36]==1'),
    (250,118,1,0,'slider8 && slider4==1'),
    (400,118,1,0,'slider4==2'),
    (260,20,1,1,'!slider8 && !slider4 && slider6==5'),
    (0,0,0,0,'pf_curve_phase(0.75,180)==0.25 && pf_curve_read(1,0,0.25,1)==1'),
    (0,0,0,0,'pf_curve_read(1,5,0,1)==0 && pf_curve_read(1,5,0,0)==-1'),
    (0,0,0,0,'pf_curve_note(160,1,0.25)==0'),
    (0,0,0,0,'pf_curve_note(160,1,0.25)==0.25 && !pf_curve_note(162,2,0.25)'),
    (0,0,0,0,'pf_curve_note(160,3,0.25)==0 && pf_curve_note(162,2,0.25)==0.25'),
]
script=['qa_frame+=1; qa_s=min(gfx_w/520,gfx_h/334); qa_cap=qa_menu=0;']
checks=[]
for i,(x,y,cap,menu,test) in enumerate(actions):
    frame=4+i*3-(2 if i==3 else 0)
    script.append(f'qa_frame=={frame} ? (qa_x={x}*qa_s; qa_y={y}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    checks.append(f'qa_frame=={frame+(1 if menu else 0)} && ({test}) ? qa_ok+=1;')
src=src.replace('@gfx 520 334','@gfx 520 334\n'+'\n'.join(script))
src+='\n'+'\n'.join(checks)+f'\nui_ink(); sprintf(#qa,"QA %d/{len(actions)}",qa_ok); ui_text(380,317,#qa,3,1);\n'
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='PatternQA',delete=False) as f:
    f.write('''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/pattern-check.jsfx" ""
        -
      >
    >
  >
>
''')
    print(f.name)
