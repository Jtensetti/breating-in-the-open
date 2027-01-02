"""Inspect the exported motion of the Dry Nave women."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_actions import Frame
from build import setup as studio, look, render

review.CLEAR.update({
    '411':[('Right studded boot','Left studded boot'),('Ivory mask and carved ridges','Folded wool scarf'),
           ('Inlaid lenses','Open nape storm hood'),('Short canvas pack','speckled hand and crescent'),
           ('Short canvas pack','gathered trouser leg'),('Short canvas pack','sawtooth cuff'),
           ('Short canvas pack','quilted sleeve'),('Quilted guard coat','gathered trouser leg'),
           ('Quilted guard coat','riveted knee shell'),('Quilted guard coat','speckled hand and crescent'),
           ('Quilted guard coat','sawtooth cuff'),('star pocket','speckled hand and crescent'),
           ('star pocket','sawtooth cuff'),('star pocket','gathered trouser leg'),
           ('Front opening and lower lining','gathered trouser leg'),('riveted knee shell','studded boot')],
    '421':[('Right riding shoe','Left riding shoe'),('Ivory mask with open eye slits','Travel scarf'),
           ('Right embroidered swallow','Left embroidered swallow'),('embroidered swallow','breeches'),
           ('embroidered swallow','split coat skirt'),('embroidered swallow','forearm and moon hand'),
           ('embroidered swallow','boot shaft'),('split coat skirt','forearm and moon hand'),
           ('split coat skirt','breeches'),('split coat skirt','sprig cuff'),('split coat skirt','riding shoe'),
           ('split coat skirt','boot shaft'),('Chased belt buckle','forearm and moon hand'),
           ('Chased belt buckle','sprig cuff'),('riding shoe','forearm and moon hand')],
    '431':[('Right dance slipper','Left dance slipper'),('Pearl mask with raised brow','Saffron neck wrap'),
           ('Pearl mask with raised brow','Raised hood'),('Long striped underskirt','leg'),
           ('Long striped underskirt','dance slipper'),('Long striped underskirt','Crossed and lifted overskirt'),
           ('Long striped underskirt','speckled wrist and hand'),('Crossed and lifted overskirt','leg'),
           ('Crossed and lifted overskirt','speckled wrist and hand'),('Hip knot and fringed ends','leg'),
           ('Hip knot and fringed ends','Crossed and lifted overskirt'),
           ('Hip knot and fringed ends','speckled wrist and hand'),('Hip knot and fringed ends','brocade cuff'),
           ('Broad folded side sash','speckled wrist and hand'),('Jacket back flower','linen sleeve')],
    '441':[('Right bell slipper','Left bell slipper'),('Pierced porcelain mask','Gathered throat wraps'),
           ('Pierced porcelain mask','Lowered hood'),('Pierced porcelain mask','Bell clasp'),
           ('Lowered hood','ear'),('Inset eyes','Lowered hood'),('Leaf edged shoulder panel','crescent hand'),
           ('Leaf edged shoulder panel','speckled arm'),('Column skirt','Ankles'),('Column skirt','bell slipper'),
           ('Sweeping robe overlap','Ankles'),('Sweeping robe overlap','Column skirt'),
           ('Column skirt','crescent hand'),('Sweeping robe overlap','crescent hand'),
           ('Knot and fringed ends','Column skirt'),('Knot and fringed ends','crescent hand'),
           ('Knot and fringed ends','flaring sleeve'),('Six horn toggles','crescent hand')]
})

BENCH=(.97,.78,.434)
START=.125


def setup(*args):
    studio(2415,509,10.22,.993,.04,16)
    scene=bpy.context.scene
    scene.cycles.samples=4
    scene.cycles.max_bounces=2
    if CURRENT=='411':
        from mathutils import Matrix
        from form import _material
        w,d,h=BENCH
        for i,degrees in ((4,0),(5,90),(6,180)):
            tr=Matrix.Translation(((i-3)*1.46,0,0))@Matrix.Rotation(math.radians(degrees),4,'Z')
            bpy.ops.mesh.primitive_cube_add(size=1,location=tr@V((0,START+d/2,h/2)))
            block=bpy.context.object
            block.rotation_euler.z=math.radians(degrees)
            block.scale=w,d,h
            block.data.materials.append(_material('8f8683'))


def mean(pts):
    return sum(pts,V())/len(pts)




def mounting_strip(rig,objects):
    """Render a separate rear perspective test with the camera six metres back."""
    from mathutils import Matrix
    scene=bpy.context.scene
    snapshots=[]
    for tick in (0,16,24,32,40,48,64):
        scene.frame_set(tick)
        graph=bpy.context.evaluated_depsgraph_get()
        meshes=[]
        for ob in objects:
            o=ob.evaluated_get(graph)
            meshes.append((bpy.data.meshes.new_from_object(o,depsgraph=graph),o.matrix_world.copy()))
        snapshots.append(meshes)
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    for i,meshes in enumerate(snapshots):
        tr=Matrix.Translation(((i-3)*1.29,0,0))@Matrix.Rotation(math.pi,4,'Z')
        for data,world in meshes:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=tr@world
    studio(1680,459,9.3,.96,.04,16)
    scene.cycles.samples=4
    scene.cycles.max_bounces=2
    camera=scene.camera
    camera.data.type='PERSP'
    camera.data.lens=23
    camera.location=(0,-6,1.51)
    look(camera,(0,0,.96))
    render(SRC.parent/'production'/'poses'/'421-rear.png')


def measure(code,sheet):
    # Re-open the binary independently so the contact report covers the
    # actual exported skin and the same frame interval used by the renderer.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    path=SRC.parent/'production'/'poses'/(code+'.json')
    pose=json.loads(path.read_text())
    series=[]
    data={}
    def basis(key):
        b=rig.pose.bones[key]
        return b.matrix@b.bone.matrix_local.inverted()
    def rest(name):
        obj=bpy.data.objects[name]
        return [obj.matrix_world@v.co for v in obj.data.vertices]
    if code=='411':
        from mathutils.bvhtree import BVHTree
        w,d,h=BENCH
        bench=BVHTree.FromPolygons([V((x,y,z)) for z in (0,h) for y in (START,START+d) for x in (-w/2,w/2)],
                          [(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
        data.update(bench_dimensions_m=BENCH,front_y_m=START)
    if code=='421':
        import numpy as np
        spreads={}
        def spread(pts):
            a=np.array([list(v) for v in pts])
            centred=a-a.mean(axis=0)
            s=np.linalg.svd(centred,compute_uv=False)
            return s[-1]/math.sqrt(len(pts))
        def area(pts):
            a=np.array([[p.x,p.z] for p in pts])
            s=np.linalg.svd(a-a.mean(axis=0),compute_uv=False)
            return s[0]*s[1]
        for side in ('Left','Right'):
            pts=rest(side+' embroidered swallow')
            spreads[side]=area(pts)
    if code=='431':
        # Follow the forward edge of each fold across the lateral stride.
        refs=[]
        for part in ('Long striped underskirt','Crossed and lifted overskirt'):
            pts=rest(part)
            i=min(range(len(pts)),key=lambda i:(pts[i]-V((.15,-.2,.51))).length)
            refs.append((part,i))
    soles={'411':'studded boot','421':'riding shoe','431':'dance slipper','441':'bell slipper'}
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floors.append(min(v.z for side in ('Left','Right') for v in frame.vertices(side+' '+soles[code])))
            if not name.startswith('action_'):continue
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            row=dict(hip_z_m=frame.bone('hips').z)
            if code=='411':
                parts=('Quilted guard coat','Short canvas pack','Left gathered trouser leg','Right gathered trouser leg')
                hit=sum(len(bench.overlap(frame.tree(n))) for n in parts)
                points=[p for p in frame.vertices(parts[0]) if START<=p.y<=START+d]
                row.update(bench_crossings=hit,back_gap_m=min(p.z for p in points)-h,
                           pack_gap_m=min(v.z for v in frame.vertices(parts[1]))-h)
            elif code=='421':
                pts={side:frame.vertices(side+' embroidered swallow') for side in spreads}
                row.update(smallest_projected_ratio=min(area(pts[k])/spreads[k] for k in spreads),
                           largest_plane_rms_m=max(spread(pts[k]) for k in spreads),
                           foot_out_m=-frame.bone('foot.R').x,
                           foot_forward_m=frame.bone('foot.R').y,
                           right_sole_m=min(v.z for v in frame.vertices('Right riding shoe')))
            elif code=='431':
                a,b=[frame.vertices(n)[i] for n,i in refs]
                row.update(ankle_span_m=frame.bone('foot.L').x-frame.bone('foot.R').x,
                           wrap_gap_m=gap('Crossed and lifted overskirt','Long striped underskirt'),
                           fold_landmark_span_m=(a-b).length)
            else:
                mask='Pierced porcelain mask'
                up=frame.axis('head')
                row.update(roll_degrees=math.degrees(math.atan2(up.x,up.z)),
                           mask_hood_gap_m=gap(mask,'Lowered hood'),
                           mask_wraps_gap_m=gap(mask,'Gathered throat wraps'))
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        samples=[row[key] for row in rows if row[key]!=None]
        return [round(f(samples),6) for f in (min,max)] if samples else None
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')
    if code=='421' and sheet:mounting_strip(rig,objects)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review.setup=setup
    for code in args:
        if code.startswith('-'):continue
        CURRENT=code
        review.inspect(code,'--measure' not in args,action_fraction=.88 if code=='411' else .5)
        measure(code,'--measure' not in args)
