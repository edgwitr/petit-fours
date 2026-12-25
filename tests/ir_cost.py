"""Compare first and repeated file selection. Timers only in this local JSFX."""
import struct
import wave
from native_source import fx
from probe_project import LocalProject

trial = LocalProject('IRCost')
code = '''desc:IR startup
options:maxmem=16777216
@init
'''
for name in ('math','delay','fft','media','pantry','impulse'):
    code += (fx/(name+'.jsfx-inc')).read_text().split('@init')[1]+'\n'
for fn,mark,label in [('accept','ir_failed=','read'),('accept','pf_ir_build(index);','copy'),
                      ('step','end=min(ir_n,i+32768);\n    pf_ir_range','norm')]:
    start=code.index('function pf_ir_'+fn+'(')
    point=code.index(mark,start,code.index('\n);',start))
    code=code[:point]+('!i ? ' if label=='norm' else '')+f'qa_{label}=time_precise(); '+code[point:]
cases=[]
for frames in (96000, 384000):
    path=trial.folder/f'ir-{frames}.wav'
    with wave.open(str(path),'wb') as wav:
        wav.setparams((2,2,48000,0,'NONE',''))
        wav.writeframes(struct.pack('<hh',16000,12000)+bytes(4*(frames-2))+struct.pack('<hh',-3000,4500))
    cases.append(f'case_no=={len(cases)} ? (n={frames}; strcpy(#path,"{path}"););')
code+='''
@sample
spl0=spl1=0;
@gfx 865 270
case_no<2 ? (
  CASES
  iter=0;
  loop(6,
    qa_begin=time_precise();
    pf_ir_select(0,file_open(#path));
    qa_end=time_precise();
    pf_ir_prepare(0,1);
    qa_ready=time_precise();
    ok+=pf_ir_length==n && ir_file.channels==2 && !ir_failed;
    iter==1 ? (a=b=c=d=e=0;);
    a+=qa_read-qa_begin; b+=qa_copy-qa_read; c+=qa_norm-qa_copy;
    d+=qa_end-qa_norm; e+=qa_ready-qa_end;
    iter==0 || iter==5 ? (
      mult=iter ? 200 : 1000;
      sprintf(#row,"%d    %s     %.3f       %.3f       %.3f       %.3f       %.3f       %.3f\\n",
        n,iter ? "mean" : "first",a*mult,b*mult,c*mult,d*mult,e*mult,(a+b+c+d+e)*mult);
      strcat(#log,#row);
    );
    iter+=1;
  );
  case_no+=1;
);
gfx_setfont(1,"Arial",17); gfx_set(1,1,1); gfx_x=12; gfx_y=12;
gfx_printf("Stereo 48 kHz   %d/12     ms     first / mean of five repeats",ok);
gfx_x=12; gfx_y=52;
gfx_drawstr("Frames                   Read        Copy        Normalize    FFT         Prepare       Total");
gfx_x=12; gfx_y=90; gfx_drawstr(#log);
'''.replace('CASES','\n'.join(cases))
trial.muted('Cost',[trial.block('ir-cost.jsfx',code)],rate=48000)
