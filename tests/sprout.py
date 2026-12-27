"""Check Shortcake parameter layout."""
from pathlib import Path
import native_source
import re

root = Path(__file__).resolve().parents[1]
source = native_source.source(root / 'Effects/shortcake.jsfx')
sliders = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)', source, re.M)
assert [int(row[0]) for row in sliders] == list(range(1, 15))
