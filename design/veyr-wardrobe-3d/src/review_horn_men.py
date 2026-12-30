"""Re-import and inspect exported Hornfolk animation. --measure skips rendering."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from finish_horn_men import CUT
from check_bear_actions import Frame
from check_horn_men import TESTS

for code,pairs in TESTS.items():
    review.CLEAR[code]=pairs.copy()
    foot='foot' if code=='V313' else 'shoe'
    review.CLEAR[code].append(('Left '+foot,'Right '+foot))
review.CLEAR['V113'] += [('hand','knee guard'),('hand','Striped work vest'),('cuff','knee guard'),
                         ('hand','Long central plait'),('cuff','side plait'),('Left knee guard','Right knee guard')]
review.CLEAR['V213'] += [('hand','Torso'),('hand','brace'),('hand','leg')]
# A hand closes on its loop during the grapple. Measure this contact separately.
review.CLEAR['V313'].remove(('grip','hand'))
review.CLEAR['V313'] += [('Left hand','Right grip'),('Right hand','Left grip'),('Gathered seat','leg'),
                         ('Forked apron','leg'),('hand','Geometric sash'),('hand','leg')]
review.CLEAR['V413'] += [('hand','Torso'),('hand','forked beard'),('arm','Sunburst clasp'),
                         ('Velvet ends','leg'),('Long right fall','leg'),('Ivory folds','leg'),
                         ('Ivory folds','Torso'),('Ivory edging','Torso'),('Long right fall','Torso')]
studio=review.setup


def probe(code):
    """Measure action landmarks and sole heights on the loaded GLB, in metres."""
    path=SRC.parent/'production'/'poses'/(code+'.json')
    data=json.loads(path.read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    for name,item in data.items():
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        work=name.startswith('action_')
        shoulder_contacts=[]
        soles=[]
        rows=[]
        for tick in range(item['last_frame']+1):
            f=Frame(rig,objects,tick)
            shoe='foot' if code=='V313' else 'shoe'
            soles.append(min(p.z for side in ('Left ','Right ') for p in f.vertices(side+shoe)))
            if code=='V413':
                shoulder_contacts.append(min(len(f.tree(side+' arm').overlap(f.tree('Torso')))
                                             for side in ('Left','Right')))
            if not work:continue
            def gap(part,target):
                tree=f.tree(target)
                return min(tree.find_nearest(v)[3] for v in f.vertices(part))
            def width(part):
                points=f.vertices(part)
                return max(p.x for p in points)-min(p.x for p in points)
            if code=='V113':
                wrists=[]
                for d in ('.L','.R'):
                    wrists.append((f.bone('bearing'+d)-f.bone('hand'+d)).length)
                left,right=f.bone('GripL'),f.bone('GripR')
                row=dict(wrist_axis_error=max(wrists),grip_height=(left.z+right.z)/2,
                         grip_height_difference=abs(left.z-right.z),grip_span=(left-right).length,
                         cuff_gap=min(gap(side+'cuff','battery pocket') for side in ('Left ','Right ')))
            elif code=='V213':
                # Endpoints trace a straight chord across each curved front brace.
                # Rigidly sewn pocket indices should move with the seat.
                if not rows:
                    anchor={}
                    local={}
                    for sign,side in ((1,'Left '),(-1,'Right ')):
                        strap=bpy.data.objects[side+'brace']
                        anchor[side]=[min(strap.data.vertices,key=lambda v:
                            ((strap.matrix_world@v.co)-V(p)*CUT[code][0]/910).length).index
                            for p in [(sign*49,-48,522),(sign*64,-7,729)]]
                        local[side]=[p-f.bone('hips') for p in f.vertices(side+'embroidered pocket')]
                chords=[]
                drift=[]
                for side in anchor:
                    outfit=f.vertices(side+'brace')
                    lo,hi=anchor[side]
                    chords.append((outfit[lo]-outfit[hi]).length)
                    drift.extend((p-f.bone('hips')-q).length for p,q in zip(
                        f.vertices(side+'embroidered pocket'),local[side]))
                row=dict(seat_height=f.bone('Seat').z,front_brace_chord=sum(chords)/2,
                         pocket_drift=max(drift),ankle_span=(f.bone('foot.L')-f.bone('foot.R')).length)
            elif code=='V313':
                row=dict(hip_height=f.bone('hips').z,seat_width=width('Gathered seat'),
                         ankle_span=(f.bone('foot.L')-f.bone('foot.R')).length,
                         left_grip_gap=gap('Left grip','Left hand'),right_grip_gap=gap('Right grip','Right hand'))
            else:
                row=dict(pin_gap=gap('Sunburst clasp','Left hand'),catch_gap=gap('Shoulder fan','Right hand'),
                         pin_height=f.bone('clasp').z,fan_height=f.bone('fan2').z,ivory_height=f.bone('ivory').z)
            rows.append(row)
        if shoulder_contacts:
            item['min_shoulder_contact_pairs']=min(shoulder_contacts)
            assert min(shoulder_contacts)>0, 'Disconnected shoulder'
        item['lowest_sole_m']=[round(fn(soles),5) for fn in (min,max)]
        if work:
            ranges={key:[round(fn(r[key] for r in rows),6) for fn in (min,max)] for key in rows[0]}
            count=len(rows)
            samples={str(i):{k:round(v,5) for k,v in rows[i].items()} for i in range(0,count,8)}
            item['work_check']=dict(work_frame_count=count,ranges_m=ranges,samples_m=samples)
            print('MEASURE',code,json.dumps(ranges),flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')


def inspect(code,sheet=True):
    def setup(width,height,span,z,tilt,samples):
        studio(2548,560,10.22,1.012,.045,16)
        scene=bpy.context.scene
        scene.cycles.samples=6
        scene.cycles.max_bounces=2
    review.setup=setup
    try:
        fraction={'V113':.78,'V213':.42,'V313':.55,'V413':.77}[code]
        review.inspect(code,sheet,action_fraction=fraction)
    finally:
        review.setup=studio
    probe(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code,'--measure' not in args)
