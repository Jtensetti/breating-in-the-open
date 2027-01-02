"""Refresh distance-only evidence in a current branch inventory.

For partial working copies, the full quality_gate.py deliberately refuses
stale close assets. This helper checks the exact same distance prerequisites
for the selected IDs, then preserves every unrelated entry from the supplied
current-HEAD quality-status.json. It never writes or accepts a new close rig.

Example (download the inventory at the current branch commit first):
  python3 production/update_distance_inventory.py --inventory /tmp/current.json \
      --output /tmp/distance-updated.json 111 112 113 121
At publication confirm the inventory's source blob and every modified ID's
close blob still match branch HEAD. Retry from a newer inventory if necessary.
"""
import argparse,json
from pathlib import Path
from quality_gate import ROOT,HERE,BUDGETS,read,sha,inspect

def update(inventory, ids):
    assert inventory['schema']==1 and len(inventory['models'])==213
    for code in ids:
        model=inventory['models'][code]
        close=inspect(ROOT/'rigged'/f'{code}.glb')
        assert close['sha256']==model['close']['sha256'], (code,'stale close GLB')
        record=read(HERE/'rigs'/f'{code}.json')
        assert record['sha256'][f'rigged/{code}.glb']==close['sha256'], (code,'stale rig report')
        ev=read(HERE/'lod'/f'{code}.json')
        assert ev['id']==code and ev['close_sha256']==close['sha256']
        for field in ('validation','silhouette','render'):
            path=ROOT/ev[field]
            assert path.is_file() and path.stat().st_size>0, (code,field)
        tiers={}
        for tier in ('40m','120m'):
            out=inspect(ROOT/'lod'/tier/f'{code}.glb')
            assert out['triangles']<=BUDGETS[tier],(code,tier,'budget')
            stated=ev['tiers'][tier]
            assert stated['accepted'] is True and stated['sha256']==out['sha256'] and stated['triangles']==out['triangles']
            # Maintain the same animated skeleton/clips as the near mesh.
            assert out['joints']==close['joints'] and sorted(out['clips'])==sorted(close['clips'])
            out.update(within_budget=True,accepted=True)
            tiers[tier]=out
        model['distance']=tiers
    remaining=[code for code,model in inventory['models'].items()
               if not all(model['distance'].get(tier,{}).get('accepted') is True for tier in ('40m','120m'))]
    inventory['pending']['distance_missing_or_unaccepted']=remaining
    inventory['distance_pair_count']=len(inventory['models'])-len(remaining)
    return inventory

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inventory',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('ids',nargs='+')
    opts=p.parse_args()
    result=update(read(opts.inventory),opts.ids)
    opts.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(f"Accepted distance pairs: {result['distance_pair_count']}/213")
