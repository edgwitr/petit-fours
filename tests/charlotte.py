"""Validate v16, optionally with a saved charlotte_gui.py project."""
from pathlib import Path
import base64, re, struct, sys
import native_source

RACK = 1 + 452
LANE = RACK + 1856
ROWS = LANE + 16
LINKS = ROWS + 16*8
GROUPS = LINKS + 16*40
AUDIO = GROUPS + 17 + 16*7
END = AUDIO + 64

def read_states(text):
    for block in re.findall(r'<JS_SER\s+([^>]+)>', text):
        data = base64.b64decode(block)
        yield list(struct.unpack(f'<{len(data)//4}f', data))

def empty():
    return [16]+[0]*452+[4]+[0]*339+[1]*4+[0]*1512+[0]*784+[0]*17+[10,450,65,350,0,0,0]*16+[0]*64

def verify(v):
    assert len(v)==END and v[0]==16
    assert v[LANE:ROWS]==[1,2,3,4,5]+[0]*11
    assert v[ROWS:ROWS+40:8]==[5,8,9,1,10]
    assert v[AUDIO:AUDIO+20]==[5,3,100,1, 1,3,100,0, 0,0,0,1, 3,2,100,0, 0,0,0,1]

if __name__=='__main__':
    src=native_source.source(Path(__file__).resolve().parents[1]/'Effects/charlotte.jsfx')
    assert list(map(int,re.findall(r'^slider(\d+):',src,re.M)))==list(range(1,17))
    assert len(empty())==END==3286
    for path in sys.argv[1:]:
        verify(next(read_states(Path(path).read_text())))
    print('Charlotte v16 layout checked')
