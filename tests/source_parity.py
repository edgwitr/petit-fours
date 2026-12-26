"""Generate muted REAPER comparisons against a specified Git revision.
Open the printed projects, check PASS.
"""
from probe_project import LocalProject
import re
import subprocess
import sys
from native_source import fx

title='desc:Source parity '
revision=subprocess.check_output(['git','rev-parse','--verify',sys.argv[1]+'^{commit}'],text=True).strip()
trial = LocalProject('Sources')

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
        init=init[init.index('pf_capture_init();'):]
        init+='''
        tape[0]=1024; tape[1]=32000;
        qa_j=0; loop(1024,samples[qa_j]=sin(qa_j*0.031); qa_j+=1;);
        '''
        if reference:
            init=init.replace('pf_capture_init','old_capture_init')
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

for name in ('sugar-plum','baklava','rice-pudding','truffle'):
    src=(fx/(name+'.jsfx')).read_text()
    before=old(name+'.jsfx')
    clip=name in ('truffle','rice-pudding')
    head=src.split('@init')[0].split('\n',1)[1]
    if clip:
        # Both engines are needed by the reference implementation only.
        for lib in ('sampler','grain'):
            if 'import '+lib+'.jsfx-inc' not in head:
                head=head.replace('in_pin:A Left','import '+lib+'.jsfx-inc\nin_pin:A Left')
        cap=old('capture.jsfx-inc')
        ref=cap[cap.index('function pf_capture_init'):cap.index('function pf_tape_stage')]
        start='function pf_grain(' if 'function pf_grain(' in cap else 'function pf_capture_tick'
        ref+=cap[cap.index(start):cap.index('function ui_capture')]
        if 'function capture_voice(' in before:
            ref=before.split('@init')[1].split('<?')[0]+ref
            ref=ref.replace('capture_voice(', 'old_capture_voice(')
        ref=ref.replace('pf_grain(', 'old_grain(').replace('pf_capture_', 'old_capture_')
        voice=src.split('@init')[1].split('<?')[0]
        current=(fx/'capture.jsfx-inc').read_text().split('function ui_capture')[0]
        head+='@init\n'+voice+current+ref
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
    block = trial.block(name+'-source-check.jsfx', code.replace('spl0=spl1=', 'qa_out='))
    trial.muted(name, [block], 48000)
