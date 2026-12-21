"""Run the generated project in REAPER, close the project, then use --clean."""
from pathlib import Path
from native_source import probe_source
import tempfile
import sys

root=Path(__file__).resolve().parents[1]
fx=root/'Effects'
fixture=fx/'biscuit-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Biscuit QA\n'):
        fixture.unlink()
    sys.exit()
s=probe_source((fx/'biscuit.jsfx').read_text(), 'desc:Biscuit QA')
for lib in ('preset.jsfx-inc','panel.jsfx-inc'):
    s=s.replace('import '+lib,'').replace('@init',(fx/lib).read_text()+'\n',1)
s=s.replace('gfx_showmenu(items)','qa_menu')
for key in ('x','y','cap'):
    s=s.replace('mouse_'+key,'qa_'+key)
before=['qa_frame+=1; qa_s=min(gfx_w/782,gfx_h/464); qa_menu=qa_cap=0;']
after=[]
def click(x,y,check,menu=0,right=False,shift=False):
    for cap in (2 if right else 9 if shift else 1,0):
        i=len(before)+4
        before.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    after.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')
click(101,80,'slider11==1 && 256[0]==112')
click(50,125,'!slider15')
click(60,270,'slider1<30')
click(60,270,'slider1<30',right=True)
click(60,270,'slider1<30')
click(60,270,'slider1==93')
click(650,323,'selected==8')
click(45,405,'slider15 && 256[128]==76')
click(45,405,'256[128]==116')
click(45,405,'!256[128]')
click(690,115,'256[4]==112 && !256[131]',1)
click(690,115,'!256[0] && !256[20]',4)
click(690,115,'256[131]==68 && 256[6]==87',2)
click(60,78,'!slider11 && 256[6]==87')
click(55,320,'!selected')
click(460,370,'slider17==2 && biscuit_sound(0,0)==1 && !biscuit_sound(1,0)')
click(125,320,'selected==1')
click(398,370,'slider18==1 && !biscuit_sound(1,1) && biscuit_sound(0,0)')
click(101,81,'slider11 && !biscuit_sound(1,slider11) && biscuit_sound(2,slider11)')
click(665,369,'!slider17 && !slider18 && biscuit_sound(1,1) && 256[6]==87')
# Trigger the same code used by the sequencer and MIDI, with a mixed kit.
after.append(f"""qa_frame=={len(before)+1} ? (
  biscuit_pattern(600,1); 600[16]=112;
  biscuit_step(600,0,0);
  0[2]==biscuit_base(0,1) && 0[3]==36000 && 16[2]==biscuit_base(1,0) ?
    qa_pass+=1 : strcat(#qa_fail," mixed");
);""")
click(155,80,'slider11==2 && 256[6]==87')
click(205,80,'slider11==3 && 256[6]==87')
click(521,370,'slider18==3 && biscuit_sound(1,3)==2')
click(182,163,'slider28>70')
click(690,115,'256[23]==38 && 256[94]==103',3)
click(45,405,'256[16]==40',shift=True)
click(55,320,'!selected')
click(76,163,'slider27<30')
click(280,320,'selected==3')
click(158,163,'slider29>60')
click(575,370,'slider20==4 && biscuit_sound(3,0)==3')
click(350,320,'selected==4')
click(95,163,'slider30<40')
s=s.replace('@gfx 782 464','@gfx 782 464\n'+'\n'.join(before))
s+='\n'+'\n'.join(after)+'''
qa_frame==2 ? (
  qa_i=0;
  loop(40,
    qa_start=biscuit_base(qa_i%10,floor(qa_i/10));
    qa_n=biscuit_length(qa_i%10,floor(qa_i/10));
    qa_v=qa_err=qa_j=0;
    loop(qa_n,
      qa_xv=qa_start[qa_j]; qa_v=max(qa_v,abs(qa_xv));
      qa_i<10 ? qa_err=max(qa_err,abs(127*qa_xv-floor(127*qa_xv+0.5)));
      qa_j+=1;
    );
    qa_v>0.1 && qa_v<=1 && qa_err<0.000001 && !qa_start[qa_n-1] ?
      qa_pass+=1 : strcat(#qa_fail," PCM");
    qa_i+=1;
  );
  biscuit_note(36)==0 && biscuit_note(38)==1 && biscuit_note(56)==8 && biscuit_note(60)==-1 ?
    qa_pass+=1 : strcat(#qa_fail," MIDI");
  biscuit_clock(0,20)==0 && biscuit_clock(0.29,20)==0 && biscuit_clock(0.31,20)==1 &&
    biscuit_clock(0.5,20)==2 && biscuit_clock(4,20)==0 ? qa_pass+=1 : strcat(#qa_fail," sync");
  biscuit_hit(4,110,0); biscuit_hit(3,90,1);
  !64[0] && 48[0]>0 && 48[2]==biscuit_base(3,1) ? qa_pass+=1 : strcat(#qa_fail," choke");
);
ui_ink(); sprintf(#qa_result,"QA %d/TOTAL  Fail%s",qa_pass,#qa_fail); ui_text(357,449,#qa_result,3,0);
'''.replace('TOTAL',str(len(after)+43))
with fixture.open('x') as f:
    f.write(s)
with tempfile.NamedTemporaryFile(mode='w',prefix='BiscuitQA',suffix='.RPP',delete=False) as f:
    f.write((root/'Examples/Biscuit.RPP').read_text().replace('biscuit.jsfx','biscuit-check.jsfx').replace('MAINSEND 1','MAINSEND 0'))
    print(f.name)
