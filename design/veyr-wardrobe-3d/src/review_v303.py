"""Check the skinned V303 GLB at every frame and render the seven review poses.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/review_v303.py -- V303 --every-frame --fast
"""
from pathlib import Path
from math import *
from itertools import combinations
import bpy
import sys
import json
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from finish_v303 import CODE,ROOT,U,WARP,WEFT,LINING,APRON,WINGS,WING_LABELS,UPPER,LOWER
from validate_rig import Glb

PAIRS=list(combinations(WING_LABELS,2))
for wing in WINGS:
    PAIRS.extend((wing,key) for key in (UPPER,'Bodice straps','hand',WARP,WEFT,LINING))
PAIRS.extend([(WARP,WEFT),(WARP,LINING),(WEFT,LINING),(WARP,APRON),(WEFT,APRON),
              (LINING,LOWER),(LINING,'shoe'),(WARP,'hand'),(WEFT,'hand'),(APRON,'hand'),
              ('Left shoe','Right shoe'),('Left shoe','Right hand'),('Right shoe','Left hand')])
CLIPS=['idle-loop','walk-loop','run-loop','turn','action_V303_basket_turn']


def reference(points,faces):
    """Mark each centre crossing once in the bind pose with barycentric coordinates."""
    trees={key:BVHTree.FromPolygons(points[key],faces[key],all_triangles=True) for key in (WARP,WEFT)}
    def hit(key,origin,axis):
        pos,normal,face,distance=trees[key].ray_cast(origin,axis)
        if pos is None:raise ValueError(f'Missing crossing on {key} at {origin}, {axis}')
        idx=faces[key][face]
        a,b,c=[points[key][k] for k in idx]
        normal=(b-a).cross(c-a)
        n=normal.length_squared
        weights=[normal.dot((v-pos).cross(w-pos))/n for v,w in ((b,c),(c,a),(a,b))]
        return list(zip(idx,weights))
    markers=[]
    for i in range(20):
        direction=V((sin(tau*i/20),-cos(tau*i/20),0))
        for j,y in enumerate((5,9,12,14,16,16)):
            origin=V(((22,32,34,37,35,36)[j]*direction.x,y,534-62*j))*U
            markers.append((i,j,direction,hit(WARP,origin,direction),hit(WEFT,origin,direction)))
    return markers


def exported(path):
    g=Glb(str(path))
    mats=g.get('materials')
    assert len(mats)==2
    glass,=[m for m in mats if m.get('alphaMode')=='BLEND']
    assert glass['doubleSided'] and 'baseColorTexture' in glass['pbrMetallicRoughness']
    assert g.get('images')[0]['mimeType']=='image/png' and 'bufferView' in g.get('images')[0]
    count=0
    for m in g.get('meshes'):
        for p in m['primitives']:
            if m['name'] in WING_LABELS:assert mats[p['material']]==glass
            uv=g.accessor(p['attributes']['TEXCOORD_0'])
            idx=[v[0] for v in g.accessor(p['indices'])]
            assert all(-.00001<=v<=1.00001 for row in uv for v in row)
            for i in range(0,len(idx),3):
                (a,b),(c,d),(e,f)=[uv[j] for j in idx[i:i+3]]
                if (c-a)*(f-b)==(d-b)*(e-a):raise ValueError('Collapsed UV on '+m['name'])
            count+=len(idx)//3
    assert count<=18000
    print('EXPORT',count,'triangles',len(mats),'materials',len(g.get('skins')[0]['joints']),'joints',flush=True)


def inspect():
    path=ROOT/'rigged'/(CODE+'.glb')
    exported(path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[ob for ob in scene.objects if ob.type=='ARMATURE']
    parts={o.name:o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig}
    rest={k:[ob.matrix_world@v.co for v in ob.data.vertices] for k,ob in parts.items()}
    tris={k:[tuple(t.vertices) for t in ob.data.loop_triangles] for k,ob in parts.items()}
    markers=reference(rest,tris)
    tips={k:[i for i,p in enumerate(rest[k]) if p.z<min(v.z for v in rest[k])+.033] for k in WING_LABELS}
    for track in rig.animation_data.nla_tracks:track.mute=True
    actions={a.name:a for a in bpy.data.actions}
    snapshots=[]
    report={}
    errors=[]
    for name,pick in zip(CLIPS,(18,15,7,15,32)):
        action=actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        end=round(action.frame_range[1])
        contacts={a+' / '+b:[] for a,b in PAIRS}
        floor=[]
        soles=[]
        separation=[]
        sweep=0
        gap={k:[] for k in WING_LABELS}
        for frame in range(end+1):
            scene.frame_set(frame)
            deps=bpy.context.evaluated_depsgraph_get()
            mesh={k:obj.evaluated_get(deps) for k,obj in parts.items()}
            cloud={k:[ob.matrix_world@v.co for v in ob.data.vertices] for k,ob in mesh.items()}
            cache={}
            def tree(key):
                if key not in cache:
                    targets=[key] if key in cloud else ['Left '+key,'Right '+key]
                    verts=[]
                    faces=[]
                    for part in targets:
                        n=len(verts)
                        verts.extend(cloud[part])
                        faces.extend(tuple(n+i for i in tri) for tri in tris[part])
                    cache[key]=BVHTree.FromPolygons(verts,faces,all_triangles=True)
                return cache[key]
            for a,b in PAIRS:
                hits=tree(a).overlap(tree(b))
                if hits:contacts[a+' / '+b].append([frame,len(hits)])
            soles.append(min(p.z for part,points in cloud.items() if part.endswith(' shoe') for p in points))
            floor.append(min(p.z for points in cloud.values() for p in points))
            hips=rig.pose.bones['hips']
            rotation=(rig.matrix_world@hips.matrix@hips.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_3x3()
            axis=rotation@V((1,0,0))
            yaw=atan2(axis.y,axis.x)
            if frame:sweep+=remainder(yaw-prev,tau)
            prev=yaw
            def pos(key,weights):
                return sum((cloud[key][idx]*w for idx,w in weights),V())
            for i,j,axis,warp,weft in markers:
                signed=(pos(WEFT,weft)-pos(WARP,warp)).dot(rotation@axis)*(-1)**(i+j)
                separation.append(signed*1000)
            for part in WING_LABELS:
                gap[part].append(1000*min(tree(layer).find_nearest(cloud[part][i])[3]
                                          for i in tips[part] for layer in (WARP,WEFT,LINING)))
            if frame==pick:
                snapshots.append([(bpy.data.meshes.new_from_object(o,depsgraph=deps),o.matrix_world.copy())
                                  for o in mesh.values()])
        def mm(values):return [round(min(values),4),round(max(values),4)]
        print('FIT',name,'yaw',round(degrees(sweep),4),'all floor m',mm(floor),'weave mm',mm(separation),
              'tip clearance mm',{k:round(min(v),3) for k,v in gap.items()},flush=True)
        print('POSE',name,{k:len(v) for k,v in contacts.items() if v},flush=True)
        report[name]=dict(last_frame=end,render_frame=pick,lowest_sole_m=mm(soles),crossings=contacts)
        if any(contacts.values()):errors.append(name+' surfaces')
        if min(floor)<-.0001:errors.append(name+' floor')
        if min(separation)<1:errors.append(name+' weave depth')
        if name.startswith('action_') and (abs(degrees(sweep)-360)>.1 or max(floor)>.001):
            errors.append(name+' floor turn')
    dest=ROOT/'production'/'poses'
    (dest/(CODE+'.json')).write_text(json.dumps(report,indent=2)+'\n')
    if '--measure' not in sys.argv:
        for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
        for i,(snapshot,angle) in enumerate(zip(snapshots+snapshots[-1:]*2,(-17,-52,82,-13,180,270,360))):
            transform=Matrix.Translation(((i-3)*1.52,0,0))@Matrix.Rotation(radians(angle),4,'Z')
            for data,world in snapshot:
                copy=bpy.data.objects.new('Review',data)
                scene.collection.objects.link(copy)
                copy.matrix_world=transform@world
        review.setup(2660,570,10.64,.86,.04,16)
        scene.cycles.transparent_max_bounces=12
        if '--fast' in sys.argv:
            scene.render.resolution_percentage=80
            scene.cycles.samples=6
            scene.cycles.max_bounces=2
        review.render(dest/(CODE+'.png'))
    if errors:raise RuntimeError(', '.join(errors))


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if [a for a in args if not a.startswith('-')]!=[CODE]:raise SystemExit('Specify V303 only')
    inspect()
