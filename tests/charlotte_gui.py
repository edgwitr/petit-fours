"""Build a temporary REAPER fixture. Replay logical input at the JSFX
boundary only, then monitor real mouse input and display what JSFX receives.
Menu results are simulated throughout. No system mouse events. Run with --clean after closing the test project.
"""
from pathlib import Path
import native_source
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
glaze='--glaze' in sys.argv
fixture = fx / ('charlotte-glaze-check.jsfx' if glaze else 'charlotte-gui-check.jsfx')
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Charlotte GUI check\n'):
        fixture.unlink()
    sys.exit()

frames = []
def click(x,y,test='',menu=0,button=1,dy=0):
    frames.append((x,y,button,menu,''))
    if dy:
        frames.append((x,y+dy,button,0,''))
    frames.append((x,y+dy,0,0,test))

click(85,170,'lane[gen_sel]==4')
click(164,575,'ui_page==1')
click(261,575,'ui_page==2')
click(357,575,'ui_page==3')
click(234,658,'rates[1]==1 && ui_selected==17')
click(209,681,'rates[1]==2',dy=-40)
click(273,681,'synced[1]==1')
click(234,659,'shapes[3]==4',menu=5)
click(448,575,'ui_arm')
click(480,160,'grid[170]==25 && !ui_arm && slider13==2400')
click(63,734,'grid[170]==45',dy=-20)
click(63,778,'via[90]==19',menu=17) # C, D, E
click(276,606,'rates[1]==2 && grid[170]==45',menu=2)
click(276,606,'!rates[1] && !synced[1] && !shapes[3] && !grid[170] && !via[90]',menu=1)
click(234,658,'rates[1]==1 && !grid[170]')
click(209,681,'rates[1]==4',dy=-80)
click(209,681)
click(209,681,'rates[1]==1')
click(448,575,'ui_arm')
click(610,160,'grid[171]==25')
click(149,734)
click(149,734,'!grid[171]')
click(420,606,'!rates[2] && !grid[160] && !via[80] && grid[216]==45 && grid[217]==-45',menu=1)
click(234,630,'ui_selected==17')
click(448,575,'ui_arm')
click(610,160,'grid[171]==25 && rates[1]==1')
click(149,778,'via[91]==13',menu=6)
click(273,681,'synced[1]==1')
click(209,681,'rates[1]==2',dy=-40)
click(234,659,'shapes[3]==1',menu=2)

click(378,682,'rates[2]==-1 && ui_selected==18 && rack_params[8]==100')
click(330,681,'rack_params[8]==200',dy=-25)
click(362,681,'rack_params[9]==700',dy=-25)
click(394,681,'rack_params[10]==40',dy=20)
click(426,681,'rack_params[11]==900',dy=-25)
click(330,681)
click(330,681,'rack_params[8]==100')
click(426,681)
click(426,681,'rack_params[11]==450')
click(448,575,'ui_arm')
click(480,160,'grid[180]==25 && slider13==2400')
click(234,630,'ui_selected==17')
click(149,778,'via[91]==19',menu=17)
click(420,606,'!rates[2] && !grid[171] && !via[91] && !rack_params[8]',menu=1)
click(378,682,'rates[2]==-1 && !grid[180]')
click(448,575,'ui_arm')
click(480,160,'grid[180]==25')
click(330,681,'rack_params[8]==400',dy=-50)

# Keep C/D/E, fill F and G, replace H, then exercise a processor chain.
click(522,630,'mods[204]==2 && mods[207]==8',menu=2)
click(610,330,'mods[207]==16',menu=16)
click(472,408,'mods[208]==0.5')
click(472,408,'mods[208]==0',button=1)
click(734,330,'mods[209]==0')
click(472,364,'mods[208]==1')
click(666,630,'mods[272]==3',menu=3)
click(734,330,'mods[292]==0')
click(463,469,'mods[276]==-0.5')
click(852,606,'!rates[5]',menu=1)
click(810,630,'mods[340]==1 && mods[341]==0',menu=1)
click(810,658,'mods[341]==21',menu=19)
click(708,606,'mods[341]==-1 && !rates[4]',menu=1)
click(666,630,'mods[272]==4',menu=4)
click(666,632,'mods[273]==20',menu=18)
click(666,657,'mods[275]==5',menu=6)
click(666,682,'mods[274]==19',menu=17)
click(810,658,'mods[341]==21',menu=19)
click(448,575,'ui_arm')
click(480,160,'grid[210]==25')
click(90,606,'rates[0]==1',menu=2)
click(132,606,'!rates[0]',menu=1)
click(90,630,'mods[0]==3',menu=3)
click(473,399,'mods[5]==0.5')

click(852,606,'!rates[5]',menu=1)
click(1070,25,'patch[8]==45 && patch[20]==43 && patch[32]==44 && patch[44]==47 && patch[53]==4',menu=11)
click(1070,25,'patch[8]==34 && patch[20]==35 && patch[32]==41 && patch[44]==39 && patch[50]==4',menu=10)
click(1070,25,'patch[8]==29 && patch[20]==26 && patch[32]==28 && patch[44]==31',menu=9)
click(1070,25,'patch[8]==1 && patch[20]==2',menu=1)
click(1185,63,'patch[1]==2')
click(1245,99,'patch[302]==3 && patch[32]==6',menu=6)
click(261,575,'ui_page==2')
click(828,642,'slider48>40',dy=-80)
click(357,575,'ui_page==3')
click(1265,518,'slider49<80',dy=58)
click(1070,25,'!patch[8] && !patch[302] && slider48>40',menu=4)

click(450,25,menu=1)
click(560,423,'rates[0]==1 && ui_page==3 && ui_selected==16')
click(730,423,'rates[1]==-1 && ui_selected==17 && rack_params[4]==100')
click(450,25,'rates[0]==0.21 && rates[1]==-1 && grid[170]==58 && grid[166]==44',menu=2)
click(164,575,'!strcmp(#ui_patch_name,"Pad - Peppermint")')
click(450,25,'!rates[0] && !rates[1] && !grid[170]',menu=1)
# Use the same macro on A, B and Flour. Only the removed row loses it.
click(130,181,'lane[0]==1')
click(380,233,'grid[82]==25',menu=2)
click(487,233,'grid[84]==25',menu=2)
click(594,233,'grid[86]==25',menu=2)
click(238,72,'lane[1]==2',menu=1)
click(380,233,'grid[83]==25',menu=2)
click(487,233,'grid[85]==25',menu=2)
click(594,233,'grid[87]==25',menu=2)
click(238,72,'lane[2]==3',menu=2)
click(410,233,'grid[88]==25',menu=2)
click(210,170,'lane[1]==3 && lane[2]==2 && grid[88]==25')
click(261,575,'ui_page==2')
click(747,574,'targets_macro==1 && target_count==7')
click(450,294,'gen_sel==2 && !targets_macro')
click(747,574,'target_count==7')
click(450,495,'gen_sel==1 && !targets_macro')
click(287,103,'!grid[82] && !grid[84] && !grid[86] && grid[83] && grid[85] && grid[87] && grid[88]')
click(287,103,'!grid[88] && grid[83] && lane[0]==2')
click(287,103,'!grid[83] && !grid[85] && !grid[87]')
click(238,72,'lane[0]==3 && !named_collect(8)',menu=2)
click(450,25,menu=1)
# GEN audio links follow row IDs across moves, fan out and reject feedback.
click(130,181,'lane[0]==1')
click(815,272,'osc_links[3]')
click(357,575,'ui_page==3')
click(238,72,'lane[1]==2 && !rates[0]',menu=1)
click(550,272,'osc_links[4]==1 && osc_links[5]==1 && osc_links[6]==100',menu=2)
click(729,272,'osc_links[6]==75',dy=25)
click(210,136,'lane[0]==2 && osc_links[4]==1 && !pf_osc_accept(lane,osc_links,1,2)')
click(144,72,'lane[2]==6 && groups[6]==1',menu=1)
click(550,272,'osc_links[20]==1 && osc_links[21]==2',menu=7)
click(550,272,'osc_links[21]==3',menu=8)
click(550,272,'osc_links[21]==4',menu=9)
click(287,136,'!osc_links[3] && !osc_links[4] && !osc_links[20]')
click(238,72,'!pf_osc_used(osc_links)',menu=1)
click(450,25,menu=1)
# Named Sift and a second Sift share gestures but keep independent routes.
click(130,181,'lane[0]==1 && !lane[1] && slider1==3')
click(238,72,'lane[1]==4',menu=3)
click(480,233,'grid[80]==25 && named_collect(0)==1',menu=2)
click(505,233,'grid[80]>25 && slider13==2400',dy=-12)
click(520,233,'named_editor==1')
click(500,374,'layer_warning==2 && named_collect(0)==1',menu=2)
click(500,374,'grid[90]==25 && named_collect(0)==2',menu=3)
click(885,375,'!grid[90] && grid[80]>25')
click(855,262,'!named_editor')
click(61,575,'!ui_page')
click(80,640,'slider28==1 && !slider29',menu=2)
click(480,233,'named_editor && named_collect(0)==2')
click(740,377,'slider30<0 && grid[80]>25',dy=24)
click(855,262,'!named_editor')
click(238,72,'lane[2]==6',menu=3)
click(480,233,'lane[214]==1',menu=2)
click(505,233,'lane[215]<0 && grid[80]>25',dy=36)
click(210,171,'lane[1]==6 && lane[2]==4 && lane[215]<0 && grid[80]>25')
click(261,575,'ui_page==2')
click(747,574,'targets_macro==1 && target_count==2')
click(450,250,'gen_sel==2 && !targets_macro')
click(747,574,'targets_macro==1 && target_count==2')
click(450,294,'gen_sel==1 && !targets_macro')
click(286,170,'!lane[2] && !grid[80] && !slider28 && !slider30 && lane[215]<0')
click(238,72,'lane[2]==4 && !named_collect(0) && lane[215]<0',menu=3)
click(450,25,menu=1)
click(130,181,'lane[0]==1 && !lane[1] && slider1==3')
click(238,72,'lane[1]==4',menu=3)
click(610,160,'slider14>18',dy=-25)
click(610,160)
click(610,160,'slider14==18')
click(238,72,'lane[2]==2 && slider9==50 && !slider10',menu=1)
click(210,170,'lane[1]==2 && lane[2]==4')
click(245,135,'lane[1]==4 && lane[2]==2')
click(238,72,'lane[3]==6',menu=1)
click(518,70,'lane[57]==1',menu=2)
click(380,160,'lane[58]>0',dy=-30)
click(380,160)
click(380,160,'!lane[58]')
click(487,160,'lane[59]<50',dy=30)
click(487,160)
click(487,160,'lane[59]==50')
click(238,72,'lane[4]==3 && slider27==20 && lane[34]==3800',menu=2)
click(289,236,'!lane[4] && lane[3]==6')
click(450,25,menu=2)
click(80,169,'lane[0]==1 && lane[1]==2 && lane[2]==4 && grid[80]==56')
click(450,25,menu=1)
click(80,220,'!lane[0]')
click(130,181,'lane[0]==1')
click(238,72,'lane[1]==4',menu=3)
click(718,70,'slider15==2')
click(740,160,'lane[44]<80',dy=55)
click(740,233,'pf_stack_links(lane,4)[4]==7 && !grid[140]',menu=8)
click(238,72,'lane[2]==6 && lane[56]==4',menu=4)
click(460,160,'lane[57]>1000',dy=-20)
click(460,160)
click(460,160,'lane[57]==1000')
click(610,160,'lane[58]<0',dy=25)
click(610,160)
click(610,160,'!lane[58]')
click(760,160,'lane[59]>1',dy=-30)
click(760,160)
click(760,160,'lane[59]==1')
click(812,70,'lane[60]==3')
click(610,160,'!lane[58]',dy=-25)
click(610,233,'!lane[216] && !lane[217]',menu=3)
click(488,70,'!lane[60]')
click(610,233,'lane[216]==2',menu=3)
click(812,70,'lane[60]==3 && lane[216]==2')
click(580,233,'lane[216]==2',menu=1)
click(488,70,'!lane[60] && lane[216]==2')
click(580,233,'!lane[216] && !lane[217]',menu=1)
click(238,72,'lane[3]==7 && lane[64]==3',menu=3)
click(261,575,'ui_page==2')
click(504,642,'ui_selected==12')
click(448,575,'ui_arm')
click(480,160,'!ui_arm && lane[224]==5 && lane[225]==0.25 && lane[65]==2400')
click(448,575,'ui_arm')
click(480,160,'!ui_arm && !lane[224] && !lane[225]')
click(448,575,'ui_arm')
click(480,160,'!ui_arm && lane[224]==5 && lane[225]==0.25')
click(505,233,'lane[225]<0',dy=36)
click(211,201,'lane[2]==7 && lane[224]==5 && lane[225]<0')
click(85,104,'!gen_sel')
click(747,574,'targets_macro==5 && target_count==1 && !strcmp(pf_stack_field_name(3,0),"Cutoff")')
click(450,250,'!targets_macro && gen_sel==2 && lane[225]<0')
click(610,233,'lane[226]==8',menu=9)
click(580,233,'!lane[226] && !lane[227]',menu=1)
click(286,170,'!lane[224] && !lane[225] && lane[2]==6')
click(238,72,'lane[3]==7 && !lane[224]',menu=3)
click(480,233,'lane[224]==5',menu=6)
click(238,72,'lane[4]==8 && lane[72]==5 && lane[73]==25 && !lane[74] && lane[75]==50',menu=5)
click(650,70,'wave_dialog==lane+77')
click(562,270,'editing && wave[0]==1 && lane[77]==6')
click(380,78,'wave[0]==2 && lane[73]==100')
click(590,78,'!editing')
click(86,270,'!wave_dialog && drawing+68<=10485760')
click(560,70,'!lane[77]',menu=1)
click(560,70,'lane[77]==6',menu=7)
click(408,160)
click(408,160,'lane[73]==25')
click(550,70,'lane[77]==3',menu=4)
click(770,70,'table_zoom==8')
click(408,160,'lane[73]==25',dy=-25)
click(408,187,'!lane[234]',menu=6)
click(770,70,'!table_zoom')
click(408,160,'lane[73]>25',dy=-35)
click(408,160)
click(408,160,'lane[73]==25')
click(532,160,'lane[74]>0',dy=-35)
click(532,160)
click(532,160,'!lane[74]')
click(656,160,'lane[75]<50',dy=35)
click(656,160)
click(656,160,'lane[75]==50')
click(408,187,'lane[234]==5 && lane[235]==0.25',menu=6)
click(532,187,'lane[236]==2',menu=3)
click(656,187,'lane[238]==8',menu=9)
click(210,236,'lane[3]==8 && lane[234]==5 && lane[224]==5')
click(289,202,'lane[3]==7 && !lane[234] && lane[224]==5')
click(238,72,'lane[4]==3 && lane[35]==1',menu=2)
click(526,70,'!lane[35]')
click(545,160,'lane[34]>3800',dy=-25)
click(545,160)
click(545,160,'lane[34]==3800')
click(545,233,'pf_stack_links(lane,3)[2]==6',menu=7)
click(625,70,'lane[35]==1 && pf_stack_links(lane,3)[2]==6')
click(526,70,'!lane[35] && pf_stack_links(lane,3)[2]==6')
click(238,72,'lane[5]==8 && lane[75]==2',menu=2)
click(545,233,'lane[236]==5',menu=6)
click(625,70,'lane[75]==1')
click(545,160,'lane[74]==3800',dy=-25)
click(515,233,'lane[236]==5',menu=1)
click(722,70,'lane[75]==2 && lane[236]==5')
click(48,277,'!gen_sel')
click(263,277,'gen_sel==5')
click(263,277,'gen_sel==5')
click(211,104,'gen_sel==4 && lane[4]==8 && lane[236]==5')
click(248,234,'gen_sel==5 && lane[5]==8 && lane[236]==5')
click(289,104,'!lane[5] && !lane[236] && gen_sel==4')
click(289,234,'!lane[4]')
click(238,72,'lane[4]==8 && lane[72]==6 && lane[73]==12 && lane[74]==20 && lane[75]==45 && lane[76]==12000',menu=6)
click(408,233,'lane[234]==2',menu=3)
click(780,160,'lane[76]<12000',dy=25)
click(780,160)
click(780,160,'lane[76]==12000')
click(408,160,'lane[73]>12',dy=-20)
click(408,160)
click(408,160,'lane[73]==12')
click(289,234,'!lane[4] && !lane[234]')

click(1030,99,'patch[8]==1',menu=1)
click(1201,335,'patch[344]==2',menu=3)
click(1030,99,'patch[20]==7',menu=7)
click(1201,335,'patch[354]==2',menu=3)
click(1070,25,'patch[11]==10 && patch[14]==11 && patch[653]==9 && patch[654]==1',menu=12)
click(1240,639,'box_edit==2')
click(708,668,'ui_arm && ui_selected==10')
click(946,427,'!ui_arm && !patch[11]')
click(708,668,'ui_arm')
click(946,427,'!ui_arm && patch[11]==10')
click(243,671,'patch[654]==5',menu=6)
click(243,671,'patch[654]==1',menu=2)
click(373,606,'!box_edit')

# Link one shared Ratio to Cinnamon, the matrix and Sift. Deleting
# its stable slot must unlink all three before the slot can be reused.
click(238,72,'lane[4]==8 && lane[72]==5',menu=5)
click(708,668,'ui_arm && ui_selected==10')
click(408,131,'lane[234]==10 && patch[11]==10 && !ui_arm')
click(61,575,'ui_page==0')
click(80,640,'slider28==7',menu=8)
click(1240,616,'ui_page==4 && ui_selected==9')
click(373,606,'!box_edit')
click(403,669,'!lane[234] && !lane[235] && !slider28 && !patch[11] && lane[224]==5',menu=1)
click(408,187,'lane[234]==11',menu=11)
click(1070,25,'!lane[234] && lane[224]==5 && patch[11]==10',menu=12)
click(408,187,'lane[234]==10 && lane[235]==0.25',menu=11)
click(61,575,'ui_page==0')
click(80,640,'slider28==7',menu=8)
click(380,640,'slider30>0',dy=-30)
click(261,575,'ui_page==2')
click(72,642,'slider41>40',dy=-90)
click(61,575,'ui_page==0')
click(1010,62,'fx_pair==2')
click(934,62,'!fx_pair && selected==1')
click(550,70,'lane[77]==5',menu=6)
click(770,70,'table_zoom==8')

# Optional endpoint for --check-shared. Match the Assort fixture's
# second Cutoff route before the later tests replace the entire rack.
if '--shared' in sys.argv:
    click(1026,427,'layer_pair==patch+11 && !layer_synth')
    click(500,374,'layer_extra[0]==2',menu=3)
    click(856,263,'!layer_pair')
    shared_end=len(frames)

# Four pages at capacity, with just one generator on the last page.
for i in range(5,16):
    click(238,72,f'gen_sel=={i}',menu=1)
for i in (10,5,0,0):
    click(48,277,f'gen_sel=={i}')
for i in (5,10,15,15):
    click(263,277,f'gen_sel=={i}')
click(289,104,'gen_sel==14 && pf_stack_count(lane)==15')

# Macro 3 reaches lane C even when the A/B pair is on screen.
click(1070,25,'patch[41]==3',menu=5)
click(261,575,'ui_page==2')
click(288,642,'ui_selected==10')
click(747,574,'targets_macro==3 && target_count==1')
click(450,250,'!targets_macro && fx_pair==2 && selected==3')
click(934,62,'!fx_pair')
click(63,746,'grid[100]>0',dy=-30)
click(747,574,'targets_macro==3 && target_count==2')
click(450,250,'!targets_macro && ui_page==2 && ui_selected==10')
click(747,574,'target_count==2')
click(450,294,'!targets_macro && fx_pair==2 && selected==3')
click(747,574,'target_count==2')
click(450,250,'!targets_macro')
click(249,70,'pf_stack_row(lane,lane[gen_sel])[0]==7',menu=7)
click(824,68,'pf_stack_row(lane,lane[gen_sel])[4]==4')
click(816,187,'pf_stack_links(lane,lane[gen_sel])[8]==5',menu=6)
click(708,187,'pf_stack_links(lane,lane[gen_sel])[6]==2',menu=3)
click(560,68,'pf_stack_row(lane,lane[gen_sel])[4]==1')
# Compact geometry, drag travel, reset and separation from the link row.
click(816,131,'abs(pf_stack_row(lane,lane[gen_sel])[6]-50)<0.01',dy=-75)
click(816,131)
click(816,131,'!pf_stack_row(lane,lane[gen_sel])[6]')
click(816,223,'!pf_stack_row(lane,lane[gen_sel])[6] && pf_stack_links(lane,lane[gen_sel])[8]==5',dy=-40)
click(55,503)
click(55,503,'slider17==10')
click(55,503,'slider17>10',dy=-40)
click(55,503)
click(55,503,'slider17==10')
click(730,423,'rates[0]==-1 && ui_selected==16')
click(106,681,'rack_params[2]==40',dy=20)
click(448,575,'ui_arm')
click(816,131,'!ui_arm && pf_stack_links(lane,lane[gen_sel])[8]==5 && pf_stack_more(lane,pf_stack_links(lane,lane[gen_sel])+8)[0]==23')
# Build two independent outputs, insert back into A and move the filter.
click(450,25,'!rates[0] && !rack_params[2]',menu=1)
click(240,72,'lane[0]==6 && !groups[6]',menu=7)
click(144,72,'lane[1]==7 && groups[7]==1',menu=5)
click(387,326,'pf_group_params(groups,1)[6]==2 && !pf_group_params(groups,0)[6]',menu=3)
click(387,326,'pf_group_params(groups,1)[6]==2',menu=0)
click(313,503,'pf_group_params(groups,1)[3]>350 && slider20==350',dy=-30)
click(397,503,'pf_group_params(groups,1)[4]<0',dy=20)
click(279,327,'pf_group_params(groups,1)[5]>0',dy=-20)
click(100,104,'!gen_sel')
click(240,72,'lane[1]==4 && lane[2]==7 && !groups[4] && gen_sel==1',menu=3)
click(40,137,'lane[2]==4 && groups[4]==1 && gen_sel==2',menu=2)
click(40,170,'lane[1]==4 && !groups[4] && gen_sel==1',menu=1)
click(100,170,'gen_sel==2')
click(40,170,'!groups[7] && pf_group_params(groups,1)[3]==350 && !pf_group_params(groups,1)[6]',menu=1)
click(40,170,'groups[7]==1 && pf_groups_valid(groups,lane)',menu=2)
click(387,326,'pf_group_params(groups,1)[6]==1 && !pf_group_params(groups,0)[6]',menu=2)
click(55,503,'pf_group_params(groups,1)[0]>10',dy=-55)
click(1100,616,'ui_page==3 && ui_selected==16')
click(90,682,'rates[0]==-1')
click(448,575,'ui_arm')
click(408,131,'lane[224]==23 && !ui_arm')
click(132,606,'!rates[0] && !lane[224] && !lane[225]',menu=1)
click(234,682,'rates[1]==-1')
click(448,575,'ui_arm')
click(408,131,'lane[224]==24')
click(1240,616,'ui_page==4 && pf_box_kind(patch,0)==1',menu=1)
click(100,780,'patch[585]==90 && box_edit==1',dy=-90)
click(350,645,'patch[586]==1')
click(330,780,'patch[586]==3 && !charlotte_bipolar(9)')
click(100,645,'patch[322]==2',menu=3)
click(720,642,'ui_arm')
click(399,392,'!ui_page && slider28==6 && slider29==9 && slider30==-25')
click(1240,616,'ui_page==4')

# Changing wave must retain the drawing, route and phase offset.
click(1100,616,'ui_page==3 && ui_selected==16')
click(90,655,'rates[0]==1')
click(565,575,'mods[1]==18',dy=-18)
click(378,655,'rates[2]==1')
click(90,605,'ui_selected==16')
click(570,370,'rack_params[0]==3 && rack_params[1]==0.5',menu=2)
click(690,370,'rack_params[2]==1')
click(690,370,'!rack_params[2]')
click(803,370,'rack_params[1]<0',dy=45)
click(378,605,'ui_selected==18')
click(570,370,'!rack_params[8]',menu=2)
click(680,575,'!mods[138] && clock_warning>0')
click(420,606,'!rates[2] && mods[1]==18 && !rack_params[0] && !rack_params[1]',menu=1)
click(1100,616,'ui_selected==16')
click(565,575,'mods[1]==90',dy=-72)
click(680,575,'mods[2]==1')
click(810,575,'mods[2]==3 && !pf_rack_bipolar(rates,mods,0)')
click(90,659,'mods[0]==3 && mods[3]==64 && mods[20]==1 && abs(mods[12]-sqrt(0.5))<0.00001',menu=6)
click(463,469,'mods[4]==-0.5')
click(90,659,'!mods[0] && shapes[2]==1',menu=2)
click(90,659,'mods[0]==3 && mods[4]==-0.5 && mods[2]==3',menu=6)
click(448,575,'ui_arm')
click(532,131,'lane[226]==23 && !ui_arm')
click(130,681,'synced[0]==1')
click(570,528,'rack_params[0]==2 && rack_params[1]==0.5',menu=2)
click(680,575,'mods[2]==3 && clock_warning>0')
click(690,528,'rack_params[2]==1')
click(690,528,'!rack_params[2]')

# Layer a per-note drawing, macro and global LFO on Env D.
click(448,575,'ui_arm')
click(408,131,'!ui_arm && lane[224]==24 && lane[494]==23')
click(408,187,'layer_pair==lane+224 && layer_synth')
click(730,376,'lane[495]<0',dy=35)
click(500,420,'lane[496]==1',menu=2)
click(500,465,'layer_warning==2 && !lane[498]',menu=2)
click(500,465,'lane[498]==9 && !layer_warning',menu=10)
click(856,263,'!layer_pair')
click(976,616,'ui_page==1 && ui_selected==3')
click(448,575,'ui_arm')
click(408,131,'layer_warning==1 && layer_pair && lane[498]==9')
click(885,375,'lane[494]==1 && lane[496]==9 && !lane[498]')
click(855,262,'!layer_pair')
click(261,575,'ui_page==2')
click(747,574,'targets_macro==1 && target_count>=1')
click(450,250,'!targets_macro && gen_sel==2')
click(408,187,'layer_pair==lane+224')

if '--shared' in sys.argv:
    frames=frames[:shared_end]

if glaze:
    # Edit both halves of Macro 1, then remove the second Position source.
    # Undo the last edit in REAPER before reloading the saved project.
    frames.clear()
    click(261,575,'ui_page==2')
    click(747,574,'target_count==2 && targets_macro==1')
    click(450,250,'gen_sel==0 && !targets_macro')
    click(816,187,'layer_pair==lane+222 && layer_extra[4]==19')
    click(730,420,'layer_extra[3]<-0.28',dy=13)
    click(855,262,'!layer_pair')
    click(747,574,'target_count==2')
    click(450,294,'selected==1 && !targets_macro')
    click(980,427,'layer_pair==patch+11 && layer_extra[0]==1')
    click(730,377,'layer_extra[1]>0.42',dy=-13)
    click(855,262,'!layer_pair')
    click(816,187,'layer_pair==lane+222')
    frames.extend([(0,0,0,0,'')]*45)
    click(885,375,'layer_extra[0]==1 && layer_extra[2]==19 && !layer_extra[4]')

src = native_source.host_sections(fx/'charlotte.jsfx').replace('desc:Petit Fours - Charlotte','desc:Charlotte GUI check')
src = src.replace('import cinnamon-panel.jsfx-inc','').replace('@init',(fx/'cinnamon-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import sample-bank-panel.jsfx-inc','').replace('@init',(fx/'sample-bank-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import assort-panel.jsfx-inc','').replace('@init',(fx/'assort-panel.jsfx-inc').read_text()+'\n',1)
src=src.replace('import pattern-panel.jsfx-inc','').replace('@init',(fx/'pattern-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import wavetable-panel.jsfx-inc','').replace('@init',(fx/'wavetable-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import link-panel.jsfx-inc','').replace('@init',(fx/'link-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import impulse-panel.jsfx-inc','').replace('@init',(fx/'impulse-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src=src.replace('gfx_showmenu(items)','qa_menu')
src = src.replace('mouse_x','qa_x').replace('mouse_y','qa_y').replace('mouse_cap','qa_cap')
start = ['qa_frame+=1; qa_x=mouse_x; qa_y=mouse_y; qa_cap=mouse_cap; qa_menu=0;',
         'mouse_cap&3 ? (qa_seen+=1; qa_lastx=mouse_x; qa_lasty=mouse_y;);',
         'qa_s=min(gfx_w/1330,gfx_h/830);']
end = []
for i,(x,y,b,m,check) in enumerate(frames,10):
    start.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y}*qa_s; qa_cap={b}; qa_menu={m};);')
    if check:
        end.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')
        print(i,check)
# Exercise the real rack functions on a separate pair of voice states.
end.append("""
qa_frame==5 ? (
  qa_n=pf_rack_env_prepare(1150000,1150010,1150040,1150080);
  1150000[0]=-1;
  1150010[0]=100; 1150010[1]=350; 1150010[2]=60; 1150010[3]=450;
  qa_n=pf_rack_env_prepare(1150000,1150010,1150040,1150080);
  loop(100,pf_rack_env_tick(qa_n,1150040,1150080,0,1,1,1150240););
  qa_first=1150240[0];
  pf_rack_env_tick(qa_n,1150040,1150080,1,1,2,1150240);
  qa_n==1 && qa_first>1150240[0] && 1150240[0]>0 ? qa_pass+=1 : strcat(#qa_fail," poly");
  pf_rack_env_tick(qa_n,1150040,1150080,0,4,1,1150240);
  1150240[0]<qa_first && 1150080[0]==4 && 1150080[3]==1 ? qa_pass+=1 : strcat(#qa_fail," off");
  pf_rack_env_tick(qa_n,1150040,1150080,0,1,3,1150240);
  1150080[0]==1 && 1150240[0]==1150080[4] ? qa_pass+=1 : strcat(#qa_fail," steal");
);
""")
end.append("""
qa_frame==6 ? (
  memset(1151000,0,800);
  1151000[0]=2; 1151000[3]=2; 1151000[4]=0.8; 1151000[5]=-0.2;
  pf_pattern(1151000,0.75)==-0.2 ? qa_pass+=1 : strcat(#qa_fail," step");
  1151000[0]=3;
  pf_pattern(1151000,0.5/64)==0.3 && pf_pattern(1151000,63.5/64)==0.4 ? qa_pass+=1 : strcat(#qa_fail," draw");
  1151000[68]=4; 1151000[69]=17; 1151000[70]=9;
  1151000[136]=4; 1151000[137]=18; 1151000[138]=9; 1151000[139]=1;
  1151000[204]=1; 1151000[205]=19;
  1151500[17]=0.6; 1151500[9]=0.5;
  qa_cnt=pf_processors(1151000,1151450,1151600);
  pf_process(qa_cnt,1151450,1151000,1151500,1151550,1151600,0,1);
  qa_cnt==3 && 1151500[19]==0.8 && 1151500[20]==0.8 ? qa_pass+=1 : strcat(#qa_fail," chain");
  1151500[9]=0;
  pf_process(qa_cnt,1151450,1151000,1151500,1151550,1151600,0,1);
  1151500[20]==0.8 ? qa_pass+=1 : strcat(#qa_fail," hold");
  1151550[3]=1;
  pf_process(qa_cnt,1151450,1151000,1151500,1151550,1151600,0,1);
  1151500[20]==0 ? qa_pass+=1 : strcat(#qa_fail," sample");
  1151720[0]=1; 1151720[1]=0.25; 1151000[68]=1;
  pf_rack_tick(1,1151720,1151740,1151750,1151760,1151000,1151770,1151785);
  qa_r=1151760[1];
  pf_rack_tick(1,1151720,1151740,1151750,1151760,1151000,1151770,1151785);
  memset(1220000,0,1000);
  qa_mod=1220000; qa_rate=1220410; qa_sync=1220420;
  qa_note=1220800; qa_states=1220600; qa_shapes=1220560; qa_o=1220570; qa_p=1220580;
  qa_rate[0]=qa_rate[1]=1; qa_sync[0]=1; qa_mod[1]=90; qa_mod[2]=3;
  qa_ctl=1220750; qa_free=1220840; qa_edge=1220880; qa_phase=1220590;
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  qa_clock.note_n==1 && qa_clock.free_n==1 && qa_free[0]==1 && qa_note[1]==2/srate && qa_free[1]==1/srate ?
    qa_pass+=1 : strcat(#qa_fail," clocks");
  qa_note[1]=0.25;
  pf_rack_note_tick(1,qa_note,qa_states,0,1,qa_mod,qa_shapes,qa_o,qa_p);
  qa_o[0]==1 && qa_p[0]==0.25 ? qa_pass+=1 : strcat(#qa_fail," offset");
  pf_rack_note_tick(1,qa_note,qa_states,0,1,qa_mod,qa_shapes,qa_o,qa_p);
  qa_first=qa_o[0];
  pf_rack_note_tick(1,qa_note,qa_states,1,2,qa_mod,qa_shapes,qa_o,qa_p);
  qa_first==0.5 && qa_o[0]==1 ? qa_pass+=1 : strcat(#qa_fail," chord");
  pf_rack_note_tick(1,qa_note,qa_states,0,1,qa_mod,qa_shapes,qa_o,qa_p);
  qa_first=qa_o[0];
  pf_rack_note_tick(1,qa_note,qa_states,0,3,qa_mod,qa_shapes,qa_o,qa_p);
  !qa_first && qa_o[0]==1 ? qa_pass+=1 : strcat(#qa_fail," restart");
  // H -> D -> C. Evaluate a later slot first and use its current sample.
  qa_rate[5]=1; qa_mod[2]=0; qa_shapes[1]=qa_shapes[5]=4;
  qa_ctl[0]=2; qa_ctl[1]=-0.5; qa_ctl[4]=6; qa_ctl[5]=0.5;
  !pf_clock_accept(qa_rate,qa_mod,qa_ctl,5,1) && !pf_clock_accept(qa_rate,qa_mod,qa_ctl,1,2) &&
    !pf_clock_accept(qa_rate,qa_mod,qa_ctl,0,4) ? qa_pass+=1 : strcat(#qa_fail," feedback");
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  qa_clock.free_n==3 && qa_free[0]==5 && qa_free[4]==1 && qa_free[8]==0 ?
    qa_pass+=1 : strcat(#qa_fail," dependency");
  qa_free[5]=0.125; qa_free[9]=0.25;
  pf_rack_tick(3,qa_free,qa_phase,qa_shapes,qa_o,qa_mod,1151770,qa_edge);
  qa_phase[1]==0.25 && qa_phase[0]==0.125 ? qa_pass+=1 : strcat(#qa_fail," rate");
  qa_ctl[20]=1; qa_ctl[21]=0.5;
  pf_clock_restore(qa_rate,qa_mod,qa_ctl);
  !qa_ctl[0] && !qa_ctl[1] && qa_ctl[4]==6 && qa_ctl[20]==1 ? qa_pass+=1 : strcat(#qa_fail," repair");
  qa_ctl[20]=7; qa_ctl[5]=1.2;
  pf_clock_restore(qa_rate,qa_mod,qa_ctl);
  !qa_ctl[20] && !qa_ctl[4] ? qa_pass+=1 : strcat(#qa_fail," malformed");
  qa_ctl[0]=2; qa_ctl[2]=1; qa_mod[1]=0; qa_shapes[0]=2;
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  pf_rack_tick(3,qa_free,qa_phase,qa_shapes,qa_o,qa_mod,1151770,qa_edge);
  qa_first=qa_o[0];
  pf_rack_tick(3,qa_free,qa_phase,qa_shapes,qa_o,qa_mod,1151770,qa_edge);
  qa_first==-1 && qa_phase[0]==4/srate ? qa_pass+=1 : strcat(#qa_fail," edge");
  qa_mod[2]=1; qa_rate[1]=-1; qa_ctl[2]=0; qa_ctl[1]=0.5;
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  qa_note[1]=0.125; qa_o[1]=1;
  pf_rack_note_tick(1,qa_note,qa_states,0,10,qa_mod,qa_shapes,qa_o,qa_p);
  qa_o[1]=0;
  pf_rack_note_tick(1,qa_note,qa_states,1,11,qa_mod,qa_shapes,qa_o,qa_p);
  qa_states[1]==0.25 && qa_states[4]==0.125 ? qa_pass+=1 : strcat(#qa_fail," voice rates");
  qa_r!=0 && qa_r==1151760[1] && !1151770[1] ? qa_pass+=1 : strcat(#qa_fail," random");
);
""")
end.append("""
qa_frame==7 ? (
  // Exercise all audio input modes directly on the shared GEN oscillator.
  qa_b=1152000; qa_b[0]=0;
  pf_generator_tick(qa_b,1,0.125,1,0.5)==1 && qa_b[0]==0.125 ?
    qa_pass+=1 : strcat(#qa_fail," PM");
  qa_b[0]=0.25;
  pf_generator_tick(qa_b,1,0.125,2,0.5)==0.5 ? qa_pass+=1 : strcat(#qa_fail," RM");
  qa_b[0]=0; pf_generator_tick(qa_b,1,0.125,3,0.5);
  qa_b[0]==0.1875 ? qa_pass+=1 : strcat(#qa_fail," FM");
  pf_generator_tick(qa_b,1,0.125,4,pf_wrap_fraction(0.9375,0.125));
  qa_b[0]==0.0625 ? qa_pass+=1 : strcat(#qa_fail," Sync");
  qa_wave=1; qa_error=0;
  loop(4,
    memset(1152000,0,1000);
    loop(512,
      qa_ref=pf_osc_tick(1152950,qa_wave,1/97);
      qa_error=max(qa_error,abs(qa_ref-pf_osc_bank(qa_b,qa_wave,1/97,1,1,0,0,0)));
    );
    qa_wave+=1;
  );
  qa_error<0.000000001 ? qa_pass+=1 : strcat(#qa_fail," oscillator parity");
);
""")
# Exercise actual stereo signal flow and stable identities outside live memory.
end.append("""
qa_frame==8 ? (
  // Verify every frame and harmonic limit, including wrap and DC.
  qa_tab=table_base; qa_ok=1;
  loop(6*5*25,
    qa_dc=qa_amp=qa_j=0;
    loop(128,
      qa_dc+=qa_tab[qa_j]; qa_amp=max(qa_amp,abs(qa_tab[qa_j])); qa_j+=1;
    );
    qa_ok &= abs(qa_dc)<0.0001 && qa_amp>0.05 && qa_amp<=1 && qa_tab[128]==qa_tab[0];
    qa_tab+=129;
  );
  qa_ok && qa_tab==table_base+pf_table_cells() ? qa_pass+=1 : strcat(#qa_fail," frames");
  memset(1200000,0,5000);
  qa_lane=1200000; qa_plan=1200950; qa_states=1201100;
  qa_ext=1204000; qa_ctrl=1204010;
  qa_ctrl[0]=400;
  !pf_stack_insert(qa_lane,1,2) && !pf_stack_insert(qa_lane,5,4) &&
    !pf_stack_add(qa_lane,0) && !pf_stack_count(qa_lane) ? qa_pass+=1 : strcat(#qa_fail," reserved");
  pf_stack_add(qa_lane,1)==1 && pf_stack_add(qa_lane,1)==2 && pf_stack_add(qa_lane,1)==6 &&
    pf_stack_add(qa_lane,4)==7 ? qa_pass+=1 : strcat(#qa_fail," named");
  qa_q=pf_stack_row(qa_lane,2); qa_q[3]=71;
  pf_stack_edit(qa_lane,1,0)==2 && !qa_q[3] && qa_q[7]==1 && pf_stack_add(qa_lane,1)==2 &&
    qa_q[7]==2 && qa_lane[3]==2 && pf_stack_valid(qa_lane) ? qa_pass+=1 : strcat(#qa_fail," recycle");
  memset(qa_lane,0,pf_stack_size());
  pf_stack_insert(qa_lane,7,1);
  qa_q=pf_stack_row(qa_lane,7); qa_q[1]=2; qa_q[3]=100; qa_q[4]=-60;
  pf_stack_insert(qa_lane,4,3);
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_gen.pf_stack_render(qa_plan,qa_n,0,1,0.01,qa_ctrl,table_base,smooth,0);
  qa_gen.left<0 && qa_gen.left>-0.1 && qa_gen.left==2*qa_gen.right ?
    qa_pass+=1 : strcat(#qa_fail," filtered");
  pf_stack_edit(qa_lane,1,-1);
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_gen.pf_stack_render(qa_plan,qa_n,1,2,0.01,qa_ctrl,table_base,smooth,0);
  qa_gen.left==-sqrt(1.6) && qa_gen.left==2*qa_gen.right ? qa_pass+=1 : strcat(#qa_fail," dry");
  qa_j=6; loop(16,pf_stack_insert(qa_lane,qa_j,1); qa_j+=1;);
  pf_stack_count(qa_lane)==16 && !pf_stack_insert(qa_lane,21,1) &&
    !pf_stack_edit(qa_lane,0,-1) && !pf_stack_edit(qa_lane,15,1) && pf_stack_valid(qa_lane) ? qa_pass+=1 : strcat(#qa_fail," capacity");
  qa_lane[1]=4;
  !pf_stack_valid(qa_lane) ? qa_pass+=1 : strcat(#qa_fail," duplicate");
  memset(qa_lane,0,184);
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_gen.pf_stack_render(qa_plan,qa_n,0,1,0.01,qa_ctrl,table_base,smooth,0);
  pf_stack_insert(qa_lane,4,3); pf_stack_insert(qa_lane,6,4);
  qa_filter=pf_stack_row(qa_lane,4); qa_eq=pf_stack_row(qa_lane,6);
  qa_filter[1]==2400 && qa_filter[2]==18 && qa_filter[3]==0 && qa_filter[4]==100 &&
    qa_eq[1]==1000 && !qa_eq[2] && qa_eq[3]==1 && !qa_eq[4] ? qa_pass+=1 : strcat(#qa_fail," init");
  qa_mod=1204700; memset(qa_mod,0,10);
  qa_mod[0]=qa_mod[1]=qa_mod[2]=qa_mod[4]=qa_mod[6]=qa_mod[8]=10;
  qa_mod[3]=qa_mod[5]=qa_mod[7]=qa_mod[9]=-10;
  charlotte_modulate(qa_mod);
  qa_mod[0]==18000 && qa_mod[1]==100 && qa_mod[2]==24 && qa_mod[3]==-24 &&
    qa_mod[4]==1 && !qa_mod[5] && qa_mod[6]==1 && qa_mod[7]==-1 &&
    qa_mod[8]==1 && !qa_mod[9] ? qa_pass+=1 : strcat(#qa_fail," limits");
  qa_mod[0]=0.25; qa_mod[1]=-0.1; qa_mod[2]=0.5; qa_mod[4]=-0.1;
  charlotte_modulate(qa_mod);
  qa_mod[0]==min(18000,slider13*2) && qa_mod[1]==max(0,slider14-10) &&
    qa_mod[2]==min(24,slider2+6) && abs(qa_mod[4]-max(0,slider3*0.01-0.1))<0.000001 ?
    qa_pass+=1 : strcat(#qa_fail," host units");
  charlotte_position(18,0.5,0,100,100,0)==0.68 &&
    charlotte_position(20,1,-24,24,12,0)==1 && charlotte_position(2400,1,30,18000,4,1)==1 ?
    qa_pass+=1 : strcat(#qa_fail," arcs");
  qa_span.low=qa_span.high=0;
  qa_span.pf_mod_span(-0.5,0); qa_span.pf_mod_span(0.2,0); qa_span.pf_mod_span(-0.25,1);
  qa_span.low==-0.75 && abs(qa_span.high-0.45)<0.000001 ? qa_pass+=1 : strcat(#qa_fail," span");
  pf_stack_insert(qa_lane,7,3);
  qa_links=pf_stack_links(qa_lane,7); qa_links[0]=5; qa_links[1]=0.25;
  qa_ext[4]=1;
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_plan[1]==pf_sift_g(2400) && qa_plan[19]==pf_sift_g(4800) &&
    qa_filter[1]==2400 && pf_stack_links_valid(qa_lane) ? qa_pass+=1 : strcat(#qa_fail," isolated");
  pf_stack_edit(qa_lane,2,-1);
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_plan[10]==pf_sift_g(4800) && qa_plan[1]==pf_sift_g(2400) ? qa_pass+=1 : strcat(#qa_fail," follow");
  qa_links[0]=29;
  !pf_stack_links_valid(qa_lane) ? qa_pass+=1 : strcat(#qa_fail," invalid");
  pf_stack_edit(qa_lane,1,0); pf_stack_insert(qa_lane,7,1);
  !qa_links[0] && !qa_links[1] ? qa_pass+=1 : strcat(#qa_fail," reuse");
  qa_links[0]=5; qa_links[1]=-1; qa_links[2]=5; qa_links[3]=1; qa_links[4]=5; qa_links[5]=-1;
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_plan[20]==0.5 && qa_plan[21]==1 && qa_plan[22]==-1 ? qa_pass+=1 : strcat(#qa_fail," osc");
  !qa_gen.left && !qa_gen.right ? qa_pass+=1 : strcat(#qa_fail," empty");
  memset(qa_lane,0,pf_stack_size()); memset(qa_states,0,<? printf("%d",21*row_cells); ?>);
  pf_stack_insert(qa_lane,6,5); pf_stack_insert(qa_lane,7,5);
  qa_links=pf_stack_links(qa_lane,6);
  qa_links[0]=qa_links[2]=qa_links[4]=5;
  qa_links[1]=0.75; qa_links[3]=1; qa_links[5]=-0.25;
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  pf_stack_valid(qa_lane) && qa_plan[1]==1 && qa_plan[2]==2 && qa_plan[3]==0.25 &&
    qa_plan[10]==0.25 ? qa_pass+=1 : strcat(#qa_fail," table links");
  qa_links[0]=10; qa_shared=1204700; qa_shared[10]=0.5;
  qa_shared[5]=1;
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_shared+1,1210000);
  qa_shared[10]=-0.25;
  pf_stack_refresh(1210000,qa_shared+1);
  pf_stack_refresh(1210000,qa_shared+1);
  qa_shared[20]=0; qa_shared[16]=0.25; qa_shared[17]=10; qa_shared[18]=0.75;
  1210000[0]==1 && qa_plan[1]==0.0625 && qa_plan[1]==pf_box_mixed(qa_shared+16,qa_shared+20,qa_shared) &&
    qa_plan[10]==0.25 ? qa_pass+=1 : strcat(#qa_fail," shared");
  qa_more=pf_stack_more(qa_lane,qa_links);
  qa_links[0]=5; qa_shared[5]=1;
  qa_more[0]=17; qa_more[1]=-0.5;
  qa_shared[17]=1;
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_shared+1,1210000);
  qa_shared[17]=0.5; pf_stack_refresh(1210000+pf_stack_watch_size(),qa_shared+1);
  qa_plan[1]==0.75 && 1210000[pf_stack_watch_size()]==1 ? qa_pass+=1 : strcat(#qa_fail," layers");
  pf_stack_unlink(qa_lane,17,17);
  qa_links[0]=17; qa_links[2]=10;
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_shared+1,1210000);
  qa_shared[17]=1; pf_stack_refresh(1210000+pf_stack_watch_size(),qa_shared+1);
  qa_first=qa_plan[1];
  qa_shared[17]=0; pf_stack_refresh(1210000+pf_stack_watch_size(),qa_shared+1);
  !1210000[0] && 1210000[pf_stack_watch_size()]==1 && qa_first==1 &&
    qa_plan[1]==0.25 && qa_plan[10]==0.25 ? qa_pass+=1 : strcat(#qa_fail," voice link");
  qa_links[2]=5;
  qa_links[0]=5; pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  pf_stack_row(qa_lane,7)[5]=4; pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_error=qa_energy=0; qa_a=1204100; qa_b=1204110;
  loop(128,
    qa_gen.pf_stack_render(qa_plan,qa_n,0,1,0.01,qa_ctrl,table_base,smooth,0);
    qa_ref=0.25*pf_table_tick(qa_a,table_base,0.02,1)+0.5*pf_table_tick(qa_b,pf_table_bank(table_base,4),0.01,0.25);
    qa_energy+=abs(qa_ref);
    qa_error+=abs(qa_gen.left-qa_ref)+abs(qa_gen.right-qa_ref);
  );
  qa_energy>1 && qa_error<0.00001 ? qa_pass+=1 : strcat(#qa_fail," table audio");
  qa_gen.pf_stack_render(qa_plan,qa_n,1,2,0.01,qa_ctrl,table_base,smooth,0);
  qa_plan[7][0]==qa_a[0] && qa_plan[16][0]==qa_b[0] &&
    qa_plan[7][<? printf("%d",voice_cells); ?>]==0.02 && qa_plan[16][<? printf("%d",voice_cells); ?>]==0.01 ? qa_pass+=1 : strcat(#qa_fail," table voices");
  memset(qa_lane,0,pf_stack_size()); memset(qa_states,0,<? printf("%d",21*row_cells); ?>);
  pf_stack_insert(qa_lane,7,1);
  qa_q=pf_stack_row(qa_lane,7); qa_q[1]=2; qa_q[3]=100; qa_q[4]=-60;
  pf_stack_insert(qa_lane,6,6);
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_fold=1204200; qa_error=0; qa_energy=0;
  loop(64,
    qa_gen.pf_stack_render(qa_plan,qa_n,0,1,0.01,qa_ctrl,table_base,smooth,0);
    qa_x0=pf_osc_tick(1204300,2,0.01)*sqrt(1.6);
    qa_fx.pf_wavefolder(qa_fold,qa_x0,qa_x0*0.5,12,0.2,12000);
    qa_error+=abs(qa_gen.left-pf_fade(qa_x0,qa_fx.left,0.45))+abs(qa_gen.right-pf_fade(qa_x0*0.5,qa_fx.right,0.45));
    qa_energy+=abs(qa_gen.left-qa_x0);
  );
  qa_error<0.00001 && qa_energy>1 ? qa_pass+=1 : strcat(#qa_fail," fold");
  qa_gen.pf_stack_render(qa_plan,qa_n,1,2,0.01,qa_ctrl,table_base,smooth,0);
  qa_old=qa_plan[16]; qa_new=qa_old+<? printf("%d",voice_cells); ?>;
  abs(qa_old[0]-qa_x0)<0.00001 && abs(qa_old[5]-qa_x0*0.5)<0.00001 &&
    abs(qa_new[0]+sqrt(1.6))<0.00001 && abs(qa_new[5]+sqrt(0.4))<0.00001 && qa_old[<? printf("%d",voice_cells-1); ?>]==1 ? qa_pass+=1 : strcat(#qa_fail," channels");
  pf_stack_edit(qa_lane,1,0); pf_stack_edit(qa_lane,0,0);
  pf_stack_insert(qa_lane,6,2);
  qa_links=pf_stack_links(qa_lane,6); qa_links[2]=5; qa_links[3]=-0.25;
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_plan[2]==pf_lowpass(1900) && qa_plan[3]==2 ? qa_pass+=1 : strcat(#qa_fail," tone");
  qa_energy=0; loop(64,
    qa_gen.pf_stack_render(qa_plan,qa_n,0,3,0.01,qa_ctrl,table_base,smooth,0);
    qa_energy+=abs(qa_gen.left);
  );
  qa_energy>0 && qa_gen.left==qa_gen.right ? qa_pass+=1 : strcat(#qa_fail," flour");
  // Named slider overrides must not leak into the free row or its saved controls.
  memset(qa_lane,0,pf_stack_size());
  pf_stack_insert(qa_lane,2,1); pf_stack_insert(qa_lane,6,1);
  pf_stack_insert(qa_lane,4,3); pf_stack_insert(qa_lane,7,3);
  qa_q=pf_stack_row(qa_lane,6); qa_q[2]=12; qa_q[4]=-100;
  pf_stack_row(qa_lane,7)[3]=2;
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_plan[1]==slider7 && qa_plan[5]==slider11 && qa_plan[6]==pf_cents(slider12) &&
    qa_plan[21]==slider15 && qa_plan[30]==2 ? qa_pass+=1 : strcat(#qa_fail," named plan");
  qa_plan[10]==3 && qa_plan[11]==2 && qa_plan[12]==0.5 && qa_plan[13]==-1 &&
    qa_plan[14]==1 && qa_plan[15]==pf_cents(9) && qa_q[2]==12 && qa_q[4]==-100 ?
    qa_pass+=1 : strcat(#qa_fail," free plan");
  qa_gen.pf_stack_render(qa_plan+9,1,0,9,0.01,qa_ctrl,table_base,smooth,0);
  qa_gen.pf_stack_render(qa_plan+9,1,0,9,0.01,qa_ctrl,table_base,smooth,0);
  qa_plan[16][0]==0.04 && abs(qa_gen.left)>0.1 && !qa_gen.right ?
    qa_pass+=1 : strcat(#qa_fail," osc pan");
  qa_gen.pf_stack_render(qa_plan+9,1,0,10,0.01,qa_ctrl,table_base,smooth,0);
  qa_plan[16][0]==0.02 ? qa_pass+=1 : strcat(#qa_fail," retrigger");
  memset(qa_lane,0,pf_stack_size());
  pf_stack_insert(qa_lane,7,1);
  qa_q=pf_stack_row(qa_lane,7); qa_q[1]=2; qa_q[3]=100; qa_q[4]=-60;
  pf_stack_insert(qa_lane,6,4);
  qa_q=pf_stack_row(qa_lane,6); qa_q[2]=9;
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_gen.pf_stack_render(qa_plan,qa_n,0,11,0.01,qa_ctrl,table_base,smooth,0);
  qa_gen.left< -sqrt(1.6) && qa_gen.left==2*qa_gen.right && qa_q[2]==9 ?
    qa_pass+=1 : strcat(#qa_fail," eq stereo");
  memset(qa_lane,0,pf_stack_size());
  pf_stack_insert(qa_lane,3,2); pf_stack_insert(qa_lane,4,3);
  qa_links=pf_stack_links(qa_lane,3); qa_links[2]=5; qa_links[3]=-0.25;
  qa_links[14]=5; qa_links[15]=-0.5; qa_ext[4]=1;
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_plan[2]==pf_lowpass(1900) && qa_plan[13]==0.5 ? qa_pass+=1 : strcat(#qa_fail," tone mix");
  pf_stack_edit(qa_lane,0,0);
  !qa_links[2] && qa_links[14]==5 ? qa_pass+=1 : strcat(#qa_fail," cleanup");
  // Two opposite-panned triangles, one per bus, on all eight voices.
  memset(qa_lane,0,5000); qa_groups=1205100; qa_runs=1205300; qa_env=1205500;
  qa_voice=1205900; memset(qa_env,0,420); pf_groups_init(qa_groups);
  pf_stack_insert(qa_lane,6,1); pf_stack_insert(qa_lane,7,1); qa_groups[7]=1;
  qa_a=pf_stack_row(qa_lane,6); qa_b=pf_stack_row(qa_lane,7);
  qa_a[1]=qa_b[1]=2; qa_a[4]=-100; qa_b[4]=100;
  qa_bout=pf_group_params(qa_groups,1); qa_bout[6]=3;
  !pf_groups_valid(qa_groups,qa_lane) ? qa_pass+=1 : strcat(#qa_fail," bad route");
  qa_bout[6]=1; qa_voice[0]=1; qa_voice[3]=7;
  pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_count=pf_groups_compile(qa_groups,qa_plan,2,qa_runs,qa_env);
  qa_i=qa_err=0;
  loop(8,
    qa_env[3*qa_i]=1;
    qa_gen.pf_groups_render(qa_runs,qa_count,qa_env,qa_i,qa_voice,1,0.01,qa_ctrl,table_base,smooth,0);
    qa_err+=abs(qa_gen.left+sqrt(0.5))+abs(qa_gen.right)+abs(qa_gen.direct_l)+(qa_gen.direct_r>=0);
    qa_i+=1;
  );
  qa_err<0.000001 ? qa_pass+=1 : strcat(#qa_fail," split");
  qa_bout[6]=2;
  pf_groups_compile(qa_groups,qa_plan,2,qa_runs,qa_env);
  qa_gen.pf_groups_render(qa_runs,qa_count,qa_env,0,qa_voice,1,0.01,qa_ctrl,table_base,smooth,0);
  qa_gen.left && !qa_gen.right && !qa_gen.direct_l && !qa_gen.direct_r ? qa_pass+=1 : strcat(#qa_fail," mod only");
  // The silent group still feeds the other group's ring input before pan.
  qa_links=1204100; qa_order=1204200;
  qa_link=pf_osc_link(qa_links,6); qa_link[0]=7; qa_link[1]=2; qa_link[2]=100;
  qa_count=pf_osc_compile(qa_links,qa_plan,2,qa_order);
  qa_voice[3]=8;
  pf_osc_render(qa_order,qa_count,0,8,0.01,qa_ctrl);
  qa_gen.pf_groups_render(qa_runs,2,qa_env,0,qa_voice,1,0.01,qa_ctrl,table_base,smooth,qa_count);
  abs(qa_gen.left-0.25*sqrt(2))<0.000001 && !qa_gen.right && !qa_gen.direct_r ?
    qa_pass+=1 : strcat(#qa_fail," silent tap");
  // Delay a direct impulse through a wrap, reset and reject stale samples.
  qa_buf=1206000; memset(qa_buf,0,802); qa_i=qa_err=0;
  loop(430,
    qa_bus.pf_align(qa_buf+2,400,qa_buf,qa_buf+1,32,qa_i==390,-(qa_i==390));
    qa_err+=abs(qa_bus.left-(qa_i==422))+abs(qa_bus.right+qa_bus.left);
    qa_i+=1;
  );
  qa_bus.pf_align(qa_buf+2,400,qa_buf,qa_buf+1,0,1,-1);
  !qa_err && qa_bus.left==1 && qa_bus.right==-1 && !qa_buf[1] ? qa_pass+=1 : strcat(#qa_fail," direct delay");
  // A stolen voice must start the new attack at zero.
  qa_v=1204200; qa_v[0]=2; qa_v[1]=0.85; qa_v[2]=5;
  pf_voice_env(qa_v,1,6,0.01,0.1,0.6,0.99)==0.01 && qa_v[2]==6 ?
    qa_pass+=1 : strcat(#qa_fail," steal");
  qa_fx=1230000; qa_st=1232000; qa_out=1238000; memset(qa_fx,0,8100);
  pf_box_mod(qa_fx,0,1); pf_box_mod(qa_fx,1,1);
  qa_v=pf_box_record(qa_fx,1); qa_v[1]=9; qa_v[2]=3;
  pf_box_mod(qa_fx,0,0); pf_box_clock(qa_fx,qa_st,qa_out);
  qa_st[1]=0.725-qa_st[5313]; pf_box_mod_tick(qa_fx,qa_st,qa_out);
  qa_v[1]==9 && qa_st[5313]==pf_lfo_sync(tempo,pf_box_cycle(0.4)) &&
    abs(qa_out[10])<0.000001 ? qa_pass+=1 : strcat(#qa_fail," Global");
  pf_box_mod(qa_fx,1,0); qa_out[10]=0.75;
  pf_box_plan(qa_fx,qa_st,qa_out); pf_box_mod_tick(qa_fx,qa_st,qa_out);
  !qa_out[10] && !qa_st[1] && !qa_st[14] ? qa_pass+=1 : strcat(#qa_fail," last mod");
  // All sixteen slots occupied, dependency order reversed, source used once.
  qa_links=1204100; qa_order=1204200;
  memset(qa_lane,0,5000); qa_i=6;
  loop(16,
    pf_stack_insert(qa_lane,qa_i,1);
    qa_q=pf_stack_row(qa_lane,qa_i); qa_q[1]=1; qa_q[3]=100;
    qa_v=pf_osc_link(qa_links,qa_i);
    qa_i<21 ? (qa_v[0]=qa_i+1; qa_v[1]=2; qa_v[2]=0;);
    qa_v[3]=qa_i!=6; qa_i+=1;
  );
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_count=pf_osc_compile(qa_links,qa_plan,qa_n,qa_order);
  qa_count==16 && qa_order[0]==pf_osc_record(qa_order,21) &&
    !pf_osc_accept(qa_lane,qa_links,21,6) ? qa_pass+=1 : strcat(#qa_fail," full chain");
  pf_osc_render(qa_order,qa_count,0,9,0.125,qa_ctrl);
  pf_osc_render(qa_order,qa_count,1,10,0.25,qa_ctrl);
  pf_osc_render(qa_order,qa_count,0,9,0.125,qa_ctrl);
  qa_gen.pf_stack_render(qa_plan,qa_n,0,9,0.125,qa_ctrl,table_base,smooth,qa_count);
  abs(qa_gen.left-sqrt(0.5))<0.00001 && qa_gen.left==qa_gen.right &&
    qa_plan[7][0]==0.25 ? qa_pass+=1 : strcat(#qa_fail," voices");
  qa_v[0]=6; qa_v[1]=1;
  pf_osc_restore(qa_lane,qa_links);
  !pf_osc_link(qa_links,6)[0] && qa_v[3] ? qa_pass+=1 : strcat(#qa_fail," cycle");

);
""")
src = src.replace('@gfx 1330 830','@gfx 1330 830\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
ui_ink();
sprintf(#qa_msg,"QA %d/%d   Fail%s   Mouse %d,%d  presses %d at %d,%d",qa_pass,TOTAL,#qa_fail,mouse_x,mouse_y,qa_seen,qa_lastx,qa_lasty);
ui_text(435,813,#qa_msg,3,1);
'''.replace('TOTAL',str(sum(block.count('qa_pass+=1') for block in end)))
with fixture.open('x') as f:
    f.write(src)
project = (root/'Examples'/('CharlotteGlaze.RPP' if glaze else 'CharlotteRack.RPP')).read_text().replace('MAINSEND 1','MAINSEND 0')
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='CharlotteGUI',delete=False) as f:
    f.write(project.replace('petit-fours/charlotte.jsfx','petit-fours/'+fixture.name))
    print(f.name)
