"""Hash, validate, and run Godot 4.8 playback for both On Frosty Ground LODs.

The checked render/silhouette reports are produced by review_lod_313.py separately.
This script needs Python 3 and the Godot executable (GODOT can override it).
"""
from pathlib import Path
import tempfile,subprocess,sys,json,hashlib,os
from validate_rig import Glb

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence'
GODOT=os.environ.get('GODOT','godot')

def run(*args):
    p=subprocess.run(args,cwd=ROOT,check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    return p.stdout

def inspect(path):
    g=Glb(path)
    joint_names=[g.get('nodes')[i]['name'] for i in g.get('skins')[0]['joints']]
    signature=[]
    for anim in g.get('animations'):
        for c in anim['channels']:
            sampler=anim['samplers'][c['sampler']];target=c['target']
            signature.append((anim['name'],g.get('nodes')[target['node']]['name'],target['path'],sampler.get('interpolation','LINEAR'),g.accessor(sampler['input']),g.accessor(sampler['output'])))
    digest=hashlib.sha256(json.dumps(sorted(signature),separators=(',',':')).encode()).hexdigest()
    clips={a['name']:max(max(x[0] for x in g.accessor(s['input'])) for s in a['samplers']) for a in g.get('animations')}
    tris=verts=surfaces=0
    weight_error=0.;influences=0;bad_uv_count=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            assert 'TEXCOORD_0' in a
            mat=g.get('materials')[p['material']]
            if mat.get('alphaMode')=='BLEND':
                assert mat['name']=='Amber membrane' and mat['doubleSided'] and 'COLOR_0' not in a
            else:assert 'COLOR_0' in a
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
    wingmat=[m for m in g.get('materials') if m.get('alphaMode')=='BLEND']
    assert len(wingmat)==1 and len(g.get('images'))==1
    mi=g.get('materials').index(wingmat[0])
    wing_nodes=[m['name'] for m in g.get('meshes') if all(p['material']==mi for p in m['primitives'])]
    assert len(wing_nodes)==4
    image=g.get('images')[0];view=g.get('bufferViews')[image['bufferView']]
    alpha_sha=hashlib.sha256(g.bin[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']]).hexdigest()
    return {'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'triangles':tris,'vertices':verts,'bytes':path.stat().st_size,'materials':len(g.get('materials')),
       'mesh_nodes':len(g.get('meshes')),'primitives':surfaces,'clips':clips,'joints':len(joint_names),
       'joint_names':joint_names,'max_weight_sum_error':weight_error,'max_influences':influences,
       'zero_uv_area_triangles':bad_uv_count,'wing_nodes':wing_nodes,'amber_texture_sha256':alpha_sha,'animation_channel_count':len(signature),'animation_sha256':digest}

def main():
    report={'10m':inspect(ROOT/'rigged/313.glb')}
    for tier,max_tri in (('40m',5000),('120m',900)):
        p=ROOT/f'lod/{tier}/313.glb'
        data=inspect(p)
        assert data['triangles']<=max_tri
        assert data['joint_names']==report['10m']['joint_names']
        assert data['clips']==report['10m']['clips']
        assert data['animation_sha256']==report['10m']['animation_sha256']
        assert data['amber_texture_sha256']==report['10m']['amber_texture_sha256']
        assert data['zero_uv_area_triangles']==0
        data['reduction_pct']=100*(1-data['triangles']/report['10m']['triangles'])
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            q=d/'rig.json'
            data['python_command_output']=run(sys.executable,'src/validate_rig.py',str(p),'--json',str(q)).splitlines()
            data['validator']=json.loads(q.read_text())[0]
            data['validator']['file']=data['path']
            (d/'313.glb').symlink_to(p)
            data['godot']=run(GODOT,'--headless','--path',str(ROOT),'--script','rig_smoke.gd','--',str(d)).splitlines()
        report[tier]=data
    switch=run(GODOT,'--headless','--path',str(ROOT),'--script','lod/preview_lod.gd','--',str(ROOT),'313','--check')
    line=next(l for l in switch.splitlines() if l.startswith('LOD_SWITCH '))
    switch_results=json.loads(line[len('LOD_SWITCH '):])
    assert not switch_results['errors'] and len(switch_results['switches'])==16
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'313-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'313-switch.json').write_text(json.dumps(switch_results,indent=2)+'\n')
    print({t:{k:r[k] for k in ('triangles','joints','max_weight_sum_error','max_influences','zero_uv_area_triangles')} for t,r in report.items()})

if __name__=='__main__':main()
