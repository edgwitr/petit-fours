"""Create one self-contained song with two persistent source slots."""
from pathlib import Path
import shutil
import sys
root=Path(sys.argv[1]).resolve()
assert root.parent==Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'PF-LAB-ONLY').exists() and (root/'transfer-phase').read_text()=='done'
assert not (root/'UserPlugins/reaper_pftransfer.dylib').exists()
work=root/'transfer'
a=(work/'bank1/song.RPP').read_text()
b=(work/'bank2/song.RPP').read_text()
part='  <TRACK\n'
head,first,reader=a.split(part)
second=b.split(part)[1]
(work/'switch.RPP').write_text(head+part+first+part+second+part+reader)
shutil.copy(Path(__file__).with_name('switch.lua'),root/'Scripts/__startup.lua')
(root/'transfer-phase').write_text('switch')
