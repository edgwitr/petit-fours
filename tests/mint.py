"""Check Palmier parameters and matrix storage."""
from pathlib import Path
import native_source,re
root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
s = native_source.source(fx / 'palmier.jsfx')
for name in re.findall(r'^import (.+)',s,re.M):
    assert (fx/name).exists()
params = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)',s,re.M)
assert [int(r[0]) for r in params]==list(range(1,44))
assert s.count('file_mem(0,pf_midi_end(),192)')==2
