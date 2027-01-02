"""Measure the exported V207, then use the shared collision review and pose sheet.

Blender: -P src/review_v207.py -- --every-frame --fast V207
production/poses/V207.json keeps the shared schema. Extra checks go to V207-clearance.json.
"""
from pathlib import Path
import json
import sys
import bpy
from mathutils.bvhtree import BVHTree

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as shared

CODE='V207'
U=1.75/906
BRUSH='White tipped brush'
CLIPS=['idle-loop','walk-loop','run-loop','turn','action_V207_trot']
shared.CLEAR[CODE]=[
    ('Split riding jacket',BRUSH),('Cornflower embroidery',BRUSH),('riding boot',BRUSH),
    ('Split riding jacket','Saddle belt'),('Split riding jacket','gloved hand'),
    ('riding breeches','gloved hand'),('Braided chin cord','gloved hand')]


def measure():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(shared.ROOT/'rigged'/(CODE+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    parts={o.name:o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig}
    rest={k:[o.matrix_world@v.co for v in o.data.vertices] for k,o in parts.items()}
    tris={}
    materials=set()
    faults,contacts=[],[]
    unbound=crowded=flat_uv=0
    hardware=[]
    for k,o in parts.items():
        data=o.data
        data.calc_loop_triangles()
        tris[k]=[tuple(t.vertices) for t in data.loop_triangles]
        materials.update(m.name for m in data.materials if m)
        for v in data.vertices:
            ws=[g.weight for g in v.groups if g.weight>0]
            unbound+=abs(sum(ws)-1)>.002
            crowded+=len(ws)>4
        if data.uv_layers.active:
            uv=data.uv_layers.active.data
            for t in data.loop_triangles:
                a,b,c=[uv[i].uv for i in t.loops]
                flat_uv+=abs((b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x))<1e-12
        else:faults.append('no UV on '+k)
        edges={e for f in data.polygons if data.materials[f.material_index].name.startswith('Hardware')
               for e in f.edge_keys}
        hardware.extend((k,a,b,(rest[k][a]-rest[k][b]).length) for a,b in edges)
    total=sum(map(len,tris.values()))
    if total>18000:faults.append('triangle budget')
    if len(materials)>2:faults.append('material budget')
    if unbound:faults.append('%d vertices without unit weights'%unbound)
    if crowded:faults.append('%d vertices with over four weights'%crowded)
    if not hardware:faults.append('no hardware found')
    actions={a.name:a for a in bpy.data.actions}
    missing=[n for n in CLIPS if n not in actions]
    if missing:raise RuntimeError('Missing clips: '+str(missing))

    coat='Split riding jacket'
    points=[i for i,p in enumerate(rest[coat]) if p.z<575*U and p.y>0]
    flowers=[i for i,p in enumerate(rest['Cornflower embroidery']) if p.z>668*U]
    # The brush root is deliberately seated inside the breeches. Test below it.
    lower=[t for t in tris[BRUSH] if max(rest[BRUSH][i].z for i in t)<470*U]
    for track in rig.animation_data.nla_tracks:track.mute=True
    clips={}
    for name in CLIPS:
        action=actions[name]
        rig.animation_data.action=action
        if hasattr(action,'slots') and len(action.slots):
            rig.animation_data.action_slot=action.slots[0]
        end=round(action.frame_range[1])
        gap,flower,stretch=(1e9,None),(1e9,None),(0.,None)
        crossings,seat,ends=[],[],[]
        step=1 if '--every-frame' in sys.argv else 2
        for frame in sorted(set(range(0,end+1,step))|{end}):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            now={}
            for k,o in parts.items():
                ev=o.evaluated_get(graph)
                now[k]=[ev.matrix_world@v.co for v in ev.data.vertices]
            brush=BVHTree.FromPolygons(now[BRUSH],tris[BRUSH],all_triangles=True)
            gap=min(gap,(min(brush.find_nearest(now[coat][i])[3] for i in points)*1000,frame))
            margin=min(now['Cornflower embroidery'][i].z for i in flowers)-max(p.z for p in now[BRUSH])
            flower=min(flower,(margin*1000,frame))
            tip=BVHTree.FromPolygons(now[BRUSH],lower,all_triangles=True)
            hits=sum(len(tip.overlap(BVHTree.FromPolygons(now[k],tris[k],all_triangles=True)))
                     for k in ('Left riding breeches','Right riding breeches'))
            if hits:crossings.append([frame,hits])
            error=max((abs((now[k][a]-now[k][b]).length-r) for k,a,b,r in hardware),default=0)*1000
            if error>stretch[0]:stretch=(error,frame)
            seat.append((rig.matrix_world@rig.pose.bones['Seat'].head).z*1000)
            if frame in (0,end):ends.append([p.copy() for b in rig.pose.bones for p in (b.head,b.tail)])
        closure=max((a-b).length for a,b in zip(*ends))*1000
        clips[name]=dict(last_frame=end,jacket_point_to_brush_mm=[round(gap[0],2),gap[1]],
            flower_above_brush_mm=[round(flower[0],2),flower[1]],brush_breeches_below_root=crossings,
            hardware_stretch_mm=[round(stretch[0],4),stretch[1]],
            seat_height_mm=[round(min(seat),1),round(max(seat),1)],closure_mm=round(closure,4))
        if stretch[0]>.05:faults.append(name+': hardware deforms')
        if name!='turn' and closure>.5:faults.append(name+': first and last poses differ')
        if gap[0]<2:contacts.append(name+': jacket point within 2 mm of brush')
        if flower[0]<0:contacts.append(name+': brush reaches the flowers')
        if crossings:contacts.append(name+': brush crosses breeches below the root')
        print('CLEARANCE',name,clips[name],flush=True)
    report=dict(triangles=total,parts={k:len(v) for k,v in tris.items()},materials=sorted(materials),
        zero_area_uv_triangles=flat_uv,clips=clips,faults=faults,contacts_to_review=contacts)
    dest=shared.ROOT/'production'/'poses'
    dest.mkdir(parents=True,exist_ok=True)
    (dest/(CODE+'-clearance.json')).write_text(json.dumps(report,indent=2)+'\n')
    print('SUMMARY',total,sorted(materials),'zero-area UV',flat_uv,'FAULTS',faults,'CONTACTS',contacts,flush=True)
    return faults


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if [a for a in args if not a.startswith('-')]!=[CODE]:raise SystemExit('This source reviews V207 only')
    faults=measure()
    shared.inspect(CODE,'--measure' not in args)
    if '--measure' not in args:
        shared.inspect(CODE,True,action_fraction=0,suffix='-seated')
    if faults:
        print('FAILED',faults,flush=True)
        sys.exit(1)
