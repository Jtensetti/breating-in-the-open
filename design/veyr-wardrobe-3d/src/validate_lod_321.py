"""Hash, validate, and run Godot 4.8 playback for both Above the Herd LODs.

The checked render/silhouette reports are produced by review_321.py separately.
This script needs Python 3 and the Godot executable (GODOT can override it).
"""
from pathlib import Path
import tempfile,subprocess,sys,json,hashlib,os,io
from PIL import Image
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
    weight_error=0.;influences=0;bad_uv_count=0;wings={}
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            assert 'TEXCOORD_0' in a
            material=g.get('materials')[p['material']]
            if 'wing' in m['name'] and material['name']=='Amber membrane.001':
                assert material['alphaMode']=='BLEND' and material['doubleSided']
                texture=g.get('textures')[material['pbrMetallicRoughness']['baseColorTexture']['index']]
                image=g.get('images')[texture['source']]
                v=g.get('bufferViews')[image['bufferView']]; at=v.get('byteOffset',0)
                data=Image.open(io.BytesIO(g.bin[at:at+v['byteLength']])).convert('RGBA')
                assert data.size==(256,1024) and data.getchannel('A').getextrema()==(50,245)
                wings[m['name']]={'rgba_sha256':hashlib.sha256(data.tobytes()).hexdigest(),'alpha_minmax':list(data.getchannel('A').getextrema()),'pixels':list(data.size)}
                assert wings[m['name']]['rgba_sha256']=='4e0a6f273a17d7eafbbfc6e507903c2bb8b2f3b9dd6c6c99ec7194328576cbdc'
                for k in ('COLOR_0','COLOR_1'):
                    if k in a:assert all(abs(x-1)<1e-5 for row in g.accessor(a[k]) for x in row)
            else:
                assert 'COLOR_0' in a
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
    assert len(wings)==4
    return {'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'triangles':tris,'vertices':verts,'bytes':path.stat().st_size,'materials':len(g.get('materials')),
       'mesh_nodes':len(g.get('meshes')),'primitives':surfaces,'clips':clips,'joints':len(joint_names),
       'joint_names':joint_names,'channel_count':len(channels),'channel_accessors_sha256':clip_hash,'max_weight_sum_error':weight_error,'max_influences':influences,
       'zero_uv_area_triangles':bad_uv_count,'membrane_textures':wings}

def main():
    report={'10m':inspect(ROOT/'rigged/321.glb')}
    for tier,max_tri in (('40m',5000),('120m',900)):
        p=ROOT/f'lod/{tier}/321.glb'
        data=inspect(p)
        assert data['triangles']<=max_tri
        assert data['joint_names']==report['10m']['joint_names']
        assert data['clips']==report['10m']['clips']
        assert data['channel_count']==report['10m']['channel_count']==825
        assert data['channel_accessors_sha256']==report['10m']['channel_accessors_sha256']
        assert data['zero_uv_area_triangles']==0,data
        data['reduction_pct']=100*(1-data['triangles']/report['10m']['triangles'])
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            q=d/'rig.json'
            data['python_command_output']=run(sys.executable,'src/validate_rig.py',str(p),'--json',str(q)).splitlines()
            data['validator']=json.loads(q.read_text())[0]
            data['validator']['file']=data['path']
            (d/'321.glb').symlink_to(p)
            data['godot']=run(GODOT,'--headless','--path',str(ROOT),'--script','rig_smoke.gd','--',str(d)).splitlines()
        data['godot_material_check']=run(GODOT,'--headless','--path',str(ROOT),'--script','src/check_lod_311_material.gd','--',str(p)).splitlines()
        report[tier]=data
    switch=run(GODOT,'--headless','--path',str(ROOT),'--script','lod/preview_lod.gd','--',str(ROOT),'321','--check')
    line=next(l for l in switch.splitlines() if l.startswith('LOD_SWITCH '))
    switch_results=json.loads(line[len('LOD_SWITCH '):])
    assert not switch_results['errors']
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'321-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'321-switch.json').write_text(json.dumps(switch_results,indent=2)+'\n')
    print({t:{k:r[k] for k in ('triangles','joints','max_weight_sum_error','max_influences','zero_uv_area_triangles')} for t,r in report.items()})

if __name__=='__main__':main()
