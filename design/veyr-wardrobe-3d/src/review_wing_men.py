"""Measure the chart sleeve, seat patch, purse and delayed swags at 30 Hz."""
from pathlib import Path
import math
import sys
import bpy
import json

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_wing_men import TESTS,UPPER,LOWER
from wing_cuts import WING_LABELS
from check_bear_actions import Frame
import review_export as review
review.CLEAR.update(TESTS)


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
        def gap(a,b):
            tree=f.tree(b)
            return min(tree.find_nearest(v)[3] for v in f.vertices(a))*1000
        wings=[v for n in WING_LABELS for v in f.vertices(n)]
        row={'span_mm':1000*(max(v.x for v in wings)-min(v.x for v in wings)),
             'skin_gap_mm':min(gap(n,UPPER) for n in WING_LABELS)}
        if code=='V111':
            row.update(pouch_gap_mm=min(gap(n,'Left chart pouch') for n in WING_LABELS),
                       collar_gap_mm=min(gap(n,'Vented stock') for n in WING_LABELS),
                       pouch_depth_mm=-min(v.y for v in f.vertices('Left chart pouch'))*1000)
        elif code=='V211':
            row.update(binding_gap_mm=min(gap(n,'Vest bindings') for n in WING_LABELS),
                       patch_gap_mm=min(gap(n,'Replacement seat') for n in WING_LABELS),
                       left_shoe_height_mm=min(v.z for v in f.vertices('Left shoe'))*1000)
        elif code=='V311':
            bag=f.vertices('Right hop bag')
            row.update(purse_gap_mm=min(gap(n,'Right hop bag') for n in WING_LABELS),
                       right_of_centre_mm=-1000*max(v.x for v in bag),
                       bag_depth_mm=-min(v.y for v in bag)*1000)
        else:
            necklaces=f.vertices('Left Chains')+f.vertices('Right Chains')
            wrap=f.vertices('Court wrap')
            row.update(wing_gap_mm=min(gap(n,'Chains') for n in WING_LABELS),
                       wrap_gap_mm=1000*(min(v.z for v in necklaces)-max(v.z for v in wrap)),
                       chain_angle_deg=math.degrees(rig.pose.bones['chain.L'].rotation_quaternion.angle))
        rows.append(row)
    bounds={k:[round(fn(r[k] for r in rows),3) for fn in (min,max)] for k in rows[0]}
    print('THORN',code,bounds,flush=True)
    report=ROOT/'production/poses'/(code+'.json')
    data=json.loads(report.read_text())
    data[action.name]['work_check']=dict(frames=len(rows),ranges=bounds)
    report.write_text(json.dumps(data,indent=2)+'\n')
    assert all(not hits for clip in data.values() for hits in clip['crossings'].values())
    assert all(v[0]>0 for k,v in bounds.items() if k.endswith('gap_mm'))
    if code=='V311':assert bounds['right_of_centre_mm'][0]>0
    if code=='V211':assert bounds['left_shoe_height_mm'][1]>55
    if code=='V411':
        peak=max(range(len(rows)),key=lambda i:rows[i]['span_mm'])
        follows=max(range(len(rows)),key=lambda i:rows[i]['chain_angle_deg'])
        print('DELAY',peak,follows,flush=True)
        assert peak<follows
        data[action.name]['work_check']['peaks']={'span_frame':peak,'chains_frame':follows}
        report.write_text(json.dumps(data,indent=2)+'\n')
    assert bounds['span_mm'][1]-bounds['span_mm'][0]>300


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        if code.startswith('-'):continue
        review.inspect(code,'--measure' not in sys.argv,spacing=2.14)
        measure(code)
