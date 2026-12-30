"""Inspect the exported listening pause and the approach to the bench."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_shadow_interim import TESTS
from check_bear_actions import Frame
from build import setup as studio, look, render

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['S304'] += [('Bell pendant','hand'),('Bell pendant','sleeve'),
                         ('Bell pendant','Brow ridges'),('Standing cowl','Porcelain'),
                         ('Rosette','leg'),('Left chevrons','Rosette')]
review.CLEAR['S404'] += [('Inner pearls','Right sleeve'),('Outside pearls','Right sleeve'),
                         ('Outside pearls','shoe'),('Inner pearls','shoe'),
                         ('Overlapping front','leg'),('Overlapping front','hand'),
                         ('Right heel','Left heel'),('Right heel','Left shoe'),('Right shoe','Left heel')]


def setup(*args):
    studio(2415,509,10.22,.993,.04,16)
    scene=bpy.context.scene
    scene.cycles.samples=4
    scene.cycles.max_bounces=2


def mean(pts):
    return sum(pts,V())/len(pts)


def measure(code):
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
    if code=='S304':
        centre=mean(rest('Rosette'))
    else:
        pearls=rest('Outside pearls')+rest('Inner pearls')
        lowest=min(range(len(pearls)),key=lambda i:pearls[i].z)
        # Find a pearl at the centre of the back where the split begins.
        rear=min(range(len(pearls)),key=lambda i:100 if pearls[i].y<0 else abs(pearls[i].x))
        tail=rest('Right square tail')
        hem=min(range(len(tail)),key=lambda i:tail[i].z+abs(tail[i].x))
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        hems=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            parts=('shoe',) if code=='S304' else ('shoe','heel')
            floors.append(min(v.z for side in ('Left','Right') for part in parts for v in frame.vertices(side+' '+part)))
            cloth=('Bell skirt',) if code=='S304' else ('Right square tail','Left square tail')
            hems.append(min(v.z for n in cloth for v in frame.vertices(n)))
            if not name.startswith('action_'):continue
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            to_hip=basis('hips').inverted()@rig.matrix_world.inverted()
            row=dict(hip_y_m=frame.bone('hips').y)
            if code=='S304':
                to_chest=basis('chest').inverted()@rig.matrix_world.inverted()
                bob=to_chest@mean(frame.vertices('Bell pendant'))
                rosette=to_hip@mean(frame.vertices('Rosette'))
                row.update(pendant_local_x_m=bob.x,pendant_depth_m=bob.y,
                           pendant_body_m=gap('Bell pendant','Dress body'),
                           pendant_cape_m=gap('Bell pendant','Shoulder cape'),
                           rosette_hip_x_m=rosette.x,rosette_drift_m=(centre-rosette).length)
            else:
                points=frame.vertices('Outside pearls')+frame.vertices('Inner pearls')
                tip=to_hip@points[lowest]
                back=to_hip@points[rear]
                fold=to_hip@frame.vertices('Right square tail')[hem]
                row.update(pearl_gap_m=min(gap(a,'square tail') for a in ('Outside pearls','Inner pearls')),
                           panel_gap_m=gap('Right square tail','Left square tail'),
                           low_pearl_y_m=tip.y,back_pearl_x_m=back.x,back_pearl_y_m=back.y,
                           panel_y_m=fold.y,pearl_floor_m=min(p.z for p in points))
            series.append(row)
        clip['hem_clearance_m']=round(min(hems),6)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def settled(key):
        return 1+max((i for i,row in enumerate(series)
                    if abs(row[key]-series[-1][key])>.001),default=-1)
    if code=='S304':
        data['pendant_settles_frame']=settled('pendant_local_x_m')
        data['pendant_after_stop_m']=[[i,round(row['pendant_local_x_m'],6)]
                    for i,row in enumerate(series) if i>=24 and not i%2]
    else:
        data['panel_settles_frame']=settled('panel_y_m')
        data['low_pearl_settles_frame']=settled('low_pearl_y_m')
        data['rear_pearl_path_m']=[[i,round(row['back_pearl_x_m'],6),round(row['back_pearl_y_m'],6)]
                    for i,row in enumerate(series) if not i%4]
    data['stop_frame']=settled('hip_y_m')
    def bounds(rows,key):
        samples=[row[key] for row in rows if row[key]!=None]
        return [round(f(samples),6) for f in (min,max)] if samples else None
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review.setup=setup
    for code in args:
        if code.startswith('-'):continue
        review.inspect(code,'--measure' not in args,action_fraction={'S304':.45,'S404':.39}[code])
        measure(code)
