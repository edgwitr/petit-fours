"""Muted rack probes. Use --stock for the installed REAPER 3-band pair."""
import sys
from native_source import fx, probe_source
from probe_project import LocalProject, fx_block

trial = LocalProject('BandLanes')
if '--stock' in sys.argv:
    source = trial.block('band-input.jsfx', '''desc:Impulse
@sample
spl0=(i%4096)==64;
spl1=-spl0/2;
i+=1;
''')
    meter = trial.block('band-output.jsfx', '''desc:Stock sum
@sample
x=(i%4096)==64;
i+=1;
err=max(err,max(abs(spl0-x),abs(spl1+x/2)));
peak=max(peak,abs(spl0));
mid=max(mid,abs(spl2));
high=max(high,abs(spl4));
spl0=spl1=spl2=spl3=spl4=spl5=0;
@gfx 570 90
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=10; gfx_y=15;
gfx_printf("Stock %s   Error %.9f   Mid %.5f   High %.5f",
  i>4096 && err<0.000001 && peak && mid && high ? "PASS" : "CHECK",err,mid,high);
''')
    trial.muted('Stock',[source,fx_block('loser/3BandSplitter','200 3600',''),
                         fx_block('loser/3BandJoiner','0 0 0',''),meter])
    path=trial.folder/'Stock.RPP'
    path.write_text(path.read_text().replace('<TRACK','<TRACK\n    NCHAN 6').replace('SHOW 1','SHOW 4').replace('LASTSEL 0','LASTSEL 3'))
    sys.exit()

# Run one test per block through each actual render call. Use dry Creme Brulee
# stages for known 16-sample latency, two upstream and one after the sum.
blocks=[]
for stem in ('assort','charlotte'):
    code=probe_source((fx/(stem+'.jsfx')).read_text(),'desc:Band lanes '+stem)
    code=code.replace('@block','''@block
qa_case<9 ? (
  qa_case+=1; qa_i=0;
  pf_box_patch(patch,4); reset_state=1;
  patch[7]=1; patch[1]=7; patch[340]=0;
  qa_case==2 ? (
    qa_id=pf_lane_add(patch,patch+302,15);
    pf_box_field(patch,qa_id,2)[0]=0;
    qa_id=pf_lane_add(patch,patch+302,15);
    pf_box_field(patch,qa_id,2)[0]=0;
    qa_id=pf_lane_add(patch,patch+314,15);
    pf_box_field(patch,qa_id,2)[0]=0;
  );
  qa_case==3 ? (
    qa_id=pf_lane_add(patch,patch+314,6);
    pf_box_field(patch,qa_id,0)[0]=0.5;
  );
  qa_case>=4 && qa_case<=6 ? (
    patch[4]=patch[5]=patch[6]=-1;
    patch[qa_case]=0;
  );
  qa_case==7 ? (
    // Three parallel Banana Split paths, with high -> low and high -> high.
    patch[7]=0; patch[1]=3; patch[340]=1;
    qa_j=0;
    loop(5,
      qa_id=pf_lane_add(patch,pf_box_lane(patch,floor((qa_j+1)/2)),25);
      pf_box_field(patch,qa_id,0)[0]=log((qa_j==2 || qa_j==4 ? 3600 : 200)/30)/log(600);
      pf_box_field(patch,qa_id,1)[0]=qa_j==0 || qa_j==2 ? 0.5 : 0;
      pf_box_field(patch,qa_id,2)[0]=qa_j==0 || qa_j==2 ? 0 : 0.5;
      qa_j+=1;
    );
  );
  qa_case==8 ? (patch[2]=-1; patch[3]=1;);
  qa_case==9 ? (patch[2]=1; patch[3]=-1; reset_state=0;);
  !pf_box_valid(patch) ? qa_fail+=1;
);
''',1)
    feed='yl=qa_x; yr=qa_y;' if stem=='charlotte' else 'spl0=qa_x; spl1=qa_y;'
    code=code.replace('box.pf_box_render(','''qa_x=qa_i==1 ? 0.5 : 0;
qa_y=qa_i==2 ? -0.25 : 0;
qa_case>=8 ? (qa_x=sin(qa_i*0.25); qa_y=cos(qa_i*0.51););
'''+feed+'\nbox.pf_box_render(',1)
    code=code.split('@gfx')[0]+'''
spl0=spl1=0;
qa_delay=qa_case==2 ? 48 : 0;
qa_gain=qa_case==3 ? pf_gain(-18) : qa_case==7 ? 1/3 : 1;
qa_case>=4 && qa_case<=6 ? (
  // Analytic first sample of the two TPT filters.
  qa_a=tan($pi*200/srate); qa_a/=1+qa_a;
  qa_b=tan($pi*3600/srate); qa_b/=1+qa_b;
  qa_gain=qa_case==4 ? qa_a : (1-qa_a)*(qa_case==5 ? qa_b : 1-qa_b);
  qa_i==1 ? qa_err=max(qa_err,pf_peak(box.left-0.5*qa_gain,box.right));
) : (
  qa_delay ? (qa_x=qa_i==49 ? 0.5 : 0; qa_y=qa_i==50 ? -0.25 : 0;);
  qa_err=max(qa_err,pf_peak(box.left-qa_gain*qa_x,box.right-qa_gain*qa_y));
);
qa_i==1 ? (
  pdc_delay!=qa_delay ? qa_fail+=1;
  qa_case==7 ? qa_parallel=box.left*2;
);
qa_i+=1;
@gfx 590 100
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=15; gfx_y=18;
gfx_printf("HOST  %s   Case %d   Error %.10f   Plan %d",
  qa_case==9 && !qa_fail && qa_err<0.000001 ? "PASS" : "CHECK",qa_case,qa_err,qa_fail);
gfx_x=15; gfx_y=53; gfx_printf("Parallel Banana Split gain %.6f",qa_parallel);
'''.replace('HOST',stem)
    blocks.append(trial.block(stem+'-lanes.jsfx',code))
trial.muted('Bands',blocks)
