"""Evaluate the four original Bearfolk women on their imported GLB meshes."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bearfolk import TESTS,TARGETS
from check_bear_actions import Frame
from build import setup as studio
from finish_bear_women import CUT

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['811'] += [('Front apron','snow trousers'),('Side panels','snow trousers'),('Short back skirt','snow trousers'),
                        ('strapped cuff','Front apron'),('Shoulder webbing','paw and claws')]
review.CLEAR['821'] += [('flaring coat skirt','riding breeches'),('flaring coat skirt','red leather boot'),
                        ('paw','Fitted curved coat'),('paw','flaring coat skirt'),('Right paw','Left paw')]
review.CLEAR['831'] += [('Gathered brown skirt','leg'),('Gathered brown skirt','broad clog'),
                        ('Striped apron','leg'),('paw','Gathered brown skirt'),('paw','Claret waistcoat')]
review.CLEAR['841'] += [(bell,part) for bell in ('Hollow presentation bell','Hanging clapper') for part in TARGETS+['paw','flared sleeve']
                        if (bell,part) not in TESTS['841']]
review.CLEAR['841'] += [('Full length pleated coat','wrinkled dress boot'),('paw','Offset front and chest'),
                        ('paw','Full length pleated coat'),('paw','Woven sash falls')]


def setup(code,*args):
    studio(2324,557,10.22,1.14,.045,16)
    scene=bpy.context.scene
    scene.cycles.samples=6
    scene.cycles.max_bounces=2


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def measure(code):
    # The envoy wears separate soles and heels underneath the visible boots.
    shoes={'811':'studded ice boot','821':'red leather boot','831':'broad clog','841':'stacked heel'}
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
    unit=CUT[code][0]
    sides=('Left ','Right ')
    if code=='811':
        body='Broad padded shoulders and body'
        ring='Brass rescue ring'
        vertices=rest(body)
        under=[]
        shoulder=[]
        for i,p in enumerate(vertices):
            x,y,z=p/unit
            if y<-76 and 652<z<696 and abs(abs(x)-(.84*(z-640)+18))<21:under.append(i)
            if z>726 and abs(x)>93:shoulder.append(i)
        points=rest(ring)
        lo=min(range(len(points)),key=lambda i:points[i].x)
        hi=max(range(len(points)),key=lambda i:points[i].x)
        data['padding_samples']=[len(under),len(shoulder)]
    if code=='821':
        picks={}
        for side,s in zip(sides,(1,-1)):
            pts=rest(side+'pleated ventilation gusset')
            picks[side]=[min(range(len(pts)),key=lambda i:(pts[i]-V((s*x,-38,613))*unit).length)
                         for x in (100,138)]
    if code=='831':
        level=437.75*unit
        edge=-252*unit
        data['test_surface_m']=dict(height=round(level,6),front_edge_y=round(edge,6),width=.96,depth=.21)
        worktop=BVHTree.FromPolygons([(-.48,edge,level),(.48,edge,level),
                                      (.48,edge-.21,level),(-.48,edge-.21,level)],[(0,1,2,3)])
    attachments=[]
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floors.append(min(v.z for side in ('Left ','Right ') for v in frame.vertices(side+shoes[code])))
            if code=='811':
                test=frame.tree(ring)
                attachments.append(all(test.overlap(frame.tree(p)) for p in ('Back load tab','Shoulder webbing')))
            if code=='821':
                for side in sides:
                    stud=frame.tree(side+'gusset stud')
                    attachments.append(all(stud.overlap(frame.tree(side+p)) for p in
                                           ('work sleeve','pleated ventilation gusset')))
            if not name.startswith('action_'):continue
            hips=frame.bone('hips')
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            row=dict(hip_height_m=hips.z)
            if code in ('811','841'):
                chest=rig.pose.bones['chest']
                undo=(rig.matrix_world@chest.matrix@chest.bone.matrix_local.inverted()).inverted()
            if code=='811':
                cloth=[undo@p for p in frame.vertices(body)]
                hoop=frame.vertices(ring)
                if tick==0:start=cloth
                row.update(diameter_m=(hoop[hi]-hoop[lo]).length,
                           chest_press_m=sum(cloth[i].y-start[i].y for i in under)/len(under),
                           shoulder_press_m=sum(start[i].z-cloth[i].z for i in shoulder)/len(shoulder))
            if code=='821':
                for side,d in zip(sides,('L','R')):
                    a,b=picks[side]
                    cloth=frame.vertices(side+'pleated ventilation gusset')
                    row[d+'_span_m']=(cloth[a]-cloth[b]).length
                    row[d+'_grip_z_m']=frame.bone('Grip'+d).z
            if code=='831':
                fabrics=['Striped apron','Gathered brown skirt','Sash ends and fringes',
                         'gathered cuff','baker sleeve']
                row['fabric_crossings']=sum(len(worktop.overlap(frame.tree(n))) for n in fabrics)
                row['paw_crossings']=len(worktop.overlap(frame.tree('paw')))
                def clearance(parts):
                    return min((p.z-level for part in parts for p in frame.vertices(part) if edge-.21<=p.y<=edge and abs(p.x)<=.48),
                               default=None)
                for side,d in zip(sides,('L','R')):
                    row[d+'_paw_m']=clearance([side+'paw'])
                    row[d+'_fabric_to_edge_m']=min(p.y-edge for suffix in ('gathered cuff','baker sleeve')
                                                       for p in frame.vertices(side+suffix))
                    low=[p for p in frame.vertices(side+'paw') if edge-.21<=p.y<=edge and abs(p.x)<=.48 and abs(p.z-level)<.004]
                    row[d+'_contact_width_m']=max((abs(p.x-q.x) for p in low for q in low),default=0)
                    row[d+'_contact_depth_m']=max((abs(p.y-q.y) for p in low for q in low),default=0)
                    row[d+'_gather_to_wrist_m']=(frame.bone('gather.'+d)-frame.bone('hand.'+d)).length
            if code=='841':
                axis=undo.to_3x3()@frame.axis('bell')
                row.update(swing_deg=math.degrees(math.atan2(-axis.x,-axis.z)),
                           throat_gap_m=gap('Hollow presentation bell','Bear head and ruff'),
                           chest_gap_m=gap('Hollow presentation bell','Offset front and chest'),
                           left_paw_x_m=min((undo@v).x for v in frame.vertices('Left paw')),
                           bell_below_pin_m=min(p.z for p in frame.vertices('Cast shoulder pin'))-
                                            max(p.z for p in frame.vertices('Hollow presentation bell')))
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        values=[r[key] for r in rows if r[key] is not None]
        return [round(fn(values),6) for fn in (min,max)] if values else None
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    if attachments:
        data['fastening_samples']=len(attachments)
        data['lost_contacts']=attachments.count(False)
    if code=='821':
        data['reaches']={t:{key:round(v,6) for key,v in series[t].items()} for t in (0,16,32,48,64)}
    if code=='831':
        data['pressure_frames']=[29,37]
        data['pressed']={k:bounds(series[29:38],k) for k in series[0]}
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
