"""Wind direction, crown clearance, talons and selected contacts in the Wind Reader GLB."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_bear_actions import Frame
from finish_v214 import FLAGS,TOES,wind

TESTS=[('Crest and gorget','Compass tunic'),('Bill','Compass tunic'),('Bill','Embroidery'),('Upper brim','Lower brim'),
       ('hat tassel','wing coverts'),('hat tassel','Compass tunic'),('Left greave','Right greave'),
       ('Left toe_inner','Right toe_inner'),('Left tunic vent','Right tunic vent')]
TESTS.extend((key,other) for key in ('wing','wing coverts',*['fan '+str(k) for k in range(5)])
             for other in ('tunic vent','breeches','Saddle belt'))
TESTS.extend(('Tail fan '+str(j),'tunic vent') for j in (-1,0,1))
TESTS.extend(('Pennant '+str(i),'Pennant '+str(j)) for i in range(len(FLAGS)) for j in range(i))
TESTS.extend(('Pennant '+str(i),'Upper brim') for i in range(len(FLAGS)))
TESTS.extend(('Pennant '+str(i),'Finial '+str(j)) for i in range(len(FLAGS)) for j in range(len(FLAGS)) if i!=j)
review.CLEAR['V214']=TESTS


def measure():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(review.ROOT/'rigged/V214.glb'))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    face=next(obj for obj in objects if obj.name=='Gaze')
    # Follow the nearest front-facing iris vertices. The finials do not enter this measure.
    scale=1.95/834
    gaze=[min(range(len(face.data.vertices)),key=lambda k:(face.matrix_world@face.data.vertices[k].co-V((s*21,-49,755))*scale).length) for s in (-1,1)]
    report={}
    for action in bpy.data.actions:
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        last=round(action.frame_range[1])
        ground=[]
        bore=[]
        eye=[]
        errors=[]
        trailing=[]
        for i in range(last+1):
            f=Frame(rig,objects,i)
            ground.append(min(v.z for side in ('Left','Right') for toe in TOES for v in f.vertices(side+' '+toe)))
            eyes=f.vertices('Gaze')
            eye.append(sum(eyes[k].z for k in gaze)/len(gaze))
            bore.append(min(f.tree('Lower brim').find_nearest(p)[-1] for p in f.vertices('Upper brim')))
            direction=wind(i/last,action.name.startswith('action_'))@V((1,0,0))
            for j in range(len(FLAGS)):
                start=f.bone(f'flag_{j}_0')
                first=(f.bone(f'flag_{j}_1')-start).normalized()
                line=(f.bone(f'flag_{j}_3')-start).normalized()
                errors.append(math.degrees(first.angle(direction)))
                trailing.append(math.degrees(line.angle(direction)))
        def span(values):return [round(k(values)*1000,4) for k in (min,max)]
        report[action.name]=dict(samples=last+1,claw_mm=span(ground),gap_mm=span(bore),eye_mm=span(eye),
                max_root_deg=round(max(errors),3),max_trailing_deg=round(max(trailing),3))
        print('FLAG',action.name,report[action.name],flush=True)
    assert sum(row['samples'] for row in report.values())==227
    for metrics in report.values():
        assert metrics['claw_mm'][0]>=-.1 and metrics['gap_mm'][0]>40
        assert metrics['max_root_deg']<.1 and metrics['max_trailing_deg']<6
    path=review.ROOT/'production/poses/V214-wind.json'
    path.write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    original=review.setup
    def studio(*args):return original(2730,648,10.75,1.126,.04,16)
    review.setup=studio
    review.inspect('V214','--measure' not in sys.argv,action_fraction=.25)
    report=measure()
    path=review.ROOT/'production/poses/V214.json'
    records=json.loads(path.read_text())
    for name,row in records.items():
        row['lowest_sole_m']=[round(h*.001,7) for h in report[name]['claw_mm']]
    path.write_text(json.dumps(records,indent=2)+'\n')
    if any(v for r in records.values() for v in r['crossings'].values()):raise ValueError('Selected contact in V214')
