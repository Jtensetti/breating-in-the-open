"""Re-import and measure exported Bearfolk variations. --measure skips rendering."""
import json
from pathlib import Path
import sys
import bpy

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_actions import Frame
from check_bear_variations import TESTS

for code,pairs in TESTS.items():
    review.CLEAR[code]=pairs.copy()
review.CLEAR['V116'] += [('lamellar row 3','trousers'),('paw','belt pouch'),('lamellar row 3','paw'),
                         ('lamellar row 2','welted boot'),('lamellar row 2','trousers')]
review.CLEAR['V116'] += [('lamellar row '+str(i),'breastplate') for i in range(1,4)]
review.CLEAR['V216'] += [('round ear','Tall felt hat'),('vented coat skirt','welted boot'),
                         ('vented coat skirt','trousers'),('paw','vented coat skirt')]
review.CLEAR['V316'] += [('Dark pleated skirt','welted boot'),('Dark pleated skirt','trousers'),
                         ('Left green fan','trousers'),('Dark pleated skirt','paw'),
                         ('Diagonal bird apron','Left green fan'),('Diagonal bird apron','Dark pleated skirt')]
review.CLEAR['V416'] += [('Right trailing mantle','slashed breeches'),('Right court shoe','Left court shoe')]

studio=review.setup


def probe(code):
    """Report the plate-specific distances on the exported skin, in metres."""
    dest=SRC.parent/'production'/'poses'/(code+'.json')
    data=json.loads(dest.read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    for name,item in data.items():
        work=name.startswith('action_')
        if not work and code!='V416':continue
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        rows=[]
        for tick in range(item['last_frame']+1):
            f=Frame(rig,objects,tick)
            if code=='V116':
                gaps={}
                for side in ('Left ','Right '):
                    rim=f.vertices(side+'lamellar row 3')
                    for other in ('trousers','welted boot'):
                        tree=f.tree(side+other)
                        gaps[side+other]=min(tree.find_nearest(v)[3] for v in rim)
                rows.append(dict(knee_height_m=f.bone('shin.R').z,
                                 kneeling_leg_bottom_m=min(p.z for p in f.vertices('Right trousers')),
                                 lowest_plate_m=min(p.z for p in f.vertices('Right lamellar row 3')),
                                 boot_to_plate_m=min(v for k,v in gaps.items() if 'boot' in k),
                                 trouser_to_plate_m=min(v for k,v in gaps.items() if 'trousers' in k)))
            if code=='V216':
                rim=f.tree('Right moon half')
                gap=min(rim.find_nearest(v)[3] for v in f.vertices('Left moon half'))
                horse=min(p.z for p in f.vertices('Horse finial'))
                rows.append(dict(moon_gap_m=gap,horse_above_2m_rail_m=horse-2,
                                 hip_height_m=f.bone('hips').z))
            if code=='V316':
                if tick==0:
                    obj=bpy.data.objects['Left green fan']
                    hem=[v for v in obj.data.vertices if (obj.matrix_world@v.co).z<.34]
                    edges=[fn(hem,key=lambda v:(obj.matrix_world@v.co).x).index for fn in (min,max)]
                fan=f.vertices('Left green fan')
                rows.append(dict(fan_chord_m=(fan[edges[0]]-fan[edges[1]]).length,
                                 left_ankle_forward_m=f.bone('foot.R').y-f.bone('foot.L').y))
            if code=='V416':
                shoes=[v for side in ('Left ','Right ') for v in f.vertices(side+'court shoe')]
                mantle=f.vertices('Right trailing mantle')
                row=dict(sole_floor_m=min(p.z for p in shoes),hem_floor_m=min(p.z for p in mantle))
                if work:
                    # Use the entire near side plane of the stack as a conservative
                    # clearance test throughout the pass, even beyond the sacks.
                    row['stack_plane_gap_m']=min(p.x for p in mantle)+.91
                    row['toe_lead_m']=min(p.y for p in mantle if p.z<.15)-min(p.y for p in shoes)
                rows.append(row)
        ranges={key:[round(fn(r[key] for r in rows),5) for fn in (min,max)] for key in rows[0]}
        if code=='V416':
            item['lowest_sole_m']=ranges['sole_floor_m']
            item['hem_floor_m']=ranges['hem_floor_m']
        if work:
            result={'ranges':ranges,'work_frame_count':len(rows)}
            if code=='V216':result['settled_moon_gap_m']=round(rows[-1]['moon_gap_m'],5)
            if code=='V316':
                result['steps']={str(i):{k:round(v,5) for k,v in rows[i].items()} for i in range(0,65,16)}
            item['work_check']=result
            print('MEASURE',code,json.dumps(result),flush=True)
    dest.write_text(json.dumps(data,indent=2)+'\n')



def inspect(code,sheet=True):
    def setup(width,height,span,z,tilt,samples):
        top=2.90 if code=='V216' else 2.45
        # Widen cells for the mantle and extended gauntlets. The studio
        # adds each snapshot in order, followed by its two rotated copies.
        spacing=.0 if code=='V316' else .22
        copies=list(bpy.context.scene.objects)
        assert len(copies)%7==0
        for i,obj in enumerate(copies):
            obj.location.x+=(i//(len(copies)//7)-3)*spacing
        span=10.43+7*spacing
        width=2548 if not spacing else 2800
        studio(width,round(width*top/span),span,top/2-.025,.045,16)
        scene=bpy.context.scene
        scene.cycles.samples=6
        scene.cycles.max_bounces=2
    review.setup=setup
    try:
        review.inspect(code,sheet)
    finally:
        review.setup=studio
    probe(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code,'--measure' not in args)
