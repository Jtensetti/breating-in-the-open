"""Measure and validate the 113 distance exports with the existing engine checks."""
from pathlib import Path
import tempfile, json, struct, hashlib, subprocess, sys, shutil, os

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence'
sys.path.insert(0,str(ROOT/'production'))
from quality_gate import inspect
paths={'10m':ROOT/'rigged/113.glb','40m':ROOT/'lod/40m/113.glb','120m':ROOT/'lod/120m/113.glb'}

def call(*args):
    result=subprocess.run([str(x) for x in args],check=True,capture_output=True,text=True,cwd=ROOT)
    return result.stdout.strip()

def skeleton(p):
    data=p.read_bytes()
    g=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    joints=g['skins'][0]['joints'];nodes=g['nodes'];name=lambda j:nodes[j]['name']
    # Layout includes the ordered named skin palette and parent-child hierarchy.
    edges=sorted((name(j),name(c)) for j in joints for c in nodes[j].get('children',[]) if c in joints)
    clips={}
    for anim in g['animations']:
        clips[anim['name']]=max(g['accessors'][s['input']]['max'][0] for s in anim['samplers'])
    return [name(j) for j in joints],edges,clips,all('TEXCOORD_0' in q['attributes']
             for m in g['meshes'] for q in m['primitives'])

def main():
    gd=os.environ.get('GODOT',shutil.which('godot'))
    assert gd
    report={'id':'113','tools':{'godot':call(gd,'--version'),'blender_review':'5.3.1'},'tiers':{}}
    near_names,near_hierarchy,near_clips,near_uv=skeleton(paths['10m'])
    with tempfile.TemporaryDirectory(prefix='veyr-lod-113-') as tmp:
        tmp=Path(tmp)
        validated=tmp/'python.json'
        call(sys.executable,ROOT/'src/validate_rig.py',*[paths[k] for k in ('40m','120m')],'--json',validated)
        validators=json.loads(validated.read_text())
        for tier,path in paths.items():
            unit=inspect(path)
            names,hierarchy,clips,uv=skeleton(path)
            unit['named_joint_palette_equal']=names==near_names
            unit['joint_hierarchy_equal']=hierarchy==near_hierarchy
            assert set(clips)==set(near_clips)
            unit['clip_duration_max_error_s']=max(abs(t-near_clips[k]) for k,t in clips.items())
            unit['all_primitives_have_uvs']=uv
            assert unit['named_joint_palette_equal'] and unit['joint_hierarchy_equal'] and uv
            assert unit['clip_duration_max_error_s']<=.001
            if tier!='10m':
                check=tmp/tier;check.mkdir();(check/path.name).symlink_to(path)
                unit['godot_smoke']=call(gd,'--headless','--script',ROOT/'rig_smoke.gd','--',check)
                assert 'Failures: 0' in unit['godot_smoke']
                v=validators[('40m','120m').index(tier)]
                v['file']=str(path.relative_to(ROOT))
                unit['python_validator']=v
                assert not v['errors']
                assert unit['triangles']<={'40m':5000,'120m':900}[tier]
            report['tiers'][tier]=unit
    switch=call(gd,'--headless','--script',ROOT/'lod/preview_lod.gd','--',ROOT,'113','--check')
    record=json.loads(next(l.removeprefix('LOD_SWITCH ') for l in switch.splitlines() if l.startswith('LOD_SWITCH ')))
    assert not record['errors'] and len(record['switches'])==16
    (OUT/'113-switch.json').write_text(json.dumps(record,indent=2)+'\n')
    (OUT/'113-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:(v['triangles'],v['surfaces'],v['bytes']) for k,v in report['tiers'].items()})

if __name__=='__main__':main()
