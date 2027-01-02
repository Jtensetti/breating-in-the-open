"""Re-import and inspect all four membranes in each motion."""
from pathlib import Path
import sys
import itertools
import json
import bpy
import math
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from finish_glade import LABELS,ROOT
from check_bear_actions import Frame
TESTS={
    '311':[('Hip rings and line coils','arm and hand'),('Left scuffed boot','Right scuffed boot')],
    '321':[('Riding breeches','Split scout coat'),('Split scout coat','riding boot'),('Left riding boot','Right riding boot')],
    '331':[('muslin sleeve','Wing sockets'),('leg','Saffron underskirt'),('Left embroidered slipper','Right embroidered slipper')],
    '341':[('leg','Trailing wrap and high step opening'),('Left strapped sandal','Right strapped sandal')]
}
for code,pairs in TESTS.items():
    names=[s+n for s in ('Left ','Right ') for n in LABELS[code]]
    pairs.extend(itertools.combinations(names,2))
    clothing={'311':['Hip rings and line coils','Load bearing harness','arm and hand','trouser leg'],
              '321':['Split scout coat','Poppy embroidery','plait','sleeve'],
              '331':['muslin sleeve','Gathered marigold skirt','Striped back drape','Cascading curls','arm'],
              '341':['Clasped shoulder fall','Trailing wrap and high step opening','Crossed pale sash','arm']}
    pairs.extend(itertools.product(names,clothing[code]))
review.CLEAR.update(TESTS)


def probe(code):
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
    names=[s+n for s in ('Left ','Right ') for n in LABELS[code]]
    rows=[]
    for i in range(65):
        f=Frame(rig,objects,i)
        def gap(a,b):
            tree=f.tree(b)
            return min(tree.find_nearest(v)[3] for v in f.vertices(a))*1000
        def lateral(x):
            return 1000*(max(v.x for v in x)-min(v.x for v in x))
        wings=[v for n in names for v in f.vertices(n)]
        row={'span_mm':lateral(wings),
             'mutual_gap_mm':min(gap(a,b) for a,b in itertools.permutations(names,2))}
        if code=='311':
            row.update(hand_reach_mm=-1000*f.bone('hand.L').y,
                       line_gap_mm=min(gap(n,'Hip rings and line coils') for n in names))
        elif code=='321':
            coat=f.vertices('Split scout coat')
            if not i:
                points=[j for j,v in enumerate(coat) if v.y>.08 and v.z<.74]
                saddle=min(coat[j].z for j in points)
            roots=[f.bone(p+'_root.'+d) for d in ('L','R') for p in ('fore','hind')]
            row.update(saddle_rise_mm=1000*(min(coat[j].z for j in points)-saddle),
                       root_reach_mm=1000*max(min((v-r).length for v in f.vertices(n))
                                              for r,n in zip(roots,names)),
                       primary_tip_mm=1000*f.bone('fore_tip.L').z)
        elif code=='331':
            skirt=f.vertices('Gathered marigold skirt')
            left,right=[min(v.z for v in skirt if v.x*sign>.14) for sign in (1,-1)]
            row.update(wrist_height_mm=1000*min(f.bone('hand'+d).z for d in ('.L','.R')),
                       hem_difference_mm=1000*(left-right),
                       sleeve_gap_mm=min(gap(n,'muslin sleeve') for n in names))
        elif code=='341':
            for j,side in enumerate(('left','right')):
                row[side+'_reach_mm']=1000*max(abs(v.x) for n in names[j*2:j*2+2] for v in f.vertices(n))
            row.update(flap_gap_mm=min(gap(n,'Clasped shoulder fall') for n in names),
                       fold_gap_mm=min(gap(n,'Trailing wrap and high step opening') for n in names))
        rows.append(row)
    bounds={k:[round(fn(r[k] for r in rows),3) for fn in (min,max)] for k in rows[0]}
    print('GLADE',code,bounds,flush=True)
    report=ROOT/'production/poses'/(code+'.json')
    data=json.loads(report.read_text())
    data[action.name]['work_check']=dict(frames=len(rows),ranges=bounds,
        samples={i:{k:round(v,3) for k,v in rows[i].items()} for i in range(0,len(rows),4)})
    report.write_text(json.dumps(data,indent=2)+'\n')
    assert all(not hits for clip in data.values() for hits in clip['crossings'].values())
    assert bounds['mutual_gap_mm'][0]>0
    assert bounds['span_mm'][1]-bounds['span_mm'][0]>200


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        if code.startswith('-'):continue
        review.inspect(code,'--measure' not in sys.argv,spacing=2.12,
                       action_fraction=.29 if code=='341' else .5)
        probe(code)
