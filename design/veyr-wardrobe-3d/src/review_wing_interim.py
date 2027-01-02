"""Measure four wing membranes, hand travel and bark clearance at 30 Hz."""
from pathlib import Path
import math
import sys
import bpy
import json

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_wing_interim import TESTS,UPPER,LOWER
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
        if code=='S103':
            row.update(webbing_gap_mm=min(gap(n,'Flight webbing') for n in WING_LABELS),
                       light_gap_mm=min(gap(n,'Cold light') for n in WING_LABELS))
        else:
            def distance(v):return 1000*math.hypot(v.x,v.y+.405)-176
            palms=[v for side in ('Left','Right') for v in f.vertices(side+' hand')]
            row.update(wrist_mm=-1000*f.bone('hand.L').y,
                       bark_gap_mm=min(distance(v) for v in f.vertices(UPPER)),
                       hand_gap_mm=min(distance(v) for v in palms),
                       palm_depth_mm=-1000*min(v.y for v in palms),
                       rung_height_mm=max(1000*min(v.z for v in f.vertices(side+' shoe'))
                                          for side in ('Left','Right')))
        rows.append(row)
    bounds={k:[round(fn(r[k] for r in rows),3) for fn in (min,max)] for k in rows[0]}
    print('ORCHID',code,bounds,flush=True)
    report=ROOT/'production/poses'/(code+'.json')
    data=json.loads(report.read_text())
    data[action.name]['work_check']=dict(frames=len(rows),ranges=bounds)
    report.write_text(json.dumps(data,indent=2)+'\n')
    assert all(not hits for clip in data.values() for hits in clip['crossings'].values())
    assert all(v[0]>0 for k,v in bounds.items() if k.endswith('gap_mm'))
    assert bounds['span_mm'][1]-bounds['span_mm'][0]>300


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        if code.startswith('-'):continue
        review.inspect(code,'--measure' not in sys.argv,spacing=2.14)
        measure(code)
