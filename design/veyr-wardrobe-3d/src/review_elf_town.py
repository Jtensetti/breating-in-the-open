"""Evaluate the four imported Elf exports on integer clip frames."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_elf_town import TESTS
from check_bear_actions import Frame
from build import setup as studio, look

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['V124'] += [('tool case','leg'),('Panelled left case latch','hand'),('tool strap','hand')]
review.CLEAR['V224'] += [('Left carved pouch','leg'),('Pouch fringe','leg'),('Loose locks','Jacket body'),
                         ('Braid','Jacket body'),('saddle pocket','hand')]
review.CLEAR['V324'] += [('Rear petal apron','hand'),('cuff bouquet','Paint apron'),('Loose locks','Jacket body')]
review.CLEAR['V424'] += [('Canal trunk','robe'),('Canal trunk','Jacket body'),('robe','leg'),('robe','shoe'),
                         ('Loose locks','Jacket body'),('hand','sleeve stitch')]


def setup(code,*args):
    studio(2324,493,10.22,1.0,.045,16)
    scene=bpy.context.scene
    scene.cycles.samples=5
    scene.cycles.max_bounces=2
    if code=='V424':
        lamp=bpy.data.lights.new('Raking light','AREA')
        lamp.size=.69
        lamp.energy=96
        edge=bpy.data.objects.new(lamp.name,lamp)
        scene.collection.objects.link(edge)
        edge.location=(.81,-.32,1.44)
        look(edge,(3.18,0,1.0))


def appearance(mesh):
    # Compare colour, UV, and loop-to-point assignment across the deformation.
    from array import array
    assert mesh.uv_layers and mesh.color_attributes
    signature=[]
    for layer,key,n in [(mesh.uv_layers[0].data,'uv',2),(mesh.color_attributes[0].data,'color',4),
                        (mesh.loops,'vertex_index',1)]:
        buffer=array('f' if n>1 else 'i',[0])*(n*len(layer))
        layer.foreach_get(key,buffer)
        signature.append(buffer.tobytes())
    return signature


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def links(name):
    obj=bpy.data.objects[name]
    points=rest(name)
    return [(i,j,(points[i]-points[j]).length) for i,j in (edge.vertices for edge in obj.data.edges)
            if (points[i]-points[j]).length>1e-5]


def islands(name):
    # Rejoin only duplicated corners at UV or normal seams to identify runs.
    points=rest(name)
    edges={i:[] for i in range(len(points))}
    known={}
    for i,point in enumerate(points):
        key=tuple(round(v,6) for v in point)
        k=known.setdefault(key,i)
        edges[k].append(i)
        edges[i].append(k)
    for i,j,_ in links(name):
        edges[i].append(j)
        edges[j].append(i)
    unseen=set(edges)
    while unseen:
        group=[unseen.pop()]
        for i in group:
            for j in edges[i]:
                if j in unseen:
                    group.append(j)
                    unseen.remove(j)
        yield group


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
    if code=='V124':
        cases=['Left tool case','Right tool case']
        edges={k:links(k) for k in cases}
    if code=='V224':
        bags=[o.name for o in objects if 'carved pouch' in o.name]
        assert bags==['Left carved pouch']
        data['bags']=bags
    if code=='V324':
        mesh=bpy.data.objects['Paint apron'].data
        fabric=appearance(mesh)
        data['colour_count']=len({tuple(round(u,4) for u in v.color) for v in mesh.color_attributes[0].data})
        assert data['colour_count']>=6
    if code=='V424':
        route='Canal trunk'
        points=rest(route)
        edges={route:links(route)}
        data['channel_runs']=len(list(islands(route)))
        assert data['channel_runs']==1
        seam=[i for i,p in enumerate(points) if 1.10<p.z<1.26]
        assert seam
        pairs=[]
        known={}
        for i,p in enumerate(points):
            k=known.setdefault(tuple(round(a,6) for a in p),i)
            if k!=i:pairs.append((k,i))
        data['seam_duplicate_pairs']=len(pairs)
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floors.append(min(v.z for side in ('Left ','Right ') for v in frame.vertices(side+'shoe')))
            if not name.startswith('action_'):continue
            hips=frame.bone('hips')
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            row=dict(hip_height_m=hips.z)
            axis=(frame.bone('thigh.L')-frame.bone('thigh.R')).normalized()
            def strain(part):
                coords=frame.vertices(part)
                return max(abs((coords[i]-coords[j]).length/n-1) for i,j,n in edges[part])
            if code in ('V224','V424'):
                row['turn_deg']=math.degrees(math.atan2(axis.y,axis.x))%360
                if row['turn_deg']>359.99:row['turn_deg']=0
            if code=='V124':
                legs=frame.bone('foot.L')-frame.bone('foot.R')
                row.update(stance_m=abs(legs.cross(axis).z),
                           case_edge_strain=max(strain(k) for k in cases),
                           sleeve_gap_m=min(gap(k,'sleeve') for k in cases),
                           hand_gap_m=min(gap(k,'hand') for k in cases))
            if code=='V224':
                lateral=[(p-hips).dot(axis) for p in frame.vertices('Left carved pouch')]
                row.update(pouch_centre_left_m=sum(lateral)/len(lateral),
                           min_left_m=min(lateral),fringe_gap_m=gap('Pouch fringe','hand'),
                           belt_gap_m=gap('Left carved pouch','Oval buckle'),
                           raised_grip_m=frame.bone('GripR').z)
            if code=='V324':
                cloth=frame.mesh['Paint apron'].data
                assert appearance(cloth)==fabric, 'Apron colour or UV drift'
                hem=rig.matrix_world@rig.pose.bones['hem'].tail
                if tick==0:start=hem
                jacket=frame.tree('Jacket body')
                row.update(hem_motion_m=(hem-start).length,
                           fold_deg=math.degrees(frame.axis('apron').angle(frame.axis('hem'))),
                           relief_m=max(jacket.find_nearest(v)[3] for side in ('Left ','Right ')
                                        for v in frame.vertices(side+'peonies')))
            if code=='V424':
                coords=frame.vertices(route)
                panels=[frame.tree(part) for part in ('Jacket body','robe')]
                row.update(channel_edge_strain=strain(route),
                           duplicate_gap_m=max(((coords[i]-coords[j]).length for i,j in pairs),default=0),
                           waist_relief_m=max(min(tree.find_nearest(coords[i])[3] for tree in panels)
                                              for i in seam))
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        return [round(fn(row[key] for row in rows),6) for fn in (min,max)]
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    if code=='V124':
        data['peak_stance_by_cycle_m']=[bounds(group,'stance_m')[1] for group in (series[:33],series[32:])]
    if code=='V324':
        data['matching_colour_uv_frames']=len(series)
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
