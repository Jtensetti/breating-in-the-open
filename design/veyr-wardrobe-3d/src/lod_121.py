"""Distance meshes for 121, The Dance in Oruun. Preserve the accepted close rig.

Run with Blender 5.3.1: blender -b -t 2 --python-exit-code 1 -P src/lod_121.py
The 120 m split coat is rebuilt on its original pattern grid; its trim and red
poppies are painted on those same weighted panels, not detached embroidery.
"""
from pathlib import Path
import math,sys,hashlib
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
NEAR=ROOT/'rigged/121.glb'
EXPECTED='bc912e173e78bf09d4df389fe92e04b4a9788da0cded6f375de0cf367eeefa73'
UNIT=1.82/916
FAR_BUDGET={
'Cheeks and nose bridge':60,'Combed hair':30,'Hair knot':24,'Nape':20,
'Left long ear':12,'Right long ear':12,'Joined seat and folded trousers':66,
'Left shoe':42,'Right shoe':42,'Shoulders and continuous sleeves':138,
'Left hand':18,'Right hand':18,'Crossed lapels':22,'Riding belt':30,

}
# Middle preserves separate geometry for slit borders, flowers, hair and hat.
MID_BUDGET={
'Brows and mouth':170,'Cheek paint':36,'Cheeks and nose bridge':320,'Combed hair':100,
'Crossed lapels':155,'Crown locks':88,'Flax hat':360,'Green stone':36,'Hair knot':66,
'Joined seat and folded trousers':330,'Left boot straps':100,'Right boot straps':100,
'Left dance coat':445,'Right dance coat':445,'Left hand':120,'Right hand':120,
'Left hip cord':24,'Right hip cord':24,'Left long ear':80,'Right long ear':80,
'Left shoe':190,'Right shoe':190,'Left sleeve braid':72,'Right sleeve braid':72,
'Nape':56,'Ribbon knot':110,'Riding belt':125,'Rust ribbons':148,
'Shoulders and continuous sleeves':605,
}
def color(hex):
    rgb=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb)+(1.,)

def prune(ob,limit,keep=None):
    bm=bmesh.new();bm.from_mesh(ob.data)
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
        groups.append((diag,queue))
    groups.sort(reverse=True,key=lambda item:item[0])
    remove=[v for i,(size,vs) in enumerate(groups) for v in vs if i>0 and (size<limit or (keep and i>=keep))]
    if remove:bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(ob.data);bm.free();ob.data.update()

def reduce(ob,budget):
    bpy.context.view_layer.objects.active=ob
    ob.data.calc_loop_triangles()
    count=len(ob.data.loop_triangles)
    if count>budget:
        mod=ob.modifiers.new('Distance reduction','DECIMATE');mod.ratio=budget/count
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_move_up(modifier=mod.name)
        bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.data.validate();ob.data.update();ob.data.calc_loop_triangles()
    assert len(ob.data.loop_triangles)>0,ob.name
    for v in ob.data.vertices:
        w=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-8],key=lambda t:t[1],reverse=True)[:4]
        assert w,(ob.name,v.index)
        for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
        norm=sum(x for _,x in w)
        for i,x in w:ob.vertex_groups[i].add([v.index],x/norm,'REPLACE')
    print('CUT',ob.name,count,'->',len(ob.data.loop_triangles),flush=True)

def custom_far(rig,parts):
    import form,m121,finish_willow_women as maker
    form.reset();m121.build()
    maker.patterns=form._parts.copy();form._parts.clear()
    maker.unit=UNIT;maker.STEEL=form.mat('Brass and steel','d0ad73',.72,.38)
    maker.rider(*maker.figure(1))
    # These are the very same fitted patterns used by the close skin. Replace
    # only a handful of sections; all other anatomical meshes stay derived from
    # the exported close file, preserving that exact boot and torso fit.
    cloth=bpy.data.materials['Dyed surfaces']
    class Fit:k=1
    def weights(name,p):
        return maker.Willow.weights(Fit(),name,p/UNIT)
    def replace(name,verts,faces,cols,source=None):
        old=bpy.data.objects[name]
        # Nearest original weights are deliberately transferred, instead of
        # inventing a new rig or binding each coat panel rigidly.
        tree=KDTree(len(old.data.vertices))
        for v in old.data.vertices:tree.insert(old.matrix_world@v.co,v.index)
        tree.balance()
        pts=[Vector(p)*UNIT for p in verts]
        ws=[]
        for p in pts:
            _co,i,d=tree.find(p)
            v=old.data.vertices[i]
            w={old.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8}
            ws.append(w)
        parts.remove(old);bpy.data.objects.remove(old,do_unlink=True)
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(pts,[],faces);mesh.update()
        mesh.materials.append(cloth)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co
                attr.data[loop].color=color(cols[face.index])
                uv.data[loop].uv=(max(0,min(1,(p.x+.45)/.9)),max(0,min(1,p.z/1.85)))
        ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.parent=rig;ob.matrix_world=Matrix.Identity(4)
        groups={}
        for v,w in zip(mesh.vertices,ws):
            # For these original pattern parts use continuous original formula
            # to avoid nearest-neighbour stair-stepping at the skirt hinges.
            if name.endswith('dance coat') or name=='Rust ribbons':
                w=weights(name,v.co)
            elif name=='Flax hat':w={'head':1}
            w=dict(sorted(w.items(),key=lambda x:-x[1])[:4]);total=sum(w.values())
            assert total>0
            for k,value in w.items():
                if k not in groups:groups[k]=ob.vertex_groups.new(name=k)
                groups[k].add([v.index],value/total,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=rig
        parts.append(ob)

    for side in ('Left','Right'):
        name=side+' dance coat'
        raw=form._parts[name][0][:225]
        # Keep both exact slit edges, waist and flared hem; narrow paint
        # columns replace bulky embroidered trim. The 15x15 grid is reduced
        # along each original construction direction.
        def sample(row,col):
            j=min(13,int(col));f=col-j
            r=min(13,int(row));g=row-r
            a=Vector(raw[r*15+j]).lerp(Vector(raw[r*15+j+1]),f)
            b=Vector(raw[(r+1)*15+j]).lerp(Vector(raw[(r+1)*15+j+1]),f)
            return a.lerp(b,g)
        ri=[0,.24,4,8,11,14]
        ci=[0,.42,3,6,9,12,13.58,14]
        verts=[sample(i,j) for i in ri for j in ci];faces=[];cols=[]
        n=len(ci)
        for i in range(len(ri)-1):
            for j in range(n-1):
                faces.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j))
                cols.append('a77b42' if j in (0,n-2) or i==0 else
                            '354b36' if j%3 else '29402e')
        # Paint two poppies as planar decals on the resampled garment behind.
        # Each follows the same skirt weights. No floating stem geometry.
        for r,c,radius in [(2,5,.31),(3,5,.18)]:
            a=verts[r*n+c];q=verts[r*n+c+1];b=verts[(r+1)*n+c];d=verts[(r+1)*n+c+1]
            def patch(u,v):
                p=a.lerp(q,u).lerp(b.lerp(d,u),v)
                normal=(q-a).cross(b-a).normalized()
                if normal.y<0:normal=-normal
                return p+normal*2.1
            base=len(verts);verts.append(patch(.5,.53))
            for k in range(6):
                t=k*math.tau/6;verts.append(patch(.5+radius*math.cos(t),.53+radius*math.sin(t)))
            for k in range(6):
                faces.append((base,base+1+k,base+1+(k+1)%6));cols.append('bb4026' if k%2 else 'd3542e')
        replace(name,verts,faces,cols)

    name='Flax hat';raw=form._parts[name][0]
    # Original brim rows include the underside and upper surface. Use one
    # connected annulus with the raised front and crown, not a flat disc.
    nr=12
    verts=[];faces=[];cols=[]
    for i in (0,4,5,9):
        for j in range(nr):
            x=j*32/nr;k=int(x);f=x-k
            verts.append(Vector(raw[i*32+k]).lerp(Vector(raw[i*32+(k+1)%32]),f))
    for i in range(3):
        for j in range(nr):
            faces.append((i*nr+j,i*nr+(j+1)%nr,(i+1)*nr+(j+1)%nr,(i+1)*nr+j))
            cols.append('b1844c' if i==0 else 'dfbc76')
    # A simple integrated red hat band and tapered crown.
    off=len(verts)
    for z,rx,ry in [(871,55,57),(889,57,58),(899,53,54),(917,39,42),(924,9,10)]:
        for j in range(nr):
            t=math.tau*j/nr
            verts.append(Vector((rx*math.sin(t),7-ry*math.cos(t),z+(10*math.cos(t) if z<900 else 0))))
    for i in range(4):
        for j in range(nr):
            faces.append((off+i*nr+j,off+i*nr+(j+1)%nr,off+(i+1)*nr+(j+1)%nr,off+(i+1)*nr+j))
            cols.append('972e24' if i<2 else 'dbb874')
    faces.append(tuple(off+4*nr+j for j in range(nr)));cols.append('dbb874')
    replace(name,verts,faces,cols)

    name='Rust ribbons'
    # Fit the two distinct falling fabric strips with a small regular grid.
    verts=[];faces=[];cols=[]
    for i in (0,1):
        off=len(verts)
        for t in (0,.18,.38,.62,.81,1):
            for u in (-1,1):
                verts.append((20+14*t+8*math.sin(t*7+i)+u*(9+3*i),66+78*math.sin(min(1,t*3.4)*math.pi/2)+4*math.sin(t*12+u*2)+7*i,
                    884-(209-34*i)*t+(6*u+2*math.sin(13*u))*t**6))
        for j in range(5):
            faces.append((off+2*j,off+2*j+1,off+2*j+3,off+2*j+2));cols.append('972e24' if i==0 else '842631')
    replace(name,verts,faces,cols)

def cuts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    custom={'Left dance coat','Right dance coat','Flax hat','Rust ribbons'} if distance==120 else set()
    budget=MID_BUDGET if distance==40 else FAR_BUDGET
    for ob in list(parts):
        if ob.name not in budget and ob.name not in custom:
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
        if ob.name in custom:continue
        # On the distant face, hair, palms and ears preserve large coherent
        # components; all tiny ornament islands disappear. Open coat panels
        # use their own explicit far topology instead of automatic reduction.
        keep=None
        if distance==120:keep=2 if ob.name.endswith(('shoe','long ear')) or ob.name in ('Crossed lapels','Riding belt') else 1
        prune(ob,.020 if distance==40 else .028,keep)
        reduce(ob,budget[ob.name])
    if distance==120:custom_far(rig,parts)
    for ob in parts:ob.data.calc_loop_triangles()
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'121 distance {distance}m'
    assert merged.find_armature()==rig
    out=ROOT/'lod'/f'{distance}m';out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [merged,rig]:ob.select_set(True)
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.gltf(filepath=str(out/'121.glb'),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in (40,120):cuts(d)
