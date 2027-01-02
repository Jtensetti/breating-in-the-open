"""Measure the actual imported left glove pinch on both hood states.
Also sample the intermediate Clearance path and forward aperture rays.
No whole-character cloth/weather claim: these are selected exact surfaces.
"""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_423 import load
GROUPS=('Shell mask','Folding hood','Left obsidian eye','Right obsidian eye','Left fingers','First horn button')
def probe(tier,path):
    scene,rig,parts=load(path)
    hood=next(o for o in parts if o.data.shape_keys)
    keys=hood.data.shape_keys.key_blocks
    action=bpy.data.actions['action_423_button'];rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    mapping={};digits={k:[] for k in ('pinch','finger')}
    for ob in parts:
        current={};mapping[ob.name]=current
        tag=ob.data.attributes.get('_SECTION');labels=json.loads(ob['source_sections']) if tag else {}
        for tri in ob.data.loop_triangles:
            n=labels[str(round(tag.data[tri.vertices[0]].value))] if tag else ob.name.split('.')[0]
            if n in GROUPS:current.setdefault(n,[]).append(tuple(tri.vertices))
        if 'Left fingers' in current:
            ids={v for t in current['Left fingers'] for v in t}
            for k in digits:
                group=ob.vertex_groups[k].index
                digits[k].extend((ob.name,i) for i in ids if any(g.group==group and g.weight>.65 for g in ob.data.vertices[i].groups))
    assert min(len(v) for v in digits.values())>0,(tier,digits)
    def sample(frame,lower,clear,rays=False):
        scene.frame_set(frame)
        keys['Lowered'].value=lower;keys['Clearance'].value=clear
        bpy.context.view_layer.update();graph=bpy.context.evaluated_depsgraph_get()
        points={n:[] for n in GROUPS};faces={n:[] for n in GROUPS};coords={}
        for ob in parts:
            ev=ob.evaluated_get(graph);coords[ob.name]=[ev.matrix_world@v.co for v in ev.data.vertices]
            for n,tris in mapping[ob.name].items():
                ids=sorted({i for t in tris for i in t});remap={i:j for j,i in enumerate(ids)}
                off=len(points[n]);points[n].extend(coords[ob.name][i] for i in ids)
                faces[n].extend(tuple(remap[i]+off for i in t) for t in tris)
        trees={k:BVHTree.FromPolygons(points[k],faces[k],all_triangles=True) for k in points}
        def pair(a,b):
            return len(trees[a].overlap(trees[b]))
        def gap(a,pts):
            return 1000*min(trees[a].find_nearest(v)[3] for v in pts)
        row={'frame':frame,'lowered':lower,'clearance':clear,'mask_hood_overlaps':pair('Shell mask','Folding hood'),
            'mask_hood_gap_mm':round(gap('Folding hood',points['Shell mask']),5),'hand_hood_overlaps':pair('Left fingers','Folding hood'),
            'button_hood_overlaps':pair('First horn button','Folding hood'),'button_hand_overlaps':pair('First horn button','Left fingers'),
            'thumb_gap_mm':round(gap('First horn button',[coords[ob][i] for ob,i in digits['pinch']]),5),
            'finger_gap_mm':round(gap('First horn button',[coords[ob][i] for ob,i in digits['finger']]),5)}
        if rays:
            eye_front=rig.matrix_world@rig.pose.bones['head'].matrix@rig.pose.bones['head'].bone.matrix_local.inverted()@rig.matrix_world.inverted()
            front=(eye_front.to_3x3()@Vector((0,-1,0))).normalized()
            eyes={}
            for n in ('Left obsidian eye','Right obsidian eye'):
                probes=[sum((points[n][i] for i in t),Vector())/3 for t in faces[n]]
                eyes[n]={'samples':len(probes),'clear_mask_and_hood':sum(all(trees[k].ray_cast(v+front*.0001,front,.2)[0] is None for k in ('Shell mask','Folding hood')) for v in probes)}
            row['eye_front_rays']=eyes
        return row
    rows=[sample(frame,low,clear,frame in (0,38)) for frame in range(65) for low,clear in ((0,0),(0,1),(1,0))]
    transitions=[sample(frame,max(0,2*w-1),1-abs(2*w-1),True) for frame in (0,38) for w in [i/20 for i in range(21)]]
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'digit_vertices':{k:len(v) for k,v in digits.items()},'states':rows,'transitions':transitions}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    report={label:probe(label,ROOT/('rigged/423.glb' if label=='10m' else f'lod/{label}/423.glb')) for label in args}
    (ROOT/'lod/evidence/423-hood.json').write_text(json.dumps(report,indent=2)+'\n')
    for label,r in report.items():
        rows=r['states'];tr=r['transitions'];hold=[v for v in rows if 36<=v['frame']<=39]
        print('HOOD',label,'digits',r['digit_vertices'],'hold max',max(max(v['thumb_gap_mm'],v['finger_gap_mm']) for v in hold),
        'overlaps', {k:sum(bool(v[k]) for v in rows) for k in ('mask_hood_overlaps','hand_hood_overlaps','button_hood_overlaps','button_hand_overlaps')},
        'transition', {k:sum(bool(v[k]) for v in tr) for k in ('mask_hood_overlaps','hand_hood_overlaps','button_hood_overlaps','button_hand_overlaps')},flush=True)
