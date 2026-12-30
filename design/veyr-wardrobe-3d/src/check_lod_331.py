"""Reimport and sample the Pollen Festival's motion, wing roots, sleeve clearance
and unequal marigold hems. Exact source provenance, not broad shape proxies;
the original named contacts from review_glade.py are preserved.
"""
from pathlib import Path
import bpy,sys,json,hashlib,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/331-motion.json'
WINGS=[s+' '+k+' wing' for s in ('Left','Right') for k in ('long','lesser')]
CLOTH=['muslin sleeve','Gathered marigold skirt','Striped back drape','Cascading curls','arm']
PAIRS=list(itertools.combinations(WINGS,2))+list(itertools.product(WINGS,CLOTH))+[
 ('muslin sleeve','Wing sockets'),('leg','Saffron underskirt'),
 ('Left embroidered slipper','Right embroidered slipper')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Burgundy gathering bows','Striped apron'}
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    return scene,rig,parts
def probe(tier,path):
    scene,rig,parts=load(path)
    mapping={};rest={k:[] for k in GROUPS}
    for ob in parts:
        current={};mapping[ob.name]=current
        tag=ob.data.attributes.get('_SECTION')
        labels=json.loads(ob['source_sections']) if tag else {}
        for face in ob.data.loop_triangles:
            idx=tuple(face.vertices)
            if tag:
                values={round(tag.data[i].value) for i in idx}
                assert len(values)==1,(tier,ob.name,idx,values)
                name=labels[str(values.pop())]
            else:name=ob.name.split('.')[0]
            for k in GROUPS:
                if name==k or (name.endswith(k)):current.setdefault(k,[]).append(idx)
    # Compact per-section indexing avoids duplication and nearest distance to irrelevant vertices.
    compact={}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    assert min(counts.values())>0,counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in GROUPS};fs={k:[] for k in GROUPS}
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,tri in mapping[ob.name].items():
                    ids,tr=compact[ob.name,k];off=len(ps[k]);ps[k].extend(coords[i] for i in ids)
                    fs[k].extend(tuple(i+off for i in t) for t in tr)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in GROUPS}
            for a,b in PAIRS:
                n=len(trees[a].overlap(trees[b]));m=record[a+'/'+b]
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
            def pos(b):return rig.matrix_world@rig.pose.bones[b].head
            def gap(k,pts):return 1000*min(trees[k].find_nearest(p)[-1] for p in pts)
            skirt=ps['Gathered marigold skirt']
            left,right=[min((v.z for v in skirt if v.x*sign>.14),default=min(v.z for v in skirt)) for sign in (1,-1)]
            chest=rig.pose.bones['chest']
            m=rig.matrix_world@chest.matrix@chest.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            wings=[v for n in WINGS for v in ps[n]]
            row={'frame':frame,'floor_mm':round(1000*floor,5),
                'wrist_height_mm':1000*min(pos('hand'+d).z for d in ('.L','.R')),
                'hem_difference_mm':1000*(left-right),
                'sleeve_gap_mm':min(gap('muslin sleeve',ps[n]) for n in WINGS),
                'mutual_gap_mm':min(gap(a,ps[b]) for a,b in itertools.permutations(WINGS,2)),
                'span_mm':1000*(max(v.x for v in wings)-min(v.x for v in wings)),
                'root_to_vane_gap_mm':max(gap(n,[pos(k+'_root.'+d)]) for n,k,d in zip(WINGS,('fore','hind','fore','hind'),('L','L','R','R'))),
                'socket_drift_mm':1000*max((m@a-b).length for a,b in zip(rest['Wing sockets'],ps['Wing sockets'])),
                'fore_socket_gap_mm':max(gap('Wing sockets',[pos('fore_root.'+d)]) for d in ('L','R')),
                'hind_socket_gap_mm':max(gap('Wing sockets',[pos('hind_root.'+d)]) for d in ('L','R')),
                'inner_skirt_leg_gap_mm':gap('leg',ps['Saffron underskirt'])}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_331_gather_lift':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections / separately skinned membranes' if tier=='10m' else 'exported exact _SECTION provenance and separately skinned membranes','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/331.glb' if tier=='10m' else f'lod/{tier}/331.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
        clips=records[tier]['clips']
        assert len(clips)==5 and sum(c['frames'] for c in clips.values())==227
        assert all(len(c['contact'])==29 for c in clips.values())
        assert not any(v['overlap_frames'] for c in clips.values() for v in c['contact'].values())
        action=clips['action_331_gather_lift']['controls']
        assert action['wrist_height_mm'][1]>1420 and action['span_mm'][1]-action['span_mm'][0]>200
        assert action['hem_difference_mm'][0]>0 and action['sleeve_gap_mm'][0]>0
        assert action['mutual_gap_mm'][0]>0 and action['root_to_vane_gap_mm'][1]<1
        assert min(c['controls']['floor_mm'][0] for c in clips.values())>-1

    OUT.write_text(json.dumps(records,indent=2)+'\n')
