"""Open Source.RPP. Save As Bundle.RPP in the empty Bundle folder with
Copy all media enabled, no conversion or move. Close and run --check PATH
on the saved copy. Rename Original to Offline and move Bundle, then reopen
the copy. Compare both Slice panels with the item. Do not save over Source.
"""
import base64
from pathlib import Path
import re
import struct
import sys
import tempfile
import wave

names = ('Shared.wav', 'SliceOnly.wav')
if '--check' in sys.argv:
    copy = Path(sys.argv[-1]).resolve()
    root = copy.parent.parent
    assert root.name.startswith('PFCollect-') and copy.parent.name == 'Bundle'
    text = copy.read_text()
    item = re.search(r'^\s*FILE (?:"([^"]+)"|(\S+))', text, re.M)
    item = item[1] or item[2]
    paths = []
    for block in re.findall(r'<JS_SER\s+([^>]+)>', text):
        data = base64.b64decode(block)
        mode, size = struct.unpack_from('<fI', data)
        assert mode == -1
        paths.append(data[8:8+size].decode())
    assert len(paths) == 2
    target = (copy.parent/item).resolve()
    assert copy.parent in target.parents
    assert target.read_bytes() == (root/'Original'/names[0]).read_bytes()
    print('Item:', item)
    for name, link in zip(names, paths):
        copies = list(copy.parent.rglob(name))
        print(name, 'copies:', len(copies), 'Slice:', link)
        assert len(copies) == int(name == names[0])
        assert Path(link).resolve() == root/'Original'/name
    sys.exit()

root = Path(tempfile.mkdtemp(prefix='PFCollect-'))
(root/'Original').mkdir()
(root/'Bundle').mkdir()
blocks = []
for i, name in enumerate(names):
    path = root/'Original'/name
    with wave.open(str(path), 'wb') as wav:
        wav.setparams((1,2,48000,0,'NONE',''))
        wav.writeframes(struct.pack('<hh',1024+i,-1024)*24000)
    link = str(path).encode()
    state = base64.b64encode(struct.pack('<fI',-1,len(link))+link+b'\0').decode()
    blocks.append(f'''      BYPASS 0 0 0
      <JS "petit-fours/truffle.jsfx" ""
        -
      >
      <JS_SER
        {state}
      >
      WAK 0 0
''')
project = root/'Source.RPP'
project.write_text(f'''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    NAME "Silent / Shared and SliceOnly"
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
{''.join(blocks)}    >
    <ITEM
      POSITION 0
      LENGTH 1
      LOOP 0
      <SOURCE WAVE
        FILE "Original/Shared.wav"
      >
    >
  >
>
''')
print(project)
