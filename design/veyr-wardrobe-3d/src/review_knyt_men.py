"""Evaluate the three imported Knytling exports on integer clip frames."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_knyt_men import TESTS
from check_bear_actions import Frame
from build import setup as studio
from knyt_men import U

review.CLEAR.update({code:pairs+[('Coat braid','leg')] for code,pairs in TESTS.items()})
review.CLEAR['V310'] += [('Sample 6','Scaly skull')]


def setup(code,*args):
    studio(2415,345,10.22,.64,.035,16)
    scene=bpy.context.scene
    scene.cycles.samples=5
    scene.cycles.max_bounces=2


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def links(name):
    obj=bpy.data.objects[name]
    points=rest(name)
    return [(i,j,(points[i]-points[j]).length) for i,j in (edge.vertices for edge in obj.data.edges)
            if (points[i]-points[j]).length>1e-5]


def measure(code):
    # Re-open the binary independently. The common reviewer's boot name
    # filter does not include shoes. Measure their actual geometry here.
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
    if code=='V410':
        wraps=links('Waist wraps')
    if code=='V210':
        data['saddle_peg_radius_m']=round(U*3.1,6)
    bell_motion={}
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floors.append(min(v.z for side in ('Left ','Right ') for v in frame.vertices(side+'shoe')))
            if code=='V210':
                def angle(d):
                    joint=rig.pose.bones['bell_1'+d]
                    bell=joint.matrix.to_quaternion()@joint.bone.matrix_local.to_quaternion().inverted()
                    shin=joint.parent.matrix.to_quaternion()@joint.parent.bone.matrix_local.to_quaternion().inverted()
                    return math.degrees((shin.inverted()@bell).to_euler().x)
                bell_motion.setdefault(name,[]).append((angle('.L'),angle('.R')))
            if not name.startswith('action_'):continue
            hips=frame.bone('hips')
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            row=dict(hip_height_m=hips.z)
            if code=='V210':
                row.update(hem_gap_m=gap('Grasping tail','Coat braid'),
                           jacket_gap_m=gap('Grasping tail','Jacket body'))
                # A transverse cylindrical saddle pin in the mounted interval.
                # Test its axis against the innermost coil on the skinned mesh.
                if 22<=tick<=46:
                    centre=hips+V((-15,209,-31))*U
                    direction=V((1,-.48,0)).normalized()
                    tree=frame.tree('Grasping tail')
                    radius=min(tree.find_nearest(centre+direction*i*U)[3] for i in range(-23,24))
                    data.setdefault('peg_clearance_m',[]).append(radius-3.1*U)
            if code=='V310':
                centres=[]
                for j in range(1,7):
                    c=frame.vertices('Sample '+str(j))
                    centres.append(sum(c,V())/len(c))
                row.update(chin_gap_m=gap('Sample 6','Scaly skull'),
                           closest_centre_m=min((a-b).length for a,b in zip(centres,centres[1:])),
                           sample_gap_m=min(gap('Sample '+str(i),'Sample '+str(i+1)) for i in range(1,6)),
                           apron_gap_m=gap('Sample 1','Bird apron'))
            if code=='V410':
                pts=frame.vertices('Waist wraps')
                row.update(wrap_edge_strain=max(abs((pts[i]-pts[j]).length/d-1) for i,j,d in wraps),
                           silk_tail_gap_m=gap('Trailing silk','Grasping tail'),
                           fringe_tail_gap_m=gap('Sash fringe','Grasping tail'),
                           fringe_floor_m=min(p.z for p in frame.vertices('Sash fringe')),
                           fringe_offset_m=frame.bone('fringe').x-hips.x,
                           tail_offset_m=frame.bone('tail_5').x-hips.x)
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        return [round(fn(row[key] for row in rows),6) for fn in (min,max)]
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    if code=='V210':
        clear=data.pop('peg_clearance_m')
        data['mounted_frames']=len(clear)
        data['minimum_peg_clearance_m']=round(min(clear),6)
        data['bell_pitch_deg']={k:[round(fn(a for a,b in values),4) for fn in (min,max)]
                                for k,values in bell_motion.items()}
        data['bell_opposition_error_deg']=round(max(abs(a+b) for values in bell_motion.values()
                                                   for a,b in values),6)
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')


def inspect(code):
    review.setup=lambda *args: setup(code,*args)
    review.inspect(code,'--measure' not in sys.argv)
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
