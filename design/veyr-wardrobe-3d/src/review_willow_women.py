"""Re-import and inspect the first four Willowmere women.

    blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/review_willow_women.py -- 111 121 131 141 --every-frame --fast
"""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_elf_women import EAR, HAND, SHOE, UPPER, LOWER

TESTS={
 '111':[(EAR,'Storm collar'),(EAR,'Top flap'),(EAR,'Silver braid'),
        ('Silver braid','Canvas pack'),('Silver braid','Top flap'),('Silver braid','Harness Y'),
        ('Canvas pack',HAND),('Top flap',HAND),('Canvas pack',LOWER),('field pocket',HAND),
        ('Left shoe','Right calf wraps'),('Right shoe','Left calf wraps'),('Left shoe','Right shoe')],
 '121':[(EAR,'Flax hat'),(EAR,'Rust ribbons'),(EAR,'Ribbon knot'),
        ('Rust ribbons',UPPER),('Rust ribbons',HAND),('Rust ribbons','dance coat'),
        ('dance coat',SHOE),('dance coat',LOWER),('dance coat',HAND),
        ('Left shoe','Right shoe'),('hip cord',HAND)],
 '131':[(EAR,'gathered cuff'),('Copper fall','Harvest apron'),('Copper fall',HAND),
        ('Wine skirt',LOWER),('Wine skirt',HAND),('Wine skirt','Left shoe'),('Wine skirt','Right shoe'),
        ('Wine skirt','foot binding'),('Harvest apron',HAND),('Harvest apron',LOWER),
        ('Left hip knot',HAND),('Left shoe','Right shoe')],
 '141':[(EAR,'Indigo mantle'),(EAR,'Reed sickle'),('White plaits','Indigo mantle'),
        ('Indigo mantle','Reed sickle'),('Indigo mantle',HAND),('Reed sickle','Left hand'),
        ('Reed sickle','Wading wrap'),('Reed sickle','Sash ends'),('Reed sickle',LOWER),
        ('Reed sickle','Saffron waist'),('Reed sickle','Cheeks and nose bridge'),
        ('Wading wrap',LOWER),('Wading wrap',HAND),('Wading wrap',SHOE),
        ('Saffron waist',HAND),('Sash ends',HAND),('Left shoe','Right shoe')]
}

def probe(code):
    """Check the moving support surfaces, tool and hair on the exported bones."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(review.ROOT/'rigged'/(code+'.glb')))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    soles={}
    measures={}
    def track(key,value):
        measures.setdefault(key,[]).append(round(value*1000,3))
    def pts(key):
        o=meshes[key]
        return [o.matrix_world@v.co for v in o.data.vertices]
    def tree(key):
        o=meshes[key]
        return BVHTree.FromPolygons(pts(key),[t.vertices[:] for t in o.data.loop_triangles],all_triangles=True)
    def distance(piece,target):
        return min(target.find_nearest(v)[3] for v in pts(piece))
    def joint(name):
        return rig.matrix_world@rig.pose.bones[name].matrix
    for action in bpy.data.actions:
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        last=round(action.frame_range[1])
        ground=[]
        yaw=0
        for frame in range(last+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            meshes={o.name:o.evaluated_get(graph) for o in parts}
            shoes=[min(p.z for p in pts(k+' shoe')) for k in ('Left','Right')]
            ground.append(min(shoes))
            if code=='121':
                for side in ('Left','Right'):
                    height=min(p.z for p in pts(side+' dance coat'))
                    track(action.name+' '+side+' hem',height)
                    if height<0:
                        raise ValueError(f'{action.name} frame {frame} {side} hem below floor {height}')
            if not action.name.startswith('action_'):continue
            if code in ('121','131'):
                axis=joint('hips').to_3x3()@V((1,0,0))
                angle=math.atan2(axis.y,axis.x)
                if frame:yaw+=math.remainder(angle-prev,2*math.pi)
                prev=angle
                track('turn deg',math.degrees(yaw)/1000)
            if code=='111':
                chest=joint('chest').inverted()
                pack=chest@pts('Canvas pack')[0]
                braid=min(pts('Silver braid'),key=lambda p:p.z)
                if not frame:first=pack
                track('pack drift',(pack-first).length)
                track('braid lateral',(chest@braid).x)
                track('braid clearance',distance('Silver braid',tree('Top flap')))
                track('uphill step',shoes[0])
                track('planted boot',shoes[1])
            if code=='121':
                track('ribbon to left ear',distance('Rust ribbons',tree('Left long ear')))
                track('ribbon to right ear',distance('Rust ribbons',tree('Right long ear')))
                track('boot span',(joint('foot.L').translation-joint('foot.R').translation).length)
                if frame<=11:
                    ptsseat=[p.z for p in pts(LOWER) if abs(p.x)<.082 and abs(p.y)<.13]
                    track('seat bottom',min(ptsseat))
                for side in ('Left','Right'):
                    coat=pts(side+' dance coat')
                    track(side+' coat floor',min(p.z for p in coat))
                    track(side+' edge scale',joint('lower.'+side[0]).to_scale().x/1000)
            if code=='131':
                pin=joint('hips').inverted()@pts('Left hip knot')[0]
                if not frame:first=pin
                track('knot drift',(pin-first).length)
                rear=tree('Wine skirt')
                for side in ('Left','Right'):
                    ankle=joint('foot.'+side[0]).translation
                    forward=joint('toe.'+side[0]).translation-ankle
                    forward.z=0
                    forward.normalize()
                    foot=[p for p in pts(side+' shoe') if (p-ankle).dot(forward)<-.022]
                    track(side+' heel to skirt',min(rear.find_nearest(p)[3] for p in foot))
            if code=='141':
                sash=joint('hips').inverted()@pts('Saffron waist')[0]
                if not frame:first=sash
                track('sash drift',(sash-first).length)
                if 20<=frame<=46:
                    shoulder=joint('upper_arm.R').translation
                    hand=joint('hand.R').translation
                    haft=joint('sickle').translation
                    track('wrist to shoulder z',hand.z-shoulder.z)
                    track('handle to shoulder z',haft.z-shoulder.z)
                    track('handle x',haft.x)
                track('wading stride',shoes[1])
        soles[action.name]=[round(min(ground),4),round(max(ground),4)]
    print('FIT',code,{k:(min(v),max(v),v[0],v[-1]) for k,v in measures.items()},flush=True)
    return soles

def studio(code):
    """Show the same review poses, leaving space for the mounted train."""
    original=review.setup
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        pitch={'111':1.46,'121':1.97,'131':1.61,'141':1.98}[code]
        count=8 if code=='121' else 7
        shift=(7-count)*.5*pitch
        for copy in scene.objects:
            index=round(copy.location.x/1.46)
            if code=='131' and index>=1:
                origin=Matrix.Translation((index*1.46,0,0))
                copy.matrix_world=origin@Matrix.Rotation(math.pi,4,'Z')@origin.inverted()@copy.matrix_world
            copy.location.x+=index*(pitch-1.46)+shift
        if code=='121':
            # Include the turn as well as the three views over the seat.
            bpy.ops.import_scene.gltf(filepath=str(review.ROOT/'rigged'/(code+'.glb')))
            rig,=[o for o in scene.objects if o.type=='ARMATURE']
            for track in rig.animation_data.nla_tracks:track.mute=True
            action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
            rig.animation_data.action=action
            rig.animation_data.action_slot=action.slots[0]
            scene.frame_set(46)
            top=rig
            while top.parent:top=top.parent
            top.location.x+=3.5*pitch
        lights=original(round(width*pitch*count/10.22),height,pitch*count,z,tilt,samples)
        if code in ('111','121'):
            from form import _material
            material=_material('d5d8d1' if code=='111' else '563628')
            for i in range(3):
                frame=Matrix.Translation(((i+1)*pitch+shift,0,0))@Matrix.Rotation(math.radians(i*90),4,'Z')
                bpy.ops.mesh.primitive_cube_add(size=1)
                cube=bpy.context.object
                if code=='111':
                    position=(.166,-.466,.1609)
                    size=(.32,.414,.3218,1.)
                else:
                    position=(0,0,.4645)
                    size=(.164,.26,.09,1.)
                cube.matrix_world=frame@Matrix.Translation(position)@Matrix.Diagonal(size)
                cube.data.materials.append(material)
        return lights
    return setup



def inspect(code,sheet=True):
    soles=probe(code)
    if '--probe' in sys.argv:return True
    review.CLEAR[code]=TESTS[code]
    original=review.setup
    review.setup=studio(code)
    try:review.inspect(code,sheet,action_fraction=.14 if code=='121' else .5)
    finally:review.setup=original
    path=review.ROOT/'production'/'poses'/(code+'.json')
    result=json.loads(path.read_text())
    for name,pair in soles.items():result[name]['lowest_sole_m']=pair
    path.write_text(json.dumps(result,indent=2)+'\n')
    return all(not any(clip['crossings'].values()) for clip in result.values())


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if not all([inspect(code,'--measure' not in args) for code in args if not code.startswith('-')]):
        raise RuntimeError('Garment contact detected on exported clips')
