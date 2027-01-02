"""Measure the three fitted spirals on the exported GLBs."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_knyt_interim import TESTS
from check_bear_actions import Frame
import review_export as review
review.CLEAR.update(TESTS)
review.CLEAR['S402']=TESTS['S402']+[
    (piece,surface) for piece in ('Front diagonal sash','Rear diagonal sash','Front pearls','Rear pearls')
    for surface in ('Jacket body','Gold brocade')]


def measure(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig,=[o for o in s.objects if o.type=='ARMATURE']
    objects=[o for o in s.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action,=[a for a in bpy.data.actions if a.name.startswith('action_')]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    rows=[]
    for i in range(65):
        f=Frame(rig,objects,i)
        def closest(x,y):
            tree=f.tree(y)
            return 1000*min(tree.find_nearest(pt)[3] for pt in f.vertices(x))
        def turn(name):
            return rig.pose.bones[name].rotation_quaternion.normalized()
        def delta(name):
            angle=math.degrees(turn(name).angle)
            return min(angle,360-angle)
        def low(name):
            return 1000*min(v.z for v in f.vertices(name))
        def high(name):
            return 1000*max(v.z for v in f.vertices(name))
        tail='Grasping tail'
        row={'tail_reach_mm':1000*max(pt.y for pt in f.vertices(tail))}
        if code=='S102':
            if i==0:angle=0
            else:angle+=math.degrees(last.rotation_difference(turn('tail_0')).angle)
            last=turn('tail_0')
            row.update(twist_path_deg=angle,pack_gap_mm=closest(tail,'Battery'),
                       pack_clearance_mm=low('Battery')-high(tail))
        elif code=='S202':
            row.update(ribbon_gap_mm=closest(tail,'ribbon'),
                       ribbon_clearance_mm=min(low(d+' ribbon') for d in ('Left','Right'))-high(tail))
            for d in ('.L','.R'):
                for j in range(3):row['pendant'+str(j)+d+'_deg']=delta('drop'+str(j)+d)
        else:
            row.update(ship_clearance_mm=low('White plume')-high('Company ship'),
                       vent_mm=closest(tail,'Vent bezel'),pearls_mm=closest(tail,'Rear pearls'),
                       plume_deg=delta('plume_tip'),plume_to_hull_mm=closest('White plume','Company ship'))
        rows.append(row)
    result={k:[round(v,3) for v in (min(a[k] for a in rows),max(a[k] for a in rows))] for k in rows[0]}
    print('COIL_ACTION',code,result,flush=True)
    if code=='S102':
        assert result['twist_path_deg'][1]>=358 and result['pack_gap_mm'][0]>1
    elif code=='S202':
        assert result['tail_reach_mm'][1]-result['tail_reach_mm'][0]>60
        assert result['ribbon_gap_mm'][0]>1
        for d in ('.L','.R'):
            paths={tuple(round(row['pendant'+str(j)+d+'_deg'],2) for row in rows) for j in range(3)}
            assert len(paths)==3
    else:
        assert result['vent_mm'][0]>.1 and result['pearls_mm'][0]>2
        assert result['plume_deg'][1]>5 and result['ship_clearance_mm'][0]>50
    return dict(frames=len(rows),ranges=result)


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        if code.startswith('-'):continue
        review.inspect(code,'--measure' not in sys.argv,action_fraction=.37 if code=='S102' else .5)
        metrics=measure(code)
        path=ROOT/'production/poses'/(code+'.json')
        info=json.loads(path.read_text())
        key,=[k for k in info if k.startswith('action_')]
        info[key]['checks']=metrics
        path.write_text(json.dumps(info,indent=2)+'\n')
        assert not any(c for row in info.values() for c in row['crossings'].values())
