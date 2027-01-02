"""The Saddler: two fitted skinned distance cuts with real spiral and separate coat points.

No edits to the accepted close rig or high-detail Blender study. Reconstruct
the hat, swallowtail coat and curled tail from this plate's own tailoring
coordinates. The winding direction and each independent point are retained.
"""
from pathlib import Path
import math,sys,hashlib
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_111 import decimate
from lod_112 import components,hull
from finish_fox import ease,chain
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/221.glb'
EXPECTED='7085f320b7f780ca8db879067af3d424a5e5cacb5cbfbdfa60a9bd617e764bb8'
UNIT=1.16/865
# Original dye and metal vertex colors, linear, measured from the exact close asset.
TEAL=(.017,.05,.048);DARK=(.008,.028,.03);OCEAN=(.03,.084,.082)
GREEN=(.231,.287,.047);LIME=(.392,.418,.072);FERN=(.136,.202,.058);JAW=(.88,.658,.352)
BRASS=(.768,.371,.054);HONEY=(.768,.474,.127);STRAW=(.694,.381,.117)
WOVEN=(.462,.202,.054);RUST=(.292,.028,.014);WALNUT=(.07,.024,.014)
HIDE=(.188,.06,.022);BOOT=(.147,.051,.030);CREAM=(.913,.753,.515)
PETAL=(.855,.120,.006);RED=(.617,.053,.009);IRIS=(.784,.296,.007);AMBER=(1,.631,.028)
PUPIL=(.07,.023,.012);FLAX=(.871,.565,.292)
MID={'Cream blouse':180,'Deerskin breeches':470,'Facial scales and crest':210,
     'Laced saddle waistpiece':235,'Round saddle buckle':170,'Saddler portrait':260,
     'Smile and eyes':590,'Throat and chin':150}
FAR={'Deerskin breeches':94,'Saddler portrait':52,'Throat and chin':18}
for s in ('Left','Right'):
    MID.update({s+' ankle boot':212,s+' scaled hand':240,s+' tailored sleeve':275})
    FAR.update({s+' scaled hand':20,s+' ankle boot':32,s+' tailored sleeve':40})

class Fitting:
    def __init__(self,rig,original):
        self.rig=rig;self.byname={o.name:o for o in original};self.samples={};self.parts=[]
    def source(self,name):
        if name not in self.samples:
            o=self.byname[name];k=KDTree(len(o.data.vertices));ww=[]
            for v in o.data.vertices:
                k.insert(o.matrix_world@v.co,v.index)
                ww.append({o.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8})
            k.balance();self.samples[name]=(k,ww)
        return self.samples[name]
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*UNIT for p in coords],[],faces);mesh.update()
        if closed:
            bm=bmesh.new();bm.from_mesh(mesh)
            assert all(e.is_manifold for e in bm.edges),name
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        mesh.materials.append(bpy.data.materials['Dyed surfaces'])
        cattr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for f in mesh.polygons:
            f.use_smooth=True
            c=col(f.index) if callable(col) else col
            a,b=[j for j in range(3) if j!=max(range(3),key=lambda j:abs(f.normal[j]))]
            for i in f.loop_indices:
                p=mesh.vertices[mesh.loops[i].vertex_index].co/UNIT
                cattr.data[i].color=(*c,1);uv.data[i].uv=((p[a]+300)/1300,(p[b]+300)/1300)
        ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.parent=self.rig;ob.matrix_world=Matrix.Identity(4)
        g={};k,ww=self.source(source)
        for v in mesh.vertices:
            blend={}
            if explicit is not None:blend=explicit[v.index]
            else:
                for _,i,d in k.find_n(v.co,3):
                    for key,w in ww[i].items():blend[key]=blend.get(key,0)+w/max(.0001,d)**2
            top=sorted(blend.items(),key=lambda x:x[1],reverse=True)[:4];total=sum(w for _,w in top)
            for key,w in top:
                if key not in g:g[key]=ob.vertex_groups.new(name=key)
                ob.vertex_groups[g[key].index].add([v.index],w/total,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=self.rig
        self.parts.append(ob);return ob
    def grid(self,name,src,rows,col,circ=False,cap=False,wrap=False,explicit=None):
        n=len(rows[0]);f=[];cols=[]
        for i in range(len(rows) if wrap else len(rows)-1):
            q=(i+1)%len(rows)
            for j in range(n if circ else n-1):
                k=(j+1)%n;f.append((i*n+j,i*n+k,q*n+k,q*n+j))
                cols.append(col(i,j) if callable(col) else col)
        if cap:
            f.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
            cols.extend([cols[0],cols[-1]])
        return self.make(name,src,sum(rows,[]),f,lambda i:cols[i],circ and (cap or wrap),explicit)
    def loft(self,name,src,rows,n,col):
        return self.grid(name,src,[[(x+w*math.sin(math.tau*j/n),y-d*math.cos(math.tau*j/n),z) for j in range(n)]
                                  for z,w,d,x,y in rows],col,True,True)
def hats(f,distance):
    def brim(a,t,h=0):
        rise=79*t*math.cos(a)+55*t**3*math.sin(a)**8
        return (171*t*math.sin(a),12-160*t*math.cos(a),832-59*t*t+rise+h)
    n=24 if distance==40 else 12
    rings=[(.36,-3),(.66,-3),(1,-2),(1,2),(.66,3),(.36,3)] if distance==40 else [(.36,-3),(1,-2),(1,2),(.36,3)]
    f.grid('Turned straw brim','Turned straw brim',
           [[brim(math.tau*j/n,t,h) for j in range(n)] for t,h in rings],
           lambda i,j:WOVEN if i<len(rings)//2-1 else HONEY if i==len(rings)//2-1 else STRAW,True,False,True)
    def cap(a,r,z,h=0):
        return ((r+h)*math.sin(a),9-(r+h)*1.055*math.cos(a),z+.41*r*math.cos(a))
    n=20 if distance==40 else 8
    rows=[(91,805),(95,811),(94,815),(87,836),(85,853),(81,857),(81,861),(69,868),(43,885),(7,890)] if distance==40 else [(91,805),(95,811),(85,853),(52,881),(7,890)]
    def crown_color(i,j):
        if distance==40:
            return WALNUT if i==0 else HONEY if i in (1,4,5) else RUST if i in (2,3) else STRAW
        return WALNUT if i==0 else RUST if i==1 else HONEY if i==2 else STRAW
    f.grid('Woven crown and band','Woven crown and band',
           [[cap(math.tau*j/n,r,z) for j in range(n)] for r,z in rows],crown_color,True,True)
    if distance==40:
        for j in range(n):
            a=math.tau*j/n;b=a+math.tau/n*.5
            f.make('Woven crown and band motif%02d'%j,'Woven crown and band',
                   [cap(a,90,829,5),cap(b,87,846 if j%2 else 818,5.5),cap(a+math.tau/n,90,829,5),
                    cap(b,89,831,5.5)],[(0,1,2,3)],HONEY)

COAT=[(252,155,148,0,16),(300,161,142,0,16),(351,157,126,0,12),(389,149,116,0,9),
      (432,121,99,0,5),(469,99,87,0,4),(492,98,85,0,2),(519,108,90,0,-1),
      (552,111,96,0,-5),(577,112,101,0,-6),(601,115,91,0,0),(621,123,80,0,4),
      (636,117,72,0,7),(648,89,65,0,9),(660,77,62,0,10),(672,76,61,0,11)]
def surf(rows,a,z,h=0):
    for p,q in zip(rows,rows[1:]):
        if z<=q[0]:break
    t=max(0,min(1,(z-p[0])/(q[0]-p[0])))
    x,y,u,v=[p[i]*(1-t)+q[i]*t for i in range(1,5)]
    return Vector((u+(x+h)*math.sin(a),v-(y+h)*math.cos(a),z))
def coat(f,distance):
    for s,side in ((1,'Left'),(-1,'Right')):
        def panel_p(t,v,h=0):
            a=.81*(1-v)+v*.756;a+=(math.pi-.222*(1-v)-a)*t
            z0=354-93*t+26*math.sin(math.pi*t)
            z=z0+(494-z0)*v
            return surf(COAT,s*a,z,h+2.25*math.sin(a*11+v*.78))
        ts=[0,.03,.13,.24,.36,.48,.60,.72,.84,.96,1] if distance==40 else [0,.25,.5,.75,1]
        vs=[0,.035,.2,.4,.6,.8,1] if distance==40 else [0,.05,.5,1]
        f.grid('Teal swallowtail coat '+side+' lower','Teal swallowtail coat',
               [[panel_p(t,v) for t in ts] for v in vs],
               lambda i,j:HONEY if i==0 or (distance==40 and j in (0,len(ts)-2)) else TEAL)
        upper=[(486,.77),(506,.66),(533,.62),(556,.61),(578,.6),(601,.55),(621,.52),(636,.52),(648,.64),(660,.84),(672,.94)]
        upper=upper[::2] if distance==40 else [upper[i] for i in (0,3,7,10)]
        u=[0,.04,.2,.4,.6,.8,.96,1] if distance==40 else [0,.25,.5,.75,1]
        f.grid('Teal swallowtail coat '+side+' upper','Teal swallowtail coat',
               [[surf(COAT,s*(a+(math.pi-a)*t),z,1.2*math.sin(t*36*.88+.019*z)) for t in u] for z,a in upper],
               lambda i,j:HONEY if distance==40 and j==0 else TEAL)
        # Faced lapel creates the shoulder/collar outline at middle distance.
        lapel=[Vector((s*x,y,z)) for x,y,z in [(56,-95,588),(67,-86,609),(47,-72,643),
            (58,-42,671),(100,-36,650),(77,-66,626),(100,-63,601),(79,-81,596)]]
        if distance==40:
            f.make('Teal swallowtail coat lapel '+side,'Teal swallowtail coat',
                   lapel+[(s*75,-84,617)],[(i,(i+1)%8,8) for i in range(8)],OCEAN)
            for z in (511,542,573):
                p=surf(COAT,s*.791,z,4.6)
                f.make('Teal swallowtail coat button '+side+str(z),'Teal swallowtail coat',
                       [p+Vector((x*s,0,dz)) for x,dz in ((-5,0),(0,5),(5,0),(0,-5))],[(0,1,2,3)],BRASS)
        # Draw an enlarged embroidered poppy directly on the same curved
        # lower panel grid's parameterization. Its original side weights are
        # preserved from that coat point, not copied from the other garment.
        def silk(t,v,h=4):return panel_p(1-t,v,h)
        def poly(name,coords,c):
            f.make('Embroidered poppies '+side+' '+name,'Embroidered poppies',
                   [silk(t,v,5 if distance==40 else 7) for t,v in coords],
                   [tuple(range(len(coords)))],c)
        bt,bv=.182,.571
        if distance==40:
            for j in range(7):
                a=j*math.tau/7
                c=(bt+.095*math.cos(a),bv+.17*math.sin(a))
                poly('petal'+str(j),[(bt,bv),(bt+.08*math.cos(a-.52),bv+.18*math.sin(a-.52)),
                     c,(bt+.08*math.cos(a+.52),bv+.18*math.sin(a+.52))],PETAL if j%2 else RED)
            poly('centre',[(bt-.025,bv),(bt,bv-.048),(bt+.025,bv),(bt,bv+.048)],HONEY)
            ps=[(.03,.078),(.092,.24),(.161,.42),(.18,.585)]
            for j in range(3):
                a,b=ps[j:j+2]
                poly('stem'+str(j),[(a[0]-.008,a[1]),(a[0]+.008,a[1]),(b[0]+.008,b[1]),(b[0]-.008,b[1])],HONEY)
            for j,(t,v) in enumerate(ps[1:]):
                sg=(-1)**j
                poly('leaf'+str(j),[(t,v),(t+sg*.055,v+.02),(t+sg*.104,v+.14),(t+sg*.026,v+.11)],HONEY)
        else:
            # One orange angular blossom and three mustard stem segments.
            poly('blossom',[(bt-.11,bv),(bt-.05,bv+.17),(bt+.05,bv+.17),(bt+.11,bv),
                            (bt+.06,bv-.14),(bt-.06,bv-.14)],PETAL)
            poly('stem',[(.04,.10),(.06,.10),(.20,.55),(.17,.55)],HONEY)
            poly('leaf',[(.10,.28),(.18,.30),(.24,.43),(.16,.40)],HONEY)

def tail(f,distance):
    ps=[Vector(p) for p in [(0,72,375),(0,107,357),(0,135,334),(-4,146,304),(-5,152,275)]]
    radii=[25,24,22,19,17]
    for j in range(82):
        a=math.pi+.111*j;r=58*math.exp(-.027*j)
        ps.append(Vector((37+.74*r*math.cos(a),207+.90*r*math.cos(a),247+1.01*r*math.sin(a))))
        radii.append(15.4*math.exp(-j*.019))
    steps=[0,2,4,6,10,14,18,27,37,48,len(ps)-1]
    inds=[0,1,2,3,4,5,8,11,14,18,22,26,30,34,38,42,46,50,54,58,62,66,70,74,78,82,86] if distance==40 else [0,2,4,6,10,14,18,22,27,32,37,43,48,54,60,67,74,80,86]
    n=6 if distance==40 else 4
    axes=[]
    for i,p in enumerate(ps):
        d=ps[min(i+1,len(ps)-1)];a=ps[max(i-1,0)]
        axes.append(((d-p).normalized()+(p-a).normalized()).normalized())
    u=axes[0].cross(Vector((0,0,1))).normalized()
    frames=[u]
    for i in range(1,len(ps)):
        u=axes[i-1].rotation_difference(axes[i])@u;frames.append(u)
    rings=[];weights=[]
    for i in inds:
        u=frames[i];v=axes[i].cross(u)
        r=radii[i]*(1.035 if distance==40 else 1.10)
        rings.append([ps[i]+r*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)])
        k=next(k for k,end in enumerate(steps[1:]) if i<=end)
        frac=(i-steps[k])/(steps[k+1]-steps[k])
        w=chain(['tail_'+str(j) for j in range(10)],k+frac-.5)
        weights.extend([w]*n)
    f.grid('Spiral tail','Spiral tail',rings,
           lambda i,j:LIME if j in (2,3) else GREEN,True,True,explicit=weights)

def far_head_and_top(f):
    for s,side in ((1,'Left'),(-1,'Right')):
        p=Vector((s*52,-80,773));yaw=Matrix.Rotation(s*.58,3,'Z')
        def t(x,y,z):return p+yaw@Vector((s*x,y,z))
        n=6
        verts=[t(0,-6,0)]+[t(math.cos(j*math.tau/n)*25,-12,math.sin(j*math.tau/n)*25) for j in range(n)]
        verts += [t(-4+math.cos(j*math.tau/n)*11,-24,math.sin(j*math.tau/n)*13) for j in range(n)]
        verts += [t(-4,-30,0)]
        faces=[(0,1+(j+1)%n,1+j) for j in range(n)]
        faces.extend((1+j,1+(j+1)%n,1+n+(j+1)%n,1+n+j) for j in range(n))
        faces.extend((1+n+j,1+n+(j+1)%n,1+2*n) for j in range(n))
        f.make('Smile and eyes pupil '+side,'Smile and eyes',verts,faces,
               lambda i:GREEN if i<n else AMBER if i<2*n else PUPIL,True)
    smile=[(-73,-79,722),(-48,-118,724),(0,-135,722),(48,-118,724),(73,-79,722)]
    f.make('Smile and eyes mouth','Smile and eyes',
           [(x,y,z+h) for x,y,z in smile for h in (-1.6,1.6)],
           [(2*j,2*j+1,2*j+3,2*j+2) for j in range(len(smile)-1)],WALNUT)
    f.loft('Cream blouse','Cream blouse',[(503,74,67,0,1),(565,94,94,0,-10),(646,61,53,0,5)],5,CREAM)
    f.loft('Laced saddle waistpiece','Laced saddle waistpiece',[(397,110,102,0,5),(476,86,79,0,0),(542,91,85,0,-8)],5,HIDE)
    # Thick round ochre buckle is a colored disc on the brown waistpiece.
    pts=[(3,-101,469)]+[(3+23*math.cos(j*math.tau/8),-100,469+21*math.sin(j*math.tau/8)) for j in range(8)]
    f.make('Round saddle buckle','Round saddle buckle',pts,[(0,j+1,(j+1)%8+1) for j in range(8)],BRASS)

def build_parts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Fitting(rig,old);hats(fit,distance);coat(fit,distance);tail(fit,distance)
    if distance==120:far_head_and_top(fit)
    budget=MID if distance==40 else FAR;parts=fit.parts
    for o in old:
        if o.name not in budget:bpy.data.objects.remove(o,do_unlink=True);continue
        if distance==120:
            if o.name.endswith('scaled hand') or o.name.endswith('ankle boot'):
                hull(o,rig)
            elif o.name not in ('Deerskin breeches',):
                components(o,largest_only=True)
        decimate(o,budget[o.name])
        if distance==40 and o.name.endswith('ankle boot'):
            # QEM can pull a few sole vertices through the studio ground datum.
            # Restore just the offending rest-space points to nominal ground.
            # Leave the ankle, toe silhouette and joint weights unchanged.
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                p=o.matrix_world@v.co
                if p.z<0:
                    p.z=.00005
                    v.co=inv@p
            o.data.update()
        parts.append(o)
    for o in parts:
        for layer in o.data.uv_layers:
            for uv in layer.data:uv.uv=tuple(min(1.,max(0.,q)) for q in uv.uv)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for p in o.data.polygons:p.material_index=0
        if o.name.endswith('.001'):o.name=o.name[:-4]
        o.data.calc_loop_triangles()
        print('PART',distance,o.name,len(o.data.loop_triangles))
    n=sum(len(o.data.loop_triangles) for o in parts)
    print('TOTAL',distance,n,flush=True)
    assert n<=(5000 if distance==40 else 900),n
    return rig,parts

def export(distance):
    rig,parts=build_parts(distance)
    scene=bpy.context.scene
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'221 distance {distance}m';assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    dest=ROOT/'lod'/f'{distance}m'/'221.glb';dest.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,
         export_yup=True,export_extras=True,export_skins=True,export_animations=True,
         export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
         export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,dest)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):export(d)
