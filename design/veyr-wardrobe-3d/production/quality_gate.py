"""Roster quality inventory; keep close-motion acceptance distinct from release readiness.

Run from anywhere. This reads the actual source tree, checks every accepted
hash, measures GLB index counts, and requires separate LOD evidence. The
budget is from docs/ART_DIRECTION.md A-07 and MECHANICS.md. It does not infer
runtime collision or crowd performance from an animation smoke test.
"""
from pathlib import Path
from collections import Counter
import json, hashlib, struct
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BUDGETS={'close':18000,'40m':5000,'120m':900}

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def inspect(p):
    data=p.read_bytes()
    assert data[:4]==b'glTF' and struct.unpack_from('<I',data,4)[0]==2
    n,kind=struct.unpack_from('<I4s',data,12)
    assert kind==b'JSON'
    g=json.loads(data[20:20+n])
    tris=verts=surfaces=0
    for m in g['meshes']:
        for prim in m['primitives']:
            assert prim.get('mode',4)==4
            i=g['accessors'][prim['indices']]['count'] if 'indices' in prim else g['accessors'][prim['attributes']['POSITION']]['count']
            assert i%3==0
            tris+=i//3;verts+=g['accessors'][prim['attributes']['POSITION']]['count'];surfaces+=1
    return {'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'triangles':tris,'vertices':verts,'surfaces':surfaces,
            'materials':len(g.get('materials',[])),'joints':len(g.get('skins',[{'joints':[]}])[0]['joints']),
            'clips':[a['name'] for a in g.get('animations',[])]}

def main():
    status=read(HERE/'status.json');plates=read(HERE/'plates.json')
    assert len(plates)==213 and len(set(p['id'] for p in plates))==213
    wind=read(HERE/'wind.json');wind={r['id']:r for r in wind}
    calibration_path=ROOT/'response/live/calibration-roster.json'
    calibration={r['id']:r for r in read(calibration_path).get('exports',[])} if calibration_path.is_file() else {}
    models={};pending={'close_over_budget':[],'distance_missing_or_unaccepted':[],'live_collision_not_verified':[],'crowd_not_verified':[]}
    for plate in plates:
        code=plate['id'];r=read(HERE/'rigs'/f'{code}.json')
        close=inspect(ROOT/'rigged'/f'{code}.glb')
        assert close['sha256']==r['sha256'][f'rigged/{code}.glb']
        accept=status['finishing'][code]
        assert len(accept)==6
        for stage,rel in accept.items():
            a=read(HERE/rel);assert a['id']==code and a['stage']==stage and a['passed'] and a['asset_sha256']==close['sha256']
        for f,h in status['verified_bases'][code]['sha256'].items():
            # base hashes are checked by production/run.py audit (paths live in catalogue).
            assert len(h)==64
        close['within_budget']=close['triangles']<=BUDGETS['close']
        if not close['within_budget']:pending['close_over_budget'].append(code)
        tiers={}
        evfile=HERE/'lod'/f'{code}.json'
        ev=read(evfile) if evfile.is_file() else {}
        evidence_ok=all(isinstance(ev.get(k),str) and (ROOT/ev[k]).is_file() for k in ('validation','silhouette','render'))
        for tier in ('40m','120m'):
            file=ROOT/'lod'/tier/f'{code}.glb'
            if file.is_file():
                rec=inspect(file)
                rec['within_budget']=rec['triangles']<=BUDGETS[tier]
                rec['accepted']=bool(evidence_ok and rec['within_budget'] and ev.get('tiers',{}).get(tier,{}).get('accepted') is True
                    and ev['tiers'][tier].get('sha256')==rec['sha256'] and ev.get('close_sha256')==close['sha256'])
                tiers[tier]=rec
        if not all(tiers.get(tier,{}).get('accepted') for tier in ('40m','120m')):pending['distance_missing_or_unaccepted'].append(code)
        # One released chain is demonstrably not a collision-aware live garment.
        # New acceptance must be a separate per-ID dynamic test bound to the rig.
        livefile=HERE/'live'/f'{code}.json'
        live=read(livefile) if livefile.is_file() else {}
        live_ok=live.get('close_sha256')==close['sha256'] and live.get('passed') is True and bool(live.get('tests')) and bool(live.get('evidence'))
        if not live_ok:pending['live_collision_not_verified'].append(code)
        # Hardware/settings/frame-time data required for the crowd gate.
        perf_file=HERE/'performance'/f'{code}.json'
        perf=read(perf_file) if perf_file.is_file() else {}
        perf_ok=perf.get('close_sha256')==close['sha256'] and perf.get('passed') is True and bool(perf.get('hardware')) and bool(perf.get('settings')) and isinstance(perf.get('p95_ms'),(int,float)) and perf['p95_ms']>0 and bool(perf.get('evidence'))
        if not perf_ok:pending['crowd_not_verified'].append(code)
        models[code]={'close':close,'distance':tiers,'one_chain_calibration':wind.get(code),
                      'additive_calibration':calibration.get(code) if calibration.get(code,{}).get('glb_sha256')==close['sha256'] else None,
                      'live_collision_verified':live_ok,'crowd_verified':perf_ok}
    out={'schema':1,'scope':'Close-motion registry and outstanding production-quality gates. No game client changes.',
         'budgets_triangles':BUDGETS,'population':{'people':dict(Counter(p['people'] for p in plates)),
         'factions':dict(Counter(p['faction'] for p in plates)),'roles':dict(Counter(p['role'] for p in plates)),
         'forest_guardians':sum(p['lineage']=='Forest guardians' for p in plates)},
         'verified_base_count':status['verified_base_count'],'verified_motion_count':status['verified_finishing_counts']['engine'],
         'calibrated_one_chain':sum(code in wind and wind[code]['clip_samples']==5 for code in models),
         'close_budget_count':213-len(pending['close_over_budget']),
         'additive_calibrated_count':sum(bool(m['additive_calibration']) for m in models.values()),
         'distance_pair_count':213-len(pending['distance_missing_or_unaccepted']),
         'live_collision_count':213-len(pending['live_collision_not_verified']),
         'crowd_verified_count':213-len(pending['crowd_not_verified']),
         'pending':pending,'models':models}
    (HERE/'quality-status.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print({k:v for k,v in out.items() if k.endswith('_count') or k=='calibrated_one_chain'})

if __name__=='__main__':main()

