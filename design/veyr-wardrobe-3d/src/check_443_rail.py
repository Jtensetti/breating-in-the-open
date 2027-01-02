"""Re-import 443 and exercise both independent manual hood states over the full original rail action."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_443 import load,U
GROUPS=('Pale branch','Folding hood','Shell mask','Oiled half cape')
PAIRS=(('Pale branch','Folding hood'),('Shell mask','Folding hood'),('Oiled half cape','Folding hood'))
def probe(path):
    scene,rig,parts=load(path)
    hood=next(o for o in parts if o.data.shape_keys)
    keys=hood.data.shape_keys.key_blocks
    action=bpy.data.actions['action_443_rail'];rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    sections={}
    for ob in parts:
        tag=ob.data.attributes.get('_SECTION');labels=json.loads(ob['source_sections']) if tag else {}
        for face in ob.data.loop_triangles:
            idx=tuple(face.vertices)
            if tag:
                values={round(tag.data[i].value) for i in idx};assert len(values)==1
                name=labels[str(values.pop())]
            else:name=ob.name.split('.')[0]
            if name in GROUPS:sections.setdefault((ob.name,name),[]).append(idx)
    compact={}
    for name,tr in sections.items():
        ids=sorted({i for t in tr for i in t});remap={i:j for j,i in enumerate(ids)}
        compact[name]=(ids,[tuple(remap[i] for i in t) for t in tr])
    rows=[]
    for frame in range(round(action.frame_range[1])+1):
      scene.frame_set(frame)
      for lower,clear in ((0,0),(1,0)):
        keys['Lowered'].value=lower;keys['Clearance'].value=clear
        bpy.context.view_layer.update();graph=bpy.context.evaluated_depsgraph_get()
        points={n:[] for n in GROUPS};faces={n:[] for n in GROUPS}
        for (ob_name,name),(ids,tr) in compact.items():
            ev=bpy.data.objects[ob_name].evaluated_get(graph);off=len(points[name])
            points[name].extend(ev.matrix_world@ev.data.vertices[i].co for i in ids)
            faces[name].extend(tuple(i+off for i in t) for t in tr)
        tree={k:BVHTree.FromPolygons(points[k],faces[k],all_triangles=True) for k in points}
        rows.append({'frame':frame,'lowered':lower,'clearance':clear,'rail_gap_mm':1000*(min(v.z for v in points['Pale branch'])-565*U),
            'overlaps':{a+'/'+b:len(tree[a].overlap(tree[b])) for a,b in PAIRS}})
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rail_height_m':565*U,'states':rows,
      'summary':{'count':len(rows),'min_rail_gap_mm':min(r['rail_gap_mm'] for r in rows),
      'max_overlaps':{a+'/'+b:max(r['overlaps'][a+'/'+b] for r in rows) for a,b in PAIRS}}}
if __name__=='__main__':
    report={label:probe(ROOT/('rigged/443.glb' if label=='10m' else f'lod/{label}/443.glb')) for label in ('10m','40m','120m')}
    (ROOT/'lod/evidence/443-rail.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v['summary'] for k,v in report.items()})
