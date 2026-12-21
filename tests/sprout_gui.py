"""Open the fresh RPP in a new REAPER tab. Check GUI 12/12 before playback.
Play for 6 seconds and check DSP 12/12. Transport start resets GUI counters.
The test track has no master send. Close the tab before running --clean.
"""
from pathlib import Path
from native_source import probe_source
import sys
import tempfile

fx = Path(__file__).resolve().parents[1]/'Effects'
fixture = fx/'sprout-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Scone QA\n'):
        fixture.unlink()
    sys.exit()

src = probe_source((fx/'sprout.jsfx').read_text(), 'desc:Scone QA')
src = src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src=src.replace('gfx_showmenu(items)','qa_menu')
for key in ('x','y','cap'):
    src = src.replace('mouse_'+key,'qa_'+key)
start = ['!(play_state&1) && !qa_time ? qa_frame+=1; qa_s=min(gfx_w/720,gfx_h/486); qa_menu=qa_cap=0;']
end = []
def click(x,y,check,menu=0,dy=0,button=1):
    for cap,offset in [(button,0),(button,dy),(0,dy)]:
        i = len(start)+5
        start.append(f'!qa_time && qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y+offset}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    end.append(f'!qa_time && qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')

click(670,256,'slider12==3')
click(510,256,'slider12==1')
click(584,256,'slider12==2')
click(440,256,'!slider12')
click(644,330,'slider14>60',dy=-70)
click(644,330,'slider14>60')
click(644,330,'slider14==24')
click(458,330,'slider13>7',dy=-50)
click(200,78,'slider1==1')
click(648,470,'slider15==1')
click(350,27,'slider12==2 && slider13==0.5 && slider14==94 && slider15',11)
click(350,27,'slider12==3 && slider7==890',13)
click(350,27,'slider12==0 && slider14==24 && slider15',1)
src = src.replace('@gfx 720 486','@gfx 720 486\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
ui_panel(10,450,585,34); ui_ink();
sprintf(#qa_msg,"GUI %d/TOTAL %s   DSP %d/12 peak %.3f  dB %.2f / %.2f  %s",qa_pass,#qa_fail,qa_dsp,qa_peak,qa_square,qa_triangle,#miss);
ui_text(20,468,#qa_msg,1,0);
'''.replace('TOTAL',str(len(end)))
# Drive the production sample loop. No synthetic system input or audible output.
src = src.replace('pf_midi_block();','''pf_midi_block();
qa_period=floor(srate*0.45);
play_state&1 && qa_time<12*qa_period ? (
  qa_stage=floor(qa_time/qa_period);
  slider12=min(3,qa_stage); slider14=qa_stage<4 ? 100 : 0;
  !qa_time ? pf_voice_start(60,0,100);
  qa_stage==5 ? pf_midi_event(176,1,127);
  qa_stage==6 ? pf_midi_event(176,64,127);
  qa_stage==6 ? pf_voice_release(0,60,0);
  qa_stage==7 ? pf_voice_pedal(0,0);
  qa_stage>=8 && qa_stage!=qa_last ? (
    qa_last=qa_stage; qa_energy=0;
    pf_voice_silence(0); pf_midi_event(176,1,0);
    slider1=min(2,qa_stage-8); slider2=slider3=slider5=slider6=0;
    slider4=18000; slider9=100;
    qa_n=0; loop(qa_stage==11 ? 8 : 1,
      pf_voice_start(60+qa_n,0,100); qa_n+=1;
    );
  );
);''')
src=src.replace('@gfx 720 486','''
play_state&1 && qa_time<12*qa_period ? (
  qa_peak=max(qa_peak,abs(spl0));
  qa_time%qa_period>qa_period*0.5 ? qa_energy+=spl0*spl0;
  qa_time+=1;
  qa_time%qa_period==0 ? (
    ok=qa_stage==0 ? breeze>0.99 && abs(pitch-1)>0.00001 :
       qa_stage==1 ? sway>0.99 && abs(color-cut)>1 :
       qa_stage==2 ? pulse>0.99 && dip>0.001 :
       qa_stage==3 ? drift>0.99 && 0[14]!=0[17] && 0[16]!=0[19] :
       qa_stage==4 ? drift<0.0001 && abs(color-cut)<0.001 :
       qa_stage==5 ? wheel_smooth[0]>0.99 :
       qa_stage==6 ? 0[0]==2 && !0[11] : qa_stage==7 ? (0[0]==4 || !0[0]) :
       qa_stage==8 ? (qa_ref=qa_energy; qa_ref>0;) :
       qa_stage<11 ? abs(10*log10(qa_energy/qa_ref))<1 :
       (0[0] && 140[0] && qa_energy>qa_ref);
    qa_stage==9 ? qa_square=10*log10(qa_energy/qa_ref);
    qa_stage==10 ? qa_triangle=10*log10(qa_energy/qa_ref);
    ok && qa_peak>0.001 && qa_peak<1 ? qa_dsp+=1 : (sprintf(#which," %d",qa_stage); strcat(#miss,#which););
  );
);
@gfx 720 486''')
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='SproutQA',delete=False) as f:
    f.write("""<REAPER_PROJECT 0.1 "7.35" 0
  TEMPO 120 4 4
  <TRACK
    MAINSEND 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/sprout-check.jsfx" ""
        0 7 18 1800 20 2 8 330 50 280 -12 0 4 24 0
      >
    >
    <ITEM
      POSITION 0
      LENGTH 8
      <SOURCE MIDI
        HASDATA 1 960 QN
        E 15360 b0 7b 00
      >
    >
  >
>
""")
    print(f.name)
