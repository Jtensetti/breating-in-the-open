"""Measure the actual task-specific travel in each exported action, in millimetres."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from mathutils.bvhtree import BVHTree
from check_bear_actions import Frame


def distance(frame,a,b):
    surface=frame.tree(b)
    return 1000*min(surface.find_nearest(v)[3] for v in frame.vertices(a))


def solid(lo,hi):
    corners=[V((x,y,z))*.001 for z in [lo[2],hi[2]] for y in [lo[1],hi[1]] for x in [lo[0],hi[0]]]
    faces=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)]
    return BVHTree.FromPolygons(corners,faces)


def check(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action,=[a for a in bpy.data.actions if a.name.startswith('action_')]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    rows=[]
    crate=solid((-157,-347,454),(157,-149,532))
    beam=solid((169,-258,860),(393,-28,974))
    seat=solid((-54,18,0),(54,148,102))
    for i in range(65):
        f=Frame(rig,objects,i)
        # Fixture coordinates are in millimetres, in the Blender export frame.
        def both(part):
            return f.vertices('Left '+part)+f.vertices('Right '+part)
        def height(pts):
            return 1000*max(v.z for v in pts)
        def floor(pts):
            return 1000*min(v.z for v in pts)
        def gap(name,lo,hi):
            # Minimum vertex distance to a rectangular solid. Negative inside.
            pts=f.vertices(name)
            centre=V(lo).lerp(V(hi),.5)
            half=V(hi)-centre
            delta=[(abs(v.x*1000-centre.x)-half.x, abs(v.y*1000-centre.y)-half.y,
                    abs(v.z*1000-centre.z)-half.z) for v in pts]
            return min(max(d) if max(d)<0 else sum(max(x,0)**2 for x in d)**.5 for d in delta)
        entry={'hips':1000*f.bone('hips').z}
        if code=='212':
            chest='Speckled breast and belly'
            for side in ['Left','Right']:
                arm=side+' pebbled arm'
                hand=f.vertices(side+' grip')
                entry[side+'_shoulder_contacts']=len(f.tree(chest).overlap(f.tree(arm)))
                entry[side+'_hand_height']=height(hand)
                entry[side+'_rung_gap']=min(math.hypot(v.y*1000+218,v.z*1000-1101)-16 for v in hand)
                entry[side+'_waist_lift']=floor(f.vertices(side+' open vest'))-height(f.vertices('Hardware belt'))
                strap=side+' front brace'
                entry[side+'_brace_span']=height(f.vertices(strap))-floor(f.vertices(strap))
                entry[side+'_belt_contacts']=len(f.tree(strap).overlap(f.tree('Hardware belt')))
        elif code=='222':
            entry['tail_height']=floor(f.vertices('Curl'))
            entry['pelvis_floor']=floor(f.vertices('Seat and tail root'))
            entry['rear_trim_gap']=distance(f,'Curl','Rear piping')
            entry['tail_seam_contacts']=len(f.tree('Curl').overlap(f.tree('Seat and tail root')))
            entry['seat_gap']=gap('Seat and tail root',(-54,18,0),(54,148,102))
            entry['tail_stool_gap']=gap('Curl',(-54,18,0),(54,148,102))
            entry['seat_crossings']=sum(len(seat.overlap(f.tree(p))) for p in ('Seat and tail root','leg','ankle boot','Curl','skirt','Bound hem'))
            entry['knee_flex_deg']=math.degrees(f.axis('thigh.L').angle(f.axis('shin.L')))
        elif code=='232':
            # Keep the shallow produce crate in place throughout the reach.
            for part in ['Left grip','Right grip','Right hip knot','Front diagonal apron','Wound apple sash']:
                entry[part+'_gap']=gap(part,(-157,-347,454),(157,-149,532))
            entry['crate_crossings']=sum(len(crate.overlap(f.tree(p))) for p in f.mesh)
            entry['knot_knee_gap']=min(distance(f,'Right hip knot',side+' gathered trouser leg') for side in ('Left','Right'))
            entry['apron_front']=-min(v.y for v in f.vertices('Front diagonal apron') if v.z>.454)*1000
        else:
            entry['knee_flex_deg']=math.degrees(f.axis('thigh.L').angle(f.axis('shin.L')))
            entry['beam_crossings']=sum(len(beam.overlap(f.tree(p))) for p in f.mesh)
            entry['beam_gap']=gap('Left mottled hand',(169,-258,860),(393,-28,974))
            entry['hood_height']=height(f.vertices('Folded hood'))
            entry['head_over_hood']=height(f.vertices('Muzzle and throat'))-entry['hood_height']
            entry['tail_rope_gap']=distance(f,'Speckled coil','Knotted rope ends')
            entry['reaching_hand']=height(f.vertices('Left mottled hand'))
        rows.append(entry)
    result={key:[round(q,3) for q in (rows[0][key],rows[32][key],min(r[key] for r in rows),max(r[key] for r in rows))]
            for key in rows[0]}
    print('MOTION',code,result,flush=True)
    if code=='212':
        for side in ['Left','Right']:
            assert result[side+'_shoulder_contacts'][2]>0 and result[side+'_belt_contacts'][2]>0
            assert 0<result[side+'_rung_gap'][2]<5
            assert result[side+'_hand_height'][1]>1080
            assert result[side+'_waist_lift'][1]-result[side+'_waist_lift'][0]>25
            assert result[side+'_brace_span'][3]-result[side+'_brace_span'][2]<3
    if code=='222':
        assert result['rear_trim_gap'][2]>10 and result['tail_seam_contacts'][2]>0
        assert result['seat_crossings'][3]==0 and result['tail_stool_gap'][2]>40
        assert result['knee_flex_deg'][1]>100
    if code=='232':
        assert result['crate_crossings'][3]==0
        assert 0<result['Left grip_gap'][1]<4 and 0<result['Right grip_gap'][1]<4
        assert 0<result['Front diagonal apron_gap'][1]<3
        assert result['Right hip knot_gap'][2]>5 and result['knot_knee_gap'][2]>10
    if code=='242':
        assert result['knee_flex_deg'][1]>95 and result['beam_crossings'][3]==0
        assert 0<result['beam_gap'][2]<10 and result['tail_rope_gap'][2]>150
        assert result['head_over_hood'][2]>150
    return dict(action=action.name,frames=len(rows),columns=['start','middle','minimum','maximum'],mm_except_deg_and_counts=result)


if __name__=='__main__':
    data={code:check(code) for code in ('212','222','232','242')}
    (ROOT/'production/poses/canal-actions.json').write_text(json.dumps(data,indent=2)+'\n')
