"""211 · The Line Master — fitted animated LODs, on the immutable reviewed close GLB.

At 40m preserve the cuff and pack profiles, flight-cap details, eyes and grasping
digits; replace subpixel detached scutes/stitches with the underlying dyed surface.
The far cut refits face, cap peak/earguards, pack, and cross-back harness using
the original plate coordinates; the prehensile tail remains a continuous weighted
skin rather than a static or polygonal billboard.
"""
from pathlib import Path
import math,sys,hashlib
import bpy,bmesh
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_112 import components,reduce,proxy,hull,normalize
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/211.glb'
EXPECTED='1ab0456f9839120eb8b4411886811b6b0bed4641046e5564932f6eb8ab3c059d'
U=1.12/900
MID={'Ballooned trouser seat':80,'Canvas line satchel':230,'Double buckle harness':260,'Leather seat panel':90,
'Muzzle and throat':230,'Panelled flight cap':285,'Peak and leather ear guards':270,'Quilted sailor jacket':300,
'Sailor collar':120,'Smile and eyes':400,'Tail socket and upward coil':350,'Waist belt and pocket':165}
FAR={'Ballooned trouser seat':24,'Canvas line satchel':52,'Double buckle harness':36,'Leather seat panel':14,
'Muzzle and throat':80,'Panelled flight cap':44,'Peak and leather ear guards':44,'Quilted sailor jacket':60,
'Sailor collar':16,'Smile and eyes':50,'Tail socket and upward coil':136,'Waist belt and pocket':20}
for side in ('Left','Right'):
    for part,cap,far in [('climbing hand',175,16),('open shoe',165,30),('pleated trousers',240,38),
      ('puttees',135,22),('quilted knee',90,12),('rolled sleeve',260,44)]:
        MID[f'{side} {part}']=cap;FAR[f'{side} {part}']=far
def color(h):
    a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)+(1.,)

# Assemble several individual small closed mesh forms in original plate units.
class Fitted:
    def __init__(self): self.v=[];self.f=[];self.c=[]
    def add(self,verts,faces,col):
        off=len(self.v);self.v.extend(Vector(p)*U for p in verts)
        self.f.extend(tuple(off+j for j in f) for f in faces)
        self.c.extend([color(col(i) if callable(col) else col) for i in range(len(faces))])
    def rings(self,rows,n,col):
        f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
        f.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
        self.add([p for r in rows for p in r],f,col)
    def loft(self,rows,n,col,ex=1):
        cs=lambda u:math.copysign(abs(u)**ex,u)
        self.rings([[(x+rx*cs(math.cos(j*math.tau/n)),y+ry*cs(math.sin(j*math.tau/n)),z) for j in range(n)]
            for z,rx,ry,x,y in rows],n,col)
    def solidpoly(self,poly,shift,col):
        n=len(poly);verts=[Vector(p) for p in poly]+[Vector(p)+Vector(shift) for p in poly]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        self.add(verts,faces,col)
    def apply(self,ob,rig):
        proxy(ob,rig,self.v,self.f,self.c)
        # Ob already owns named source groups; only the assigned nearest source
        # weights survive, preserving separate hand, earflap and tail controls.
        ob.data.calc_loop_triangles()

def eyes(ob,rig):
    b=Fitted()
    for s in (-1,1):
        p=Vector((s*52,-77,787))
        yaw=Matrix.Rotation(s*.56,3,'Z')
        def t(x,y,z):return p+yaw@Vector((s*x*.89,y,z))
        n=6
        # Amber iris and dark pupil are painted on independent radial rings.
        v=[t(0,8,0)]+[t(math.cos(j*math.tau/n)*25,-10,math.sin(j*math.tau/n)*24) for j in range(n)]
        v+=[t(-5+math.cos(j*math.tau/n)*11,-28,math.sin(j*math.tau/n)*12) for j in range(n)]
        v+=[t(-5,-30,0)]
        f=[(0,1+(j+1)%n,1+j) for j in range(n)]
        f.extend((1+j,1+(j+1)%n,1+n+(j+1)%n,1+n+j) for j in range(n))
        f.extend((1+n+j,1+n+(j+1)%n,1+2*n) for j in range(n))
        b.add(v,f,lambda i:'61622b' if i<n else ('f5ae23' if i<2*n else '382318'))
    # Short smile ribbon retained as a fitted curve; no individual nostril islands
    ps=[(-78,-69,743),(-52,-108,738),(0,-127,737),(52,-108,738),(78,-69,743)]
    verts=[(x,y,z+d) for x,y,z in ps for d in (-1.9,1.9)]
    b.add(verts,[(j*2,j*2+1,(j+1)*2+1,(j+1)*2) for j in range(len(ps)-1)],'6b3424')
    b.apply(ob,rig)

def ear_peak(ob,rig):
    b=Fitted()
    # Broad brim's outer corners and center nose cover are retained.
    b.solidpoly([(-82,-67,836),(-72,-98,842),(0,-134,844),(72,-98,842),(82,-67,836),(0,-78,849)],(0,0,-8),'91412a')
    # The ear protectors wrap close to cheeks in profile and hang from their
    # individual earflap joints. Preserve the rounded-drop outline.
    for s in (-1,1):
        b.solidpoly([(s*94,-48,793),(s*97,35,789),(s*111,20,711),(s*122,-32,673),
                     (s*106,-54,690)],(-9*s,0,0),'91412a')
    b.apply(ob,rig)

def bag(ob,rig):
    b=Fitted()
    # The approved close cut raises the original pack by 26 plate units.
    # Preserve the resulting lower edge, rather than recutting at the drawing's
    # unraised waist where the active tail would hit the satchel.
    b.loft([(448,66,39,0,135),(476,93,56,0,136),(530,93,55,0,134),(572,65,31,0,129)],6,'c49f71',.67)
    # Flap and latch on the rear as one compact colored surface.
    b.add([(-69,170,568),(69,170,568),(-72,197,527),(72,197,527),(-68,184,516),(68,184,516),
           (-8,203,528),(8,203,528),(-8,200,478),(8,200,478)],
          [(0,1,3,2),(2,3,5,4),(6,7,9,8)],lambda i:'d2b37e' if i<2 else '91412a')
    b.apply(ob,rig)
def harness(ob,rig):
    b=Fitted()
    # Preserve the fore suspenders and distinctive back Y above the satchel.
    def strip(ps,w,col):
        verts=[(x+d*w/2,y,z) for x,y,z in ps for d in (-1,1)]
        b.add(verts,[(j*2,j*2+1,(j+1)*2+1,(j+1)*2) for j in range(len(ps)-1)],col)
    for s in (-1,1):
        strip([(s*56,-70,510),(s*69,-79,575),(s*73,-47,634),(s*76,1,654),(s*72,55,642)],23,'91412a')
        strip([(s*73,53,642),(s*46,76,616),(0,91,583)],22,'91412a')
        b.add([(s*84,-80,618),(s*57,-80,618),(s*60,-81,602),(s*82,-81,602)],[(0,1,2,3)],'d8b27e')
    strip([(0,90,583),(0,99,540)],31,'91412a')
    b.add([(-66,-76,607),(0,-91,608),(66,-76,607),(66,-76,595),(0,-91,594),(-66,-76,595)],[(0,1,4,5),(1,2,3,4)],'91412a')
    b.apply(ob,rig)

def head(ob,rig):
    b=Fitted()
    # Broad cheek/jaw and protruding nose follow the approved skull silhouette;
    # the ivory underside remains a distinct band below the green scaly brow.
    n=8
    ringdata=[(688,48,-72,35),(719,88,-118,82),(750,97,-125,94),
              (792,91,-89,94),(856,51,-47,59)]
    rows=[]
    for z,w,lo,hi in ringdata:
        rows.append([(w*math.sin(a), (lo*math.cos(a) if math.cos(a)>0 else -hi*math.cos(a)), z)
                     for a in [j*math.tau/n for j in range(n)]])
    b.rings(rows,n,lambda i:'e4c28a' if i<2*n and (i%n in (0,1,6,7)) else '929839')
    b.loft([(612,54,49,0,0),(705,53,55,0,0)],4,'ddbe8a',.74)
    b.apply(ob,rig)
def far_knee(ob,rig,s):
    b=Fitted()
    b.add([(s*35,-81,264),(s*77,-105,269),(s*122,-81,256),
           (s*42,-85,196),(s*80,-91,173),(s*123,-71,194)],
          [(0,1,4,3),(1,2,5,4)],'443735')
    b.apply(ob,rig)
def far_seat_patch(ob,rig):
    b=Fitted()
    rows=[(266,77,106),(301,98,124),(334,103,133),(375,96,123)]
    v=[(t*w,y-17*t*t,z+12*t*t) for z,w,y in rows for t in (-1,0,1)]
    f=[(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j) for i in range(len(rows)-1) for j in (0,1)]
    b.add(v,f,'443735');b.apply(ob,rig)
def far_cap(ob,rig):
    b=Fitted()
    def row(j,n):
        z,r,d,tilt,front,back=[
          (727,96,98,52,51,48),(769,102,105,46,38,34),
          (828,93,99,29,17,14),(884,34,39,4,0,0)][j]
        return [(r*math.sin(a),13-d*math.cos(a),z+tilt*math.cos(a)+(1+math.cos(a))*.5*front+(1-math.cos(a))*.5*back) for a in [i*math.tau/n for i in range(n)]]
    b.rings([row(j,6) for j in range(4)],6,lambda i:'394658' if i<6 else '485667')
    b.apply(ob,rig)
def fitted_puttee(ob,rig,s,mid=False):
    b=Fitted()
    # One continuous tapered shell carries compact cloth bands and leather cinch.
    if mid:
        rows=[(45,31,34,72*s,0),(61,33,38,72*s,0),(79,31,37,72*s,0),
          (93,32,39,72*s,0),(111,33,40,72*s,0),(133,38,44,72*s,0),
          (146,39,44,72*s,0),(164,39,43,72*s,0)]
        b.loft(rows,8,lambda i: '91412a' if 40<=i<48 else ('c49f71' if i//8%2 else 'b48d61'))
    else:
        b.loft([(47,33,36,72*s,0),(110,34,40,72*s,0),(164,41,44,72*s,0)],4,'c49f71',.72)
    b.apply(ob,rig)

def far_sleeve(ob,rig,s):
    b=Fitted()
    # Continuous elbow rings follow the original rolled sleeve, with a cuff
    # painted on the same closed shell to avoid detached wraps at distance.
    rows=[(425,32,37,177*s,-15),(466,36,40,165*s,-12),(510,37,42,146*s,0),
          (561,40,47,125*s,4),(614,34,37,102*s,4)]
    b.loft(rows,5,lambda i:'c49f71' if i<5 else '485667')
    b.apply(ob,rig)

def refit_rail(rig,ob):
    # The coarser tail initially comes to 10.185 mm at the midpoint, just
    # outside the original 10 mm approach target. Fit the distal surface
    # against the same review rail at action frame 32, keeping the rig/clip.
    a=bpy.data.actions['action_211_reach_rail']
    rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
    bpy.context.scene.frame_set(32)
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    c=Vector((-.225,0,.410));rank=[]
    for i,v in enumerate(ev.data.vertices):
        p=ev.matrix_world@v.co
        if p.y>.09:
            d=Vector((p.x-c.x,0,p.z-c.z))
            rank.append((d.length-.015,i,d))
    gap,index,radial=min(rank,key=lambda x:x[0])
    if gap>.0087:
        delta=-radial.normalized()*(gap-.0087)
        src=ob.data.vertices[index]
        # Invert the weighted linear skin transform at the chosen vertex;
        # smooth displacement only over the local distal curl.
        mat=Matrix(((0,0,0),(0,0,0),(0,0,0)))
        for g in src.groups:
            if g.weight<=1e-8:continue
            pb=rig.pose.bones[ob.vertex_groups[g.group].name]
            m=(rig.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@rig.matrix_world.inverted()).to_3x3()
            mat+=m*g.weight
        step=mat.inverted()@delta;point=src.co.copy()
        for v in ob.data.vertices:
            f=max(0.,1-(v.co-point).length/.023)
            v.co+=step*(f*f)
        print('Distal rail fit mm',1000*gap,1000*step.length,flush=True)
        ob.data.update()
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.scene.frame_set(0)
    bpy.context.view_layer.update()
def uv_project(ob):
    # Explicit bounded per-face UV projection; no texture dependency because
    # surface pigment is vertex color. All face-area and skin checks run below.
    uv=ob.data.uv_layers.active
    if not uv:uv=ob.data.uv_layers.new(name='UVMap')
    for f in ob.data.polygons:
        axis=max(range(3),key=lambda j:abs(f.normal[j]))
        a,b=[j for j in range(3) if j!=axis]
        for li in f.loop_indices:
            p=ob.data.vertices[ob.data.loops[li].vertex_index].co
            uv.data[li].uv=((p[a]+.6)/1.8,(p[b]+.4)/1.8)
def cut(distance):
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
        name=ob.name
        if name not in caps:
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
        if distance==40:
            # Keep large contours on bag, eye and harness; drop floating needlework.
            limit=.014 if name in ('Smile and eyes','Double buckle harness','Canvas line satchel','Panelled flight cap') else .022
            if name.endswith('puttees'):fitted_puttee(ob,rig,1 if name.startswith('Left') else -1,True)
            else:components(ob,limit=limit)
        else:
            if name=='Smile and eyes':eyes(ob,rig)
            elif name=='Canvas line satchel':bag(ob,rig)
            elif name=='Double buckle harness':harness(ob,rig)
            elif name=='Panelled flight cap':far_cap(ob,rig)
            elif name=='Peak and leather ear guards':ear_peak(ob,rig)
            elif name.endswith('climbing hand') or name.endswith('open shoe'):hull(ob,rig)
            elif name.endswith('rolled sleeve'):far_sleeve(ob,rig,1 if name.startswith('Left') else -1)
            elif name.endswith('puttees'):fitted_puttee(ob,rig,1 if name.startswith('Left') else -1)
            elif name=='Tail socket and upward coil':components(ob,largest_only=True)
            elif name=='Muzzle and throat':head(ob,rig)
            elif name=='Leather seat panel':far_seat_patch(ob,rig)
            elif name.endswith('quilted knee'):far_knee(ob,rig,1 if name.startswith('Left') else -1)
            elif name=='Waist belt and pocket':
                b=Fitted()
                b.loft([(485,85,76,0,0),(514,85,76,0,0)],6,'91412a')
                b.add([(-14,-90,517),(14,-90,517),(14,-90,485),(-14,-90,485)],[(0,1,2,3)],'d8b27e')
                b.apply(ob,rig)
            else:components(ob,largest_only=True)
        reduce(ob,caps[name]);normalize(ob);ob.data.validate()
        if name.endswith('open shoe'):
            # QEM may introduce a sub-millimetre extrapolation below the accepted
            # ground-plane or merge the toe and leather pigmentation. Refit sole
            # vertices without changing the rigid foot attachment.
            for v in ob.data.vertices:
                if v.co.z<0:v.co.z=0
            if distance==120:
                attr=ob.data.color_attributes.get('Color')
                for f in ob.data.polygons:
                    p=sum((ob.data.vertices[j].co for j in f.vertices),Vector())/len(f.vertices)
                    shade='929839' if p.y<-.062 else '443735'
                    for l in f.loop_indices:attr.data[l].color=color(shade)
            ob.data.update()
        if name=='Tail socket and upward coil':refit_rail(rig,ob)
        ob.data.calc_loop_triangles();uv_project(ob)
        assert len(ob.data.polygons)>0,name
        # Preserve the hardware where useful at 40m. At far distance the bright
        # painted hardware colors share the single dyed surface draw call.
        if distance==120:
            ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for f in ob.data.polygons:f.material_index=0
        print('PART',distance,name,len(ob.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count<=(5000 if distance==40 else 900),count
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'211 distance {distance}m';assert mesh.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in (mesh,rig):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'211.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for distance in map(int,args):cut(distance)
