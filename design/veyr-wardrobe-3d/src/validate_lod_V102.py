"""Hash, validate, and run Godot 4.8 playback for both Steam Valve Cleaner LODs.

The checked render/silhouette reports are produced by review_V102.py separately.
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
    weight_error=0.;influences=0;bad_uv_count=0; shell_colours=[];shell_material=None;wheel_joints={}
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            assert 'TEXCOORD_0' in a and 'COLOR_0' in a
            indices=[i for i, in g.accessor(p['indices'])]
            mat=g.get('materials')[p['material']]
            if mat['name']=='Orange rain skin':
                shell_colours.extend(g.accessor(a['COLOR_0']));shell_material=mat
            if '_SECTION' in a:
                # The actual exported vertex-section labels are on the mesh's node.
                node=next(n for n in g.get('nodes') if 'mesh' in n)
                labels=json.loads(node['extras']['source_sections'])
                ids=g.accessor(a['_SECTION']);ws=g.accessor(a['WEIGHTS_0']);js=g.accessor(a['JOINTS_0'])
                for idx,(tag,) in enumerate(ids):
                    part=labels[str(round(tag))]
                    if part in ('Flow wheel','Return wheel','Fixed grille'):
                        wheel_joints.setdefault(part,set()).update(joint_names[j] for j,w in zip(js[idx],ws[idx]) if w>1e-8)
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
    assert shell_material and shell_material.get('alphaMode')=='BLEND'
    assert abs(shell_material['pbrMetallicRoughness']['baseColorFactor'][3]-.48)<.00001
    shell_rgb=[sum(c[k] for c in shell_colours)/len(shell_colours) for k in range(3)]
    assert shell_rgb[0]>.90 and .20<shell_rgb[1]<.35 and shell_rgb[2]<.05,shell_rgb
    if wheel_joints:assert wheel_joints=={'Fixed grille':{'chest'},'Flow wheel':{'valve'},'Return wheel':{'chest'}},wheel_joints
    return {'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'triangles':tris,'vertices':verts,'bytes':path.stat().st_size,'materials':len(g.get('materials')),
       'mesh_nodes':len(g.get('meshes')),'primitives':surfaces,'clips':clips,'joints':len(joint_names),
       'joint_names':joint_names,'channel_count':len(channels),'channel_accessors_sha256':clip_hash,'max_weight_sum_error':weight_error,'max_influences':influences,
       'shell_mean_linear_rgb':shell_rgb,'shell_alpha':shell_material['pbrMetallicRoughness']['baseColorFactor'][3],'valve_control_joint_assignments':{k:sorted(x) for k,x in wheel_joints.items()},'zero_uv_area_triangles':bad_uv_count,'emissive_materials':{m['name']:m['emissiveFactor'] for m in g.get('materials') if any(m.get('emissiveFactor',[]))}}

def main():
    report={'10m':inspect(ROOT/'rigged/V102.glb')}
    for tier,max_tri in (('40m',5000),('120m',900)):
        p=ROOT/f'lod/{tier}/V102.glb'
        data=inspect(p)
        assert data['triangles']<=max_tri
        assert data['joint_names']==report['10m']['joint_names']
        assert data['clips']==report['10m']['clips']
        assert data['channel_count']==report['10m']['channel_count']
        assert data['channel_accessors_sha256']==report['10m']['channel_accessors_sha256']
        assert data['zero_uv_area_triangles']==0,data
        assert data['emissive_materials']==report['10m']['emissive_materials']
        data['reduction_pct']=100*(1-data['triangles']/report['10m']['triangles'])
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            q=d/'rig.json'
            data['python_command_output']=run(sys.executable,'src/validate_rig.py',str(p),'--json',str(q)).splitlines()
            data['validator']=json.loads(q.read_text())[0]
            data['validator']['file']=data['path']
            (d/'V102.glb').symlink_to(p)
            data['godot']=run(GODOT,'--headless','--path',str(ROOT),'--script','rig_smoke.gd','--',str(d)).splitlines()
        report[tier]=data
    switch=run(GODOT,'--headless','--path',str(ROOT),'--script','lod/preview_lod.gd','--',str(ROOT),'V102','--check')
    line=next(l for l in switch.splitlines() if l.startswith('LOD_SWITCH '))
    switch_results=json.loads(line[len('LOD_SWITCH '):])
    assert not switch_results['errors'] and len(switch_results['switches'])==16
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'V102-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'V102-switch.json').write_text(json.dumps(switch_results,indent=2)+'\n')
    print({t:{k:r[k] for k in ('triangles','joints','max_weight_sum_error','max_influences','zero_uv_area_triangles')} for t,r in report.items()})

if __name__=='__main__':main()
