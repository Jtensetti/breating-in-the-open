"""Reimport each child distance cut and measure the actual apron scoop.
Classify merged apron/corner and rear panel triangles by skin ownership.
Identify finger triangles by proximity to the accepted rest-shape fingers,
rather than treating the entire sleeve as a finger contact surface.
"""
from pathlib import Path
import bpy,json,hashlib
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/133-motion.json'
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    return scene,rig,parts
def surface(o):
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
        [tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
def finger_reference():
    _,_,parts=load(ROOT/'rigged/133.glb')
    p={o.name:o for o in parts}
    return {s:surface(p[s+' fingers']) for s in ('Left','Right')},surface(p['Joined shoulders sleeves wrists and palms'])
def probe(path,refs,palm):
    scene,rig,parts=load(path)
    groups={}
    for o in parts:
        front=[];rear=[];hands={s:[] for s in refs}
        for v in o.data.vertices:
            w={o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>0}
            front.append(sum(w.get(k,0.) for k in ('apron0','apron1','apron2','apron3','corner.L','corner.R')))
            rear.append(w.get('apron_back',0.))
            p=o.matrix_world@v.co
            for side,ref in refs.items():
                handed=w.get('hand.'+side[0],0.)>.95
                hands[side].append(handed and ref.find_nearest(p)[-1] < palm.find_nearest(p)[-1]+.0001)
        groups[o.name]={
            'front':[tuple(t.vertices) for t in o.data.loop_triangles if min(front[i] for i in t.vertices)>.3],
            'rear':[tuple(t.vertices) for t in o.data.loop_triangles if min(rear[i] for i in t.vertices)>.3],
            **{s:[tuple(t.vertices) for t in o.data.loop_triangles if all(hands[s][i] for i in t.vertices)] for s in refs}
        }
        if o.name in ('Left fingers','Right fingers'):
            groups[o.name][o.name.split()[0]]=[tuple(t.vertices) for t in o.data.loop_triangles]
        if o.name=='Front striped picking apron':
            groups[o.name]['front']=[tuple(t.vertices) for t in o.data.loop_triangles]
        if o.name=='Rear striped picking apron':
            groups[o.name]['rear']=[tuple(t.vertices) for t in o.data.loop_triangles]
    counts={k:sum(len(v[k]) for v in groups.values()) for k in ('front','rear','Left','Right')}
    assert min(counts.values())>0,counts
    clips={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        floors=[];gaps={k:[] for k in refs};overlap={k:[] for k in gaps};rear_drift=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            ps={k:[] for k in counts};fs={k:[] for k in ps};floor=999
            for o in parts:
                ev=o.evaluated_get(graph)
                coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k in ps:
                    if groups[o.name][k]:
                        off=len(ps[k]);ps[k]+=coords;fs[k].extend(tuple(off+i for i in t) for t in groups[o.name][k])
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            floors.append(round(floor*1000,4))
            for s in refs:
                overlap[s].append(len(trees['front'].overlap(trees[s])))
                idx={i for t in fs[s] for i in t}
                gaps[s].append(round(min(trees['front'].find_nearest(ps[s][i])[-1] for i in idx)*1000,4))
            # The authored rear panel is hung from its waist joint.
            # Its hips-relative angle remains independent of the front lift.
            relation=rig.pose.bones['hips'].matrix.inverted()@rig.pose.bones['apron_back'].matrix
            if frame==0:start=relation.copy()
            rear_drift.append(round(relation.to_quaternion().rotation_difference(start.to_quaternion()).angle*180/3.141592653589793,6))
        clips[action.name]={'frames':len(floors),'floor_mm':[min(floors),max(floors)],
                            'rear_apron_relative_angular_excursion_deg':max(rear_drift)}
        for s in refs:
            clips[action.name][s]={'clearance_mm':[min(gaps[s]),max(gaps[s])],
              'overlap_frames':[i for i,n in enumerate(overlap[s]) if n>0],
              'overlap_max_pairs':max(overlap[s])}
            if action.name=='action_133_scoop':
                lift=gaps[s][17:48]
                clips[action.name][s]['lift_clearance_mm']=[min(lift),max(lift)]
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_group':counts,'clips':clips}
if __name__=='__main__':
    refs,palm=finger_reference()
    data={tier:probe(ROOT/p,refs,palm) for tier,p in [('10m','rigged/133.glb'),('40m','lod/40m/133.glb'),('120m','lod/120m/133.glb')]}
    OUT.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data))
