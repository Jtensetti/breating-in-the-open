"""Generate independently skinned distance cuts for the Pass Runner (plate 111).

The accepted close rig is read-only. Distances use the exact same animated
skeleton and the original bone weights on reduced parts. The smallest proxy
rebuilds the pack cover, storm collar, braid, ear rims, straps and boots as
explicit silhouettes rather than deleting their thin surface islands.
Run from the wardrobe studio: blender -b -t 2 -P src/lod_111.py -- 40 120
"""
from collections import defaultdict
from pathlib import Path
import math,sys,hashlib
import bpy,bmesh
from mathutils import Vector,Matrix,kdtree
ROOT=Path(__file__).resolve().parents[1]
NEAR=ROOT/'rigged/111.glb'
EXPECTED='d7bd39acd164f85bbda4b3b41831ae5981c176d2142a388aa7b48024f30022b6'
# Positions below use the original 111 portrait drawing axes, scaled to the
# measured accepted rig, whose feet are grounded and height is 1.754m.
U=1.78/906
BUDGET40={'Brows and mouth':205,'Canvas pack':155,'Cheek paint':36,'Cheeks and nose bridge':400,
'Chest tie':64,'Combed hair':128,'Crown locks':205,'Field belt':120,'Hair knot':70,'Harness Y':130,
'Jacket skirt':136,'Joined seat and folded trousers':600,'Nape':70,'Shoulder straps':160,
'Shoulders and continuous sleeves':780,'Silver braid':180,'Storm collar':290,'Top flap':190}
for s in ('Left','Right'):
    BUDGET40.update({s+' calf wraps':100,s+' cuffs':70,s+' field pocket':88,s+' hand':130,
                     s+' long ear':110,s+' shoe':150})
BUDGET120={'Shoulders and continuous sleeves':154,'Joined seat and folded trousers':152,
           'Cheeks and nose bridge':48,'Nape':8}
DROP120={'Brows and mouth','Cheek paint','Crown locks','Hair knot','Combed hair',
'Canvas pack','Top flap','Harness Y','Shoulder straps','Field belt','Chest tie','Jacket skirt',
'Storm collar','Silver braid'}
for s in ('Left','Right'):
    DROP120.update(s+' '+n for n in ('calf wraps','cuffs','field pocket','hand','long ear','shoe'))

def weld(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data);bm.free();ob.data.update()

def normalize(ob):
    for v in ob.data.vertices:
        w=sorted([(g.group,g.weight) for g in v.groups if g.weight>1e-8],key=lambda t:t[1],reverse=True)[:4]
        assert w,(ob.name,v.index)
        for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
        norm=sum(x for _,x in w)
        for i,x in w:ob.vertex_groups[i].add([v.index],x/norm,'REPLACE')

def decimate(ob,count):
    weld(ob)
    before=len(ob.data.loop_triangles)
    if count<before:
        bpy.context.view_layer.objects.active=ob
        mod=ob.modifiers.new('Distance mesh reduction','DECIMATE')
        mod.ratio=count/max(1,before);mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_move_up(modifier=mod.name);bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.data.validate();ob.data.update();normalize(ob)
    assert len(ob.data.polygons)>0,ob.name
    if ob.name in ('Shoulders and continuous sleeves','Joined seat and folded trousers'):
        bm=bmesh.new();bm.from_mesh(ob.data)
        nonmanifold=sum(not e.is_manifold for e in bm.edges);bm.free()
        print('continuous shell',ob.name,'nonmanifold edges',nonmanifold,flush=True)
        assert not nonmanifold
    print('part',ob.name,before,'->',len(ob.data.loop_triangles),flush=True)

def far_proxies(rig,parts):
    sources={o.name:o for o in parts}
    cloth=bpy.data.materials['Dyed surfaces']
    skin=(.319,.087,.036);red=(.309,.027,.018);darkred=(.147,.017,.009)
    dark=(.056,.038,.036);silver=(.768,.672,.565);ash=(.418,.352,.296)
    ochre=(.638,.301,.041);canvas=(.509,.279,.112);flap=(.672,.44,.209)
    leather=(.184,.056,.025);flax=(.515,.352,.181);boot=(.093,.038,.019)
    weights={}
    for name in DROP120:
        old=sources[name]
        kd=kdtree.KDTree(len(old.data.vertices));samples=[]
        for i,v in enumerate(old.data.vertices):
            p=old.matrix_world @ v.co / U;kd.insert(p,i)
            samples.append({old.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-7})
        kd.balance();weights[name]=(kd,samples)
        parts.remove(old);bpy.data.objects.remove(old,do_unlink=True)
    def replace(name,target,verts,faces,col):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*U for p in verts],[],faces);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        mesh.materials.append(cloth)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            # Locally project onto the axes orthogonal to the dominant normal.
            # This preserves valid UVs even for closed caps and thin strap rims.
            ax=max(range(3),key=lambda k:abs(face.normal[k]))
            a,b=[i for i in range(3) if i!=ax]
            color=col(face.index) if callable(col) else col
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co/U
                attr.data[loop].color=(*color,1)
                uv.data[loop].uv=((p[a]+250)/1200,(p[b]+250)/1200)
        ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.parent=rig;ob.matrix_world=Matrix.Identity(4)
        groups={};kd,samples=weights[target]
        for v in mesh.vertices:
            near=kd.find_n(v.co/U,3)
            blend=defaultdict(float)
            for _,idx,dist in near:
                for key,w in samples[idx].items():blend[key]+=w/max(.01,dist)**2
            weights4=sorted(blend.items(),key=lambda x:x[1],reverse=True)[:4];total=sum(w for _,w in weights4)
            assert total>0
            for key,w in weights4:
                if key not in groups:groups[key]=ob.vertex_groups.new(name=key)
                groups[key].add([v.index],w/total,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=rig
        parts.append(ob)
    def loft(name,target,rows,n,col):
        verts=[(x+rx*math.cos(j*2*math.pi/n),y+ry*math.sin(j*2*math.pi/n),z) for z,rx,ry,x,y in rows for j in range(n)]
        faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
        replace(name,target,verts,faces,col)
    def tube(name,target,rows,n,col):
        verts=[]
        for i,(p,w,d) in enumerate(rows):
            p=Vector(p)
            tangent=(Vector(rows[min(i+1,len(rows)-1)][0])-Vector(rows[max(0,i-1)][0])).normalized()
            a=tangent.cross(Vector((0,1,0)))
            if a.length<.05:a=tangent.cross(Vector((1,0,0)))
            a.normalize();b=tangent.cross(a).normalized()
            verts.extend(p+w*a*math.cos(j*math.tau/n)+d*b*math.sin(j*math.tau/n) for j in range(n))
        faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
        replace(name,target,verts,faces,col)
    # The jacket flares over the hips; do not turn it into thin exposed triangles.
    loft('Jacket skirt','Jacket skirt',[(542,65,58,0,0),(505,95,84,0,0),(460,112,95,0,0)],8,red)
    loft('Storm collar','Storm collar',[(721,56,50,0,0),(749,65,62,0,0),(780,69,64,0,0)],8,lambda i: darkred if i<8 else red)
    loft('Pack','Canvas pack',[(545,57,32,1,95),(620,67,40,1,96),(740,57,36,1,96)],6,canvas)
    loft('Pack flap','Top flap',[(712,64,41,0,96),(740,71,44,0,96),(756,37,29,0,94)],5,flap)
    loft('Silver crown cap','Combed hair',[(802,40,41,0,20),(864,46,61,0,3),(889,23,30,0,3)],6,lambda i: ash if i%3==0 else silver)
    # The descending single braid follows the distinctive kink over the pack.
    tube('Silver braid','Silver braid',[((0,54,843),13,10),((0,81,797),12,10),((0,130,777),11,9),
        ((0,155,742),11,9),((0,163,698),8,7),((0,173,645),4,3)],5,lambda i: ash if i%5==1 else silver)
    for sg,side in ((1,'Left'),(-1,'Right')):
        # Ear ribbon is a tapered closed prism with one crease. The tip retains
        # its local ear joint and the actual rearward sweep.
        tube(side+' ear',side+' long ear',[((sg*38,0,812),11,8),((sg*67,11,819),7,5),((sg*104,33,825),.8,.7)],4,skin)
        loft(side+' mitten-silhouette hand',side+' hand',[(371,9,13,sg*140,-22),
              (433,15,21,sg*140,-20),(470,12,15,sg*140,-19)],4,skin)
        loft(side+' boot',side+' shoe',[(0,27,62,sg*71,-32),(26,26,52,sg*71,-29),
              (81,24,27,sg*66,0)],5,lambda i:dark if i<5 else boot)
        # Restore the calf's diameter rather than accepting a pinched, barely
        # connected ankle where automatic reduction collapsed the four lower rings.
        loft(side+' calf bindings',side+' calf wraps',[(72,24,26,sg*66,0),(148,29,30,sg*66,0)],5,flax)
        # Cargo flap silhouette and ochre straps are separate closed facets.
        loft(side+' field pocket',side+' field pocket',[(338,15,25,sg*91,-28),
             (423,20,36,sg*91,-28)],4,lambda i:darkred if i<4 else red)
        tube(side+' shoulder harness','Shoulder straps',[((sg*44,-47,575),8,5),
            ((sg*58,-61,683),9,5),((sg*59,-12,745),8,5),((sg*54,42,731),7,4)],3,ochre)
        tube(side+' Y prong','Harness Y',[((sg*54,40,728),9,4),((sg*65,124,700),9,4),
            ((sg*9,146,651),9,4)],3,ochre)
    tube('Y stem','Harness Y',[((0,138,548),9,4),((0,146,650),9,4)],4,ochre)
    loft('Field belt','Field belt',[(545,68,61,0,0),(567,68,61,0,0)],6,leather)
    # A continuous horizontal chest strap preserves the harness read. The
    # isolated jade bead is below one pixel and deliberately omitted.
    tube('Chest strap','Chest tie',[((-59,-60,693),6,4),((0,-79,693),6,4),((59,-60,693),6,4)],3,canvas)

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
    for ob in list(parts):
        if distance==120 and ob.name in DROP120:continue
        decimate(ob,round(BUDGET40[ob.name]*.93) if distance==40 else BUDGET120[ob.name])
    if distance==120:far_proxies(rig,parts)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),(distance,count)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'111 distance {distance}m'
    assert merged.find_armature()==rig
    out=ROOT/'lod'/f'{distance}m';out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (merged,rig):ob.select_set(True)
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.gltf(filepath=str(out/'111.glb'),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cuts(d)
