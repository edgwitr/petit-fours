"""Open the printed muted RPP. --baseline uses the previous committed engine.
--fixed compares uniform 512-frame partitions. Close the tab before --clean."""
from pathlib import Path
import re, struct, subprocess, sys, tempfile, wave

root=Path(__file__).resolve().parents[1]
fx=root/'Effects'
mode='base' if '--baseline' in sys.argv else 'fixed' if '--fixed' in sys.argv else 'long'
probe=fx/f'ganache-{mode}-check.jsfx'
title='desc:Ganache QA'
if '--clean' in sys.argv:
    for probe in fx.glob('ganache-*-check.jsfx'):
        if probe.read_text().startswith(title): probe.unlink()
    sys.exit()
folder=Path(tempfile.mkdtemp(prefix='Ganache-'))
baseline='--baseline' in sys.argv
fixed='--fixed' in sys.argv
def source(name):
    if baseline:
        return subprocess.check_output(['git','show','8edc25f:Effects/'+name+'.jsfx-inc'],cwd=root,text=True)
    return (fx/(name+'.jsfx-inc')).read_text()
src=title+'\noptions:maxmem=16777216\n@init\n'
for name in ('math','delay','fft','media','impulse'):
    if name=='impulse' and not baseline: src+=source('pantry').split('@init')[1]+'\n'
    src+=source(name).split('@init')[1]+'\n'
if fixed:
    src=src.replace('1+floor(i*128/w)','1+i+floor(i/2)').replace('256*(i%(w/128))','0').replace('128 : w','w : w')
    src=src.replace('p<=t[6] ? (','loop(i==w-1 ? 1 : 1+(i%2),p<=t[6] ? (').replace('  );\n);\nfunction pf_impulse','  ); p+=1;);\n);\nfunction pf_impulse')
    src=src.replace('min(n,4096)','n').replace('ir,n,4096','ir,0,4096').replace('b+20,4096,n','b+20,4096,0')
src=re.sub(r'\bsrate\b','rate_qa',src)
cases=[]
for rate in [44100,48000,96000]:
    for seconds in [1,2,4]:
        n=seconds*rate
        ch=1 if baseline or seconds!=4 else 2
        path=folder/f'{rate}-{seconds}.wav'
        with wave.open(str(path),'wb') as wav:
            wav.setparams((ch,2,rate,0,'NONE',''))
            buf=bytearray(2*n*ch)
            for i in [0,511,512,513,4095,4096,4097,8192,32767,32768,n-1]:
                struct.pack_into('<h',buf,2*i*ch,8192)
                if ch==2:struct.pack_into('<h',buf,4*i+2,-4096 if i<8192 else 16384)
            wav.writeframes(buf)
        cases.append(f'case_qa=={len(cases)} ? (rate_qa={rate}; seconds={seconds}; channels={ch}; strcpy(#path,"{path}"););')
src+='''
@sample
spl0=spl1=0;
@gfx 790 370
!cab_done ? (
  cab_done=1; rate_qa=48000; start=time_precise();
  pf_ir_prepare(0,0); cab_setup=time_precise()-start;
  start=time_precise(); i=0;
  loop(48000,test.pf_impulse(0,!i,0,0,0,100); i+=1;);
  cab_time=time_precise()-start;
);
case_qa<9 ? (
CASES
  n=rate_qa*seconds;
  memset(0,0,512);
  0[320512]=0.234;
  start=time_precise();
  pf_ir_select(0,file_open(#path));
  pf_ir_prepare(0,FILE_MODEL);
  load_ms=1000*(time_precise()-start);
  i=worst=err=last=0;
  loop(ceil((n+1024)/512),
    start=time_precise();
    loop(512,
      test.pf_impulse(0,i==511,i==517,FILE_MODEL,0,100);
      l=i-511; r=i-517;
      vl=l>=0 && l<pf_ir_length ? pf_ir_pool()[l] : 0;
      vr=r>=0 && r<pf_ir_length ? pf_ir_pool()[r+RIGHT] : 0;
      err=max(err,max(abs(vl-test.left),abs(vr-test.right)));
      i==n+510 ? last=test.left;
      i+=1;
    );
    worst=max(worst,time_precise()-start);
  );
  ok=pf_ir_length==min(n,pf_ir_limit()) && err<0.000001 && 0[320512]==0.234 &&
    (n>pf_ir_limit() ? abs(last)<0.000001 : last>0.01);
  passed+=ok;
  sprintf(#line,"%d   %d s   %d ch     %d     %.2f ms      %.2f ms      %.8f      %.4f   %s\\n",
    rate_qa,seconds,channels,pf_ir_length,load_ms,1000*worst,err,last,ok?"OK":"FAIL");
  strcat(#log,#line); case_qa+=1;
);
gfx_set(0.09,0.08,0.09); gfx_rect(0,0,gfx_w,gfx_h);
gfx_set(1,0.93,0.83); gfx_setfont(1,"Arial",17);
gfx_x=12; gfx_y=14; gfx_printf("QA %d/9     rate / length / frames / load+setup / max 512 / error / last",passed);
gfx_x=12; gfx_y=52; gfx_drawstr(#log);
gfx_x=12; gfx_y=310; gfx_printf("Cab 48 kHz   setup %.3f ms   48000 samples %.2f ms",1000*cab_setup,1000*cab_time);
'''.replace('FILE_MODEL','3' if baseline else '1').replace('CASES','\n'.join(cases)).replace('RIGHT','0' if baseline else '0[4]')
with probe.open('x') as out: out.write(src)
project=folder/'GanacheQA.RPP'
project.write_text(f'''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    NAME "Ganache QA"
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{probe.name}" ""
        -
      >
      WAK 0 0
    >
  >
>
''')
print(project)
