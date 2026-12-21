"""Make a silent REAPER fixture. Run one case per FX at each simulated rate.
DSP uses the production source with srate replaced locally, never the device rate.
"""
from pathlib import Path
import native_source
import re
import sys
import tempfile

fx=Path(__file__).resolve().parents[1]/'Effects'
fixture=fx/'stress-check.jsfx'
header='desc:Rack Stress QA\n'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()

host=native_source.source(fx/'assort.jsfx').split('import preset')[0]
parts=[]
for name in re.findall(r'^import (\S+)',host,re.M):
    source=(fx/name).read_text()
    assert source.count('@init')==1,name
    if name=='assort.jsfx-inc':
        # Include the branch sources inline so the simulated rate reaches adapters.
        defs = '\n'.join((fx/('recipe-'+native_source.STEMS[n]+'.jsfx-inc')).read_text() for n in native_source.racks())
        source=source.replace('rack_pass=2; include("recipe-rack.jsfx-inc"); rack_pass=0;', 'rack_pass=2; ?>\n'+defs+'\n<? rack_pass=0;')
    parts.append(source.split('@init')[1])
dsp=re.sub(r'\bsrate\b','qa_rate','\n'.join(parts))
count=len(native_source.racks())
src=header+'options:maxmem=65011712\n@init\n'+dsp+'''
qa_total=COUNT*12;
qa_p=0; qa_src=pf_box_size(); qa_st=qa_src+24;
qa_slot=pf_slot(qa_st,0);
@gfx 710 280
loop(min(5,qa_total-qa_done),
  qa_type=1+qa_done%COUNT; qa_case=floor(qa_done/COUNT)%4;
  qa_bank=floor(qa_done/(4*COUNT));
  qa_rate=qa_bank==0 ? 44100 : qa_bank==1 ? 48000 : 96000;
  qa_size=ceil(0.03*qa_rate)+4;
  memset(0,0,qa_slot); memset(qa_slot,0.37,320512);
  qa_slot[320512]=0.12345;
  pf_box_patch(qa_p,4); pf_lane_add(qa_p,qa_p+296,qa_type);
  qa_e=pf_box_extra(qa_p,1);
  qa_j=0;
  loop(6,
    qa_cell=qa_j<3 ? qa_p+10+3*qa_j : qa_e+1+3*(qa_j-3);
    qa_case==1 || qa_case==2 ? qa_cell[0]=qa_case-1;
    qa_case==3 && !(qa_type==47 && !qa_j) ? (
      qa_cell[1]=1; qa_cell[2]=qa_j%2 ? -1 : 1;
    );
    qa_j+=1;
  );
  pf_box_plan(qa_p,qa_st,qa_src);
  qa_i=qa_bad=qa_peak=0; qa_k=pf_slew(0.008);
  qa_start=time_precise();
  loop(4096,
    qa_src[1]=qa_i<2048;
    qa_input=qa_case ? (qa_i==0 ? 1 : 0.2*sin(qa_i*0.19)) : 0;
    qa_box.pf_box_audio(qa_p,qa_st,qa_src,qa_size,qa_k,qa_input,-qa_input*0.5);
    !(abs(qa_box.left)<1000 && abs(qa_box.right)<1000) ? qa_bad=1;
    qa_peak=max(qa_peak,pf_peak(qa_box.left,qa_box.right));
    qa_i+=1;
  );
  qa_elapsed=time_precise()-qa_start;
  qa_elapsed>qa_max ? (qa_max=qa_elapsed; qa_slow=qa_type;);
  qa_bad || (!qa_case && qa_peak>0.000001) || qa_slot[320512]!=0.12345 ? (
    qa_failed<6 ? (
      sprintf(#item,"  %s/%d/%d",pf_fx_short(qa_type),qa_case,qa_rate);
      strcat(#errors,#item);
    );
    qa_failed+=1;
  );
  qa_done+=1;
  qa_done==qa_total ? (
    // Simultaneous File slots, with an independent signal in each history.
    qa_n=96000; qa_ir=pf_ir_pool(); memset(qa_ir,0,qa_n);
    qa_ir[0]=0.75; qa_ir[qa_n-1]=-0.25;
    pf_ir_compile(pf_ir_kernel(0),qa_ir,qa_n);
    pf_ir_length=qa_n; pf_ir_version+=1;
    pf_box_patch(qa_p,4); pf_box_reset(qa_p,qa_st);
    pf_lane_add(qa_p,qa_p+296,47); pf_lane_add(qa_p,qa_p+302,47);
    qa_p[1]=1; qa_p[10]=qa_p[22]=qa_p[16]=qa_p[28]=1;
    qa_p[13]=qa_p[25]=2/3;
    pf_box_plan(qa_p,qa_st,qa_src);
    qa_slot[641024]=0.12345;
    qa_i=qa_err=0;
    loop(qa_n+16,
      qa_box.pf_box_audio(qa_p,qa_st,qa_src,qa_size,1,!qa_i,0);
      qa_err=max(qa_err,abs(qa_box.left-(!qa_i ? 0.75 : qa_i==qa_n-1 ? -0.25 : 0)));
      qa_i+=1;
    );
    qa_p[9]=1; pf_box_plan(qa_p,qa_st,qa_src);
    qa_box.pf_box_audio(qa_p,qa_st,qa_src,qa_size,1,1,0);
    qa_err=max(qa_err,abs(qa_box.left-0.875));
    qa_p[9]=0; pf_ir_version+=1; pf_box_plan(qa_p,qa_st,qa_src);
    qa_box.pf_box_audio(qa_p,qa_st,qa_src,qa_size,1,0,0);
    qa_err<0.000001 && qa_slot[641024]==0.12345 && !qa_box.left &&
      qa_slot[16]!=qa_slot[320512+16] ? qa_pair=1 : qa_failed+=1;
  );
);
gfx_set(0.1,0.08,0.1); gfx_rect(0,0,gfx_w,gfx_h);
gfx_set(1,0.93,0.83); gfx_setfont(1,"Arial",17);
gfx_x=18; gfx_y=20; gfx_printf("Rack   %d / %d    Failed %d",qa_done,qa_total,qa_failed);
gfx_x=18; gfx_y=60; gfx_drawstr("44.1 / 48 / 96 kHz    Silence / Min / Max / Macro swing");
gfx_x=18; gfx_y=100; gfx_printf("Slowest 4096 samples incl. setup   %s   %.2f ms",pf_fx_short(qa_slow),qa_max*1000);
gfx_x=18; gfx_y=185; gfx_printf("Parallel IR %d/1    Error %.8f",qa_pair,qa_err);
gfx_x=18; gfx_y=142; gfx_drawstr(#errors);
'''.replace('COUNT',str(count))
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='StressQA',delete=False) as f:
    f.write('''<REAPER_PROJECT 0.1 "7.35" 0
  TEMPO 120 4 4
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/stress-check.jsfx" ""
        -
      >
    >
  >
>
''')
    print(f.name)
