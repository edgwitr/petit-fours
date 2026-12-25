"""Compare PF Duck and instant detection in Fudge and both rack hosts."""
from native_source import fx, probe_source
from probe_project import LocalProject

trial = LocalProject('Duck')
blocks = []
for stem in ('press', 'assort', 'charlotte'):
    code = probe_source((fx/(stem+'.jsfx')).read_text(), 'desc:Duck QA '+stem)
    standalone = stem == 'press'
    setup = '''slider1=-32; slider2=8; slider3=1; slider4=210;
slider5=0; slider6=100; slider7=qa_mode;''' if standalone else '''
!qa_id ? (
  pf_box_patch(patch,4);
  qa_id=pf_lane_add(patch,patch+296,10);
  pf_box_field(patch,qa_id,0)[0]=16/48;
  pf_box_field(patch,qa_id,1)[0]=7/11;
  pf_box_field(patch,qa_id,3)[0]=log(5)/log(400);
  pf_box_field(patch,qa_id,4)[0]=log(10.5)/log(40);
);
pf_box_extra(patch,qa_id)[0]=qa_mode;
qa_hidden=pf_box_hidden(10,3,qa_mode);
qa_bad+=!!qa_hidden!=(qa_mode==2);
'''
    # Switch on block boundaries. Instant follows a stronger hit than the
    # remaining envelope, so its first sample must reach exactly 28 dB.
    code = code.replace('@block','''@block
!qa_mode ? qa_mode=1;
qa_mode==1 && qa_i>srate*0.22 ? (qa_mode=2; qa_i=0;);
'''+setup,1)
    point = 'key_peak=' if standalone else 'box.pf_box_render('
    audio = 'yl=0.25; yr=-0.125;' if stem=='charlotte' else 'spl0=0.25; spl1=-0.125;'
    code = code.replace(point,'''
spl2=qa_i==64 ? -0.5 : 0;
spl3=qa_i==64 ? 1 : 0;
'''+audio+'\n'+point,1)
    out = 'spl0; qa_r=spl1;' if standalone else 'box.left; qa_r=box.right;'
    code = code.split('@gfx')[0]+'\nqa_l='+out+'''
spl0=spl1=spl2=spl3=0;
qa_db=-pf_db(4*qa_l);
qa_err=max(qa_err,abs(qa_l+2*qa_r));
qa_mode==1 && qa_i==63 ? qa_before=qa_db;
qa_i==64 ? (qa_mode==1 ? qa_normal=qa_db : qa_hit=qa_db;);
qa_mode==2 && qa_i==64+floor(srate*0.21+0.5) ? (qa_tail=qa_db; qa_done=1;);
qa_i+=1;
@gfx 570 120
qa_ok=qa_done && !qa_bad && abs(qa_before)<0.00001 && qa_err<0.000001 &&
  abs(qa_normal-28*(1-exp(-1000/srate)))<0.00001 &&
  abs(qa_hit-28)<0.00001 && abs(qa_tail-28/exp(1))<0.002;
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=12; gfx_y=18;
gfx_printf("HOST  %s   Duck %.5f dB    Instant %.5f dB",qa_ok?"PASS":"CHECK",qa_normal,qa_hit);
gfx_x=12; gfx_y=56;
gfx_printf("210 ms %.5f dB    Stereo error %.9f   UI %d",qa_tail,qa_err,qa_bad);
'''.replace('HOST',stem)
    blocks.append(trial.block('duck-check-'+stem+'.jsfx',code))
trial.muted('Duck',blocks)
