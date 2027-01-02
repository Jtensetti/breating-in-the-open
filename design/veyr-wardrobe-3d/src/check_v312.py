"""Evaluate every exported pose against the raised hood, working tails and a pedal fixture."""
import sys,json,hashlib
from pathlib import Path
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import review_export as r
r.CLEAR['V312']=[('Gathered hood','Ivory mask'),('Gathered hood','Horn mask seat'),('Gathered hood','Wild rose cheeks'),('Gathered hood','open ear'),('checked tail','leggings'),('Left checked tail','Right checked tail'),('checked tail','crescent hand'),('checked tail','soft shoe'),('pointed lapel','leggings'),('Left soft shoe','Right soft shoe'),('Left leggings','Right leggings')]

def pedal():
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    file=ROOT/'rigged/V312.glb';bpy.ops.import_scene.gltf(filepath=str(file))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    for track in rig.animation_data.nla_tracks:track.mute=True
    act=next(a for a in bpy.data.actions if a.name.startswith('action_'));rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
    result=[]
    for f in range(round(act.frame_range[1])+1):
        scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get()
        ob=bpy.data.objects['Right soft shoe'].evaluated_get(graph);shoe=[ob.matrix_world@v.co for v in ob.data.vertices]
        # An independently measured support under the forward third of the shoe.
        # Hinge stays on the floor; tread end is constrained to sole height.
        # This is a declared fixture, not a reconstruction of the unspecified organ.
        toe=min(v.y for v in shoe);foot=[v for v in shoe if v.y<toe+.095]
        h=min(v.z for v in foot);x=sum(v.x for v in foot)/len(foot);y=toe+.055
        pivot=V((x,y+.55,.012));tip=V((x,y,h-.003))
        verts=[]
        for p in (pivot,tip):
            for k in (-1,1):
                for z in (-.019,0):verts.append(p+V((k*.055,0,z)))
        faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        tree=BVHTree.FromPolygons(verts,faces)
        intersections=0;gap=10.
        for name in ('Left checked tail','Right checked tail','Left pointed lapel','Right pointed lapel'):
            ob=bpy.data.objects[name].evaluated_get(graph);points=[ob.matrix_world@v.co for v in ob.data.vertices]
            other=BVHTree.FromPolygons(points,[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
            intersections+=len(tree.overlap(other));gap=min(gap,min(tree.find_nearest(p)[3] for p in points))
        result.append({'frame':f,'tread_height_m':round(tip.z,4),'tail_fixture_gap_m':round(gap,4),'intersections':intersections})
    d={'id':'V312','asset_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'action':act.name,'fixture':'0.55 m pivot distance, 110 mm width, 19 mm thickness; moving tread end follows the measured toe sole, with 3 mm offset. A test fixture, separate from the character export.','frames':result,'min_clearance_m':min(r['tail_fixture_gap_m'] for r in result),'range_tread_m':[min(r['tread_height_m'] for r in result),max(r['tread_height_m'] for r in result)],'intersections':sum(r['intersections'] for r in result)}
    print('PEDAL',d['min_clearance_m'],d['range_tread_m'],d['intersections'],flush=True)
    (ROOT/'production/poses/V312-action.json').write_text(json.dumps(d,indent=2)+'\n')
if __name__=='__main__':
    r.inspect('V312',sheet='--no-sheet' not in sys.argv,action_fraction=.45)
    pedal()
