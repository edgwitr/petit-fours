"""Open the printed RPP in REAPER, verify the footer, close it and use --clean."""
from pathlib import Path
from native_source import probe_source
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
fx=root/'Effects'
fixture=fx/'nougat-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Nougat QA\n'):
        fixture.unlink()
    sys.exit()
src=probe_source((fx/'nougat.jsfx').read_text(), 'desc:Nougat QA')
src=src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
for key in ('x','y','cap'):
    src=src.replace('mouse_'+key,'qa_'+key)
src=src.replace('gfx_showmenu(items)','2').replace('@gfx 530 280','''@gfx 530 280
qa_frame+=1; qa_s=min(gfx_w/530,gfx_h/280);
qa_x=165*qa_s; qa_y=186*qa_s; qa_cap=0;
qa_frame==4 || qa_frame==5 ? qa_cap=1;
qa_frame==5 ? qa_y-=40*qa_s;
qa_frame==7 ? qa_cap=2;
qa_frame==9 || qa_frame==11 ? qa_cap=1;
qa_frame==13 ? (qa_cap=1; qa_x=265*qa_s; qa_y=20*qa_s;);
''')
src+='''
qa_frame==5 ? qa_drag=slider2; qa_frame==11 ? qa_reset=slider2;
qa_frame==5 && slider2>-10 ? qa_pass+=1;
qa_frame==7 && slider2==qa_drag ? qa_pass+=1;
qa_frame==11 && slider2==-18 ? qa_pass+=1;
qa_frame==15 && slider1==140 && slider2==-25 && slider3==-6 && slider4==4 && slider5==160 ? qa_pass+=1;
ui_ink(); sprintf(#qa,"QA %d/4  %.3f %.3f",qa_pass,qa_drag,qa_reset); ui_text(356,263,#qa,1,1);
'''
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='NougatQA',delete=False) as f:
    f.write('''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    MAINSEND 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/nougat-check.jsfx" ""
        220 -18 -15 3 140 0
      >
    >
  >
>
''')
    print(f.name)
