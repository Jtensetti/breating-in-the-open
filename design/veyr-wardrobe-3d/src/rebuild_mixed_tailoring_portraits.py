"""Rebake from mixed-tailoring candidates. 941's old tailored override is
deliberately excluded because it refers to the previous model hash."""
from pathlib import Path
import sys
if __name__=='__main__':
    hero=Path(sys.argv.pop(1)).resolve()
    sys.path.insert(0,str(hero))
    import build
    build.PATTERNS=tuple(x for x in build.PATTERNS if x!='941')
    build.main()
