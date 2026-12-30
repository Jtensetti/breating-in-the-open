"""Inspect exported Elf robes, mechanical sleeves, riding panels and wooden sandals."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_elf_river import TESTS
from check_bear_actions import Frame
from build import setup as studio, look, render
from elf_river import FIT

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['V118'] += [('Patent point','leg zip'),('Shoulder cup','Patent collar'),('Patent overlap','leg'),
                         ('Left heel','Right heel'),('Left shoe','Right shoe'),
                         ('Left heel','Right shoe'),('Right heel','Left shoe')]
review.CLEAR['V218'] += [('train','Jacket body'),('train','Riding belt'),('train','leg embroidery'),
                         ('Plait clasp','Shoulder cape'),('garnets','Bodice edge')]
review.CLEAR['V318'] += [('Rose wrap','sleeve'),('Rose wrap','Waist yoke'),('Cream hip panel','leg'),
                         ('Left platform','Right platform'),('Rose wrap','sandal strap and toes')]
review.CLEAR['V418'] += [('swags','hand'),('Plait','Skirt pins'),('Pendant brush','Skirt pins'),
                         ('Black overskirt','leg'),('Apron return','leg'),('Gathered silk','shoe'),('Black overskirt','shoe'),
                         ('Gathered silk','heel'),('Black overskirt','heel')]


def setup(code,*args):
    if code=='V218':
        # Allow room for the streaming panels and the extended hands.
        for obj in bpy.context.scene.objects:
            if obj.type=='MESH':
                k=round(obj.location.x/1.46)
                obj.location.x+=.54*k
        studio(2660,440,14.4,.993,.04,16)
    else:studio(2415,509,10.22,.993,.04,16)
    scene=bpy.context.scene
    scene.cycles.samples=4
    scene.cycles.max_bounces=2


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def measure(code):
    # Re-open the binary independently. The common reviewer's boot name
    # filter does not include the performer's footwear.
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
    U=FIT[int(code[1])-1][-1]/FIT[int(code[1])-1][-2]
    if code in ('V118','V318'):
        part='Zip teeth' if code=='V118' else 'Rose wrap'
        # Weld only in the measurement, to follow each physical island
        # through all the UV and normal seams made by the glTF exporter.
        points=rest(part)
        keys=[tuple(round(v,6) for v in p) for p in points]
        adjacency={v:set() for v in keys}
        faces=[]
        lookup={v:i for i,v in enumerate(keys)}
        for tri in bpy.data.objects[part].data.loop_triangles:
            face={keys[v] for v in tri.vertices}
            faces.append(face)
            for v in face:adjacency[v].update(face)
        islands=[]
        unseen=set(keys)
        while unseen:
            group=[unseen.pop()]
            for v in group:
                for w in adjacency[v]:
                    if w not in unseen:continue
                    unseen.remove(w)
                    group.append(w)
            islands.append(sorted(lookup[v] for v in group))
        data['physical_islands']=len(islands)
        if code=='V118':
            assert len(islands)==43 and all(len(g)==8 for g in islands)
            islands.sort(key=lambda g:-sum(points[j].z for j in g))
            def pitch(verts):
                centres=[sum((verts[j] for j in group),V())/len(group) for group in islands]
                return [(a-b).length for a,b in zip(centres,centres[1:])]
            ref=pitch(points)
        if code=='V318':
            assert len(islands)==1
            arc=[(.65-math.atan2(p.x,-p.y))%math.tau for p in points]
            ends=[arc.index(f(arc)) for f in (min,max)]
    if code=='V218':
        lining={}
        for side in ('Left','Right'):
            mesh=bpy.data.objects[side+' train'].data
            attr=mesh.color_attributes[0]
            painted=[]
            for tri in mesh.loop_triangles:
                key=tri.loops[0] if attr.domain=='CORNER' else tri.vertices[0]
                r,g,b,a=attr.data[key].color
                if g>.39 and b>.22:painted.append(tuple(tri.vertices))
            lining[side]=painted
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        block_errors=[]
        hems=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floor=[]
            for side in ('Left','Right'):
                parts=('toe block','heel block') if code=='V318' else ('shoe','heel')
                heights=[min(v.z for v in frame.vertices(side+' '+part)) for part in parts]
                floor.append(min(heights))
                if code=='V318':block_errors.append(abs(heights[0]-heights[1]))
            floors.append(min(floor))
            if code=='V418':
                hems.append(min(v.z for n in ('Gathered silk','Black overskirt') for v in frame.vertices(n)))
            if code=='V318':
                tree=frame.tree('Rose wrap')
                crossings=sum(1 for i,j in tree.overlap(tree) if j>i and faces[i].isdisjoint(faces[j]))
                if crossings:clip.setdefault('wrap_self_contacts',[]).append([tick,crossings])
            if not name.startswith('action_'):continue
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            across=(frame.bone('upper_arm.L')-frame.bone('upper_arm.R')).normalized()
            yaw=math.degrees(math.atan2(across.y,across.x))
            row=dict(shoulder_yaw_deg=yaw)
            if code=='V118':
                samples=pitch(frame.vertices('Zip teeth'))
                row.update(min_pitch_m=min(samples),max_pitch_m=max(samples),
                           max_pitch_change_m=max(abs(p-q) for p,q in zip(ref,samples)),
                           side_point_gap_m=gap('Patent point','leg'))
            if code=='V218':
                to_hip=basis('hips').inverted()@rig.matrix_world.inverted()
                for side in ('Left','Right'):
                    panel=frame.vertices(side+' train')
                    lower=[to_hip@v for v in panel if (to_hip@v).z<495*U]
                    projected=sum(abs((panel[j]-panel[i]).cross(panel[k]-panel[i]).x)/2
                                  for i,j,k in lining[side])
                    row[side+'_seat_gap_m']=gap(side+' train','Waist yoke')
                    row[side+'_lateral_m']=min(abs(v.x) for v in lower) if lower else None
                    row[side+'_rearward_m']=max((to_hip@v).y for v in panel)
                    row[side+'_lining_side_m2']=projected
            if code=='V318':
                wrap=frame.vertices('Rose wrap')
                row.update(cut_edge_span_m=(wrap[ends[0]]-wrap[ends[1]]).length,
                           skirt_leg_gap_m=gap('Rose wrap','leg'),
                           hip_tie_x_m=sum(v.x for v in frame.vertices('Hip tie'))/len(frame.vertices('Hip tie')))
            if code=='V418':
                silk=('Gathered silk','swags')
                row.update(brim_ear_gap_m=gap('Pleated brim','long ear'),
                           clasp_pin_gap_m=gap('Plait clasp','Skirt pins'),
                           plait_silk_gap_m=min(gap(a,b) for a in ('Plait','Plait clasp','Pendant brush') for b in silk))
            series.append(row)
        if code=='V318':
            clip['max_block_height_difference_m']=round(max(block_errors),6)
            print('WRAP',code,name,len(clip.get('wrap_self_contacts',[])),flush=True)
        if hems:clip['hem_clearance_m']=round(min(hems),6)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        samples=[row[key] for row in rows if row[key]!=None]
        return [round(f(samples),6) for f in (min,max)] if samples else None
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')
    if '--measure' not in sys.argv and code in ('V218','V318'):
        action=bpy.data.actions[next(k for k in pose if k.startswith('action_'))]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        if code=='V218':
            scene.frame_set(46)
            studio(940,810,2.38,.895,.04,16)
            scene.camera.location=(-7,7,3.8)
            look(scene.camera,(0,.316,.93))
            dest=path.with_name(code+'-lining.png')
        else:
            scene.frame_set(64)
            studio(940,810,2.53,.925,.04,16)
            scene.camera.location=(5.1,-8,3.8)
            look(scene.camera,(.43,.30,.9))
            dest=path.with_name(code+'-unwind.png')
        scene.cycles.samples=4
        scene.cycles.max_bounces=2
        render(dest)




def inspect(code):
    review.setup=lambda *args: setup(code,*args)
    review.inspect(code,'--measure' not in sys.argv,action_fraction={'V118':.37,'V218':.25,'V318':.43,'V418':.35}[code])
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
