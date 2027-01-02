"""112 Hushfell: build separately skinned distance cuts with fitted Hushfell geometry.
Requires the verified close export; does not change it. Blender 5.3.1.
"""
from pathlib import Path
import math,hashlib
import bpy,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree

ROOT=Path(__file__).resolve().parents[1]
NEAR=ROOT/'rigged/112.glb'
EXPECTED='e8114e64792652d938dd9eae10eca394573beb1859149c50f0b75510b6dfa76e'

# Measured geometry priorities: the calf wraps, trousers and open separate waistcoat
# panels are the characteristic Skeld silhouette; the ears, long tied hair and bare feet
# distinguish this particular Hushfell elf. The small face marks are only retained at 40 m.
MID={
 'Brows and mouth':120,'Cheek paint':30,'Cheeks and nose bridge':260,'Combed hair':120,
 'Crown locks':300,'Gathered hair':60,'Joined seat and folded trousers':410,'Lake stone':44,
 'Loose silver hair':320,'Moustache and chin':65,'Nape':50,'Reed ends':48,'Reed knot':125,
 'Shoulders and continuous sleeves':560,'Woven Y':65,'Left loose cord':32,'Left rope coil':125,
}
for side in ('Left','Right'):
 for part,cap in {'back waistcoat':175,'front waistcoat':185,'bellows pocket':62,'calf wraps':220,'hand':125,'long ear':75,'shoe':175,'shoulder join':50}.items():
  MID[f'{side} {part}']=cap
# Far caps are set per part, not proportional to near complexity. At the smallest
# distance band the two legs and arms retain deforming joints; small individual finger,
# hair and toe islands are replaced by coherent measured shells.
FAR={
 'Cheeks and nose bridge':46,'Combed hair':40,'Gathered hair':12,
 'Joined seat and folded trousers':102,'Lake stone':8,'Loose silver hair':52,
 'Moustache and chin':8,'Nape':18,'Reed ends':18,'Reed knot':32,
 'Shoulders and continuous sleeves':124,'Woven Y':20,'Left loose cord':10,
 'Left rope coil':22,
}
for side in ('Left','Right'):
 for part,cap in {'back waistcoat':28,'front waistcoat':28,'bellows pocket':12,'calf wraps':44,'hand':22,'long ear':18,'shoe':30,'shoulder join':10}.items():
  FAR[f'{side} {part}']=cap

def components(ob, limit=0, largest_only=False):
    """Weld glTF's UV/normal splits before sorting true connected components."""
    m=ob.data
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    seen=set();groups=[]
    for v in bm.verts:
        if v in seen:continue
        queue=[v];seen.add(v)
        for q in queue:
            for e in q.link_edges:
                u=e.other_vert(q)
                if u not in seen:seen.add(u);queue.append(u)
        diag=Vector(tuple(max(u.co[k] for u in queue)-min(u.co[k] for u in queue) for k in range(3))).length
        groups.append((len(queue),diag,queue))
    groups.sort(reverse=True,key=lambda g:g[0])
    remove=[v for count,size,verts in groups[1:] if largest_only or size<limit for v in verts]
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(m);bm.free();m.update();m.calc_loop_triangles()

def reduce(ob,cap):
    ob.data.calc_loop_triangles()
    if len(ob.data.loop_triangles)<=cap:return
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Fitted polygon budget','DECIMATE');mod.ratio=cap/len(ob.data.loop_triangles);mod.use_collapse_triangulate=True
    bpy.ops.object.modifier_move_up(modifier=mod.name)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.data.update();ob.data.calc_loop_triangles()

def proxy(ob,rig,verts,faces,face_colors=None):
    """Build fitted closed primitives and transfer nearest 3 source weight/colour samples."""
    old=ob.data
    group_names=[g.name for g in ob.vertex_groups]
    kd=KDTree(len(old.vertices)); source={}
    colors=old.color_attributes.get('Color')
    olduv=old.uv_layers.active
    for v in old.vertices:
        kd.insert(v.co,v.index)
    kd.balance()
    for loop in old.loops:
        if loop.vertex_index not in source:
            source[loop.vertex_index]=(
                tuple(colors.data[loop.index].color if colors and colors.domain=='CORNER' else colors.data[loop.vertex_index].color if colors else (.5,.5,.5,1)),
                tuple(olduv.data[loop.index].uv) if olduv else (0.,0.))
    m=bpy.data.meshes.new(ob.name+' fitted')
    m.from_pydata(verts,[],faces);m.update()
    bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
    for mat in old.materials:m.materials.append(mat)
    col=m.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
    uv=m.uv_layers.new(name='UVMap')
    wt={};cl={};tex={}
    for v in m.vertices:
        matches=kd.find_n(v.co,3)
        mass=sum(1/(d+.001)**2 for _,i,d in matches)
        weights={};c=[0.]*4;t=[0.]*2
        for _,i,d in matches:
            p=1/(d+.001)**2/mass
            for g in old.vertices[i].groups:
                weights[g.group]=weights.get(g.group,0.)+p*g.weight
            for k,val in enumerate(source[i][0]):c[k]+=p*val
            for k,val in enumerate(source[i][1]):t[k]+=p*val
        wt[v.index]=weights;cl[v.index]=c;tex[v.index]=t
    for f in m.polygons:
        f.use_smooth=True
        for li in f.loop_indices:
            i=m.loops[li].vertex_index
            col.data[li].color=face_colors[f.index] if face_colors else cl[i];uv.data[li].uv=tex[i]
    ob.data=m
    for name in group_names:ob.vertex_groups.new(name=name)
    for i,weights in wt.items():
        w=sorted(weights.items(),key=lambda g:g[1],reverse=True)[:4]
        z=sum(val for _,val in w)
        for idx,val in w:ob.vertex_groups[idx].add([i],val/z,'REPLACE')
    m.calc_loop_triangles()

def hull(ob,rig):
    """Fuse only closely adjacent contours from one named object; no hull across limbs."""
    bm=bmesh.new()
    for v in ob.data.vertices:bm.verts.new(v.co)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    ret=bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
    gone=set(ret['geom_interior'])|set(ret['geom_unused'])
    bmesh.ops.delete(bm,geom=[v for v in gone if isinstance(v,bmesh.types.BMVert) and v.is_valid and not v.link_faces],context='VERTS')
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    verts=[tuple(v.co) for v in bm.verts]
    faces=[tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    proxy(ob,rig,verts,faces)

def hair_shell(ob,rig):
    # Tied cascade from the nine measured loose-hair locks; center and width
    # taper down the back, avoiding the face, neck and open armholes.
    rows=[(1.735,.071,.025,.0,.139),(1.670,.105,.045,.0,.162),
        (1.580,.115,.065,.0,.185),(1.490,.119,.052,.004,.201),
        (1.415,.093,.05,.006,.20),(1.368,.055,.049,.004,.184),(1.315,.012,.025,.0,.176)]
    n=6
    verts=[(x+rx*math.cos(j*2*math.pi/n),y+ry*math.sin(j*2*math.pi/n),z) for z,rx,ry,x,y in rows for j in range(n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
    proxy(ob,rig,verts,faces)

def cap_shell(ob,rig):
    # A continuous swept scalp shell covers the measured 1.857 m high head.
    # The frontal hairline sits higher, then wraps behind each ear.
    n=10
    verts=[]
    for j in range(n):
        a=j*2*math.pi/n
        front=max(0.,-math.sin(a))
        back=max(0.,math.sin(a))
        verts.append((.123*math.cos(a),.008+.143*math.sin(a),1.724+.063*front-.067*back))
    for j in range(n):
        a=j*2*math.pi/n
        verts.append((.104*math.cos(a),.008+.116*math.sin(a),1.841+.017*max(0.,-math.sin(a))))
    verts.append((0,.008,1.882))
    faces=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
    faces.extend((n+j,n+(j+1)%n,2*n) for j in range(n))
    faces.append(tuple(reversed(range(n))))
    # Silver-grey, measured from the silver hair palette of the close model.
    colors=[(.59,.53,.49,1) if j%2 else (.70,.64,.59,1) for j in range(len(faces))]
    proxy(ob,rig,verts,faces,colors)

def wrap_shell(ob,rig):
    # 3 articulated cross-sections preserve the calf silhouette; overlapping
    # copper-brown ribbons are thin and separate rather than painting the whole
    # ochre cloth red. The panels share the original shin weights.
    sign=1 if ob.name.startswith('Left') else -1
    n=6
    rows=[(.176,.051,.056),(.304,.073,.080),(.432,.060,.076)]
    verts=[(sign*.122+rx*math.cos(j*2*math.pi/n),.009+ry*math.sin(j*2*math.pi/n),z) for z,rx,ry in rows for j in range(n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
    colors=[(.48,.29,.14,1)]*len(faces)
    for k in (-1,1):
        # Front diagonal binding is visible across the small projected calf.
        # It rises on opposite sides and remains within the original cord envelope.
        off=len(verts)
        for t in (0.,1/3,2/3,1.):
            a=(-math.pi+math.pi*t) if k==1 else (-math.pi*t)
            z=.223+.160*t
            # Interpolate measured cross-sections, putting each strip corner
            # just outside a shell corner rather than cutting chords through it.
            idx=0 if z<=rows[1][0] else 1
            r0,r1=rows[idx:idx+2]
            u=(z-r0[0])/(r1[0]-r0[0])
            rx=(1-u)*r0[1]+u*r1[1]+.004
            ry=(1-u)*r0[2]+u*r1[2]+.004
            x=sign*.122+rx*math.cos(a);y=.009+ry*math.sin(a)
            verts.extend([(x,y,z-.007),(x,y,z+.007)])
        faces.extend((off+i*2,off+i*2+2,off+i*2+3,off+i*2+1) for i in range(3))
        colors.extend([(.34,.075,.025,1)]*3)
    proxy(ob,rig,verts,faces,colors)

def normalize(ob):
    for v in ob.data.vertices:
        w=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-8],key=lambda t:t[1],reverse=True)[:4]
        assert w,(ob.name,v.index)
        for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
        norm=sum(x for _,x in w)
        for i,x in w:ob.vertex_groups[i].add([v.index],x/norm,'REPLACE')

def cuts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    caps=MID if distance==40 else FAR
    bpy.ops.object.select_all(action='DESELECT')
    for ob in list(parts):
        if ob.name not in caps:
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
        if distance==40:
            components(ob,limit=.022 if ob.name not in ('Brows and mouth','Cheek paint','Lake stone') else .004)
        else:
            if ob.name=='Loose silver hair':hair_shell(ob,rig)
            elif ob.name=='Combed hair':cap_shell(ob,rig)
            elif any(s in ob.name for s in (' hand',' shoe','bellows pocket'))  :hull(ob,rig)
            elif ob.name=='Moustache and chin':
                # Preserve a pointed goatee, not a fused white mask around the mouth.
                proxy(ob,rig,[(-.021,-.11,1.630),(.021,-.11,1.630),(.016,-.116,1.606),(0,-.116,1.589),(-.016,-.116,1.606),(0,-.079,1.623)],[(0,1,2,3,4),(0,5,1),(1,5,2),(2,5,3),(3,5,4),(4,5,0)],[(.65,.58,.53,1)]*6)
            elif 'calf wraps' in ob.name:wrap_shell(ob,rig)
            elif 'waistcoat' in ob.name or 'shoulder join' in ob.name:
                # The original outer cloth is one uninterrupted topological panel.
                # Remove separate narrow edge pipes, not arbitrary panel fragments.
                components(ob,largest_only=True)
            elif 'long ear' in ob.name or ob.name in ('Combed hair','Gathered hair','Lake stone'):
                components(ob,largest_only=True)
            elif ob.name=='Left rope coil':
                components(ob,largest_only=True)
            else:components(ob,limit=.015)
        reduce(ob,caps[ob.name]);normalize(ob)
        ob.data.validate();ob.data.calc_loop_triangles()
        print('PART',distance,ob.name,len(ob.data.loop_triangles),flush=True)
        assert len(ob.data.polygons)>0,ob.name
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'112 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (merged,rig):ob.select_set(True)
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'112.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)

if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in (40,120):cuts(d)
