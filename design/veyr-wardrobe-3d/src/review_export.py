"""Re-import a wardrobe GLB. Render exported poses and measure named intersections."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from build import setup, render
from check_fox_men import CLEAR

ROOT=SRC.parent
CLEAR['722'].append(('riding skirt','heeled boot'))
CLEAR.update({
    '113':[('Hood with two open side gussets','tapered ear'),('Pointed school cape','fingers'),('Mittens and safety cords','fingers')],
    '123':[('Riding hat','tapered ear'),('Loop fastenings','plait and tie'),('Loop fastenings','fingers')],
    '133':[('Front striped picking apron','fingers'),('Rear striped picking apron','fingers')],
    '143':[('Hood with two open side gussets','tapered ear'),('Diagonal rain cape','boot and bindings'),('Loop fastenings','plait and tie')]
})


def inspect(code, sheet=True, *, action_fraction=.5, suffix='', spacing=1.46):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    assert objects
    actions={a.name:a for a in bpy.data.actions}
    action=next(n for n in actions if n.startswith('action_'))
    for track in rig.animation_data.nla_tracks:track.mute=True
    report={}
    snapshots=[]
    if code in ('V115','V215','V315','V415'):
        from check_fox_variations import CASES
        pairs=CASES[code].copy()
        if code=='V315':
            pairs.append(('Front apron','banquet skirt'))
    elif code in ('812','822','832','842'):
        from check_bear_men import TESTS
        pairs=TESTS[code]
    else:
        pairs=CLEAR[code]
    for name in ['idle-loop','walk-loop','run-loop','turn',action]:
        a=actions[name]
        rig.animation_data.action=a
        if hasattr(a,'slots') and len(a.slots):
            rig.animation_data.action_slot=a.slots[0]
        end=round(a.frame_range[1])
        chosen=round(end*{'idle-loop':.25,'walk-loop':.50,'run-loop':.33,'turn':.42}.get(name,action_fraction))
        low,high=100,-100
        brush_low=(100,None)
        collisions={x+' / '+y:[] for x,y in pairs}
        for frame in sorted(set(range(0,end+1,1 if "--every-frame" in sys.argv else 2))|{chosen,end}):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            mesh={o.name:o.evaluated_get(graph) for o in objects}
            cache={}
            def tree(part):
                if part not in cache:
                    targets=[mesh[part]] if part in mesh else [mesh[side+' '+part] for side in ('Left','Right')]
                    verts,faces=[],[]
                    for obj in targets:
                        n=len(verts)
                        verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
                        faces.extend(tuple(n+i for i in t.vertices) for t in obj.data.loop_triangles)
                    cache[part]=BVHTree.FromPolygons(verts,faces,all_triangles=True)
                return cache[part]
            for x,y in pairs:
                overlaps=tree(x).overlap(tree(y))
                if overlaps:collisions[x+' / '+y].append([frame,len(overlaps)])
            boots=[ob for ob in mesh.values() if 'boot' in ob.name.lower() or 'sole' in ob.name.lower() or 'clog' in ob.name.lower()]
            if boots:
                ground=min((ob.matrix_world@v.co).z for ob in boots for v in ob.data.vertices)
                low,high=min(low,ground),max(high,ground)
            if 'White tipped brush' in mesh:
                brush=mesh['White tipped brush']
                height=min((brush.matrix_world@v.co).z for v in brush.data.vertices)
                brush_low=min(brush_low,(height,frame))
            if frame==chosen and sheet:
                snapshots.append([(bpy.data.meshes.new_from_object(o,depsgraph=graph),o.matrix_world.copy()) for o in mesh.values()])
        report[name]=dict(last_frame=end,render_frame=chosen,lowest_sole_m=[round(low,4),round(high,4)] if boots else None,
                          crossings=collisions)
        if brush_low[1] is not None:
            report[name]['brush_floor_mm']=[round(brush_low[0]*1000,2),brush_low[1]]
            print('BRUSH',code,name,report[name]['brush_floor_mm'],flush=True)
        print('POSE',code,name,{k:len(v) for k,v in collisions.items() if v},report[name]['lowest_sole_m'],flush=True)
    dest=ROOT/'production'/'poses'
    dest.mkdir(parents=True,exist_ok=True)
    (dest/(code+suffix+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    if not sheet:return
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    bear=code in ('812','822','832','842')
    for i,(snapshot,angle) in enumerate(zip(snapshots+snapshots[-1:]*2,[-15,-52,80,-13,0,90,180])):
        transform=Matrix.Translation(((i-3)*(1.60 if bear else spacing),0,0))@Matrix.Rotation(math.radians(angle),4,'Z')
        for data,world in snapshot:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=transform@world
    if spacing!=1.46:
        setup(round(2548*spacing/1.46),575,7*spacing,.97,.045,16)
    elif bear:
        setup(2380,545,11.28,1.10,.045,16)
        scene.cycles.samples=6
    else:
        setup(2548,575,10.22,.97,.045,16)
    if '--fast' in sys.argv:
        scene.cycles.samples=6
        scene.cycles.max_bounces=2
        scene.render.resolution_percentage=80
    render(dest/(code+suffix+'.png'))


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code,'--measure' not in args)
