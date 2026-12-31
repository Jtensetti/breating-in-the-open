"""Rebake affected candidate portraits; no stale tailored-source overlay."""
from pathlib import Path
import sys
if __name__=='__main__':
    hero=Path(sys.argv.pop(1)).resolve();manifest=Path(sys.argv.pop(1));sys.path.insert(0,str(hero))
    import json,build
    ids=tuple(json.loads(manifest.read_text())['models'])
    build.PATTERNS=tuple(x for x in build.PATTERNS if x not in ids)
    sys.argv.extend(ids);build.main()
