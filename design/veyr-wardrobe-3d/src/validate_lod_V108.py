"""Hash, validate, and run Godot 4.8 playback for both Cold Store LODs.

The checked render/silhouette reports are produced by review_V108.py separately.
This script needs Python 3 and the Godot executable (GODOT can override it).
"""
from pathlib import Path
import tempfile,subprocess,sys,json,hashlib,os,io
from PIL import Image
from copy_lod_clips import read
from validate_rig import Glb

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence'
GODOT=os.environ.get('GODOT','godot')

def run(*args):
    p=subprocess.run(args,cwd=ROOT,check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    return p.stdout

def inspect(path):
    g=Glb(path)
    raw,buf=read(path); images={}
    for i in raw['images']:
        v=raw['bufferViews'][i['bufferView']];off=v.get('byteOffset',0);data=buf[off:off+v['byteLength']];im=Image.open(io.BytesIO(data));images[i['name']]={'width':im.width,'height':im.height,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    socket_nodes={n['name']:n for n in raw['nodes'] if n['name'].startswith('attach_')};node_index={i:n['name'] for i,n in enumerate(raw['nodes'])};parent={node_index[c]:node_index[j] for j,n in enumerate(raw['nodes']) for c in n.get('children',[])}
    bind_hash=hashlib.sha256(json.dumps(g.accessor(raw['skins'][0]['inverseBindMatrices']),sort_keys=True).encode()).hexdigest()
    socket_hash=hashlib.sha256(json.dumps({k:[v,parent.get(k)] for k,v in socket_nodes.items()},sort_keys=True).encode()).hexdigest()
    material_hash=hashlib.sha256(json.dumps(raw['materials'],sort_keys=True).encode()).hexdigest()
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
            assert 'TEXCOORD_0' in a and 'TEXCOORD_1' in a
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
       'zero_uv_area_triangles':bad_uv_count,'inverse_bind_sha256':bind_hash,'attachments':len(socket_nodes),'attachment_transform_parent_sha256':socket_hash,'material_definition_sha256':material_hash,'atlas_images':images}

def main():
    report={'10m':inspect(ROOT/'rigged/V108.glb')}
    for tier,max_tri in (('40m',5000),('120m',900)):
        p=ROOT/f'lod/{tier}/V108.glb'
        data=inspect(p)
        assert data['triangles']<=max_tri
        assert data['joint_names']==report['10m']['joint_names']
        assert data['clips']==report['10m']['clips']
        assert data['channel_count']==report['10m']['channel_count']==720
        assert data['channel_accessors_sha256']==report['10m']['channel_accessors_sha256']
        for k in ('inverse_bind_sha256','attachments','attachment_transform_parent_sha256','material_definition_sha256'):assert data[k]==report['10m'][k],k
        size=512 if tier=='40m' else 256; assert len(data['atlas_images'])==3 and all(i['width']==i['height']==size for i in data['atlas_images'].values())
        assert data['zero_uv_area_triangles']==0,data
        data['reduction_pct']=100*(1-data['triangles']/report['10m']['triangles'])
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            q=d/'rig.json'
            data['python_command_output']=run(sys.executable,'src/validate_rig.py',str(p),'--json',str(q)).splitlines()
            data['validator']=json.loads(q.read_text())[0]
            data['validator']['file']=data['path']
            (d/'V108.glb').symlink_to(p)
            data['godot']=run(GODOT,'--headless','--path',str(ROOT),'--script','rig_smoke.gd','--',str(d)).splitlines()
        report[tier]=data
    switch=run(GODOT,'--headless','--path',str(ROOT),'--script','lod/preview_lod.gd','--',str(ROOT),'V108','--check')
    line=next(l for l in switch.splitlines() if l.startswith('LOD_SWITCH '))
    switch_results=json.loads(line[len('LOD_SWITCH '):])
    assert not switch_results['errors'] and len(switch_results['switches'])==16
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'V108-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'V108-switch.json').write_text(json.dumps(switch_results,indent=2)+'\n')
    print({t:{k:r[k] for k in ('triangles','joints','max_weight_sum_error','max_influences','zero_uv_area_triangles')} for t,r in report.items()})

if __name__=='__main__':main()
