"""V405 exported boot paths, copper edges and independent lift checks."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review

review.CLEAR['V405']=[('flounces',key) for key in ('riding boot','leg','hand','cuff sleeve','sleeve')]+[
    ('Left flounces','Right flounces'),('horn','Raised collar'),('horn','puff sleeve'),
    ('hand','Fitted torso'),('Left riding boot','Right riding boot'),('horn','hand')]

def measure():
    """Track every flounce edge and the posterior boot samples in the exported action."""
    import bpy
    import json
    from check_bear_actions import Frame
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(review.ROOT/'rigged/V405.glb'))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action=bpy.data.actions['action_V405_lift']
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    from mathutils.bvhtree import BVHTree
    # The upper surface is 0.1 mm below the tread to distinguish contact from intrusion.
    stair=BVHTree.FromPolygons([(x,y,z) for z in (-.05,.1599) for y in (-.80,-.29) for x in (-1,1)],
         [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    samples=[]
    baseline={}
    heels={}
    error=0.
    sides=('Right','Left')
    for number in range(int(action.frame_range[1])+1):
        scene=Frame(rig,objects,number)
        row={'frame':number}
        for part in ('flounces','riding boot','leg'):
            if stair.overlap(scene.tree(part)):
                raise ValueError(f'Step penetration on {part} at frame {number}')
        tree=scene.tree('flounces')
        for side in sides:
            name=side+' flounces'
            panel=scene.vertices(name)
            if number==0:
                baseline[name]=[(a,b,(panel[a]-panel[b]).length)
                                for a,b in (e.vertices for e in scene.mesh[name].data.edges)]
            error=max(error,max(abs((panel[a]-panel[b]).length-q) for a,b,q in baseline[name]))
            boots=scene.vertices(side+' riding boot')
            if number==0:
                sole=min(p.z for p in boots)
                back=max(p.y for p in boots if p.z<sole+.046)
                heels[side]=[i for i,p in enumerate(boots) if p.y>back-.057 and p.z<sole+.046]
            heel=[boots[i] for i in heels[side]]
            assert heel
            if side=='Right' and 30<=number<=34:
                assert max(p.y for p in boots if p.z<.17)<-.29
                assert abs(min(p.z for p in boots)-.16)<.00001
            row[side]=dict(hem_mm=round(min(p.z for p in panel)*1000,3),
                           sole_mm=round(min(p.z for p in boots)*1000,3),
                           heel_gap_mm=round(min(tree.find_nearest(p)[-1] for p in heel)*1000,3))
        samples.append(row)
    report={'id':'V405','frames':len(samples),'maximum_edge_length_change_mm':round(error*1000,6),
            'min_heel_gap_mm':min(r[s]['heel_gap_mm'] for s in sides for r in samples),
            'hem_range_mm':{s:[fn(r[s]['hem_mm'] for r in samples) for fn in (min,max)] for s in sides},
            'highest_right_sole_mm':max(r['Right']['sole_mm'] for r in samples),
            'riser_mm':160,'tread_start_mm':290,'full_foot_contact_frames':[30,31,32,33,34],
            'samples':[samples[i] for i in [0,16,32,48,64]]}
    print('LIFT',report,flush=True)
    assert error<.00002 and report['min_heel_gap_mm']>0
    assert samples[16]['Right']['hem_mm']>samples[16]['Left']['hem_mm']
    assert samples[48]['Left']['hem_mm']>samples[48]['Right']['hem_mm']
    (review.ROOT/'production/poses/V405-lift.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    original=review.setup
    def stair_studio(*args):
        import bpy
        from mathutils import Matrix
        from math import radians
        original(2800,590,10.85,.965,.055,16)
        for i,degrees in enumerate((0,90,180),1):
            rot=Matrix.Rotation(radians(degrees),4,'Z')
            bpy.ops.mesh.primitive_cube_add(size=1)
            step=bpy.context.object
            step.matrix_world=Matrix.Translation((i*1.46,0,0))@rot@Matrix.Translation((0,-.545,.08))@Matrix.Diagonal((.835,.51,.16,1))
    review.setup=stair_studio
    review.inspect('V405','--measure' not in sys.argv)
    measure()
