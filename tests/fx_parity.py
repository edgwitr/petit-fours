"""Compare real standalone sections against a one-slot rack in REAPER.
Open the printed RPP, read the summary, close the tab, then run with --clean.
No master send. Each frame runs one pair, using independent memory regions.
"""
from pathlib import Path
import native_source
import re
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
fx=root/'Effects'
fixture=fx/'parity-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:FX Parity QA\n'):
        fixture.unlink()
    sys.exit()

rack=native_source.source(fx/'assort.jsfx')
imports=rack[rack.index('import '):rack.index('import preset')]
catalog=(fx/'rack-catalog.jsfx-inc').read_text()
names=native_source.racks()
# Use audible settings where Init is neutral. Turntable is tempo-synced.
settings={
    'Swirl':([27,70],'p[10]=0.8; p[16]=0.7;'),
    'Turntable':(None,'p[344]=1;'),
    'Pinch':([-9],'p[10]=0.75;'),
    'Coulis':([1000,6,1,0],'p[13]=2/3;'),
    'Salt':([60],'p[10]=0.6;'),
    'Spatula':([-6,150,0,1,0,1,0],'p[10]=0.75; p[13]=0.75; p[344]=10;'),
    'Strudel':([220,100,0],'p[16]=0;'),
    'Bonbon':([0.125,100,100],'p[10]=0; p[13]=1;'),
    'Opera':([4,7,45,70,12,-12,2],'p[344]=2;'),
    'Gelato':([60,100,100,0],'p[10]=log(3)/log(37.5); p[13]=1;'),
    'Domino':([0,-6],'p[13]=0.25;'),
}
src='''desc:FX Parity QA
options:maxmem=65011712
<? include("recipe.jsfx-inc"); ?>
'''+imports+'''
@init
p=4200000; sources=p+pf_box_size(); rs=sources+24;
ring_size=ceil(0.03*srate)+4;
@gfx 640 280
gfx_set(0.11,0.08,0.09); gfx_rect(0,0,gfx_w,gfx_h);
gfx_setfont(1,"Arial",17);
qa_frame+=1;
qa_frame==1 ? (
  first=1; slew=0.25; v2=77; target1=8; target2=9; target3=6;
  <? smooth_range("target",1,3,2); ?>
  qa_step=v1==8 && v2==77 && v3==6;
  target1=0; target2=12; target3=10;
  <? smooth_range("target",1,3,2); ?>
  qa_step=qa_step && v1==6 && v2==77 && v3==7;
  v1=v2=v3=0;
);
'''
for i,name in enumerate(names,1):
    standalone=native_source.source(fx/(native_source.STEMS[name]+'.jsfx'))
    sliders=re.findall(r'^slider\d+:([-0-9.]+)<',standalone,re.M)
    values,patch=settings.get(name,(None,''))
    if values is None: values=sliders
    code=standalone.split('@init')[1].split('@gfx')[0]
    if name=="Ganache": code=code.split("@serialize")[0]+"@sample"+code.split("@sample")[1]
    code=re.sub(r'//[^\n]*','',code).replace('@block','')
    code=re.sub(r'\bslider(\d+)\b',lambda m:'('+str(values[int(m[1])-1])+')',code)
    code=re.sub(r'\bspl([0123])\b',r'qa_s\1',code)
    code=re.sub(r'\b(ext_tail_size|pdc_\w+)\b',r'qa_\1',code)
    # The Recipe preprocessor emits the slider reads after the substitutions
    # above. Feed the same test values to its generated sample code.
    setup,sample=code.split('@sample')
    if 'smooth_sliders(' in sample or 'smooth_range(' in sample:
        setup+=''.join(f'qa_slider{j}=({v});' for j,v in enumerate(values,1))
        sample=re.sub(r'smooth_sliders\((\d+)\)',r'smooth_range("qa_slider",1,\1,0)',sample)
        sample=sample.replace('smooth_range("slider"', 'smooth_range("qa_slider"')
    # Popcorn's separate host buffer is larger. Test one short, shared tap.
    if name=='Popcorn':
        setup=setup.replace('min(4000000,ceil(8*srate)+2)','pf_echo_limit()')
        setup=setup.replace('pf_echo_beats((3))','pf_echo_beats(0)')
        patch='p[344]=0;'
    duration='min(160100,ceil(15*srate/max(1,tempo))+512)' if name=='Popcorn' else 'ceil(0.07*srate)'
    if i>=33:
        duration='ceil(0.52*srate)'
    src+=f'''
qa_frame=={i} ? (
  memset(0,0,400000); memset(p,0,1120);
  pf_box_patch(p,4); pf_lane_add(p,p+296,{i}); {patch}
  memset(pf_slot(rs,0),0.7,320512);
  pf_box_plan(p,rs,sources);
  {setup}
  qa_i=qa_diff=qa_peak=0;
  loop({duration},
    qa_s0=qa_l=qa_i==0 ? 1 : 0.53*sin(qa_i*0.17)+0.26*cos(qa_i*0.49);
    qa_s1=qa_r=qa_i==0 ? -0.7 : 0.72*cos(qa_i*0.053);
    {sample}
    qa_box.pf_box_audio(p,rs,sources,ring_size,0.01,qa_l,qa_r);
    qa_diff=max(qa_diff,pf_peak(qa_s0-qa_box.left,qa_s1-qa_box.right));
    qa_peak=max(qa_peak,pf_peak(qa_s0,qa_s1));
    qa_i+=1;
  );
  qa_worst=max(qa_worst,qa_diff);
  qa_diff<0.000001 && qa_peak>0.001 && qa_peak<10 ? qa_pass+=1 : (
    sprintf(#err," {name} %.8f",qa_diff); strcat(#errors,#err);
  );
);
'''
src+='''
qa_frame==TOTAL+1 ? (
  qa_ir=pf_ir_pool(); pf_ir_length=96000; pf_ir_version+=1;
  memset(qa_ir,0,192000); qa_ir[511]=0.25; qa_ir[95999]=-0.5;
  qa_ir[96000+512]=-0.75; qa_ir[191999]=0.125; ir_file.channels=2;
  pf_ir_compile(pf_ir_kernel(0),qa_ir,96000);
  pf_ir_compile(pf_ir_kernel(1),qa_ir+96000,96000);
  pf_box_patch(p,4); pf_lane_add(p,p+296,47); p[10]=p[16]=1; p[13]=2/3;
  pf_box_reset(p,rs); pf_box_plan(p,rs,sources);
  memset(0,0,512); 0[8]=23;
  qa_i=qa_file_error=0;
  loop(97000,
    qa_l=qa_i==511; qa_r=qa_i==512;
    qa_unit.pf_impulse(0,qa_l,qa_r,1,0,100);
    qa_box.pf_box_audio(p,rs,sources,ring_size,1,qa_l,qa_r);
    qa_file_error=max(qa_file_error,pf_peak(qa_unit.left-qa_box.left,qa_unit.right-qa_box.right));
    qa_i==96510 ? qa_file_error=max(qa_file_error,abs(qa_box.left+0.5));
    qa_i==96511 ? qa_file_error=max(qa_file_error,abs(qa_box.right-0.125));
    qa_i+=1;
  );
  qa_file_ok=qa_file_error<0.000001;
);
qa_frame==TOTAL+2 ? (
  qa_visible=pf_box_hidden(38,4,0) && pf_box_hidden(38,5,0) &&
    !pf_box_hidden(38,4,1) && pf_box_hidden(38,5,1) && !pf_box_hidden(38,5,2);
  qa_mode=-1;
  loop(4,
    memset(0,0,64); qa_i=0;
    qa_start=time_precise();
    loop(48000,
      qa_x=sin(qa_i*0.035);
      qa_mode<0 ? qa_op.pf_pitch_shift(0,qa_x,-qa_x,4,70,100) :
        qa_op.pf_harmony(0,qa_x,-qa_x,4,7,100,70,12,-12,qa_mode);
      qa_bad+=!(abs(qa_op.left)<=1.00001 && abs(qa_op.left+qa_op.right)<0.00001);
      qa_i+=1;
    );
    400000[qa_mode+1]=(time_precise()-qa_start)*1000;
    qa_mode+=1;
  );
  memset(0,0,64); qa_i=0;
  loop(4800,
    qa_op.pf_harmony(0,0.5,-0.25,0,0,100,70,0,0,qa_i<800 ? 0 : qa_i<1600 ? 1 : qa_i<3200 ? 2 : 0);
    qa_bad+=abs(qa_op.left-0.5)>0.000001 || abs(qa_op.right+0.25)>0.000001;
    qa_i+=1;
  );
  qa_bad+=0[6]>0 || 0[7]>0;
);
gfx_set(1,0.94,0.86); gfx_x=20; gfx_y=240;
gfx_printf("Opera: hidden %d/1, errors %d, 1-4 voices %.2f / %.2f / %.2f / %.2f ms",qa_visible,qa_bad,400000[0],400000[1],400000[2],400000[3]);
gfx_x=20; gfx_y=200; gfx_printf("Stereo file %d/1   Error %.9f",qa_file_ok,qa_file_error); gfx_x=20; gfx_y=20;
gfx_printf("Standalone / rack   %d of TOTAL   |   %d Hz",qa_pass,srate);
gfx_x=20; gfx_y=60; gfx_printf("Max absolute error  %.10f",qa_worst);
gfx_x=20; gfx_y=100; gfx_drawstr(#errors);
gfx_x=20; gfx_y=160; gfx_printf("Frames %d    Smoothing step %d/1",qa_frame,qa_step);
'''.replace('TOTAL',str(len(names)))
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='ParityQA',delete=False) as f:
    f.write('''<REAPER_PROJECT 0.1 "7.35" 0
  TEMPO 120 4 4
  <TRACK
    MAINSEND 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/parity-check.jsfx" ""
        -
      >
    >
  >
>
''')
    print(f.name)
