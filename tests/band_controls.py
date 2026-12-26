"""Select both FX, save after both PASS, reopen and check both RESTORED."""
from native_source import fx, probe_source
from probe_project import LocalProject, simulated_input

trial = LocalProject('BandControls')
blocks = []
for stem, w, h, button, low, high, gain in (
    ('dobos-torte',860,740,700,(210,24),(390,24),(140,255)),
    ('sweets',1330,830,1180,(1100,62),(1180,62),(1025,287)),
):
    code = probe_source((fx/(stem+'.jsfx')).read_text(),'desc:Band controls '+stem)
    events = [(button,25,0), (*low,-26), (*high,13), (*gain,39),
              (button,25,0), (button,25,0)]
    frames = []
    for x,y,dy in events:
        for offset,cap in ((0,1),(dy,1),(dy,0)):
            frames.append(f'qa_n=={len(frames)+2} ? (qa_x={x}*qa_s; qa_y={y+offset}*qa_s; qa_cap={cap};);')
    setup = f'''@gfx 590 112
qa_s=min(gfx_w/{w},gfx_h/{h});
qa_n+=1; qa_cap=0;
qa_n==1 ? (
  qa_restored=patch[7];
  !qa_restored ? (patch[1]=5; patch[340]=0.7;);
);
!qa_restored ? (
'''+'\n'.join(frames)+'''
);
'''
    code = code.replace(f'@gfx {w} {h}',setup)
    code += '''
qa_n==16 && !patch[7] && patch[1]==5 && patch[340]==0.7 ? qa_normal=1;
qa_ok=(qa_restored || (qa_normal && qa_n>=19)) && patch[7] && patch[1]==5 &&
  abs(patch[340]-0.7)<0.00001 && abs(patch[2]-0.4)<0.00001 &&
  abs(patch[3]+0.2)<0.00001 && abs(patch[4]+0.6)<0.00001;
gfx_set(0,0,0); gfx_rect(0,0,gfx_w,gfx_h);
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=14; gfx_y=14;
gfx_printf("HOST   %s    Split %d    Links %d    Weight %.3f",
  qa_ok ? (qa_restored ? "RESTORED" : "PASS") : "CHECK",patch[7],patch[1],patch[340]);
gfx_x=14; gfx_y=56;
gfx_printf("Low %.3f   High %.3f   Gain %.3f   Toggle %d",patch[2],patch[3],patch[4],qa_normal);
'''.replace('HOST',stem)
    blocks.append(trial.block('band-controls-'+stem+'.jsfx',code))
panel=trial.effects/'panel.jsfx-inc'
panel.write_text(simulated_input(panel.read_text()))
trial.muted('Controls',blocks)
