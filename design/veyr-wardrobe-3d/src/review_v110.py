"""Measure both shock linkages and the bag reach on the re-imported V110."""
from pathlib import Path
import bpy,sys,json
from mathutils import Matrix
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from check_bear_actions import Frame
from finish_v110 import U,TURNS,WIRE,STROKE
import review_export as review
from build import setup as stage

BAG='Vermilion tool satchel'
TAIL='Prehensile tail'
review.CLEAR['V110']=[
    ('return spring','trouser leg'),('return spring','red toe boot'),
    ('return spring','piston'),('return spring','upper stop'),('return spring','lower stop'),
    (TAIL,'trouser leg'),(TAIL,'red toe boot'),(TAIL,BAG),
    ('Left forearm and digits',BAG),('Right hand',BAG),('Rolled sleeve',BAG),
    ('Leather goggle harness','Smile and eyes'),('Right hand','return spring'),
    ('Left forearm and digits','return spring')]

class LiftStudio:
    Rotation=staticmethod(Matrix.Rotation)
    @staticmethod
    def Translation(offset):
        return Matrix.Translation((offset[0]*.72,offset[1],offset[2]))

def setup(*args):
    stage(2288,498,7.36,.63,.04,16)
    bpy.context.scene.cycles.samples=6
    bpy.context.scene.cycles.max_bounces=2

def measure():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged/V110.glb'))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    report=SRC.parent/'production/poses/V110.json'
    data=json.loads(report.read_text())
    hand=bpy.data.objects['Right hand']
    tips=[v.index for v in hand.data.vertices if (hand.matrix_world@v.co).z<321*U]
    assert tips
    for name in data:
        if '--landing' in sys.argv and not name.startswith('action_'):continue
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        rows=[]
        for i in range(round(action.frame_range[1])+1):
            frame=Frame(rig,objects,i)
            row={}
            for d in ('.L','.R'):
                a,b=(frame.bone(k+d) for k in ('capA','capB'))
                piston=rig.pose.bones['shock'+d]
                # Importers choose arbitrary display lengths for leaf bones.
                # Project the two actual rod caps onto the measured line of travel.
                side='Left' if d=='.L' else 'Right'
                line=(b-a).normalized()
                rod=frame.vertices(side+' piston')
                coord=[(v-a).dot(line) for v in rod]
                def cap(end):
                    points=[v for v,t in zip(rod,coord) if abs(t-end)<.00001]
                    return sum(points,points[0]*0)/len(points)
                x=cap(min(coord))
                y=cap(max(coord))
                row['span'+d]=(b-a).length
                row['end error'+d]=max((a-x).length,(b-y).length)
                row['axial turn space'+d]=(b-a).length*.64/TURNS-2*WIRE*U
                row['heel'+d]=min(p.z for p in frame.vertices(('Left' if d=='.L' else 'Right')+' red toe boot'))
            tree=frame.tree(BAG)
            points=frame.vertices('Right hand')
            row['hand to bag']=min(tree.find_nearest(p)[-1] for p in points)
            row['fingertips to bag']=min(tree.find_nearest(points[k])[-1] for k in tips)
            row['tail floor']=min(v.z for v in frame.vertices(TAIL))
            if name.startswith('action_'):row['hits']=len(tree.overlap(frame.tree('Right hand')))
            rows.append(row)
        bounds={k:[round(fn(r[k] for r in rows)*1000,4) for fn in (min,max)] for k in rows[0]}
        if 'hits' in bounds:
            gap=[r['fingertips to bag'] for r in rows[46:56]]
            data[name]['reach_mm']=[round(fn(gap)*1000,4) for fn in (min,max)]
            bounds.pop('hits')
            data[name]['hand_contacts']=[i for i,v in enumerate(rows) if v['hits']]
            print('CONTACT',data[name]['hand_contacts'],flush=True)
        data[name]['linkage_mm']=bounds
        if name.startswith('action'):
            data[name]['minimum_span_frame']={k:min(range(len(rows)),key=lambda i:rows[i][k]) for k in ('span.L','span.R','hand to bag')}
        print('LINKAGE',name,bounds,flush=True)
    report.write_text(json.dumps(data,indent=2)+'\n')

if __name__=='__main__':
    review.setup=setup
    review.Matrix=LiftStudio
    if '--work' not in sys.argv:
        review.inspect('V110','--measure' not in sys.argv,action_fraction=.375)
        if '--measure' not in sys.argv:
            review.inspect('V110',True,action_fraction=.75,suffix='-reach')
    measure()
