"""Probe named manual fold states after binary reimport; include mask sightline."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_433 import load
def probe(tier,path):
    scene,rig,parts=load(path)
    hood=next(o for o in parts if o.data.shape_keys)
    keys=hood.data.shape_keys.key_blocks
    action=bpy.data.actions['action_433_climb'];rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    rows=[]
    for frame in (0,24,58):
      scene.frame_set(frame)
      for lower,clear in ((0,0),(0,1),(1,0)):
        keys['Lowered'].value=lower;keys['Clearance'].value=clear
        bpy.context.view_layer.update();graph=bpy.context.evaluated_depsgraph_get()
        points={};faces={}
        for ob in parts:
            ev=ob.evaluated_get(graph);tag=ob.data.attributes.get('_SECTION');labels=json.loads(ob['source_sections']) if tag else {}
            for tri in ob.data.loop_triangles:
                n=labels[str(round(tag.data[tri.vertices[0]].value))] if tag else ob.name.split('.')[0]
                if n not in ('Shell mask','Folding hood','Left obsidian eye','Right obsidian eye'):continue
                ps=points.setdefault(n,[]);fs=faces.setdefault(n,[]);off=len(ps)
                ps.extend(ev.matrix_world@ev.data.vertices[i].co for i in tri.vertices);fs.append((off,off+1,off+2))
        tree={k:BVHTree.FromPolygons(points[k],faces[k],all_triangles=True) for k in points}
        eye_front=rig.matrix_world@rig.pose.bones['head'].matrix@rig.pose.bones['head'].bone.matrix_local.inverted()@rig.matrix_world.inverted()
        front=(eye_front.to_3x3()@Vector((0,-1,0))).normalized()
        eyes={}
        for n in ('Left obsidian eye','Right obsidian eye'):
            probes=[sum((points[n][i] for i in t),Vector())/3 for t in faces[n]]
            # The face aperture is independent; inspect triangle-centre sightlines toward front.
            eyes[n]={'samples':len(probes),'clear_mask_and_hood':sum(all(tree[k].ray_cast(v+front*.0001,front,.2)[0] is None for k in ('Shell mask','Folding hood')) for v in probes)}
        rows.append({'frame':frame,'lowered':lower,'clearance':clear,'mask_hood_overlaps':len(tree['Shell mask'].overlap(tree['Folding hood'])),
            'mask_hood_gap_mm':1000*min(tree['Folding hood'].find_nearest(v)[3] for v in points['Shell mask']),'eye_front_rays':eyes})
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'states':rows}
if __name__=='__main__':
    report={label:probe(label,ROOT/('rigged/433.glb' if label=='10m' else f'lod/{label}/433.glb')) for label in ('10m','40m','120m')}
    (ROOT/'lod/evidence/433-hood.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
