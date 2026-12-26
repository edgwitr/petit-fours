"""Open the printed RPP in REAPER and verify the footer."""
from native_source import fx, probe_source
from probe_project import LocalProject, fx_block

trial = LocalProject("NougatQA")
src=probe_source((fx/'whoopie-pie.jsfx').read_text(), 'desc:Whoopie Pie QA')
src=src.replace('@gfx 530 280','''@gfx 530 280
qa_frame+=1; qa_s=min(gfx_w/530,gfx_h/280);
qa_x=165*qa_s; qa_y=186*qa_s; qa_cap=0;
qa_frame==4 || qa_frame==5 ? qa_cap=1;
qa_frame==5 ? qa_y-=40*qa_s;
qa_frame==7 ? qa_cap=2;
qa_frame==9 || qa_frame==11 ? qa_cap=1;
qa_frame==13 || qa_frame==14 ? (qa_cap=9; qa_x=265*qa_s;);
qa_frame==14 ? qa_y-=40*qa_s;
''')
src+='''
qa_frame==5 ? qa_drag=slider2;
qa_frame==5 && slider2>-10 ? qa_pass+=1;
qa_frame==7 && slider2==qa_drag ? qa_pass+=1;
qa_frame==11 && slider2==-18 ? qa_pass+=1;
qa_frame==15 && abs(slider3+13.7)<0.001 && slider2==-18 ? qa_pass+=1;
ui_ink(); sprintf(#qa,"QA %d/4  %.3f %.3f",qa_pass,qa_drag,slider3); ui_text(356,263,#qa,1,1);
'''
trial.mouse_probe("nougat-check.jsfx", src)
trial.muted("NougatQA", [fx_block("nougat-check.jsfx", "220 -18 -15 3 140 0", "")])
