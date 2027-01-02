"""Re-import and inspect the first four Willowmere men.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/review_willow_men.py -- 112 122 132 142 --every-frame --fast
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
 '112':[(EAR,'shoulder join'),(EAR,'Loose silver hair'),('Left front waistcoat','Right front waistcoat'),
        ('front waistcoat',HAND),('Left rope coil',HAND),('bellows pocket',HAND),
        ('Left shoe','Right calf wraps'),('Right shoe','Left calf wraps'),('Left shoe','Right shoe'),
        ('Left loose cord','Right hand'),('Left loose cord','Right calf wraps'),('Left loose cord','Left shoe')],
 '122':[(EAR,'Peaked cap'),(EAR,'Fleece'),(EAR,'rear plait'),(EAR,'shoulder plait'),
        ('rear plait','Fleece'),('shoulder plait','Fleece'),('shoulder plait','Fleece collar'),
        ('Inner robe',LOWER),('Inner robe',SHOE),('shoulder plait','Chest toggles'),('Diagonal overlap',UPPER),
        ('storm coat',SHOE),('storm coat',LOWER),('storm coat',HAND),('rearing horse',SHOE),
        ('Left shoe','Right shoe'),('Sash ends',HAND)],
 '132':[(EAR,'Rolled collar'),('Braided beard','Rolled collar'),('Braided beard',UPPER),
        ('Braided beard',HAND),('Braided beard','rolled cuff'),('Dark ringlets',HAND),
        ('Brewer sash',UPPER),('Front malt apron',HAND),('Back malt apron',HAND),
        ('Front malt apron',LOWER),('Back malt apron',LOWER),('Crimson ends',HAND),('Left shoe','Right shoe')],
 '142':[(EAR,'Single shoulder mantle'),(EAR,'Standing collar'),('Silver plait','Single shoulder mantle'),
        ('Silver plait','Standing collar'),('Single shoulder mantle',HAND),('Single shoulder mantle',UPPER),
        ('Single shoulder mantle','embroidered wrist'),
        ('Single shoulder mantle',SHOE),('lake coat',LOWER),('lake coat',SHOE),
        ('lake coat',HAND),('Sash ends',HAND),('Left shoe','Right shoe')]
}

def probe(code):
    """Check the seam anchors and moving garment details on the exported bones."""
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
    if code=='142':
        # The two light sash ends are coloured facets of the left coat panel.
        # Match split vertices at rest and check the same pairs after skinning.
        meshes={o.name:o for o in parts}
        lookup={tuple(p):i for i,p in enumerate(pts('Left lake coat'))}
        seam=[(j,lookup[tuple(p)]) for j,p in enumerate(pts('Sash ends')) if tuple(p) in lookup]
        if not seam:raise ValueError('No matching sash seam vertices')
    for action in bpy.data.actions:
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        last=round(action.frame_range[1])
        ground=[]
        indices={}
        for frame in range(last+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            meshes={o.name:o.evaluated_get(graph) for o in parts}
            shoes=[min(p.z for p in pts(k+' shoe')) for k in ('Left','Right')]
            ground.append(min(shoes))
            if code=='142':
                ends,panel=pts('Sash ends'),pts('Left lake coat')
                drift=max((ends[i]-panel[j]).length for i,j in seam)
                track('sash seam drift',drift)
                if drift>.00001:raise ValueError(f'Sash separated on {action.name} at frame {frame}')
            if not action.name.startswith('action_'):continue
            def local(bone,key):
                inverse=joint(bone).inverted()
                return [inverse@p for p in pts(key)]
            def follow(label,bone,key,fn):
                cloud=local(bone,key)
                if not frame:indices[label]=min(range(len(cloud)),key=lambda i:fn(cloud[i]))
                return cloud[indices[label]]
            if code=='112':
                for side in ('Left','Right'):
                    name=side+' front waistcoat'
                    knot=follow(name,'hips',name,lambda p:(p-V((0,.185,.157))).length)
                    if not frame:indices[side]=knot
                    track(side+' panel fastening drift',(knot-indices[side]).length)
                    lapel=follow(side+' mid','chest',name,lambda p:(p-V((0,0,.165))).length)
                    if not frame:indices[side+' edge']=lapel
                    track(side+' lapel excursion',(lapel-indices[side+' edge']).length)
                track('raised foot',shoes[0])
                track('support foot',shoes[1])
                if 28<=frame<=37:track('cord to left hand',distance('Left loose cord',tree('Left hand')))
            if code=='122':
                left=local('chest','Diagonal overlap')
                # The chest bone points up. Local +Y is the height along it.
                track('flap past sternum',-min(p.x for p in left if .025<p.y<.103))
                for side in ('Left','Right'):
                    horse=pts(side+' rearing horse')
                    cloth=tree(side+' storm coat')
                    track(side+' horse reach',max(cloth.find_nearest(v)[3] for v in horse))
                    track(side+' rear hem height',min(v.z for v in horse))
            if code=='132':
                for d in ('.L','.R'):
                    track('lift'+d,(joint('hand'+d).translation-joint('upper_arm'+d).translation).z)
                track('beard clearance',distance('Braided beard',tree('Rolled collar')))
                hem=local('hips',UPPER)
                if not frame:
                    indices['hem']=[j for j,v in enumerate(hem) if .107<v.y<.119 and abs(v.x)<.152]
                lastrow=[hem[i] for i in indices['hem']]
                track('tuck radius',max(math.hypot(p.x,p.z) for p in lastrow))
                track('tuck height',min(p.y for p in lastrow))
            if code=='142':
                track('plait clearance',distance('Silver plait',tree('Single shoulder mantle')))
                plait=local('chest','Silver plait')
                tail=min(plait,key=lambda v:v.y)
                track('plait tip x',tail.x)
                track('plait tip depth',tail.z)
                track('tip to mantle',tree('Single shoulder mantle').find_nearest(joint('chest')@tail)[3])
        soles[action.name]=[round(min(ground),4),round(max(ground),4)]
    print('FIT',code,{k:(min(v),max(v),v[0],v[-1]) for k,v in measures.items()},flush=True)
    return soles


def inspect(code,sheet=True):
    soles=probe(code)
    if '--probe' in sys.argv:return True
    review.CLEAR[code]=TESTS[code]
    setup=review.setup
    def studio(w,h,span,z,tilt,samples):
        if code=='112':
            # Leave more room between the three bent poses.
            for obj in bpy.context.scene.objects:obj.location.x*=1.13
            w=round(w*1.13)
            span*=1.13
        return setup(w,h,span,1.00,tilt,samples)
    review.setup=studio
    try:review.inspect(code,sheet)
    finally:review.setup=setup
    path=review.ROOT/'production'/'poses'/(code+'.json')
    result=json.loads(path.read_text())
    for name,pair in soles.items():result[name]['lowest_sole_m']=pair
    path.write_text(json.dumps(result,indent=2)+'\n')
    return all(not any(clip['crossings'].values()) for clip in result.values())


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if not all([inspect(code,'--measure' not in args) for code in args if not code.startswith('-')]):
        raise RuntimeError('Garment contact detected on exported clips')
