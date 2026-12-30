"""Reimport and sample floor contact and pack/braid response in each 111 LOD.

The pack and braid are reconstructed from the actual skinned GLB triangle
sets by bone influence, not assumed from the keyed transforms.
"""
from pathlib import Path
import bpy,json,hashlib
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/111-motion.json'
def probe(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    groups={}
    for o in parts:
        pack=[];hair=[]
        for v in o.data.vertices:
            w={o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>0}
            pack.append(w.get('pack',0.))
            hair.append(sum(w.get('hair'+str(i),0.) for i in range(4)))
        groups[o.name]={
            'pack':[tuple(t.vertices) for t in o.data.loop_triangles if min(pack[i] for i in t.vertices)>.5],
            'braid':[tuple(t.vertices) for t in o.data.loop_triangles if min(hair[i] for i in t.vertices)>.3],
        }
    clips={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        floors=[];braid_gaps=[];overlap=[];pack_drift=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            ps=[];pf=[];hs=[];hf=[]
            floor=999
            for o in parts:
                ev=o.evaluated_get(graph)
                coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                if groups[o.name]['pack']:
                    off=len(ps);ps+=coords;pf.extend(tuple(off+i for i in t) for t in groups[o.name]['pack'])
                if groups[o.name]['braid']:
                    off=len(hs);hs+=coords;hf.extend(tuple(off+i for i in t) for t in groups[o.name]['braid'])
            p=BVHTree.FromPolygons(ps,pf,all_triangles=True);h=BVHTree.FromPolygons(hs,hf,all_triangles=True)
            floors.append(round(floor*1000,4))
            overlap.append(len(p.overlap(h)))
            bidx={i for t in hf for i in t}
            braid_gaps.append(round(min(p.find_nearest(hs[i])[-1] for i in bidx)*1000,4))
            local=(rig.matrix_world@rig.pose.bones['chest'].matrix).inverted()@ps[pf[0][0]]
            if frame==0:start=local
            pack_drift.append(round((local-start).length*1000,4))
        clips[action.name]={'frames':len(floors),'floor_mm': [min(floors),max(floors)],'pack_drift_max_mm':max(pack_drift),
            'braid_pack_gap_mm':[min(braid_gaps),max(braid_gaps)],
            'braid_pack_overlap_frames':[i for i,n in enumerate(overlap) if n>0],
            'braid_pack_overlap_max_pairs':max(overlap)}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pack_triangles':sum(len(v['pack']) for v in groups.values()),'braid_triangles':sum(len(v['braid']) for v in groups.values()),'clips':clips}
if __name__=='__main__':
    data={tier:probe(ROOT/p) for tier,p in [('10m','rigged/111.glb'),('40m','lod/40m/111.glb'),('120m','lod/120m/111.glb')]}
    OUT.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data))
