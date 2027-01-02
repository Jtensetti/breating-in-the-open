"""Inspect the re-imported Willowmere GLBs. Named collisions and selected poses.

    blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/review_elf_women.py -- --every-frame --fast V101 V201 V301 V401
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
from check_elf_women import TESTS, LOWER, UPPER, EAR, MAP, HAND, TOOL, FAN

EXTRA={
    'V101': [('Left index',TOOL),('Left thumb',TOOL),('Left middle',TOOL),('Left ring',TOOL),('Left little',TOOL),
              ('Left index',MAP),('Left middle',MAP),('Left ring',MAP),('Left little',MAP),('Left thumb',MAP)],
    'V201': [('Right hand','Left hand'),('Ochre brim',UPPER)],
    'V301': [('Left shoulder plait','Berry wreath'),(EAR,'Right hand'),('Right hand','Cheeks and nose bridge'),
             ('embroidered point','Gathered skirt')],
    'V401': [('Right bell sleeve','Plum train'),('Right trailing sleeve','Left hand')]
}


def probe(code):
    """Measure the exported shoe geometry and prop positions at 30 Hz."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(review.ROOT/'rigged'/(code+'.glb')))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    stair=BVHTree.FromPolygons(
        [(x,y,z) for z in (0.,.16975) for y in (-.637,-.245) for x in (-.24,.24)],
        [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(2,6,7,3),(0,4,6,2)])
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
        for frame in range(last+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            meshes={o.name:o.evaluated_get(graph) for o in parts}
            shoes=[min(p.z for p in pts(k+' shoe')) for k in ('Left','Right')]
            ground.append(min(shoes))
            if code=='V401':
                track('train z',min(p.z for p in pts('Plum train')))
                track('sleeve z',min(p.z for p in pts('Right trailing sleeve')))
            if not action.name.startswith('action_'):continue
            if code=='V101':
                board=tree(MAP)
                if frame==32:
                    track('map to knee',distance(MAP,tree(LOWER)))
                    for part in ('Left index','Left thumb','Left middle','Left hand'):
                        track(part+' to map',distance(part,board))
                    print('EDGE',code,{k:[tuple(round(min(p[i] for p in pts(k))*1000) for i in range(3)),
                        tuple(round(max(p[i] for p in pts(k))*1000) for i in range(3))] for k in
                        (MAP,'Left index','Left thumb','Left middle','Left hand',TOOL)},flush=True)
                track('map to tool',distance(TOOL,board))
            if code=='V201':
                jacket=pts('Jacket point')
                rear=min([p for p in jacket if p.y>0],key=lambda p:p.z)
                yoke=max([p for p in pts('Scalloped yoke') if p.y>0 and abs(p.x)<.009],key=lambda p:p.z)
                track('jacket to yoke rim',(rear-yoke).length)
                track('centre offset',abs(rear.x-yoke.x))
            if code=='V301':
                end=min(pts('Left shoulder plait'),key=lambda p:p.z)
                point=joint('chest').inverted()@end
                track('plait lateral',point.x)
                track('plait facing',end.y-joint('chest').translation.y)
                track('cherry to wreath',distance('Cherry 06',tree('Berry wreath')))
                if frame>=39:track('cherry to hand',distance('Cherry 06',tree('Right hand')))
            if code=='V401':
                for name in ('Left shoe','Right shoe','Plum train','Right trailing sleeve'):
                    overlap=tree(name).overlap(stair)
                    track('stair crossings x 1000',len(overlap))
                    if overlap:print('RISER_CONTACT',name,frame,len(overlap),flush=True)
                for side,h in zip(('Left','Right'),shoes):
                    track(side+' sole',h)
                    ahead=[p.z-.082*1.866/.9 for p in pts(side+' shoe') if p.y<-.245]
                    if ahead:track('stair gap',min(ahead))
                for garment in ('Plum train','Right trailing sleeve'):
                    edges=[p.z-.082*1.866/.9 for p in pts(garment) if p.y<-.245 and abs(p.x)<.24]
                    if edges:
                        track(garment+' over stair',min(edges))
                        if min(edges)<0:print('RISER',frame,min(edges),flush=True)
                crest=joint('fan').to_quaternion()
                up=crest@V((0,1,0))
                track('fan z component x 1000',up.z)
        soles[action.name]=[round(min(ground),4),round(max(ground),4)]
    print('FIT',code,{k:(min(v),max(v),v[0],v[-1]) for k,v in measures.items()},flush=True)
    return soles


def inspect(code,sheet=True):
    soles=probe(code)
    if '--probe' in sys.argv:return True
    review.CLEAR[code]=TESTS[code]+EXTRA[code]
    # The proxy stair is a study prop, recorded only in the review sheet.
    setup=review.setup
    def with_step(*args):
        pitch=1.46
        if code=='V401':
            pitch=1.92
            for copy in bpy.context.scene.objects:
                if copy.name.startswith('Review'):
                    copy.location.x+=round(copy.location.x/1.46)*(pitch-1.46)
            args=(3060,566,7*pitch,1.,.045,16)
        lights=setup(*args)
        if code=='V401':
            from form import _material
            stone=_material('716c64')
            for i in range(3):
                frame=Matrix.Translation(((i+1)*pitch,0,0))@Matrix.Rotation(math.radians(i*90),4,'Z')
                bpy.ops.mesh.primitive_cube_add(size=1)
                cube=bpy.context.object
                cube.matrix_world=frame@Matrix.Translation((0,-.441,.085))@Matrix.Diagonal((.48,.392,.17,1.))
                cube.data.materials.append(stone)
        return lights
    review.setup=with_step
    try:review.inspect(code,sheet)
    finally:review.setup=setup
    path=review.ROOT/'production'/'poses'/(code+'.json')
    result=json.loads(path.read_text())
    # The common code searches for boot names. These studies name the full
    # footwear "shoe" and keep the high boot embroidery in another section.
    for name,pair in soles.items():result[name]['lowest_sole_m']=pair
    path.write_text(json.dumps(result,indent=2)+'\n')
    return all(not any(clip['crossings'].values()) for clip in result.values())


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if not all([inspect(code,'--measure' not in args) for code in args if not code.startswith('-')]):
        raise RuntimeError('Garment contact detected on exported clips')
