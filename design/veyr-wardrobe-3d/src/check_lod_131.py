"""Reimport and sample the skinned skirt/foot clearance in every 131 LOD.

The outer cloth and foot triangles are identified from the actual mesh
bone ownership, so this follows the consolidated distance meshes too.
"""
from pathlib import Path
import bpy,json,hashlib
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/131-motion.json'
def probe(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    groups={};pinned={}
    for o in parts:
        cloth=[];feet=[];hand=[];hair=[];pinned[o.name]=[]
        for v in o.data.vertices:
            w={o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>0}
            if w.get('pin',0.)>.99:pinned[o.name].append(v.index)
            cloth.append(sum(w.get(k+'.'+side,0.) for k in ('front','lower','back','fall') for side in ('L','R')))
            foot=sum(w.get(k+'.'+side,0.) for k in ('shin','foot','toe') for side in ('L','R'))
            feet.append(foot if (o.matrix_world@v.co).z<.2 else 0)
            hand.append(sum(w.get(k,0.) for k in ('hand.L','hand.R')))
            hair.append(sum(w.get('hair'+str(i),0.) for i in range(4)))
        groups[o.name]={
            'cloth':[tuple(t.vertices) for t in o.data.loop_triangles if min(cloth[i] for i in t.vertices)>.5],
            'feet':[tuple(t.vertices) for t in o.data.loop_triangles if min(feet[i] for i in t.vertices)>.5],
            'hands':[tuple(t.vertices) for t in o.data.loop_triangles if min(hand[i] for i in t.vertices)>.5],
            'hair':[tuple(t.vertices) for t in o.data.loop_triangles if min(hair[i] for i in t.vertices)>.3],
        }
    clips={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        floors=[];gaps={k:[] for k in ('feet','hands','hair')};overlap={k:[] for k in gaps};pin_drift=[];knot_drift=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            ps={k:[] for k in ('cloth','feet','hands','hair')};fs={k:[] for k in ps};floor=999;knot=[]
            for o in parts:
                ev=o.evaluated_get(graph)
                coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                knot.extend(coords[i] for i in pinned[o.name])
                for k in ps:
                    if groups[o.name][k]:
                        off=len(ps[k]);ps[k]+=coords;fs[k].extend(tuple(off+i for i in t) for t in groups[o.name][k])
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            floors.append(round(floor*1000,4))
            for k in gaps:
                overlap[k].append(len(trees['cloth'].overlap(trees[k])))
                idx={i for t in fs[k] for i in t}
                gaps[k].append(round(min(trees['cloth'].find_nearest(ps[k][i])[-1] for i in idx)*1000,4))
            # The pinned gathering point stays in the hips' frame.
            pin=(rig.matrix_world@rig.pose.bones['hips'].matrix).inverted()@(rig.matrix_world@rig.pose.bones['pin'].head)
            if frame==0:start=pin
            pin_drift.append(round((pin-start).length*1000,4))
            inv=(rig.matrix_world@rig.pose.bones['hips'].matrix).inverted()
            assert knot, 'No pin-bound vertices'
            knot=[inv@p for p in knot]
            if frame==0:knot_start=knot
            knot_drift.append(round(1000*max((p-q).length for p,q in zip(knot,knot_start)),4))
        clips[action.name]={'frames':len(floors),'floor_mm': [min(floors),max(floors)],'pin_joint_drift_max_mm':max(pin_drift),'actual_knot_drift_max_mm':max(knot_drift)}
        for k in gaps:
            clips[action.name][k]={'clearance_mm':[min(gaps[k]),max(gaps[k])],
                'overlap_frames':[i for i,n in enumerate(overlap[k]) if n>0],
                'overlap_max_pairs':max(overlap[k])}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'pin_bound_vertices':sum(map(len,pinned.values())),'triangles_by_group':{k:sum(len(v[k]) for v in groups.values()) for k in ('cloth','feet','hands','hair')},'clips':clips}
if __name__=='__main__':
    data={tier:probe(ROOT/p) for tier,p in [('10m','rigged/131.glb'),('40m','lod/40m/131.glb'),('120m','lod/120m/131.glb')]}
    OUT.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data))
