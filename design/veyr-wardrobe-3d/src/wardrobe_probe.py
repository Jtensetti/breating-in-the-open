"""Reimport each model in Blender 5.3, play all baked poses, check fitted contact pairs.
Usage: blender -b -t 1 --python-exit-code 1 -P src/wardrobe_probe.py -- /tmp/output ID ...
"""
import bpy,json,sys,hashlib,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np
root=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def probe(k,tier,out,checks):
    path=root/('rigged' if tier=='10m' else 'lod/'+tier)/(k+'.glb')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=False)
    rig,=[o for o in s.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    pairs=sorted({n for c in checks.values() for n in c['crossings']})
    sections=sorted({t for pair in pairs for t in pair.split(' / ')})
    fixtures={}
    if k in ('V117','V317','V320','V420'):
        sys.path.insert(0,str(root/'src'))
        from review_horn_garden import bounds,BED,tree_box
        from review_horn_snow import scenery
        fixtures={'Bark':[bounds(tree_box())],'Seedbed':[bounds(BED)],'Seats':[bounds(b) for b in scenery('V420')],'Bench':[bounds(b) for b in scenery('V320')]}
    sections=[n for n in sections if n not in fixtures]
    group={name:[] for name in sections}
    blocks=[];tri=[];rgb=[];cnt=0
    for o in sorted((o for o in s.objects if o.type=='MESH' and o.find_armature()==rig),key=lambda x:x.name):
        mesh=o.data
        n=len(mesh.vertices);blocks.append((o,n,cnt))
        ix=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',ix.ravel())
        tag=mesh.attributes.get('_SECTION')
        if tag:
            labels=json.loads(o['source_sections']);ids=np.empty(n,'f');tag.data.foreach_get('value',ids)
            assert np.all(np.ptp(ids[ix],axis=1)<.01)
            lab=np.array([labels[str(int(i))] for i in np.rint(ids[ix[:,0]])])
        else:lab=np.full(len(ix),o.name)
        for key in sections:
            matched=np.isin(lab,[key,'Left '+key,'Right '+key])
            if matched.any():group[key].append(ix[matched]+cnt)
        tri.append(ix+cnt)
        color=mesh.color_attributes.get('Color') or next(iter(mesh.color_attributes),None)
        if color:
            cols=np.empty((len(color.data),4),'f');color.data.foreach_get('color',cols.ravel())
            if color.domain=='CORNER':
                ci=np.empty_like(ix);mesh.loop_triangles.foreach_get('loops',ci.ravel())
            else:ci=ix
            rgb.append(cols[ci,:3].mean(axis=1))
        else:rgb.append(np.tile([.65,.38,.16],(len(ix),1)))
        cnt+=n
    compact={};sizes={}
    for key,parts in group.items():
        assert parts,(k,tier,key)
        faces=np.vstack(parts);ids,indices=np.unique(faces,return_inverse=True)
        compact[key]=(ids,indices.reshape(-1,3).tolist());sizes[key]=len(faces)
    x=np.empty((cnt,3),'f');poses={};results={}
    for action in bpy.data.actions:
        name=action.name;row=checks[name]
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        last=round(action.frame_range[1]);assert last==row['last_frame'],(k,name,last,row['last_frame'])
        hits={};floor=99.;top=-99.
        samples={row['render_frame']}
        if name.startswith('action_'):samples.update([last//4,last//2,3*last//4])
        for frame in range(last+1):
            s.frame_set(frame)
            dg=bpy.context.evaluated_depsgraph_get()
            for o,n,start in blocks:
                ev=o.evaluated_get(dg);xyz=x[start:start+n]
                ev.data.vertices.foreach_get('co',xyz.ravel())
                m=np.asarray(ev.matrix_world,dtype='f')
                xyz[:]=xyz@m[:3,:3].T+m[:3,3]
            low=float(x[:,2].min());floor=min(floor,low);top=max(top,low)
            if frame in samples:poses[f'{name}@{frame}']=x.copy()
            if tier=='10m':continue
            trees={key:BVHTree.FromPolygons(x[ids].tolist(),fs,all_triangles=True) for key,(ids,fs) in compact.items()}
            for pair in row['crossings']:
                a,b=pair.split(' / ');c=sum(len(trees[a].overlap(t)) for t in fixtures[b]) if b in fixtures else len(trees[a].overlap(trees[b]))
                if c:hits.setdefault(pair,[]).append(frame)
        results[name]={'frames':last+1,'pairs':len(row['crossings']),'lowest_mm':[round(1000*floor,4),round(1000*top,4)],'crossing_frames':hits if tier!='10m' else {p:f for p,f in row['crossings'].items() if f}}
    assert len(results)==5 and np.isfinite(x).all()
    np.savez(out/f'{k}-{tier}.npz',faces=np.vstack(tri),rgb=np.vstack(rgb),**poses)
    res={'sha256':sha(path),'contact_source':'production/poses/'+k+'.json' if tier=='10m' else 'Blender BVH on exported triangles by _SECTION','section_triangles':sizes,'clips':results}
    (out/f'{k}-{tier}.json').write_text(json.dumps(res))
    print('CONTACT',k,tier,[a['crossing_frames'].keys() for a in results.values()],flush=True)
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
for k in args[1:]:
    checks=json.loads((root/'production/poses'/(k+'.json')).read_text())
    for tier in ('120m','40m','10m'):
        path=root/('rigged' if tier=='10m' else 'lod/'+tier)/(k+'.glb')
        prev=out/f'{k}-{tier}.json'
        if prev.exists() and json.loads(prev.read_text())['sha256']==sha(path) and prev.with_suffix('.npz').exists():continue
        probe(k,tier,out,checks)
