"""First Snow: fit separate skinned distance cuts to the approved 213 child.
The cape, pointed hood and tiny curled tail are kept separate from underlayers.
The approved close export is immutable; recover its exact clip channels.
"""
from pathlib import Path
import math,sys,hashlib
import bpy,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_142 import reduce,normalize
from collections import defaultdict
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/213.glb'
EXPECTED='d7f1a634b46f4c2397df0bbe1379a60ab17d3e01992e93b2d9732e544d87275e'
U=.85/900
MID={'Round skull':190,'Pale jaw':320,'Cheek and crown scales':60,
 'Drooping knit hood':280,'Face ribbing':160,'Hood welt':180,'Mustard snow cape':580,
 'Storm yoke':270,'Cross belts':120,'Diamond slides':50,'Four hole fastener':60,
 'Olive smock':190,'Seat':64,'Nape and throat':44,'Spiral tail':300,'Tail socket':44}
FAR={'Round skull':40,'Pale jaw':46,'Drooping knit hood':82,'Face ribbing':24,
 'Hood welt':20,'Mustard snow cape':74,'Storm yoke':34,'Cross belts':32,'Diamond slides':8,
 'Four hole fastener':8,'Olive smock':24,'Seat':6,'Nape and throat':8,'Spiral tail':100,'Tail socket':8}
for side in ('Left','Right'):
 for target,cap in {'amber eye':290,'snow breeches':180,'round knee guard':90,'wool sock':70,
                     'laced boot':155,'under sleeve':100,'mitt cuff':45,'gripping hand':125}.items():
    MID[f'{side} {target}']=cap
 for target,cap in {'amber eye':32,'snow breeches':30,'round knee guard':12,'wool sock':8,
                     'laced boot':32,'under sleeve':10,'mitt cuff':10,'gripping hand':20}.items():
    FAR[f'{side} {target}']=cap

def subset(ob,keep=None,minverts=0):
    """Weld render splits before selecting legitimate connected shells."""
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
        groups.append(queue)
    groups.sort(key=len,reverse=True)
    rm=[v for i,g in enumerate(groups) if (keep is not None and i>=keep) or (i>0 and len(g)<minverts) for v in g]
    if rm:bmesh.ops.delete(bm,geom=rm,context='VERTS')
    bm.to_mesh(ob.data);bm.free();ob.data.update();ob.data.calc_loop_triangles()

def sample(ob):
    kd=KDTree(len(ob.data.vertices));data=[]
    col=ob.data.color_attributes.get('Color');uv=ob.data.uv_layers.active
    first={}
    for l in ob.data.loops:
        if l.vertex_index not in first:first[l.vertex_index]=l.index
    for v in ob.data.vertices:
        kd.insert(ob.matrix_world@v.co,v.index)
        c=tuple(col.data[first.get(v.index,0) if col.domain=='CORNER' else v.index].color) if col else (.5,.5,.5,1)
        w={ob.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8}
        data.append((c,w))
    kd.balance();return kd,data

def replacement(rig,source,verts,faces,colors=None,weights_from=None,closed=False,explicit_weights=None):
    """Create individually drafted surfaces at metre scale; transfer nearby weights."""
    kd,data=sample(weights_from or source)
    mesh=bpy.data.meshes.new(source.name+' distance draft')
    mesh.from_pydata(verts,[],faces);mesh.update()
    if closed:
        bm=bmesh.new();bm.from_mesh(mesh)
        assert all(e.is_manifold for e in bm.edges),source.name
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
    col=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
    uv=mesh.uv_layers.new(name='UVMap')
    mesh.materials.append(bpy.data.materials.get('Dyed surfaces') or source.data.materials[0])
    ob=bpy.data.objects.new(source.name+' fitted',mesh);bpy.context.scene.collection.objects.link(ob)
    ob.parent=rig
    wcache=[];cc=[]
    for v in mesh.vertices:
        nn=kd.find_n(v.co,3);ss=defaultdict(float);cs=[0.]*4
        factor=[1/max(.000001,d)**2 for _,i,d in nn];s=sum(factor)
        for (_,i,d),f in zip(nn,factor):
            c,w=data[i];f/=s
            for k,val in w.items():ss[k]+=f*val
            for k,val in enumerate(c):cs[k]+=f*val
        wcache.append(explicit_weights[v.index] if explicit_weights is not None else ss);cc.append(cs)
    g={}
    for v,ww in zip(mesh.vertices,wcache):
        top=sorted(ww.items(),key=lambda x:-x[1])[:4];total=sum(w for _,w in top)
        for k,w in top:
            if k not in g:g[k]=ob.vertex_groups.new(name=k)
            g[k].add([v.index],w/total,'REPLACE')
    for f in mesh.polygons:
        f.use_smooth=True
        ax=max(range(3),key=lambda k:abs(f.normal[k]));ix=[k for k in range(3) if k!=ax]
        for j in f.loop_indices:
            v=mesh.loops[j].vertex_index;p=mesh.vertices[v].co
            uv.data[j].uv=tuple(.5+p[k]*.4 for k in ix)
            col.data[j].color=colors[f.index] if colors else cc[v]
    ob.modifiers.new('Skin','ARMATURE').object=rig
    bpy.data.objects.remove(source,do_unlink=True)
    mesh.calc_loop_triangles()
    return ob

def lin(h):
    x=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4 for a in x)+(1.,)

def eye(rig,source,sg):
    # The warm amber iris and dark pupil are actual shaped, layered cap facets,
    # scaled to the original 213 orbit, not a dot substituted for an eye.
    ca,sa=math.cos(sg*.45),math.sin(sg*.45)
    def p(x,y,z):
        x*=sg;return Vector((sg*59+ca*x-sa*y,-86+sa*x+ca*y,763+z))*U
    n=7
    verts=[p(0,-31,0)]
    for rx,rz,y in [(13,19,-27),(26,26,-18),(33,34,-8)]:
        verts.extend(p(rx*math.cos(j*math.tau/n),y,rz*math.sin(j*math.tau/n)) for j in range(n))
    faces=[(0,1+j,1+(j+1)%n) for j in range(n)]
    colors=[lin('241815')]*n
    for i,c in enumerate(('ffc52c','87913d')):
        a=1+i*n;b=a+n
        for j in range(n):
            faces.append((a+j,b+j,b+(j+1)%n,a+(j+1)%n));colors.append(lin(c))
    return replacement(rig,source,verts,faces,colors)

def kneeguard(rig,source,sg,tier):
    # Convex protective leather patch on the actual knee contour. Keep a
    # smooth middle ring at 40 m rather than torn islands of folded trim.
    n=16 if tier==40 else 8
    verts=[Vector((sg*68,-80,218))*U];faces=[]
    for r in ((.53,1.) if tier==40 else (1.,)):
        for j in range(n):
            a=j*math.tau/n;x=39*math.cos(a)*r;z=45*math.sin(a)*r
            verts.append(Vector((sg*(68+x),-79+x*x*.012+z*z*.0025,218+z))*U)
    faces.extend((0,j+1,(j+1)%n+1) for j in range(n))
    if tier==40:
        faces.extend((1+j,1+n+j,1+n+(j+1)%n,1+(j+1)%n) for j in range(n))
    return replacement(rig,source,verts,faces,[lin('382523')]*len(faces))

def hood_shell(rig,source):
    # Draft from the original hood hoops. The face remains hollow and the
    # front lip is integrated into the same red knit surface.
    n=10;verts=[]
    rows=[(-69,745,126,113),(-42,744,130,120),(30,752,126,118),
          (105,776,82,72),(173,771,24,20),(187,743,4,3)]
    for i,(y,z,w,h) in enumerate(rows):
        for j in range(n):
            a=j*math.tau/n
            verts.append(Vector((w*math.sin(a),y-13*math.cos(a)*max(0,1-i/2),z+h*math.cos(a)))*U)
    faces=[];colors=[]
    for i in range(len(rows)-1):
        for j in range(n):
            faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
            colors.append(lin('9b2920' if i==0 else '752217' if j%3 else '84271c'))
    faces.append(tuple((len(rows)-1)*n+j for j in range(n)));colors.append(lin('752217'))
    a=len(verts)
    for j in range(n):
        r=j*math.tau/n
        verts.append(Vector((116*math.sin(r),-73-13*math.cos(r),745+103*math.cos(r)))*U)
    for j in range(n):
        faces.append((j,a+j,a+(j+1)%n,(j+1)%n));colors.append(lin('a12d18'))
    return replacement(rig,source,verts,faces,colors)

def clasps(rig,source):
    verts=[];faces=[];colors=[]
    for d in (-1,1):
        a=len(verts)
        for j in range(4):
            r=j*math.pi/2
            verts.append((.014*math.cos(r),d*.133,.495+.014*math.sin(r)))
        faces.append((a,a+1,a+2,a+3));colors.append(lin('be9255'))
    return replacement(rig,source,verts,faces,colors)

def fastener(rig,source):
    verts=[(0,-.129,.572)]
    verts.extend((.018*math.cos(j*math.pi/3),-.127,.572+.018*math.sin(j*math.pi/3)) for j in range(6))
    faces=[(0,j+1,(j+1)%6+1) for j in range(6)]
    return replacement(rig,source,verts,faces,[lin('db9a52')]*6)

def cross_belts(rig,source,cape,tier):
    # The close fitting already deforms the four diagonal strips with the
    # cape. Preserve their actual broad webbing shells, dropping the tiny
    # seam stitches before reducing, rather than retargeting the belt.
    subset(source,4)
    reduce(source,168 if tier==40 else 88)
    normalize(source)
    return source

def fit_belts(rig,belt,cape):
    # The coarse snow-cape folds can bow outward during the sled crouch.
    # Fit the front strap to the reduced *moving* cloth; keep the small
    # adjustment in rest space so the animation stays exactly unchanged.
    act=bpy.data.actions['action_213_sledge'];scene=bpy.context.scene
    rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
    target=[v.index for v in belt.data.vertices if v.co.y<-.03 and .392<v.co.z<.55]
    adjust={i:0. for i in target}
    for frame in (0,8,16,24,32,40,48,56,64):
        scene.frame_set(frame);dg=bpy.context.evaluated_depsgraph_get()
        co=cape.evaluated_get(dg);be=belt.evaluated_get(dg)
        trees=BVHTree.FromPolygons([co.matrix_world@v.co for v in co.data.vertices],
            [tuple(t.vertices) for t in co.data.loop_triangles],all_triangles=True)
        for i in target:
            p=be.matrix_world@be.data.vertices[i].co
            q,_,_,_=trees.ray_cast(Vector((p.x,-.4,p.z)),Vector((0,1,0)),.65)
            if q is not None:
                # The strap should be held outside its cloak rather than
                # moving a weighted strip through the visible front.
                adjust[i]=max(adjust[i],p.y-q.y+.0025)
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    scene.frame_set(0)
    for i,delta in adjust.items():belt.data.vertices[i].co.y-=min(.022,delta)
    belt.data.update();bpy.context.view_layer.update()
    print('Front belt measured rest fit mm',max(adjust.values(),default=0)*1000,flush=True)

def build_parts(tier):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    parts={o.name:o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig}
    caps=MID if tier==40 else FAR
    # Keep the largest true surfaces; drop stitching islands before reducing.
    for name,ob in list(parts.items()):
        if name not in caps:
            bpy.data.objects.remove(ob,do_unlink=True);del parts[name];continue
        if name=='Cross belts':continue
        if tier==120 and 'amber eye' in name:
            parts[name]=eye(rig,ob,1 if name.startswith('Left') else -1);continue
        if 'round knee guard' in name:
            parts[name]=kneeguard(rig,ob,1 if name.startswith('Left') else -1,tier);continue
        if tier==120 and name=='Drooping knit hood':
            parts[name]=hood_shell(rig,ob);continue
        if tier==120 and name=='Face ribbing':
            bpy.data.objects.remove(ob,do_unlink=True);del parts[name];continue
        if tier==120 and name=='Diamond slides':
            parts[name]=clasps(rig,ob);continue
        if tier==120 and name=='Four hole fastener':
            parts[name]=fastener(rig,ob);continue
        keep=None;mn=0
        if name=='Cheek and crown scales':
            # Small scales are numerous, and random isolated pieces clutter the face.
            # retain the larger ridge group only at the medium tier.
            keep=20
        elif name=='Drooping knit hood':keep=1
        elif name=='Face ribbing':keep=1
        elif name=='Hood welt':keep=3 if tier==40 else 1
        elif name=='Mustard snow cape':keep=2 if tier==40 else 1
        elif name=='Storm yoke':keep=2 if tier==40 else 1
        elif name=='Olive smock':keep=1
        elif name=='Spiral tail':keep=1
        elif name=='Diamond slides':keep=2
        elif name=='Four hole fastener':keep=3 if tier==40 else 1
        elif name=='Pale jaw':keep=6 if tier==40 else 2
        elif 'amber eye' in name:mn=8
        elif 'round knee guard' in name:keep=2 if tier==40 else 1
        elif 'wool sock' in name:keep=1
        elif 'snow breeches' in name:keep=1
        elif 'laced boot' in name:keep=4 if tier==40 else 2
        elif 'mitt cuff' in name:keep=1
        elif 'gripping hand' in name:keep=6 if tier==40 else 1
        subset(ob,keep,mn)
        reduce(ob,caps[name])
        bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(ob.data);bm.free();ob.data.update();ob.data.calc_loop_triangles()
        if tier==120 and 'laced boot' in name:
            for v in ob.data.vertices:
                if v.co.z<.02:v.co.z+=.00015
            ob.data.update()
        normalize(ob)
        print(name,len(ob.data.loop_triangles),flush=True)
    parts['Cross belts']=cross_belts(rig,parts['Cross belts'],parts['Mustard snow cape'],tier)
    fit_belts(rig,parts['Cross belts'],parts['Mustard snow cape'])
    # Preserve open cape/yoke boundary; use a UV projection only when a collapsed
    # original UV is degenerate. All other loop mappings are retained.
    for ob in parts.values():
        m=ob.data;m.calc_loop_triangles()
        uv=m.uv_layers.active or m.uv_layers.new(name='UVMap')
        bad=set()
        for t in m.loop_triangles:
            a,b,c=[uv.data[i].uv for i in t.loops]
            if abs((b-a).cross(c-a))<1e-10:bad.add(t.polygon_index)
        for p in m.polygons:
            if p.index in bad:
                ax=max(range(3),key=lambda k:abs(p.normal[k]));ix=[k for k in range(3) if k!=ax]
                for li in p.loop_indices:
                    v=m.vertices[m.loops[li].vertex_index].co
                    uv.data[li].uv=tuple(.5+v[k]*.4 for k in ix)
        for l in uv.data:l.uv=tuple(min(1.,max(0.,q)) for q in l.uv)
        # One dyed material at the far tier; keep two for close-range hardware.
        if tier==120:
            ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for p in m.polygons:p.material_index=0
        normalize(ob)
    for ob in parts.values():
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        degenerate=[f for f in bm.faces if f.calc_area()<1e-12]
        if degenerate:bmesh.ops.delete(bm,geom=degenerate,context='FACES')
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
        bm.to_mesh(ob.data);bm.free();ob.data.update();ob.data.calc_loop_triangles()
    count=sum(len(o.data.loop_triangles) for o in parts.values())
    print('LOD',tier,count,flush=True)
    assert count <= (5000 if tier==40 else 900),(tier,count)
    return rig,parts

def build(tier):
    rig,parts=build_parts(tier);scene=bpy.context.scene
    # The exported draw is consolidated; preserve separate weighted face sets
    # in the rerunnable source for subsequent collision measurements.
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts.values():ob.select_set(True)
    bpy.context.view_layer.objects.active=next(iter(parts.values()));bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'213 distance {tier}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in (merged,rig):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{tier}m'/'213.glb'
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):build(d)
