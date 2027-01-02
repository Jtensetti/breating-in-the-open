"""Re-import and measure actual named 432 smooth apron sheet clearance and clothing contacts."""
from pathlib import Path
import bpy,sys,json,hashlib,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/432-motion.json'
# Intended stitched/laced panel-edge contacts are excluded from clearance pairs.
PAIRS=[(p,q) for p in ('Carrying face','Rear apron','side lacing') for q in
    ('gathered breeches','crescent hand','Knotted sash ends')]+[
    ('side lacing','Striped sash'),('Rust folded hood','Horn mask seat'),
    ('Horn mask seat','open ear'),('Rust folded hood','open ear'),
    ('Ivory mask','Rust folded hood'),('Right protective boot','Left protective boot'),
    ('Left crescent hand','Right crescent hand')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Left side lacing','Right side lacing'}
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    return scene,rig,parts
def probe(tier,path):
    scene,rig,parts=load(path)
    mapping={};rest={k:[] for k in GROUPS}
    for ob in parts:
        current={};mapping[ob.name]=current
        tag=ob.data.attributes.get('_SECTION')
        labels=json.loads(ob['source_sections']) if tag else {}
        for face in ob.data.loop_triangles:
            idx=tuple(face.vertices)
            if tag:
                values={round(tag.data[i].value) for i in idx}
                assert len(values)==1,(tier,ob.name,idx,values)
                name=labels[str(values.pop())]
            else:name=ob.name.split('.')[0]
            for k in GROUPS:
                if name==k or (name.endswith(k)):current.setdefault(k,[]).append(idx)
    # Compact per-section indexing avoids duplication and nearest distance to irrelevant vertices.
    compact={}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    assert min(counts.values())>0,counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in GROUPS};fs={k:[] for k in GROUPS}
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,tri in mapping[ob.name].items():
                    ids,tr=compact[ob.name,k];off=len(ps[k]);ps[k].extend(coords[i] for i in ids)
                    fs[k].extend(tuple(i+off for i in t) for t in tr)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in GROUPS}
            for a,b in PAIRS:
                n=len(trees[a].overlap(trees[b]));m=record[a+'/'+b]
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
            # The copper sheet sits against the smooth carrying surface.
            # Define the tangent plane from its foremost sample along body-local -Y,
            # carried by the animated hips orientation (not world fixed during the turn).
            # The sheet extends to infinity for a conservative side-fastening clearance.
            hips=rig.pose.bones['hips']
            forward=(rig.matrix_world @ hips.matrix @ hips.bone.matrix_local.inverted()).to_3x3()@Vector((0,-1,0))
            forward.normalize()
            bearing=max(ps['Carrying face'],key=lambda p:forward.dot(p))
            plane=forward.dot(bearing)
            # Finite, tangible collision fixture: 600 x 420 mm, two triangles in
            # the tangent plane, centred on the sampled bearing point.
            upward=(rig.matrix_world @ hips.matrix @ hips.bone.matrix_local.inverted()).to_3x3()@Vector((0,0,1))
            right=upward.cross(forward).normalized()
            upward=forward.cross(right).normalized()
            corners=[bearing+a*right+b*upward for a,b in ((-.3,-.21),(.3,-.21),(.3,.21),(-.3,.21))]
            sheet=BVHTree.FromPolygons(corners,[(0,1,2),(0,2,3)],all_triangles=True)
            row={'frame':frame,'floor_mm':1000*floor,'plane_front_mm':1000*plane,
                'bearing_sheet_gap_mm':1000*sheet.find_nearest(bearing)[3]}
            for side in ('Left','Right'):
                setback=plane-max(forward.dot(p) for p in ps[side+' side lacing'])
                row[side+'_lacing_setback_mm']=1000*setback
                row[side+'_sheet_triangle_pairs']=len(sheet.overlap(trees[side+' side lacing']))
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_432_carry':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'sheet_fixture':{'width_m':.60,'height_m':.42,'motion':'continuous orientation from animated hips; translated per pose to maximal front projection on measured apron','contact':'two triangles centered at the sampled bearing point; conservative infinite-plane setback also calculated'},
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/432.glb' if tier=='10m' else f'lod/{tier}/432.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
