"""Run after the first transfer test with REAPER closed."""
from pathlib import Path
import sys
root=Path(sys.argv[1]).resolve()
assert root.parent==Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'PF-LAB-ONLY').exists() and (root/'transfer-phase').read_text()=='done'
assert (root/'transfer/run/copy.RPP').exists()
(root/'UserPlugins/reaper_pftransfer.dylib').rename(root/'transfer/disabled.dylib')
for i in (1,2):
    (root/'Data'/f'pftransfer-{i}.wav').unlink(missing_ok=True)
(root/'transfer-phase').write_text('bare')
