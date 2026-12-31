"""Reconcile character IDs, authored clips, poses, serialized offsets and engine evidence."""
import argparse
from pathlib import Path
from hashlib import sha256
import json
from collections import Counter
from rig import Rig

def verify(src,target):
    read=lambda name:json.loads((target/name).read_bytes())
    build,check,gd=map(read,['build.json','check.json','godot.json'])
    ids=set(build)
    assert len(ids)==213 and sorted(ids)==sorted(p.stem for p in (target/'rigged').glob('*.glb'))
    assert ids==set(check['actors'])==set(gd['actors'])
    assert check['ok'] and not check['errors'] and not check['review']
    assert gd['ok'] and not gd['failures'] and not gd['duplicates']
    assert gd['counts']['models']==213 and gd['counts']['clips']==2130
    assert len(gd['unique_motion'])==len(check['summary'])==5
    assert set(gd['unique_motion'])==set(check['summary'])
    assert all(v==213 for v in gd['unique_motion'].values())
    assert all(row['unique']==213 for row in check['summary'].values())
    people=Counter();styles=Counter();gestures=Counter();factions=Counter()
    palm=0
    for actor,record in build.items():
        raw=(src/(actor+'.glb')).read_bytes()
        dest=(target/'rigged'/(actor+'.glb')).read_bytes()
        assert sha256(raw).hexdigest()==record['source'],actor
        assert sha256(dest).hexdigest()==record['sha256'] and len(dest)==record['bytes'],actor
        a,b=Rig(raw),Rig(dest)
        assert a.name==b.name==actor and a.joints==b.joints and a.parent==b.parent
        for group in ('images','textures','materials','skins','nodes'):
            assert a.d.get(group)==b.d.get(group),(actor,group)
        assert b.bin[:len(a.bin)]==a.bin
        assert b.d['accessors'][:len(a.d['accessors'])]==a.d['accessors']
        assert b.d['bufferViews'][:len(a.d['bufferViews'])]==a.d['bufferViews']
        for before,after in zip(a.d['meshes'],b.d['meshes'],strict=True):
            for old,new in zip(before['primitives'],after['primitives'],strict=True):
                for key in old:assert old[key]==new[key]
        for old,ac in a.actions.items():
            label=old if old.startswith('action_') else 'source-'+old.replace('-loop','')
            assert abs(a.duration[old]-b.duration[label])<1e-6
            for key in ['channels','samplers']:assert ac[key]==b.actions[label][key][:len(ac[key])]
        assert set(b.actions)==set(gd['actors'][actor]['clips']) and len(b.actions)==10
        assert record['direction']==b.roles
        p=b.roles
        people[p['people']]+=1;gestures[p['gesture']]+=1;styles[p['style']]+=1;factions[p['faction']]+=1
        palm+=bool(record['palm_tracks'])
    evidence=dict(models=len(ids),people=people,factions=factions,gaits=styles,responses=gestures,
        hand_deformation=palm,engine=gd['engine'],engine_counts=gd['counts'],
        distinct_engine_motion=gd['unique_motion'],distinct_offline_motion={k:r['unique']for k,r in check['summary'].items()},
        key_samples=sum(r['keys']for r in check['summary'].values()),
        midpoint_samples=sum(r['midpoints']for r in check['summary'].values()),
        max_floor_penetration_mm={k:r['worst_feet']['penetration_mm'][0]for k,r in check['summary'].items()if r.get('worst_feet')},
        scope='Isolated design GLBs. Geometric checks and headless playback exclude in-world contacts, crowds and LOD handover.')
    (target/'evidence.json').write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n')
    print(json.dumps(evidence,indent=1))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('target',type=Path)
    a=p.parse_args();verify(a.source,a.target)
