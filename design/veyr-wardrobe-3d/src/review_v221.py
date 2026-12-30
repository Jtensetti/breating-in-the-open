"""Sample exported V221 seat, head travel and cloth clearance."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_ground import measure
review.CLEAR['V221']=[('Wound roll',w) for w in ('Market hood','Waistband','Breeches','full sleeve','hand','Gathered shirt','turned cuff')]+[(name,k) for name in ('Porcelain','Night crown','Face lining','lens','small ear','Brow ridges') for k in ('Market hood','Canvas peak','Ridge pins','Inner folds','Neck wrap')]+[('Left riding boot','Right riding boot'),('Left hand','Right hand'),('hand','Breeches'),('hand','Gathered shirt')]
review.inspect('V221',sheet='--measure' not in sys.argv,action_fraction=.5)
print('GROUND',json.dumps(measure('V221')))

# Re-import and measure seat-cantle gauge against actual deformed vertices.
# A cantle scaled to the rider: 0.30m wide, 0.17m fore/aft, 0.40m high.
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).resolve().parents[1]
bpy.ops.import_scene.gltf(filepath=str(root/'rigged/V221.glb'))
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
for track in rig.animation_data.nla_tracks:track.mute=True
a=bpy.data.actions['action_V221_saddle']
rig.animation_data.action=a
if len(a.slots):rig.animation_data.action_slot=a.slots[0]
unit=2.035780/910
# Cantle top just below the roll in the fitted seat, centred behind rider.
gauge=[[-67,43,160],[67,133,326]]
coords=[Vector((x*unit,y*unit,z*unit)) for x in (-67,67) for y in (43,133) for z in (160,326)]
tree=BVHTree.FromPolygons(coords,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
result={'bounds_m':[[round(t*unit,5) for t in b] for b in gauge],'frames':[],'scope':'Cantle clearance gauge only, not a production saddle or a mount.'}
for f in range(15,51):
    scene.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    zmin=10.; overlaps=0;n=0
    for o in scene.objects:
        if o.type!='MESH' or not (o.name in ('Wound roll','Tool flower') or o.name.endswith(('wound end','harness'))):continue
        ob=o.evaluated_get(dg)
        vs=[ob.matrix_world@v.co for v in ob.data.vertices]
        ts=[tuple(t.vertices) for t in ob.data.loop_triangles]
        overlaps+=len(tree.overlap(BVHTree.FromPolygons(vs,ts,all_triangles=True)))
        for v in vs:
            if -67*unit<=v.x<=67*unit and 43*unit<=v.y<=133*unit:
                n+=1;zmin=min(zmin,v.z-326*unit)
    result['frames'].append({'frame':f,'overlap_pairs':overlaps,'vertices_over_cantle':n,'minimum_vertical_gap_mm':round(zmin*1000,3) if n else None})
out=root/'production/poses/V221-saddle.json';out.write_text(json.dumps(result,indent=2)+'\n')
print('CANTLE',sum(r['overlap_pairs'] for r in result['frames']),min(r['minimum_vertical_gap_mm'] for r in result['frames'] if r['minimum_vertical_gap_mm'] is not None))

