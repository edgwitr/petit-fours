"""Generate muted REAPER comparisons against a specified Git revision.
Open the printed projects, check PASS, close them, then run with --clean.
"""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from native_source import fx

title='desc:Source parity '
clean=sys.argv[1:]==['--clean']
if not clean:
    revision=subprocess.check_output(['git','rev-parse','--verify',sys.argv[1]+'^{commit}'],text=True).strip()
    folder=Path(tempfile.mkdtemp(prefix='Sources-'))

def old(name):
    return subprocess.check_output(['git','show',revision+':Effects/'+name],text=True)

def render(src,reference,clip):
    init,rest=src.split('@init')[1].split('@block')
    block,sample=rest.split('@gfx')[0].split('@sample')
    init=init.split('@serialize')[0]
    init=re.sub(r'<\?.*?\?>','',init)
    block=block.replace('pf_capture_block();','').replace('pf_layer_block(slider3,slider4,slider5,slider6,slider7);',
        'layer_attack=pf_env_attack(slider3); layer_decay=pf_env_decay(slider4); layer_hold=slider5*0.01; layer_release=pf_env_release(slider6); layer_target=layer_gain;')
    if clip:
        init+='''
        tape[0]=1024; tape[1]=32000;
        qa_j=0; loop(1024,samples[qa_j]=sin(qa_j*0.031); qa_j+=1;);
        '''
        if reference:
            sample=sample.replace('pf_capture_tick','old_capture_tick')
    return init+block+'''
    qa_i=0;
    loop(16000,
      qa_i==0 ? pf_midi_event(144,60,100);
      qa_i==700 ? pf_midi_event(144,67,92);
      qa_i==3000 ? pf_midi_event(224,0,68);
      qa_i==4000 ? pf_midi_event(128,60,0);
      qa_i==6000 ? pf_midi_event(144,60,80);
      qa_i==8800 ? pf_midi_event(176,123,0);
      '''+sample+('''
      qa_ref[qa_i]=qa_out;
      qa_peak=max(qa_peak,abs(qa_out));''' if reference else '''
      qa_diff=max(qa_diff,abs(qa_ref[qa_i]-qa_out));
      !(abs(qa_ref[qa_i]-qa_out)<0.00000001) ? qa_bad=1;''')+'''
      qa_i+=1;
    );
    '''

for name in ('truffle','torte','granita','slice'):
    probe=fx/(name+'-source-check.jsfx')
    if clean:
        if probe.exists() and probe.read_text().startswith(title): probe.unlink()
        continue
    src=(fx/(name+'.jsfx')).read_text()
    before=old(name+'.jsfx')
    clip='import capture.jsfx-inc' in src
    head=src.split('@init')[0].split('\n',1)[1]
    if clip:
        head=head.replace('import capture.jsfx-inc','')
        for ref,cap in [(True,old('capture.jsfx-inc')),(False,(fx/'capture.jsfx-inc').read_text())]:
            tick=cap[cap.index('function pf_capture_tick'):]
            tick=tick[:tick.index('\n);')+3]
            if ref:
                head+='@init\n'+cap[cap.index('function pf_tape_limit'):cap.index('function pf_tape_stage')]
                tick=cap[cap.index('function pf_grain('):cap.index('function pf_capture_tick')]+tick
                tick=tick.replace('pf_grain','old_grain').replace('pf_capture_tick','old_capture_tick')
            head+=tick.replace('spl0=spl1=', 'qa_out=')+'\n'
    else:
        head+='@init\n'
    code=title+name+'\n'+head+'''
qa_ref=3000000;
@gfx 570 120
!qa_done ? (
'''+render(before,True,clip)+render(src,False,clip)+'''
  qa_done=1;
);
gfx_setfont(1,"Arial",17); gfx_set(1,1,1); gfx_x=12; gfx_y=24;
gfx_printf("'''+name+'''  %s   peak %.5f   max difference %.12f",qa_done && !qa_bad && qa_peak>0.001 ? "PASS" : "FAIL",qa_peak,qa_diff);
'''
    with probe.open('x') as out:
        out.write(code.replace('spl0=spl1=', 'qa_out='))
    path=folder/(name+'.RPP')
    path.write_text(f'''<REAPER_PROJECT 0.1 "7.35" 0
  SAMPLERATE 48000 1 0
  <TRACK
    MAINSEND 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{probe.name}" ""
        -
      >
    >
  >
>
''')
    print(path)
