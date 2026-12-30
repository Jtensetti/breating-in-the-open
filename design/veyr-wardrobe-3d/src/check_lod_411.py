"""Re-import and sample 411's original named contact pairs, rigid blue lens visibility and bench fit. Actual exported mesh groups and the original bench geometry; sampled baked motion only.
"""
from pathlib import Path
import bpy,sys,json,hashlib,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/411-motion.json'
PAIRS=[
 ('Right studded boot','Left studded boot'),('Ivory mask and carved ridges','Folded wool scarf'),
 ('Inlaid lenses','Open nape storm hood'),('Short canvas pack','speckled hand and crescent'),
 ('Short canvas pack','gathered trouser leg'),('Short canvas pack','sawtooth cuff'),
 ('Short canvas pack','quilted sleeve'),('Quilted guard coat','gathered trouser leg'),
 ('Quilted guard coat','riveted knee shell'),('Quilted guard coat','speckled hand and crescent'),
 ('Quilted guard coat','sawtooth cuff'),('star pocket','speckled hand and crescent'),
 ('star pocket','sawtooth cuff'),('star pocket','gathered trouser leg'),
 ('Front opening and lower lining','gathered trouser leg'),('riveted knee shell','studded boot')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Nape and speckled head'}
W,D,H=.97,.78,.434
START=.125
BENCH_GROUPS=('Quilted guard coat','Short canvas pack','gathered trouser leg')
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
    # Original bench fixture, same dimensions and placement as review_nave_women.py.
    bench=BVHTree.FromPolygons([Vector((x,y,z)) for z in (0,H) for y in (START,START+D) for x in (-W/2,W/2)],
        [(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
    # Identify mineral-blue pupil samples by actual vertex dye. Record a local
    # head-relative forward visibility ray against the mask/hood (not an image heuristic).
    pupil={}
    for ob in parts:
        ids=set()
        c=ob.data.color_attributes.get('Color')
        if c is None:continue
        for t in ob.data.loop_triangles:
            if tuple(t.vertices) not in mapping[ob.name].get('Inlaid lenses',[]):continue
            for vi,li in zip(t.vertices,t.loops):
                r,g,b,a=c.data[li if c.domain=='CORNER' else vi].color
                if r<.25 and g>.48 and b>.48:ids.add(vi)
        if ids:pupil[ob.name]=sorted(ids)
    assert pupil,'mineral-blue eyes missing'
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
            def gap(a,b):
                return 1000*min(trees[b].find_nearest(p)[-1] for p in ps[a])
            head=rig.pose.bones['head']
            m=rig.matrix_world@head.matrix@head.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            direction=(m.to_3x3()@Vector((0,-1,0))).normalized()
            samples=[]
            for ob in parts:
                if ob.name not in pupil:continue
                ev=ob.evaluated_get(graph)
                samples.extend(ev.matrix_world@ev.data.vertices[i].co for i in pupil[ob.name])
            visible=0
            for target in samples:
                root=target+direction*.3
                if all(trees[k].ray_cast(root,-direction,.2995)[0] is None for k in ('Ivory mask and carved ridges','Open nape storm hood')):
                    visible+=1
            points=[p for p in ps['Quilted guard coat'] if START<=p.y<=START+D]
            row={'frame':frame,'floor_mm':round(1000*floor,5),'hip_z_mm':1000*pos('hips').z,
                'pupil_samples':len(samples),'pupil_forward_visible':visible,
                'mask_to_scarf_mm':gap('Ivory mask and carved ridges','Folded wool scarf'),
                'lens_to_hood_mm':gap('Inlaid lenses','Open nape storm hood'),
                'pack_gap_mm':1000*(min(v.z for v in ps['Short canvas pack'])-H),
                'back_gap_mm':1000*(min(p.z for p in points)-H) if points else 1000,
                'bench_overlaps':sum(len(bench.overlap(trees[k])) for k in BENCH_GROUPS) if action.name=='action_411_bench' else 0,
                **{('bench_'+k+'_overlaps'):len(bench.overlap(trees[k])) if action.name=='action_411_bench' else 0 for k in BENCH_GROUPS}}
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_411_bench':clips['frame_samples']=rows
        result[action.name]=clips
    return {'bench_dimensions_m':[W,D,H],'bench_front_y_m':START,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/411.glb' if tier=='10m' else f'lod/{tier}/411.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
