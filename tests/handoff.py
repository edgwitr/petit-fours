"""Build an isolated Charlotte preset and Save As check from sampler_move --mixed."""
import base64
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
from native_source import fx,host_sections
from probe_project import LocalProject

source=Path(sys.argv[1]).resolve()
assert source.name=='Samplers.RPP' and (source.parent/'mixed').exists()
assert (source.parent/'results').read_text().endswith('PASS\n')
trial=LocalProject('Handoff')
root=trial.folder
shutil.copytree(source.parent/'Media',root/'Pool')
(root/'Copy').mkdir()
scope='PF'+root.name.replace('-','')
(root/'scope').write_text(scope)
code=host_sections(fx/'charlotte.jsfx').replace('gmem=PetitFoursTheme','gmem='+scope)
code=code.split('@gfx ')[0]+'''
gmem[950]=pf_clip(1)[0];
gmem[951]=pf_ir_length;
gmem[952]=pf_ir_needed;
'''
assert 'gmem='+scope in code
# Point only this private FX at the test pool, even before the watcher starts.
code=code.replace('@init',f'''@init
strcpy(#qa_pool,"{root}/Pool");
gmem[40]=strlen(#qa_pool); qa_i=0;
loop(gmem[40],gmem[41+qa_i]=str_getchar(#qa_pool,qa_i);qa_i+=1);
''',1)
raw=base64.b64decode(re.findall(rb'<JS_SER\s+([^>]+)>',source.read_bytes())[-1])
count,tag=struct.unpack_from('<ff',raw,-8)
assert tag==7341022
cut=len(raw)-20-4*((int(count)+3)//4)
assert raw[cut+12:].startswith(b'Pantry/IR/')
body,tail=raw[:cut],raw[cut:]
path=re.search(rb'Pantry/Samples/[^\0]+?\.wav',body)[0]
start=body.index(path)-16
n,hz,ch,size=struct.unpack_from('<fffI',body,start)
assert (n,hz,ch,size)==(-48000,44100,2,len(path))
def pcm(link):
    return (root/'Pool'/link.decode().split('/',1)[1]).read_bytes()[44:]
embedded=body[:start]+struct.pack('<fff',-n,hz,ch)+pcm(path)+body[start+16+((size+3)//4)*4:]
ir=struct.pack('<fffff',7341021,48000,48000,2,0)+pcm(tail[12:12+int(count)])+struct.pack('<ff',96000,7341021)
def preset(label,state):
    header=('-12 10 450 65 350 '+'0 '*8+'100 - 0 '+'- '*48+'"'+label+'"\0').encode()
    data=base64.b64encode(header+state).decode()
    return '  <PRESET `'+label+'`\n'+''.join('    '+data[i:i+128]+'\n' for i in range(0,len(data),128))+'  >\n'
title='<REAPER_PRESET_LIBRARY "JS: Petit Fours - Charlotte (Rack Synth)"\n'
labels=['QA Embedded','QA Sample link','QA IR link','QA Linked']
states=[embedded+ir,body+ir,embedded+tail,raw]
for name,variants in [('Mixed',states),('Portable',[states[0]]*4),('Light',[raw]*4)]:
    (root/(name+'.rpl')).write_text(title+''.join(map(preset,labels,variants))+'>\n')
subprocess.run([sys.argv[2],str(Path(__file__).parent/'media_lab/bank.lua'),str(root)],check=True)
trial.muted('Handoff',[trial.block(scope+'.jsfx',code)],rate=48000)
