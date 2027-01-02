"""Measure the re-imported Candle Maker, including both ends of the free strip."""
from pathlib import Path
import json
import sys
import bpy
from mathutils.kdtree import KDTree

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_actions import Frame
from finish_v304 import CODE, MASK, HOOD, COWL, RUFF, APRON, STRIP

PANTS='gathered trouser leg'
BANDS='removable ankle braid'
HANDS='hand and forearm'
review.CLEAR[CODE]=[
    (MASK,HOOD),(MASK,COWL),(MASK,RUFF),(MASK,'Head and ears'),
    (RUFF,'slashed sleeve'),(HOOD,'Head and ears'),
    (PANTS,APRON),(PANTS,STRIP),(PANTS,'Gold apron stripe'),
    (HANDS,PANTS),(HANDS,APRON),(HANDS,STRIP),(HANDS,'Gold apron stripe'),
    (HANDS,BANDS),(HANDS,RUFF),(BANDS,STRIP),(STRIP,'shoe'),
    ('Left shoe','Right shoe'),('Left '+BANDS,'Right '+BANDS)
]


def anchors(objects):
    """Match the coincident sewn edges by unposed position before skinning."""
    def original(name):
        obj=next(o for o in objects if o.name==name)
        return [obj.matrix_world@v.co for v in obj.data.vertices]
    strip=original(STRIP)
    tree=KDTree(len(strip))
    for i,p in enumerate(strip):tree.insert(p,i)
    tree.balance()
    seam={}
    for i,p in enumerate(original(APRON)):
        q,j,d=tree.find(p)
        if d<.000005:
            seam[round(p.x,5)]=(i,j)
    assert len(seam)==33,len(seam)
    return [seam[x] for x in sorted(seam)]


def probe():
    path=SRC.parent/'production'/'poses'/(CODE+'.json')
    data=json.loads(path.read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(CODE+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    pairs=anchors(objects)
    for name,item in data.items():
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        work=name.startswith('action_')
        floor=[]
        soles=[]
        rows=[]
        for tick in range(item['last_frame']+1):
            f=Frame(rig,objects,tick)
            verts={part:f.vertices(part) for part in f.mesh}
            lows={part:min(v.z for v in vertices) for part,vertices in verts.items()}
            floor.append(min((z,part,tick) for part,z in lows.items()))
            soles.append(min(lows[side+' shoe'] for side in ('Left','Right')))
            gap=[(verts[APRON][i]-verts[STRIP][j]).length for i,j in pairs]
            row=dict(min_seam_gap=min(gap),max_seam_gap=max(gap))
            for side,j in (('Left',pairs[-1][1]),('Right',pairs[0][1])):
                hand=side+' '+HANDS
                row[side+'_corner_to_hand']=f.tree(hand).find_nearest(verts[STRIP][j])[3]
                if work:
                    trim=f.tree(STRIP)
                    row[side+'_hand_to_trim']=min(trim.find_nearest(v)[3] for v in verts[hand])
            for part in (HOOD,COWL,RUFF):
                tree=f.tree(part)
                row['mask_to_'+part]=min(tree.find_nearest(v)[3] for v in verts[MASK])
            rows.append(row)
        z,part,frame=min(floor)
        item['ground_check']=dict(frames=len(floor),min_mm=round(z*1000,3),part=part,frame=frame)
        item['lowest_sole_m']=[round(fn(soles),5) for fn in (min,max)]
        ranges={key:[round(fn(r[key] for r in rows),6) for fn in (min,max)] for key in rows[0]}
        samples={str(i):{k:round(v,5) for k,v in rows[i].items()} for i in range(0,len(rows),4)}
        item['seam_samples']=len(pairs)
        item['ranges_m']=ranges
        if work:
            item['work_check']=dict(work_frame_count=len(rows),ranges=ranges,samples=samples,
                hold_18_to_47_max_gap_m={side:round(max(row[side+'_hand_to_trim']
                    for row in rows[18:48]),6) for side in ('Left','Right')})
        print('CHECK',name,item['ground_check'],ranges,flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')
    for name,item in data.items():
        assert not any(item['crossings'].values()),name
        assert item['ground_check']['min_mm']>=-.01
        if 'work_check' in item:
            samples=item['work_check']['samples']
            for t in (0,16,48,64):assert samples[str(t)]['max_seam_gap']<.00001
            assert samples['32']['min_seam_gap']>.12
            assert max(item['work_check']['hold_18_to_47_max_gap_m'].values())<.002
        else:assert item['ranges_m']['max_seam_gap'][1]<.00001


def inspect():
    if '--every-frame' not in sys.argv:sys.argv.append('--every-frame')
    studio=review.setup
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        studio(2646,465,10.22,.873,.035,16)
        scene.cycles.samples=4
        scene.cycles.max_bounces=2
    review.setup=setup
    try:review.inspect(CODE,'--measure' not in sys.argv)
    finally:review.setup=studio
    probe()


if __name__=='__main__':inspect()
