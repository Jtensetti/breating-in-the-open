"""Reproduce the 142 distance pair validation with the accepted close export.

Run python3 src/verify_lod_142.py after Blender builds and visually reviews
the three meshes. Separate evidence files preserve the raw Godot test outputs.
"""
from pathlib import Path
import tempfile,subprocess,hashlib,sys,json,shutil
from validate_rig import Glb
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence'
P={'10m':ROOT/'rigged/142.glb','40m':ROOT/'lod/40m/142.glb','120m':ROOT/'lod/120m/142.glb'}
EXPECTED='9490c8b84790b62c44c86606b9459a7ab25825e0712f24e5f1476cdd4bfdf67c'

def file_sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def inspect(p):
    g=Glb(p)
    joints=[g.get('nodes')[i]['name'] for i in g.get('skins')[0]['joints']]
    clips={a['name']:max(max(t[0] for t in g.accessor(s['input'])) for s in a['samplers']) for a in g.get('animations')}
    primitives=[prim for m in g.get('meshes') for prim in m['primitives']]
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':file_sha(p),
       'triangles':sum(g.get('accessors')[pr['indices']]['count']//3 for pr in primitives),
       'bytes':p.stat().st_size,'materials':len(g.get('materials')),
       'mesh_nodes':sum('mesh' in n for n in g.get('nodes')),
       'primitives':len(primitives),'clips':len(clips),'joints':len(joints),'joint_names':joints,
       'clip_duration_s':clips}

def call(cmd):
    r=subprocess.run(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,check=True)
    return r.stdout

def main():
    assert file_sha(P['10m'])==EXPECTED
    data={label:inspect(p) for label,p in P.items()}
    for label,budget in [('40m',5000),('120m',900)]:
        item=data[label]
        assert item['triangles']<=budget and item['mesh_nodes']==1 and item['materials']==item['primitives']==data['10m']['materials']
        assert set(item['joint_names'])==set(data['10m']['joint_names'])
        assert item['clip_duration_s'].keys()==data['10m']['clip_duration_s'].keys()
        assert max(abs(value-data['10m']['clip_duration_s'][k]) for k,value in item['clip_duration_s'].items())<.001
        item['reduction_pct']=round(100*(1-item['triangles']/data['10m']['triangles']),3)
    with tempfile.TemporaryDirectory(prefix='veyr-lod-142-') as tmp:
        tmp=Path(tmp)
        f=tmp/'python.json'
        log=call([sys.executable,'src/validate_rig.py',*(str(p) for p in P.values()),'--json',str(f)])
        print(log.strip())
        for label,record in zip(P,json.loads(f.read_text())):
            record.pop('file',None)
            assert not record['errors'] and not record['warnings']
            data[label]['validator']=record
        for label,p in P.items():
            dest=tmp/label
            dest.mkdir()
            shutil.copyfile(p,dest/p.name)
            log=call(['godot','--headless','--path',str(ROOT),'--script',str(ROOT/'rig_smoke.gd'),'--',str(dest)])
            assert 'Failures: 0' in log
            data[label]['godot']=log.strip().splitlines()
        switch=call(['godot','--headless','--path',str(ROOT),'--script',str(ROOT/'lod/preview_lod.gd'),'--',str(ROOT),'142','--check'])
        result=json.loads(next(l.removeprefix('LOD_SWITCH ') for l in switch.splitlines() if l.startswith('LOD_SWITCH ')))
        assert result['errors']==0 and len(result['switches'])==16
        (OUT/'142-switch.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'142-validation.json').write_text(json.dumps(data,indent=2)+'\n')
    print({k:(v['triangles'],v['bytes'],v['joints'],v['clips']) for k,v in data.items()})
if __name__=='__main__':main()
