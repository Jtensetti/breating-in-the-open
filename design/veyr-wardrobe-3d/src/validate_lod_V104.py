"""Hash, validate, and run Godot 4.8 playback for both The Signal in the Fog LODs.

The checked render/silhouette reports are produced by review_V104.py separately.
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

GODOT_ALPHA=r"""extends SceneTree
func _initialize() -> void:
    GLTFDocument.register_gltf_document_extension(GLTFDocumentExtensionConvertImporterMesh.new())
    var args := OS.get_cmdline_user_args()
    await process_frame
    var doc := GLTFDocument.new()
    var state := GLTFState.new()
    if doc.append_from_file(args[0], state) != OK:
        quit(1)
        return
    var scene := doc.generate_scene(state)
    root.add_child(scene)
    var rows := []
    for mesh: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
        for i in mesh.get_surface_override_material_count():
            var mat := mesh.get_active_material(i) as StandardMaterial3D
            if mat != null and mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
                if mat.transparency not in [BaseMaterial3D.TRANSPARENCY_ALPHA,BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS] or mat.cull_mode != BaseMaterial3D.CULL_DISABLED or mesh.skin == null:
                    quit(2)
                    return
                rows.append({"name":str(mesh.name), "alpha":mat.transparency, "cull_mode":mat.cull_mode,"factor":mat.albedo_color.a})
    print("GODOT_SHELL "+JSON.stringify(rows))
    scene.free()
    quit(0 if rows.size()==4 else 3)
"""
def godot_alpha(path,tmp):
    script=tmp/'alpha.gd';script.write_text(GODOT_ALPHA)
    out=run(GODOT,'--headless','--path',str(ROOT),'--script',str(script),'--',str(path))
    return json.loads(next(l[len("GODOT_SHELL "):] for l in out.splitlines() if l.startswith("GODOT_SHELL ")))

def exact_channels(g):
    items=[]
    for animation in g.get('animations'):
        for ch in animation['channels']:
            target=ch['target'];sampler=animation['samplers'][ch['sampler']]
            items.append((animation['name'],g.get('nodes')[target['node']]['name'],target['path'],
                sampler.get('interpolation','LINEAR'),g.accessor(sampler['input']),g.accessor(sampler['output'])))
    items.sort(key=lambda i:i[:3])
    return len(items),hashlib.sha256(json.dumps(items,separators=(',',':')).encode()).hexdigest()

def inspect(path):
    g=Glb(path)
    joint_names=[g.get('nodes')[i]['name'] for i in g.get('skins')[0]['joints']]
    clips={a['name']:max(max(x[0] for x in g.accessor(s['input'])) for s in a['samplers']) for a in g.get('animations')}
    tris=verts=surfaces=0
    alpha=[]
    weight_error=0.;influences=0;bad_uv_count=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            assert 'TEXCOORD_0' in a and 'COLOR_0' in a
            mat=g.get('materials')[p['material']]
            if mat.get('alphaMode')=='BLEND':
                assert mat['doubleSided']
                alpha.append(round(mat['pbrMetallicRoughness']['baseColorFactor'][3],4))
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
    channel_count, channel_hash=exact_channels(g)
    assert alpha==[.36]*4,alpha
    return {'shell_alpha_factors':alpha,'channel_count':channel_count,'channel_digest':channel_hash,'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'triangles':tris,'vertices':verts,'bytes':path.stat().st_size,'materials':len(g.get('materials')),
       'mesh_nodes':len(g.get('meshes')),'primitives':surfaces,'clips':clips,'joints':len(joint_names),
       'joint_names':joint_names,'max_weight_sum_error':weight_error,'max_influences':influences,
       'zero_uv_area_triangles':bad_uv_count}

def main():
    report={'10m':inspect(ROOT/'rigged/V104.glb')}
    for tier,max_tri in (('40m',5000),('120m',900)):
        p=ROOT/f'lod/{tier}/V104.glb'
        data=inspect(p)
        assert data['triangles']<=max_tri
        assert data['joint_names']==report['10m']['joint_names']
        assert data['clips']==report['10m']['clips']
        assert data['channel_count']==report['10m']['channel_count']==660
        assert data['channel_digest']==report['10m']['channel_digest']
        assert data['zero_uv_area_triangles']==0
        data['reduction_pct']=100*(1-data['triangles']/report['10m']['triangles'])
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            q=d/'rig.json'
            data['python_command_output']=run(sys.executable,'src/validate_rig.py',str(p),'--json',str(q)).splitlines()
            data['validator']=json.loads(q.read_text())[0]
            data['validator']['file']=data['path']
            (d/'V104.glb').symlink_to(p)
            data['godot_shells']=godot_alpha(p,d)
            data['godot']=run(GODOT,'--headless','--path',str(ROOT),'--script','rig_smoke.gd','--',str(d)).splitlines()
        report[tier]=data
    with tempfile.TemporaryDirectory() as t:report['10m']['godot_shells']=godot_alpha(ROOT/'rigged/V104.glb',Path(t))
    for tier in report:
        assert len(report[tier]['godot_shells'])==4 and all(abs(x['factor']-.36)<1e-5 for x in report[tier]['godot_shells'])
    switch=run(GODOT,'--headless','--path',str(ROOT),'--script','lod/preview_lod.gd','--',str(ROOT),'V104','--check')
    line=next(l for l in switch.splitlines() if l.startswith('LOD_SWITCH '))
    switch_results=json.loads(line[len('LOD_SWITCH '):])
    assert not switch_results['errors']
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'V104-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'V104-switch.json').write_text(json.dumps(switch_results,indent=2)+'\n')
    print({t:{k:r[k] for k in ('triangles','joints','max_weight_sum_error','max_influences','zero_uv_area_triangles')} for t,r in report.items()})

if __name__=='__main__':main()
