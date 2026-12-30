"""Evaluate the four imported Knytling exports on integer clip frames."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_knyt_trade import TESTS
from check_bear_actions import Frame
from build import setup as studio, look, render
from knyt_trade import U

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['V123'] += [('Air tank','hand'),('guard','Breathing tube'),('guard','Jacket body'),
                         ('hand','Jacket body'),('Left guard','Right guard')]
review.CLEAR['V223'] += [('Grasping tail','Sprays'),('beads','sleeve')]
review.CLEAR['V323'] += [('Grasping tail','Fleece'),('Apron tassel 0','blade'),('Lovebirds','blade')]
review.CLEAR['V423'] += [('Grasping tail','platform'),('hand','Folded silk'),('Tail ring 4','Rigid rim'),
                         ('Tail ring 11','Rigid rim'),('Tail ring 18','Rigid rim')]

# Horizontal pipe used in the review scene only, given in pattern units.
PIPE=(315,349,14)


def setup(code,*args):
    studio(2415,345,10.22,.64,.035,16)
    scene=bpy.context.scene
    scene.cycles.samples=4
    scene.cycles.max_bounces=2


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def measure(code):
    # Re-open the binary independently. The common reviewer's boot name
    # filter does not include shoes, skate blades or platforms.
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
    def drift(frame,part,joint):
        conversion=basis(joint).inverted()@rig.matrix_world.inverted()
        return max((conversion@v-u).length for u,v in zip(rest(part),frame.vertices(part)))
    if code=='V123':
        from mathutils.bvhtree import BVHTree
        y,z,r=[v*U for v in PIPE]
        # Circumscribe the analytic cylinder to err on the side of caution.
        r/=math.cos(math.pi/96)
        tube=BVHTree.FromPolygons(
            [V((x,y+r*math.cos(j*math.tau/96),z+r*math.sin(j*math.tau/96)))
             for x in (-.23,.23) for j in range(96)],
            [(i,(i+1)%96,96+(i+1)%96,96+i) for i in range(96)])
    if code=='V423':
        lower=[i for i,v in enumerate(rest('Rigid rim')) if v.z<.45]
    # glTF splits shared vertices at UV seams. Reunite their rest positions
    # for the purpose of rejecting trivially adjacent triangle contacts.
    tail_obj=bpy.data.objects['Grasping tail']
    vertices=[tuple(round(v,6) for v in xyz) for xyz in rest('Grasping tail')]
    adjacency=[{vertices[i] for i in tri.vertices} for tri in tail_obj.data.loop_triangles]
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            foot={'V323':' blade','V423':' platform'}.get(code,' shoe')
            floor={s:min(v.z for v in frame.vertices(s+foot)) for s in ('Left','Right')}
            floors.append(min(floor.values()))
            tail=frame.tree('Grasping tail')
            hits=sum(1 for i,j in tail.overlap(tail) if j>i and adjacency[i].isdisjoint(adjacency[j]))
            if hits:clip.setdefault('tail_nonadjacent',[]).append([tick,hits])
            if not name.startswith('action_'):continue
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            across=(frame.bone('thigh.L')-frame.bone('thigh.R')).normalized()
            yaw=math.degrees(math.atan2(across.y,across.x))
            if series:
                while yaw<series[-1]['yaw_deg']-180:yaw+=360
            tip=frame.bone('tail_20')
            row=dict(yaw_deg=yaw,tail_span_m=(tip-frame.bone('tail_0')).length)
            if code=='V123':
                tank=frame.vertices('Air tank')
                if not series:anchor=tank
                y,z,r=[v*U for v in PIPE]
                pts=frame.vertices('Grasping tail')
                angles=[]
                for i in range(6,21):
                    v=frame.bone('tail_'+str(i))
                    a=math.degrees(math.atan2(v.z-z,v.y-y))
                    if angles:
                        while a<angles[-1]-180:a+=360
                    angles.append(a)
                row.update(glove_gap_m=gap('Left hand','Right hand'),
                           tank_motion_m=max((v-u).length for u,v in zip(tank,anchor)),
                           pipe_crossings=len(tube.overlap(frame.tree('Grasping tail'))),
                           pipe_gap_m=min(math.hypot(v.y-y,v.z-z)-r for v in pts),
                           pipe_wrap_deg=angles[-1]-angles[0])
            if code=='V223':
                row.update(spiral_sweep_m=tip.x,edge_gap_m=gap('Grasping tail','Gold edges'),
                           fish_gap_m=gap('Grasping tail','Twin fish'),
                           fan_height_m=max(v.z for s in ('Left','Right') for v in frame.vertices(s+' fan')))
            if code=='V323':
                row.update(round_trim_gap_m=gap('Grasping tail','Round trim'),
                           skirt_blade_gap_m=gap('Pleats','blade'))
            if code=='V423':
                pts=frame.vertices('Rigid rim')
                height=[pts[i].z for i in lower]
                pivot=frame.bone('Sole.L')
                if not series:pin=pivot
                up=basis('hoop').to_3x3()@V((0,0,1))
                tilt=math.degrees(math.atan2(math.hypot(up.x,up.y),up.z))
                row.update(rim_tilt_deg=tilt,rim_thickness_m=max(height)-min(height),
                           rim_tail_gap_m=gap('Grasping tail','Rigid rim'),
                           pivot_drift_m=(pivot-pin).length,
                           sole_height_m=floor['Left'])
            series.append(row)
        print('TAIL',code,name,len(clip.get('tail_nonadjacent',[])),flush=True)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        return [round(fn(row[key] for row in rows),6) for fn in (min,max)]
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    if code=='V123':
        data['held_glove_gap_m']=bounds(series[29:36],'glove_gap_m')
        data['held_pipe_gap_m']=bounds(series[29:36],'pipe_gap_m')
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')
    if '--measure' not in sys.argv and code in ('V123','V223'):
        action=bpy.data.actions[next(k for k in pose if k.startswith('action_'))]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        if code=='V123':
            scene.frame_set(32)
            y,z,r=[value*U for value in PIPE]
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=.46,
                        location=(0,y,z),rotation=(0,math.pi*.5,0))
            pipe=bpy.context.object
            metal=bpy.data.materials.new('Test pipe')
            metal.diffuse_color=(.29,.19,.12,1)
            pipe.data.materials.append(metal)
            studio(890,510,.99,.59,.06,16)
            scene.camera.location=(9,-2,2)
            look(scene.camera,(0,.037,.58))
            dest=path.with_name(code+'-pipe.png')
        else:
            # Show the actual walking rigs from the two neighbouring
            # Stormkin plates, retaining their authored heights.
            from mathutils import Matrix
            for other,x in [('V224',-.91),('V225',1.04)]:
                seen=set(scene.objects)
                oldactions=set(bpy.data.actions)
                bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(other+'.glb')))
                group=set(scene.objects)-seen
                walker=next(o for o in group if o.type=='ARMATURE')
                for track in walker.animation_data.nla_tracks:track.mute=True
                walk=next(a for a in set(bpy.data.actions)-oldactions if a.name.startswith('walk-loop'))
                walker.animation_data.action=walk
                walker.animation_data.action_slot=walk.slots[0]
                for o in group:
                    if o.parent is None:
                        o.matrix_world=Matrix.Translation((x,.23,0))@o.matrix_world
            scene.frame_set(18)
            studio(1260,810,3.54,1.08,.04,16)
            dest=path.with_name(code+'-procession.png')
        scene.cycles.samples=4
        scene.cycles.max_bounces=2
        render(dest)


def inspect(code):
    review.setup=lambda *args: setup(code,*args)
    review.inspect(code,'--measure' not in sys.argv)
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
