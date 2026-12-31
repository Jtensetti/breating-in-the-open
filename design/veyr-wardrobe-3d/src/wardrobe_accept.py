"""Validate variation geometry, exact skin/clip equivalence, Godot playback and actual tier changes."""
from pathlib import Path
import sys,hashlib,json,subprocess,tempfile,os
from validate_rig import check
from validate_rig import Glb
def inspect(path):
    g=Glb(path)
    joint_names=[g.get('nodes')[i]['name'] for i in g.get('skins')[0]['joints']]
    clips={a['name']:max(max(x[0] for x in g.accessor(s['input'])) for s in a['samplers']) for a in g.get('animations')}
    channels={}
    for animation in g.get('animations'):
        for c in animation['channels']:
            t=c['target'];sampler=animation['samplers'][c['sampler']]
            key=animation['name']+'/'+g.get('nodes')[t['node']]['name']+'/'+t['path']
            v=[g.accessor(sampler[q]) for q in ('input','output')]
            channels[key]=hashlib.sha256(json.dumps([sampler.get('interpolation','LINEAR'),v],sort_keys=True).encode()).hexdigest()
    clip_hash=hashlib.sha256(json.dumps(channels,sort_keys=True).encode()).hexdigest()
    tris=verts=surfaces=0
    weight_error=0.;influences=0;bad_uv_count=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            assert 'TEXCOORD_0' in a
            assert 'COLOR_0' in a or 'baseColorTexture' in g.get('materials')[p['material']]['pbrMetallicRoughness']
            indices=[i for i, in g.accessor(p['indices'])]
            uv=g.accessor(a['TEXCOORD_0'])
            assert all(-.00001<=v<=1.00001 for row in uv for v in row)
            for i in range(0,len(indices),3):
                (a0,b0),(a1,b1),(a2,b2)=[uv[j] for j in indices[i:i+3]]
                bad_uv_count+=int((a1-a0)*(b2-b0)==(b1-b0)*(a2-a0))
            weights=g.accessor(a['WEIGHTS_0'])
            weight_error=max(weight_error,max(abs(sum(w)-1) for w in weights))
            influences=max(influences,max(sum(w>1e-8 for w in row) for row in weights))
            tris+=len(indices)//3;verts+=len(uv);surfaces+=1
    assert weight_error<.0001 and influences<=4
    return {'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'triangles':tris,'vertices':verts,'bytes':path.stat().st_size,'materials':len(g.get('materials')),
       'mesh_nodes':len(g.get('meshes')),'primitives':surfaces,'clips':clips,'joints':len(joint_names),
       'joint_names':joint_names,'channel_count':len(channels),'channel_accessors_sha256':clip_hash,'max_weight_sum_error':weight_error,'max_influences':influences,
       'zero_uv_area_triangles':bad_uv_count}


ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def test(k,out):
    def godot(script,*args):
        p=subprocess.run([os.environ.get('GODOT','godot'),'--headless','--script',str(ROOT/script),'--',*map(str,args)],capture_output=True,text=True)
        assert p.returncode==0 and 'ERROR:' not in p.stderr,(k,p.stdout[-600:],p.stderr[-450:])
        return p.stdout
    data={};near=inspect(ROOT/'rigged'/(k+'.glb'))
    for t,budget in [('40m',5000),('120m',900)]:
        path=ROOT/'lod'/t/(k+'.glb');r=inspect(path)
        assert r['triangles']<=budget and r['zero_uv_area_triangles']==0,(k,t,r)
        assert all(r[n]==near[n] for n in ('joint_names','channel_accessors_sha256','clips','channel_count'))
        v=check(path);assert not v['errors'] and not v['warnings'],(k,t,v)
        with tempfile.TemporaryDirectory() as td:
            (Path(td)/path.name).symlink_to(path)
            s=godot('rig_smoke.gd',td)
            r['godot']=next(a for a in s.splitlines() if a.startswith(path.name))
        r['measured_clips']=v['clips'];data[t]=r
    result=godot('lod/preview_lod.gd',ROOT,k,'--check')
    a=json.loads(next(l[11:] for l in result.splitlines() if l.startswith('LOD_SWITCH ')))
    assert not a['errors'] and len(a['switches'])==16
    data.update({'10m':near,'godot_switch':a})
    (out/(k+'-test.json')).write_text(json.dumps(data,indent=1)+'\n')
    print(k,'PASS',flush=True)
if __name__=='__main__':
    for k in sys.argv[2:]:test(k,Path(sys.argv[1]))
