"""Inspect skin and equipment intersections on exported and re-imported GLBs."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_dress import TESTS
from check_bear_actions import Frame
from finish_bear_dress import CUT
from build import setup as studio

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
for code in CUT:
    review.CLEAR[code]+=[('stocking','dress panel'),('paw','dress panel')]
    if code!='V208': review.CLEAR[code].append(('boot','dress panel'))
review.CLEAR['S108'] += [('Amber strips','dress panel'),('Cyan guidance','Fitted jacket'),('Amber strips','forearm plate')]
review.CLEAR['V208'] += [('fleece cuff','riding braid'),('boot','riding braid'),('Fringed front','boot')]
review.CLEAR['V308'] += [('Left wedding ribbon','Right wedding ribbon'),('wedding ribbon','Fitted jacket'),('paw','Birds and posy')]
review.CLEAR['V408'] += [('weighted sleeve','paw'),('weighted sleeve','dress panel'),('paw','brocade panels'),('brocade panels','dress panel')]


def setup(code,*args):
    scene=bpy.context.scene
    if code in ('V208','V408'):
        # Keep the spread riding hem and the wide open sleeves inside the sheet.
        for obj in scene.objects:
            if obj.type=='MESH': obj.location.x*=1.28
        studio(2688,512,13.08,1.12,.045,16)
    else:
        studio(2170,530,10.22,1.12,.045,16)
    scene.cycles.samples=5
    scene.cycles.max_bounces=2


def average(points):
    return sum(points,Vector((0,0,0)))/len(points)


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def links(name):
    obj=bpy.data.objects[name]
    points=rest(name)
    return [(i,j,(points[i]-points[j]).length) for i,j in (edge.vertices for edge in obj.data.edges)
            if (points[i]-points[j]).length>1e-5]


def islands(name):
    # Rejoin only duplicated corners at UV or normal seams to identify light runs.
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
    # Test the exported matrices independently of the source weighting scene.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    unit=CUT[code][0]
    data={}
    series=[]
    tips=[]
    if code=='S108':
        lamps=['Cyan guidance','Amber strips']
        groups={name:list(islands(name)) for name in lamps}
        edges={name:links(name) for name in lamps}
        data['light_runs']={name:len(parts) for name,parts in groups.items()}
        # Each of the routed tubes ends in a ring near the middle of the Y.
        centre=Vector((0,151,643.5))*unit
        points=rest(lamps[0])
        junction=[[i for i in group if (points[i]-centre).length<10*unit] for group in groups[lamps[0]]]
        assert len(junction)==3 and all(junction)
    if code=='V208':
        braids=['Left riding braid','Right riding braid']
        edges={name:links(name) for name in braids}
        front={name:[i for i,v in enumerate(rest(name)) if v.z<190*unit and v.y<0] for name in braids}
    for tick in range(round(action.frame_range[1])+1):
        frame=Frame(rig,objects,tick)
        hips=frame.bone('hips')
        def gap(a,b):
            tree=frame.tree(b)
            return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
        def stretch(name):
            points=frame.vertices(name)
            return max(abs((points[i]-points[j]).length/n-1) for i,j,n in edges[name])
        row={'hip_height_m':hips.z}
        if code=='S108':
            points=frame.vertices(lamps[0])
            hubs=[average([points[i] for i in ring]) for ring in junction]
            row.update(y_junction_span_m=max((p-q).length for p in hubs for q in hubs),
                       cyan_edge_strain=stretch(lamps[0]),amber_edge_strain=stretch(lamps[1]),
                       amber_to_quilt_m=gap(lamps[1],'dress panel'),
                       cyan_to_jacket_m=gap(lamps[0],'Fitted jacket'))
            right=frame.bone('thigh.L')-frame.bone('thigh.R')
            row['turn_deg']=math.degrees(math.atan2(right.y,right.x))
            stride=frame.bone('foot.L')-frame.bone('foot.R')
            row['stride_m']=abs(right.normalized().cross(stride).z)
        if code=='V208':
            points={name:frame.vertices(name) for name in braids}
            opening=sum(min(abs(points[name][i].x) for i in front[name]) for name in braids)
            row.update(front_hem_opening_m=opening,
                       trim_edge_strain=max(stretch(name) for name in braids),
                       fleece_to_braid_m=min(gap(s+'fleece cuff','riding braid') for s in ('Left ','Right ')),
                       fleece_to_panel_m=min(gap(s+'fleece cuff','dress panel') for s in ('Left ','Right ')),
                       hem_floor_m=min(p.z for coords in points.values() for p in coords))
        if code=='V308':
            right=frame.bone('ear.R')
            left=frame.bone('ear.L')
            wreath=average(frame.vertices('Right ear wreath'))
            row.update(wreath_to_right_ear_m=(wreath-right).length,wreath_to_left_ear_m=(wreath-left).length,
                       wreath_above_ear_pivot_m=wreath.z-right.z)
            for s,d in [('Right','.R'),('Left','.L')]:
                shoulder=frame.bone('upper_arm'+d)
                row[s.lower()+'_ribbon_behind_shoulder_m']=min(p.y-shoulder.y for p in frame.vertices(s+' wedding ribbon'))
                row[s.lower()+'_reach_m']=shoulder.y-frame.bone('Grip'+d[-1]).y
        if code=='V408':
            coin=average(frame.vertices('Right counterweight'))
            tips.append(coin)
            row.update(bidding_paw_m=frame.bone('GripR').z,weight_height_m=coin.z,
                       weight_to_paw_m=gap('Right counterweight','Right paw'),
                       sleeve_to_paw_m=gap('Right paw','Right weighted sleeve'))
        series.append(row)
    data['work_frame_count']=len(series)
    data['ranges']={name:[round(fn(row[name] for row in series),6)
                          for fn in (min,max)] for name in series[0]}
    if code=='S108':
        data['peak_stance_by_cycle_m']=[round(max(row['stride_m'] for row in rows),5)
                                          for rows in [series[:32],series[32:]]]
    if code=='V208':
        data['standing']={k:round(v,6) for k,v in series[0].items()}
    if code=='V408':
        bids=[]
        for start,end in [(0,21),(21,42),(42,64)]:
            high=max(range(start,end+1),key=lambda i:series[i]['bidding_paw_m'])
            path=sum((tips[i+1]-tips[i]).length for i in range(start,end))
            bids.append(dict(peak_frame=high,grip_height_m=round(series[high]['bidding_paw_m'],5),
                         tip_path_m=round(path,5),return_error_m=round((tips[end]-tips[start]).length,5)))
        data['bids']=bids
    print('FIT',code,json.dumps(data),flush=True)
    path=SRC.parent/'production'/'poses'/(code+'.json')
    pose=json.loads(path.read_text())
    pose[action.name]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')


def inspect(code):
    review.setup=lambda *args: setup(code,*args)
    review.inspect(code,'--measure' not in sys.argv)
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
