set -eu
python - <<'PY'
from pathlib import Path
src=Path('unirig/run.py')
s=src.read_text()
if 'torch.serialization.add_safe_globals([Box])' not in s:
    at=s.index('import torch\n')+len('import torch\n')
    src.write_text(s[:at]+'torch.serialization.add_safe_globals([Box])\n'+s[at:])
PY
