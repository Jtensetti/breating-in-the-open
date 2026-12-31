"""Hash, validate, and run Godot 4.8 playback for both The Air Surveyor LODs.

The checked render/silhouette reports are produced by review_V111.py separately.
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
                if mat.transparency not in [BaseMaterial3D.TRANSPARENCY_ALPHA,BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS] or mat.cull_mode != BaseMaterial3D.CULL_DISABLED or mat.albedo_texture == null or mesh.skin == null:
                    quit(2)
                    return
                rows.append({"name":str(mesh.name), "alpha":mat.transparency, "cull_mode":mat.cull_mode,"width":mat.albedo_texture.get_width(),"height":mat.albedo_texture.get_height()})
    print("GODOT_MEMBRANES "+JSON.stringify(rows))
    scene.free()
    quit(0 if rows.size()==4 else 3)
"""
def godot_alpha(path,tmp):
    script=tmp/'alpha.gd';script.write_text(GODOT_ALPHA)
    out=run(GODOT,'--headless','--path',str(ROOT),'--script',str(script),'--',str(path))
    return json.loads(next(l[len("GODOT_MEMBRANES "):] for l in out.splitlines() if l.startswith("GODOT_MEMBRANES ")))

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
    weight_error=0.;influences=0;bad_uv_count=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            a=p['attributes']
            assert 'TEXCOORD_0' in a
            mat=g.get('materials')[p['material']]
            if mat.get('alphaMode')=='BLEND':assert mat.get('doubleSided') and 'baseColorTexture' in mat['pbrMetallicRoughness']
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
    images=g.get('images')
    assert len(images)==1
    im=images[0]
    view=g.get('bufferViews')[im['bufferView']]
    # Compare decoded pixel content: Blender may rewrite PNG IDAT while preserving all pixels.
    import io
    from PIL import Image
    texture=Image.open(io.BytesIO(g.bin[view.get('byteOffset',0):view.get('byteOffset',0)+view['byteLength']])).convert('RGBA')
    alpha=texture.getchannel('A')
    assert alpha.getextrema()[0]<alpha.getextrema()[1]
    channel_count,channel_hash=exact_channels(g)
    return {'channel_count':channel_count,'channel_digest':channel_hash,'membrane_texture_size':list(texture.size),'membrane_texel_rgba_sha256':hashlib.sha256(texture.tobytes()).hexdigest(),'membrane_alpha_extrema':alpha.getextrema(),'alpha_meshes':sum(any(g.get('materials')[p['material']].get('alphaMode')=='BLEND' for p in m['primitives']) for m in g.get('meshes')),'path':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
       'triangles':tris,'vertices':verts,'bytes':path.stat().st_size,'materials':len(g.get('materials')),
       'mesh_nodes':len(g.get('meshes')),'primitives':surfaces,'clips':clips,'joints':len(joint_names),
       'joint_names':joint_names,'max_weight_sum_error':weight_error,'max_influences':influences,
       'zero_uv_area_triangles':bad_uv_count}

def main():
    report={'10m':inspect(ROOT/'rigged/V111.glb')}
    for tier,max_tri in (('40m',5000),('120m',900)):
        p=ROOT/f'lod/{tier}/V111.glb'
        data=inspect(p)
        assert data['triangles']<=max_tri
        assert data['joint_names']==report['10m']['joint_names']
        assert data['clips']==report['10m']['clips']
        assert data['channel_count']==report['10m']['channel_count']==840
        assert data['channel_digest']==report['10m']['channel_digest']
        assert data['zero_uv_area_triangles']==0
        assert data['alpha_meshes']==report['10m']['alpha_meshes']==4
        assert data['membrane_texel_rgba_sha256']==report['10m']['membrane_texel_rgba_sha256']
        data['reduction_pct']=100*(1-data['triangles']/report['10m']['triangles'])
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            q=d/'rig.json'
            data['python_command_output']=run(sys.executable,'src/validate_rig.py',str(p),'--json',str(q)).splitlines()
            data['validator']=json.loads(q.read_text())[0]
            data['validator']['file']=data['path']
            (d/'V111.glb').symlink_to(p)
            data['godot_membranes']=godot_alpha(p,d)
            data['godot']=run(GODOT,'--headless','--path',str(ROOT),'--script','rig_smoke.gd','--',str(d)).splitlines()
        report[tier]=data
    with tempfile.TemporaryDirectory() as t:report['10m']['godot_membranes']=godot_alpha(ROOT/'rigged/V111.glb',Path(t))
    for tier in ('40m','120m'):
        expected=sorted((r['alpha'],r['cull_mode'],r['width'],r['height']) for r in report['10m']['godot_membranes'])
        actual=sorted((r['alpha'],r['cull_mode'],r['width'],r['height']) for r in report[tier]['godot_membranes'])
        assert actual==expected
    switch=run(GODOT,'--headless','--path',str(ROOT),'--script','lod/preview_lod.gd','--',str(ROOT),'V111','--check')
    line=next(l for l in switch.splitlines() if l.startswith('LOD_SWITCH '))
    switch_results=json.loads(line[len('LOD_SWITCH '):])
    assert not switch_results['errors'] and len(switch_results['switches'])==16
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'V111-validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'V111-switch.json').write_text(json.dumps(switch_results,indent=2)+'\n')
    print({t:{k:r[k] for k in ('triangles','joints','max_weight_sum_error','max_influences','zero_uv_area_triangles')} for t,r in report.items()})

if __name__=='__main__':main()
