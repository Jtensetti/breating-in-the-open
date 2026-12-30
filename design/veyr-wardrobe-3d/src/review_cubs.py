"""Re-import and inspect the four child Foxfolk GLBs without changing the studies."""
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review

CASES={
    '713':[('patterned mitten','stitched knee'),('White-tipped brush','snow boot'),
           ('Tail vent button tab','White-tipped brush'),('paw','stitched knee')],
    '723':[('boot turnup','paw'),('White-tipped brush','paddock boot'),
           ('White-tipped brush','Clover and daisy embroidery'),('paw','Wooden buttons')],
    '733':[('Blue striped apron','shoe'),('White-tipped brush','shoe'),
           ('Blue striped apron','paw'),('Left shoe','Right shoe')],
    '743':[('Left upright ear','Right upright ear'),('Brush through the centre vent','storm boot'),
           ('Saffron waist wraps','dark paw'),('dark paw','gathered trouser leg')]
}
review.CLEAR.update(CASES)


def gauges(code):
    """Use re-imported points in metres and the action's actual bind transforms."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(review.ROOT/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    values=[]
    cuffs={}
    for frame in range(65):
        scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        def points(name):
            obj=bpy.data.objects[name].evaluated_get(graph)
            return [obj.matrix_world@v.co for v in obj.data.vertices]
        def joint(name):
            return rig.matrix_world@rig.pose.bones[name].head
        if code=='733':
            if not 26<=frame<=38:continue
            apron=bpy.data.objects['Blue striped apron'].evaluated_get(graph)
            cloud=points('Blue striped apron')
            tree=BVHTree.FromPolygons(cloud,[tuple(t.vertices) for t in apron.data.loop_triangles],all_triangles=True)
            origin=points('Amber eyes')
            eye=sum(origin,V())/len(origin)
        for side,d in [('Left ','.L'),('Right ','.R')]:
            foot=joint('foot'+d)
            axis=(joint('shin'+d)-foot).normalized()
            def along(name):return [(v-foot).dot(axis) for v in points(name)]
            if code=='713':
                height=max(along(side+'snow boot'))
                coverage=height-min(along(side+'leg and cargo pocket'))
                values.append(coverage*1000)
                if frame==32:
                    pad=min(v.z for v in points(side+'stitched knee'))
                    print('CONTACT',code,side,'knee pad min z mm',round(pad*1000,1))
                    if side=='Right ':assert abs(pad)<=.003,(code,frame,pad)
            elif code=='723':
                height=max(along(side+'boot turnup'))
                if frame in (0,32):
                    cuffs[side,frame]=height
                    print('CONTACT',code,side,frame,'cuff above ankle mm',round(height*1000,1))
                if 13<=frame<=51:
                    trouser='Left tucked trouser' if d=='.L' else 'Gathered blue trousers'
                    values.append((height-min(along(trouser)))*1000)
            elif code=='733':
                shoe=points(side+'shoe')
                front=min(v.y for v in shoe)
                toe=max((v for v in shoe if v.y<=front+.025),key=lambda v:v.z)
                ray=toe-eye
                hit=tree.ray_cast(eye,ray.normalized(),ray.length)[0]
                values.append(int(hit is None))
            else:
                # The central seam lies at local x = 0 in head space.
                pose=rig.matrix_world@rig.pose.bones['head'].matrix
                rest=rig.data.bones['head'].matrix_local
                inverse=rest@pose.inverted()
                sign=1 if d=='.L' else -1
                values.append(1000*min(sign*(inverse@v).x for v in points(side+'upright ear')))
    if code=='733':
        print('CONTACT 733 visible toe rays',sum(values),'of',len(values))
        assert sum(values)==26
    else:
        print('CONTACT',code,'minimum axial overlap or ear offset in mm',round(min(values),2))
        assert min(values)>0
        if code=='723':
            for side in ('Left ','Right '):
                assert cuffs[side,32]-cuffs[side,0]>.04


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):
            if '--gauges' in args:gauges(code)
            else:review.inspect(code,'--measure' not in args)
