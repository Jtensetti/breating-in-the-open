"""Compare Godot behaviour and prepared-model checksums with the review build."""
import json,sys
from pathlib import Path
src=Path(__file__).parent
def read(p):return json.loads(p.read_text())
def behaviour(p):
    d=read(p)
    assert d['ok']
    for a in d['assets']:
        for k in ['file','sha256']: del a[k]
        assert not a['errors'] and not a['warnings']
    return d['assets']
review=behaviour(src/'godot.json')
assert behaviour(src/'external.json')==review
if len(sys.argv)>1:
    out=Path(sys.argv[1])
    assert read(out/'geometry.json')==read(src/'geometry.json')
    assert behaviour(out/'godot.json')==review
    assert read(out/'v417.json')==read(src/'v417.json')
print('Matched',sum(len(a['clips']) for a in review),'clips and',sum(c['poses_checked'] for a in review for c in a['clips']),'sampled bone transforms.')
