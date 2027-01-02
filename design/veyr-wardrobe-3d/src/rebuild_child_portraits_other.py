"""Rebake eight isolated child candidates without stale tailored input.
Invoke with the existing portrait/hero source directory followed by its
standard build.py arguments. Deliberately disable old tailored overrides for
523 and 533; this reproducibility trial is not promotion of portrait art."""
import sys
from pathlib import Path
if __name__=='__main__':
    hero=Path(sys.argv.pop(1)).resolve()
    sys.path.insert(0,str(hero))
    import build
    build.PATTERNS=tuple(x for x in build.PATTERNS if x not in ('523','533'))
    build.main()
