"""Fit animated distance meshes to The First Apples, child plate 133.
Preserve the accepted child proportions and apron scoop's hand controls.
The 40m front apron and finger meshes retain their accepted geometry.
The far apron is an explicit resampling of the original picking apron.
"""
from pathlib import Path
import math,sys,hashlib
from collections import defaultdict
import bpy,bmesh
from mathutils import Vector,Matrix,kdtree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_111 import decimate
NEAR=ROOT/'rigged/133.glb'
EXPECTED='e817b5fbaf6f849974d5819938cd346cc9a34a5bd0b5706af7a2daf5777672c8'
U=1.78/906
BUDGET40={'Apron ties and jade':115,'Cheeks and nose bridge':340,
 'Crown and temple locks':940,'Front striped picking apron':708,
 'Joined seat and gathered legs':350,'Joined shoulders sleeves wrists and palms':680,
 'Neck':50,'Rear striped picking apron':290,'Shirt and laced waistcoat':220,'Smile and eyes':210}
for s in ('Left','Right'):
    BUDGET40.update({s+' fingers':228,s+' tapered ear':100,s+' wooden clog and stocking':175})
KEEP120={'Joined shoulders sleeves wrists and palms':208,'Joined seat and gathered legs':100,
         'Cheeks and nose bridge':48,'Neck':8,'Left fingers':66,'Right fingers':66}

def far_proxies(rig,parts):
    sources={o.name:o for o in parts}
    cloth=bpy.data.materials['Dyed surfaces']
    skin=(.515,.178,.070); copper=(.168,.038,.012); brown=(.067,.016,.009)
    cream=(.815,.584,.352); ochre=(.651,.319,.100); red=(.352,.041,.019)
    leather=(.366,.144,.04); dark=(.063,.033,.023); jacket=(.082,.036,.022); jade=(.089,.178,.084)
    weights={}
    for name in set(sources)-set(KEEP120):
        old=sources[name]
        kd=kdtree.KDTree(len(old.data.vertices));samples=[]
        for i,v in enumerate(old.data.vertices):
            p=old.matrix_world @ v.co / U;kd.insert(p,i)
            samples.append({old.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-7})
        kd.balance();weights[name]=(kd,samples)
        parts.remove(old);bpy.data.objects.remove(old,do_unlink=True)
    def replace(name,target,verts,faces,col,closed=True):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*U for p in verts],[],faces);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh)
        if closed:
            assert all(e.is_manifold for e in bm.edges),name
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh);bm.free()
        mesh.materials.append(cloth)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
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
            if near[0][2]<.001:near=near[:1]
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
    # Retain exact corners, the lifting rows and seam pattern from the original child source.
    import form,m133
    form.reset();m133.build()
    patterns=form._parts
    for side,rows,cols in [('Front',(0,3,6,9,12),(0,2,6,10,14,18,20,22)),
                            ('Rear',(0,4,8,12),(0,4,8,12,16,20,22))]:
        target=side+' striped picking apron'
        src=patterns[target][0]
        verts=[Vector(src[i*23+j])/U for i in rows for j in cols]
        n=len(cols)
        faces=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n-1)]
        replace(target,target,verts,faces,lambda i:red if i%(n-1)%2==0 else cream,False)
    form.reset()
    # Full short curls, with a lowered nape and a high crown. Angular scallops
    # preserve the swept profile without deleting the original curl volume.
    n=8
    verts=[]
    for i,(z,w,d,y) in enumerate([(502,35,30,25),(541,46,46,10),(579,49,50,5),(610,17,20,3)]):
        for j in range(n):
            a=math.tau*j/n
            q=1+.075*math.cos(3*a+i)
            zz=z+(32*max(0,-math.sin(a)) if i==0 else 0)
            verts.append((w*q*math.cos(a),y+d*q*math.sin(a),zz))
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(3) for j in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(3*n+j for j in range(n))])
    replace('Rounded curl cap','Crown and temple locks',verts,faces,lambda i:(.123,.032,.011) if i%3==0 else (.147,.037,.014))
    for j,(x,y,z) in enumerate([(-27,-36,587),(4,-41,597),(29,-26,589),(-35,28,563),(28,33,564),(0,49,552)]):
        # Low-poly six-point lobes accent the hairline and rear silhouette.
        coords=[(x-12,y,z),(x+12,y,z),(x,y-12,z),(x,y+12,z),(x,y,z+13),(x,y,z-12)]
        f=[(4,0,2),(4,2,1),(4,1,3),(4,3,0),(5,2,0),(5,1,2),(5,3,1),(5,0,3)]
        replace('Curl accent '+str(j),'Crown and temple locks',coords,f,
                (.168,.041,.014) if j%2 else (.117,.028,.010))
    for sg,side in ((1,'Left'),(-1,'Right')):
        tube(side+' ear',side+' tapered ear',[((sg*29,0,547),9,7),((sg*48,6,551),7,5),((sg*80,39,557),.7,.6)],4,skin)
        # One continuous stocking and clog; the gathered trouser cuff covers its high rim.
        loft(side+' stocking and clog',side+' wooden clog and stocking',
             [(0,23,48,sg*41,-25),(12,25,48,sg*42,-25),(33,20,32,sg*38,-10),
              (48,16,18,sg*38,0),(83,19,20,sg*38,0),(128,21,22,sg*38,0)],5,
             lambda i:dark if i<5 else (leather if i<15 else cream))
    # Broad ochre waistcoat front, cream shirt reveal and the two crossing dark laces.
    verts=[(-23,-27,494),(23,-27,494),(-33,-45,468),(33,-45,468),
           (-41,-51,418),(41,-51,418),(-45,-54,364),(45,-54,364),
           (0,-53,440),(0,-55,364)]
    faces=[(0,1,8),(0,8,4,2),(1,3,5,8),(4,8,9,6),(8,5,7,9)]
    replace('Ochre waistcoat','Shirt and laced waistcoat',verts,faces,
            lambda i:cream if i==0 else ochre,False)
    for a in ((-10,10),(10,-10)):
        tube('Waistcoat lacing','Shirt and laced waistcoat',[((a[0],-55,430),1.9,1.9),((a[1],-55,405),1.9,1.9)],3,dark)
    loft('Apron waist tie','Apron ties and jade',[(363,65,58,0,0),(368,65,58,0,0)],6,cream)
def fit_scoop_contact(rig,parts):
    """Move the distal simplified finger surface to the actual scoop target.

    The reference close lift has 1.4–3 mm clearance. Reducing the fingers
    changes the contact point by a few millimetres. Measure the distance
    on the evaluated far skin at frame 32, then adjust the rest positions
    of vertices within the little finger/hand surface (not the rig).
    """
    from mathutils.bvhtree import BVHTree
    scene=bpy.context.scene
    action=bpy.data.actions['action_133_scoop']
    rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    scene.frame_set(32)
    graph=bpy.context.evaluated_depsgraph_get()
    apron=next(o for o in parts if o.name=='Front striped picking apron').evaluated_get(graph)
    av=[apron.matrix_world@v.co for v in apron.data.vertices]
    tree=BVHTree.FromPolygons(av,[tuple(t.vertices) for t in apron.data.loop_triangles],all_triangles=True)
    for side in ('Left','Right'):
        ob=next(o for o in parts if o.name==side+' fingers')
        ev=ob.evaluated_get(graph)
        candidates=[]
        for i,v in enumerate(ev.data.vertices):
            p=ev.matrix_world@v.co
            q,_,_,d=tree.find_nearest(p)
            candidates.append((d,i,q-p))
        d,i,delta=min(candidates,key=lambda x:x[0])
        b=rig.pose.bones['hand.'+side[0]]
        transform=(rig.matrix_world@b.matrix@b.bone.matrix_local.inverted()).to_3x3()
        step=transform.inverted() @ (delta * max(0,1-(.0019 if side=='Left' else .00065)/d))
        p0=ob.data.vertices[i].co.copy()
        for v in ob.data.vertices:
            # Distal-only, smooth falloff towards the palm.
            f=min(1.,max(0.,1-(v.co-p0).length/.05))
            v.co+=step*f*f
        ob.data.update()
        print('far scoop rest fit',side,'from mm',1000*d,'rest step mm',1000*step.length,flush=True)
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    scene.frame_set(0)
    bpy.context.view_layer.update()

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
        if distance==120 and ob.name not in KEEP120:continue
        decimate(ob,BUDGET40[ob.name] if distance==40 else KEEP120[ob.name])
        if ob.name.startswith('Joined '):
            bm=bmesh.new();bm.from_mesh(ob.data)
            assert all(e.is_manifold for e in bm.edges),ob.name
            bm.free()
        # Collapse interpolation can exceed the valid UV interval by < 2e-5.
        # Clamp that small numerical extrapolation; no face UV is zero-area.
        for layer in ob.data.uv_layers:
            for corner in layer.data:
                corner.uv=tuple(min(1.,max(0.,q)) for q in corner.uv)
    if distance==120:
        far_proxies(rig,parts)
        fit_scoop_contact(rig,parts)
    # Merge both original dyed and metallic surfaces into the vertex-color draw.
    for ob in parts:
        ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for p in ob.data.polygons:p.material_index=0
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),(distance,count)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'133 distance {distance}m'
    assert merged.find_armature()==rig
    out=ROOT/'lod'/f'{distance}m';out.mkdir(parents=True,exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (merged,rig):ob.select_set(True)
    for ob in scene.objects:
        if ob.type=='EMPTY':ob.select_set(True)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.export_scene.gltf(filepath=str(out/'133.glb'),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cuts(d)
