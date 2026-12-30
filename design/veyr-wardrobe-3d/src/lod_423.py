"""423 first riding lesson: fitted asymmetrical split riding panels, horse
embroideries, preserved gloved pinch and named folding hood controls.
Read the verified source rig only; re-export both skinned distance cuts.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,chain,mix
from copy_lod_clips import copy_clips
from fox_men import profile as sample_profile

def profile(rows):return lambda z:sample_profile(rows,z)
NEAR=ROOT/'rigged/423.glb';EXPECTED='71dd412087a40c5a7e6cd03b650408fbadcc7cf707630b425da206ec64d9d0d7'
U=1265/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
MOSS=(.122,.117,.037);SHADE=(.041,.041,.018);TRIM=(.352,.216,.037)
RUST=(.332,.036,.014);RED=(.413,.051,.02);DARKRED=(.258,.03,.014);GOLD=(.791,.381,.098)
YARN=(.617,.266,.034);HIDE=(.078,.025,.014);OAK=(.216,.08,.034);SOLE=(.032,.014,.012)
BUTTON=(.753,.366,.091);BROWN=(.22,.061,.025);STITCH=(.474,.171,.047)
BONE=(.922,.716,.44);RIDGE=(1.,.871,.584);DARK=(.021,.014,.045);INK=(.003,.002,.01);GLOW=(.191,.831,1.)
UPPER='Joined shoulders sleeves wrists and palms';HOOD='Folding hood'
MID={'Shell mask':580,'Mask lining':66,'Night crown':105,'Throat':36,'Seat lining':40,
     UPPER:760,'Swept placket':100,'Riding cowl':225,'First horn button':212,
     'Second horn button':75,'Third horn button':75,'Fourth horn button':75}
FAR={'Mask lining':18,'Night crown':22,'Throat':6,'Seat lining':12,UPPER:155,
     'Swept placket':10,'First horn button':38}
for side in ('Left','Right'):
    MID.update({side+' obsidian eye':75,side+' fingers':180 if side=='Left' else 100,
                side+' breeches':180,side+' cuff braid':65,side+' glove binding':22})
    FAR.update({side+' fingers':48 if side=='Left' else 18,side+' breeches':44})
class RidingFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source.endswith(('riding skirt','galloping foal')):
        explicit=[]
        for v in coords:
            x,y,z=Vector(v)/U
            if z<524:
                front=ease((77-y)/154);drop=ease((500-z)/117);d='.L' if source.startswith('Left') else '.R'
                explicit.append({k:v for k,v in {'hips':1-drop,'lap'+d:front*drop,'vent'+d:(1-front)*drop}.items() if v>0})
            else:explicit.append(chain(['hips','spine','chest'],(z-526)/50))
    elif source in ('Shell mask','Mask lining','Night crown') or source.endswith('obsidian eye'):explicit=[{'head':1.} for v in coords]
    elif source=='Riding cowl':explicit=[{'chest':1.} for v in coords]
    elif source.endswith('horn button'):explicit=[{'chest' if source.startswith('First') else 'spine':1.} for v in coords]
    elif source==HOOD:explicit=[chain(['chest','neck','head'],(Vector(v).z/U-704)/24) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)

def skirt(f,d,s,side):
    n=side+' riding skirt'
    def point(a,t,h=0):
        w=97+46*t+2*sin(9*a)*t+h; depth=78+29*t+2*sin(9*a)*t+h
        z=520-223*t+35*t**3*cos(a)**3*(1+cos(a))*.5
        e=ease((516-z)/98)
        return p(s*w*sin(a)*(1+.11*e),-depth*cos(a)*(1+.28*e),z)
    def pt(u,t,h=0):
        a0=.034+.11*s*(1-t)+.64*t**2.5
        a1=pi-.038-.18*t**1.7
        return point(a0+u*(a1-a0),t,h)
    us=(0,.06,.12,.24,.38,.50,.62,.76,.88,.94,1) if d==40 else (0,.12,.30,.50,.70,.88,1)
    ts=(0,.12,.24,.36,.48,.60,.72,.84,.96,1) if d==40 else (0,.27,.54,.79,1)
    panel=f.grid(n,n,[[pt(u,t) for u in us] for t in ts],lambda i,j:TRIM if i==len(ts)-2 and d==40 else MOSS)
    if d==40:
        for u in (0,1):
            f.grid(n+' piping '+str(u),n,[[pt(u+(1-2*u)*v,t,1.6) for v in (0,.014)] for t in sorted(set(ts[::2]+(1,)))],TRIM)
    # The motif follows the actual low-polygon coat, not an imaginary smooth
    # shell which would float over or disappear into the faceted silhouette.
    tree=BVHTree.FromPolygons([v.co for v in panel.data.vertices],[tuple(poly.vertices) for poly in panel.data.polygons])
    def horse(x,z):
        q=point(pi-(.45+.008*x),.498-.0045*z,1.6)
        loc,no,idx,dist=tree.find_nearest(q/1000)
        v=Vector((loc.x,loc.y,0)).normalized()
        return (loc+v*.0018)*1000
    n=side+' galloping foal'
    def line(path,width,c=GOLD):
        pts=[horse(x,z) for x,z in path]
        ribbon(f,n,n,pts,[v*U for v in width],c)
    line([(-21,14),(-15,18),(-11,9),(-7,1),(4,1),(13,1),(16,0)], [2.4,5,5,8,7.3,8.2,5.6])
    line([(-7,1),(-14,-4),(-18,1),(-22,-7)],[3.6,2.9,1.8,1.3])
    line([(14,-1),(20,-7),(18,-14),(26,-17)],[3.7,2.5,1.8,1.3])
    line([(14,4),(24,7),(30,-4),(35,-4)],[2.4,4,2.8,.5],YARN)
    if d==40:
        line([(-15,18),(-16,23)],[2.5,.4],GOLD)
        line([(-10,-2),(-15,8),(-22,8),(-27,4)],[3.1,2.4,1.8,1.1])
        line([(-15,18),(-6,18),(1,12),(7,13)],[2.7,2.8,1.8,.5],YARN)
        line([(11,0),(13,-7),(8,-12),(12,-17)],[4.2,3.8,2,1.1],GOLD)
        line([(-26,-21),(-11,-28),(0,-26),(15,-29),(31,-21)],[1.3]*5,YARN)
        for i in range(-2,3):
            x=i*9
            line([(x,-26),(x-4,-23),(x-7,-19)],[1,2.4,.4])
    # At both tiers the back vent remains open and each emblem follows its own independent fabric vent weights.

def boots(f,d,s,side):
    n=side+' riding boot';N=10 if d==40 else 6
    rows=[(0,32,71,-38),(8,36,73,-38),(14,37,74,-38),(30,34,72,-37),
          (57,28,44,-14),(73,26,30,0),(84,29,32,0),(130,31,34,0),(146,31,34,0)]
    if d==120:rows=[rows[j] for j in (0,2,4,8)]
    def at(a,z,w,h,y):
        x=w*sin(a);q=y-h*cos(a)
        return p(s*(55+x-q*.17),q+.17*x,z)
    f.grid(n,n,[[at(tau*j/N,*r) for j in range(N)] for r in rows],lambda i,j:SOLE if i==0 else HIDE if i<len(rows)-2 else OAK,True,True)
def cowl(f,d):
    n='Riding cowl';N=8
    def at(a,t):
        k=max(0,-cos(a));x=(54+52*t)*sin(a);y=-(52+26*t)*cos(a)+17*k
        z=738-t*(42+57*k**6)-15*(1-t)*max(0,cos(a))**4+9*sin(2*a+.5)*sin(pi*t)-11*sin(a)**2*t
        z-=17*ease((-y-12)/47)
        return p(x,y,z)
    f.grid(n,n,[[at(tau*j/N,t) for j in range(N)] for t in (0,.4,.76,1)],lambda i,j:DARKRED if i==1 else RED,True,False)
def buttons(f,d):
    # Three smaller buttons use a shallow silhouette disk and central dark stitch.
    # Top action button is kept as a reduced original, with its fitted thumb reach.
    for name,cx,cy,cz in [('Second',34.8,-73,619.1),('Third',17,-77,581),('Fourth',.8,-79,543.5)]:
        n=name+' horn button';N=5
        pts=[p(cx+15.2*sin(j*tau/N),cy-7,cz+15.2*cos(j*tau/N)) for j in range(N)]
        f.make(n,n,pts,[tuple(range(N))],BUTTON)
        f.make(n+' thread',n,[p(cx+dx,cy-7.5,cz+dz) for dx,dz in ((-3,-4),(3,-4),(3,4),(-3,4))],[(0,1,2,3)],SOLE)
def hood(f,d):
    n=HOOD;N=18 if d==40 else 8
    path=profile([(0,-62,68,700,721,68),(.18,-70,130*.84,705,793,80),(.36,-74,130,708,865,85),(.56,-77,130*.74,710,906,86),(.76,-80,21,713,922,82),(1,-73,-46,718,910,71)])
    ts=(0,.15,.30,.48,.65,.82,.94,1) if d==40 else (0,.30,.56,.82,.96,1)
    def point(a,t,down=False):
        ca,sa=cos(a),sin(a);wave=3*sin(7*a+6*t)+2*sin(12*a-7*t);b=(1-ca)*.5
        if down:
            r=68+20*sin(pi*t)+wave;return p(sa*r,-ca*r+34*b*t,708+14*t+b*(39*t-12)+5*sin(t*pi*5+a*2))
        fr,back,lo,hi,r=path(t);return p(sa*(r+wave),fr*(1-b)+back*b+wave*b,lo*(1-b)+hi*b+wave*b)
    angles=[tau*j/N for j in range(N)];ob=f.grid(n,n,[[point(a,t) for a in angles] for t in ts],lambda i,j:GOLD if i==len(ts)-2 else RUST,True,False)
    # The low-poly hood samples the same source pattern at the same parameters.
    # Retain two manual states and exact names, not an automatic rebake.
    ob.shape_key_add(name='Basis');low=ob.shape_key_add(name='Lowered');clear=ob.shape_key_add(name='Clearance')
    for v,(t,a) in enumerate((t,a) for t in ts for a in angles):
        x=point(a,t)/U;y=point(a,t,True)/U
        low.data[v].co=y*U/1000;w=max(0,min(1,(x.z-716)/172))
        r=Vector(((x.x+y.x)*.5*(1+.37*sin(w*pi)),(x.y+y.y)*.5+w*(100-.42*x.y),.53*x.z+.47*y.z+80*w*w))
        clear.data[v].co=r*U/1000
    low.value=0.0;clear.value=0.0
    return ob

def mask(f,d):
    n='Shell mask';w=52
    rows=[(738,2,3,0,-61),(746,15,12,0,-57),(775,w*.66,28,0,-53),(803,w*.92,38,0,-51),(830,w,40,0,-48),(849,w*.97,39,0,-45),(871,w*.74,29,0,-44),(888,w*.38,15,0,-41),(893,2,3,0,-38)]
    guide=profile(rows)
    def face(x,z,d=0):
        width,h,_,y=guide(z);return p(x*width,y-h*sqrt(max(0,1-x*x))-d,z)
    for s,side in ((1,'Left'),(-1,'Right')):
        def eye(t,k,d=0):return face(s*(.19+.595*t),801+4*t+(k-.5)*24*sin(pi*t)**.62,d)
        for k in (0,1):
            def point(u,v):
                t=max(0,min(1,(u-.19)/.595));z=801+4*t+(k-.5)*24*sin(pi*t)**.62;return face(s*u,z+((891 if k else 740)-z)*v)
            us=(0,.19,.49,.785,1.);vs=(0,.53,1.)
            f.grid(n+str(s)+str(k),n,[[point(u,v) for u in us] for v in vs],BONE)
        for j in range(3):
            pts=[face(s*t*.92,826+12*j+13*(1-t*t),1.6) for t in (0,.5,1)]
            ribbon(f,n+' ridge'+str(s)+str(j),n,pts,2.1*U,RIDGE)
        n1=side+' obsidian eye'
        f.make(n1,n1,[eye(t,k,-2.5) for t,k in ((0,0),(.5,0),(1,0),(.5,1))],[(0,1,2,3)],INK)
        q=eye(.45,.5,-1.2);f.make(n1+' glow',n1,[q+Vector((0,-1,4)),q+Vector((4,-1,0)),q+Vector((0,-1,-4)),q+Vector((-4,-1,0))],[(0,1,2,3)],GLOW)

def mid_quilt(f,ob,d,side):
    # Rebuild a visible lattice from the actual reduced breeches surface.
    # Per-band interpolation follows the fitted coat, not loose crossing
    # ribbons; the small stitch rays are below screen width at 120 m.
    source=side+' breeches';n=side+' quilt stitching';s=1 if side=='Left' else -1
    tree=BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[tuple(poly.vertices) for poly in ob.data.polygons])
    guide=profile([(162,30,32,55),(177,47,45,56),(193,50,48,57),(213,51,48,59),
                   (227,47,46,60),(260,53,54,60),(310,54,57,59),(390,48,58,54),(447,42,55,47)])
    def at(a,z):
        w,h,x=guide(z);r=1.6*sin(8*a+.03*z)+1.2*sin(4*a-.08*z)
        q=p(s*56+(s*(x+(w+r)*sin(a))-s*56)*.89,-(h+r)*cos(a)*.85,z)
        loc,no,idx,dist=tree.find_nearest(q/1000)
        outward=Vector((loc.x-s*56*U/1000,loc.y,0)).normalized()
        return (loc+outward*.0012)*1000
    # Five diagonal strips in each direction; each is resampled at the
    # real shell, leaving the narrow gathered knee/ankle edge undecorated.
    for direction in (-1,1):
        for j in range(5):
            points=[at(j*tau/5+direction*k*.25,188+24*k) for k in range(7)]
            # Keep source specificity and use the exact weight field of the
            # reduced breech. Add only a narrow embroidered ribbon.
            ribbon(f,n+str(direction)+str(j),source,points,1.35*U,STITCH)
            f.parts[-1]['source_section']=n
def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=RidingFit(rig,old)
    h=hood(f,d)
    for s,side in ((1,'Left'),(-1,'Right')):skirt(f,d,s,side);boots(f,d,s,side)
    if d==120:mask(f,d);cowl(f,d);buttons(f,d)
    parts=f.parts;caps=MID if d==40 else FAR
    for ob in old:
        n=ob.name
        if not caps.get(n):bpy.data.objects.remove(ob,do_unlink=True);continue
        components(ob,limit=.0 if ob.name.endswith('fingers') else .004 if ob.name.endswith('horn button') else .01);reduce(ob,caps[n]);normalize(ob);ob.data.validate();ob.data.calc_loop_triangles();ob['source_section']=n;parts.append(ob)
    h.name=HOOD;h.data.name='Folding hood mapped cuts'
    if d==40:
        for side in ('Left','Right'):
            ob=next(o for o in parts if o['source_section']==side+' breeches')
            mid_quilt(f,ob,d,side)
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT');stats={}
    for o in parts:
        n=o['source_section']
        if o!=h:
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();stats[n]=stats.get(n,0)+len(o.data.loop_triangles)
        if o!=h:tagpart(o,labels,n);o.select_set(True)
    total=sum(stats.values());print('LOD',d,total,stats,flush=True);assert total<=(5000 if d==40 else 900),total
    main=next(o for o in parts if o!=h);bpy.context.view_layer.objects.active=main;bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'423 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,h]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'423.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
