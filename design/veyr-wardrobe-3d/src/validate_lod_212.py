"""Measure and validate the 212 distance exports with the existing engine checks."""
from pathlib import Path
import tempfile, json, struct, hashlib, subprocess, sys, shutil, os

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence'
sys.path.insert(0,str(ROOT/'production'))
from quality_gate import inspect
from validate_rig import Glb
paths={'10m':ROOT/'rigged/212.glb','40m':ROOT/'lod/40m/212.glb','120m':ROOT/'lod/120m/212.glb'}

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

def samples(path):
    g=Glb(path)
    return {(a['name'],g.get('nodes')[ch['target']['node']]['name'],ch['target']['path']):
            (a['samplers'][ch['sampler']].get('interpolation','LINEAR'),
             g.accessor(a['samplers'][ch['sampler']]['input']),
             g.accessor(a['samplers'][ch['sampler']]['output']))
            for a in g.get('animations') for ch in a['channels']}
def attributes(path):
    g=Glb(path);zero=bad=inf=0;err=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes'];uv=g.accessor(a['TEXCOORD_0'])
            indices=[i for i, in g.accessor(p['indices'])]
            for i in range(0,len(indices),3):
                (a0,b0),(a1,b1),(a2,b2)=[uv[j] for j in indices[i:i+3]]
                zero+=int((a1-a0)*(b2-b0)==(b1-b0)*(a2-a0))
            bad+=sum(any(x<-.00001 or x>1.00001 for x in row) for row in uv)
            w=g.accessor(a['WEIGHTS_0'])
            err=max(err,max(abs(sum(row)-1) for row in w))
            inf=max(inf,max(sum(v>1e-8 for v in row) for row in w))
    return {'zero_uv_area_triangles':zero,'out_of_bounds_uvs':bad,
            'maximum_weight_sum_error':err,'maximum_influences':inf}

def main():
    gd=os.environ.get('GODOT',shutil.which('godot'))
    assert gd
    report={'id':'212','tools':{'godot':call(gd,'--version'),'blender_review':'5.3.1'},'tiers':{}}
    near_names,near_hierarchy,near_clips,near_uv=skeleton(paths['10m'])
    near_samples=samples(paths['10m'])
    with tempfile.TemporaryDirectory(prefix='veyr-lod-212-') as tmp:
        tmp=Path(tmp)
        validated=tmp/'python.json'
        call(sys.executable,ROOT/'src/validate_rig.py',*[paths[k] for k in ('40m','120m')],'--json',validated)
        validators=json.loads(validated.read_text())
        for tier,path in paths.items():
            unit=inspect(path)
            names,hierarchy,clips,uv=skeleton(path)
            unit['animation_samples_identical']=samples(path)==near_samples
            assert unit['animation_samples_identical']
            unit.update(attributes(path))
            if tier!='10m':
                assert not unit['zero_uv_area_triangles'] and not unit['out_of_bounds_uvs']
                assert unit['maximum_weight_sum_error']<.0001 and unit['maximum_influences']<=4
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
    switch=call(gd,'--headless','--script',ROOT/'lod/preview_lod.gd','--',ROOT,'212','--check')
    record=json.loads(next(l.removeprefix('LOD_SWITCH ') for l in switch.splitlines() if l.startswith('LOD_SWITCH ')))
    assert not record['errors'] and len(record['switches'])==16
    (OUT/'212-switch.json').write_text(json.dumps(record,indent=2)+'\n')
    (OUT/'212-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:(v['triangles'],v['surfaces'],v['bytes']) for k,v in report['tiers'].items()})

if __name__=='__main__':main()
