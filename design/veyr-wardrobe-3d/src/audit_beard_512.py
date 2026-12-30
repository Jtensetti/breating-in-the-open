"""Compare every named section against the lifted beard, plus the 16 atlas contact pairs."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import audit_insert_421 as exhaustive
from check_lod_512 import probe
exhaustive.SECTION='Forks of grey beard'
if __name__=='__main__':
    source,candidate,out=map(Path,sys.argv[sys.argv.index('--')+1:])
    exhaustive.audit(source,candidate,out/'all-beard-contacts.json')
    r=probe('10m',candidate)
    (out/'atlas-motion.json').write_text(json.dumps(r,indent=2)+'\n')
    print('ATLAS', {c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in r['clips'].items()},flush=True)
