"""Check shared layer controls and audio entry points."""
from pathlib import Path
import native_source,re
root=Path(__file__).resolve().parents[1]
for source,name in enumerate(('lamington','cream-horn'),1):
    code=native_source.source(Path(__file__).resolve().parents[1]/'Effects'/f'{name}.jsfx')
    defaults=re.findall(r'^slider[3-7]:([^<]+)',code,re.M)
    assert len(defaults)==5 and code.count('<? layer_controls(')==1, name
    assert f'pf_layer_sample({source},' in code and 'loop(voices' not in code
recipe=(root/'Effects/recipe.jsfx-inc').read_text().split('function layer_controls(y)')[1].split('function initial')[0]
assert re.findall(r'knob\((\d+),',recipe)==list('34567')
assert 'bank=pf_reserve(pf_table_cells())' in code
print('Layer sources and reset values OK')
