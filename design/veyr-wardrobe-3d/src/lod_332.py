"""At the Fruit Press: measured pointed leather apron, red cinch and
paired amber wing openings. An independently fitted 40/120 m silhouette.
The original 332 press-pedal rig, including all 57 joints, remains immutable.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,pi,tau,exp,asin,sqrt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_231 import Millimetres
from lod_111 import decimate
from lod_112 import components
from copy_lod_clips import copy_clips
from finish_fox import ease
from m332 import U as U0,profile
from lod_322 import film
NEAR=ROOT/'rigged/332.glb';EXPECTED='fae09c9f13211be549af5a31eb957d5b48af08f355018da3f6610f5b71a6c5e9'
U=1000*U0

def col(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2],16)/255 for i in (0,2,4)))
SKIN,CREAM,IVORY,GREEN,GOLD,BOUND,RED,WINE,WEFT,HIDE,BROWN,DARK,LEATHER,HAIR,GRAY=[col(h) for h in ('c3754c','eed2a9','ffedcf','2d3826','ebb458','a97139','b03521','802313','d44b30','704329','74452a','43291e','78442b','38211b','c2ad92')]
def p(q):return Vector((q[0]*U,q[1]*U,(930-q[2])*U))
MID={'Forest waistcoat':380,'Open linen shirt':300,'Orchard worker torso':90,'Seat':80,
     'Eyes and pollen dots':115,'Neck and face':190,'Peppered chin':135,'Smile':30,'Four antennae':100,'Press toggles':80,'Left hip knot':175}
for side in ('Left','Right'):
    MID.update({side+' forearm':100,side+' hand':130,side+' gathered breeches':220,side+' calf bindings':95,side+' leg and foot':84,side+' loose sleeve':170,side+' turned cuff':115,side+' orchard shoe':150,side+' wing roots':90,side+' leather side toggles':65,side+' orchard embroidery':140})

# Repeat the pattern of the original shell and its approved rig-space ease.
# Retain a continuous hem and avoid separate loose stitch triangles.
def apron(f,d):
    n=20 if d==40 else 12;vs=(0,.28,.59,.9,1) if d==40 else (0,.81,.968,1)
    def ap(a,v,offset=0):
        t=401+(107+89*(1-abs(sin(a)))+5.33*sin(4*a))*v
        h=1.94*cos(11*a-v)+1.55*sin(6.11*v+3*a)+offset
        x=(90+35*sin(v*pi*.53)+h)*sin(a)
        y=-(81+20*sin(v*pi*.53)+h)*cos(a)
        z=930-t
        y*=1+.17*ease((521-z)/86);x*=1+.08*ease((521-z)/86)
        tuck=1-.12*ease((z-481)/38);x*=tuck;y*=tuck
        # Compensate for radial chord undershoot at each tier, chiefly on the
        # mobile lower skirt. Keep the top beneath the fixed red waist band.
        v0=ease(v/.5)
        x*=1+(.019 if d==40 else .069)*v0;y*=1+(.026 if d==40 else .072)*v0
        if d==120:
            x*=1+.105*(1-v0);y*=1+.105*(1-v0)
        return p((x,y,t))
    src='Pointed hide apron';f.grid(src,src,[[ap(j*tau/n,v) for j in range(n)] for v in vs],lambda i,j:BOUND if i==len(vs)-2 else HIDE,True)
    if d==40:
        f.grid(src+' stitched hem',src,[[ap(j*tau/n,v,1.35) for j in range(n)] for v in (.948,.971)],GOLD,True)

def sash(f,d):
    src='Red waist wrap';n=14 if d==40 else 8
    rows=[(343,86,80),(354,89,82),(369,86,78),(385,91,82),(400,93,85),(413,94,83)] if d==40 else [(343,86,80),(382,91,85),(413,94,83)]
    def q(t,x,y,a):return p(((x+2.7)*sin(a),-(y+2.7)*cos(a),t+5*sin(2*a+.069*t)))
    f.grid(src,src,[[q(t,x,y,j*tau/n) for j in range(n)] for t,x,y in rows],lambda i,j:RED if (i+j)%3 else WEFT,True)
    if d==40:
        for k in (0,4):
            t,x,y=rows[k]
            f.grid(src+' diagonal '+str(k),src,[[q(t+h,x+1,y+1,j*tau/n) for j in range(n)] for h in (0,2.1)],WINE,True)

def tails(f,d):
    src='Press cloth ties'
    for j in range(2 if d==40 else 1):
        def q(u,v):
            x=-65-v*(23-16*j)+10*(u-.5);y=-71-25*sin(v*1.83)-4*j+u*3;t=418+v*(175+j*39)
            z=930-t+38;y-=7+26*ease((553-z)/47);x-=5*ease((515-z)/58)
            return p((x,y,930-z))
        f.grid(src+str(j),src,[[q(u,v) for u in (0,.25,.75,1)] for v in ((0,.22,.52,.76,1) if d==40 else (0,.52,1))],lambda i,k:CREAM if k in (0,2) else RED)
    if d==120:
        src='Left hip knot'
        def q(u,v,j):
            x=65+v*(6+9*j)+(u-.5)*(28+16*v);y=-76-39*sin(v*1.79)-8*j+5*u+3.7*cos(2*tau*u);t=404+v*(189-57*j)+(-11+9*j)*(.5-u)
            z=930-t+32;y-=7+21*ease((558-z)/53);x+=6*ease((515-z)/58)
            return p((x,y,930-z))
        for j in (0,1):f.grid(src+str(j),src,[[q(u,v,j) for u in (0,.5,1)] for v in (0,.52,1)],lambda i,k:RED if k==0 else WEFT)
        waist=next(o for o in f.parts if o.name.startswith('Red waist wrap'))
        tree=BVHTree.FromPolygons([v.co*1000 for v in waist.data.vertices],[tuple(z.vertices) for z in waist.data.polygons])
        coords=[p(v) for v in [(49,-71,355),(70,-89,354),(88,-71,365),(78,-83,385),(56,-84,380)]]
        for i in (0,2):
            hit,no,_,_=tree.find_nearest(coords[i]);coords[i]=hit+Vector((hit.x,hit.y,0)).normalized()*.4
        f.make(src+' twist',src,coords,[(0,1,4),(1,3,4),(1,2,3)],RED,explicit=[{'hips':1}]*5)

# Far cut: closed fitted longitudinal body, sleeve and trouser shells, kept
# separate by the actual garment boundaries. Centre-front cream V opening,
# rear wing-socket holes deliberately omitted from the shell faces.
SHIRT=profile([(143,47,44,0,1,1),(162,88,56,0,2,1.67),(183,112,71,0,1,1.96),(209,109,84,0,-4,2),(237,107,89,0,-6,2.66),(268,100,81,0,-4,2.76),(294,91,77,0,-2,3.1),(322,85,79,0,0,3.24),(339,88,81,0,0,4.33),(354,77,66,0,0,2.18),(388,79,66,0,0,2.44)])
def shirt(t,a,r):
    w,h,_,y,_=SHIRT(t);return p(((w+r)*sin(a),y-(h+r)*cos(a),t+6.6*max(0,cos(a))**4*max(0,(t-300)/43)))
def far_vest(f):
    # Rear right/left oval sockets span the actual close root positions.
    src='Forest waistcoat';ts=(155,183,238,270,342)
    def start(t):return .194+.51*max(0,(266-t)/109)**.94
    def theta(t):return (start(t),.95,1.57,2.36,2.78,2.98,pi)
    for s,side in ((1,'Left'),(-1,'Right')):
        coords=[shirt(t,s*a,8) for t in ts for a in theta(t)]
        faces=[];colors=[]
        for j,t in enumerate(ts[:-1]):
            for i in range(6):
                if 183<=t<238 and i==4:continue
                a=j*7+i;faces.append((a,a+1,a+8,a+7));colors.append(GREEN)
        vest=f.make(src+' '+side,src,coords,faces,GREEN)
        tree=BVHTree.FromPolygons([v.co*1000 for v in vest.data.vertices],[tuple(z.vertices) for z in vest.data.polygons])
        # Flatten brass edging and climbing branch in individual panels.
        def fit(t,a,gap=2):
            q=shirt(t,s*a,10);hit,n,_,_=tree.find_nearest(q);rad=Vector((q.x,q.y,0)).normalized()
            return hit+rad*gap
        es=side+' orchard embroidery'
        f.grid(es+' binding',es,[[shirt(t,s*(start(t)+da),9) for da in (0,.038)] for t in ts],GOLD)
        for angle in (.84,2.57):
            f.grid(es+str(angle),es,[[fit(t,angle+dt) for dt in (-.014,.014)] for t in (175,240,325)],GOLD)
            for k,t in enumerate((220,288)):
                f.make(es+str(angle)+str(k),es,[fit(t,angle),fit(t-11,angle-.12),fit(t-19,angle-.09),fit(t-8,angle-.04)],[(0,1,2,3)],GOLD)
        
    # Cream opening, flaring V on the chest and a narrow bound neckline.
    src='Open linen shirt'
    for s in (-1,1):
        f.grid(src+str(s),src,[[shirt(t,s*a,3) for a in (max(.02,start(t)-.13),start(t)+.015)] for t in (155,230,270,342)],CREAM)
    f.grid('Press toggles','Press toggles',[[p((x,-84,t+h)) for x in (-22,22)] for t,h in [(285,-2),(285,2),(309,-2),(309,2),(333,-2),(333,2)]],BOUND)

def shell(f,src,rows,n,col,theta=0,name=None,cap=False):
    return f.grid(name or src,src,[[p((x+w*sin(a),y-h*cos(a),t)) for a in [theta+j*tau/n for j in range(n)]] for t,w,h,x,y in rows],col,True,cap)
def coiffure(f,d):
    n=10 if d==40 else 6;src='Salt and pepper hair'
    rings=[(.075,15,24),(.22,37,48),(.44,53,61),(1,48,62)] if d==40 else [(.075,15,24),(.44,54,61),(1,48,62)]
    def q(t,w,h,a,delta=0):
        # Front hairline leaves the brow clear; side locks cover the ears
        # above the bun. Crown extends along the distinctive salt-flecked arc.
        z=12+90*t - 53*t**3*max(0,cos(a))**2 + 5*sin(3*a)*t + (2.1 if d==40 else 1.4)*cos(5*a)
        curl=(2.8 if d==40 else 1)*sin(3*a+4*t)
        y=-3+12*t**2-(h+delta+curl)*cos(a);x=(w+delta+curl)*sin(a)
        return p((x,y,z))
    f.grid(src,src,[[q(t,w,h,j*tau/n) for j in range(n)] for t,w,h in rings],lambda i,j:HAIR if j%3 else col('4f3026'),True,True)
    # Fine, directional silver rather than broad checkerboard panels.
    if d==40:
        for s in (-1,1):
            for k in (0,1):
                f.grid(src+' streak '+str(s)+str(k),src,[[q(t,w,h,s*(.87+.28*k+1.12*(t-.22))+k2,.8) for k2 in (-.035,.035)] for t,w,h in rings[1:]],col('8c7866'))
    src='Tied bun';rows=[(83,14,14,0,73),(96,30,22,0,78),(114,34,21,0,77),(131,12,11,0,71)] if d==40 else [(83,13,13,0,73),(104,34,23,0,75),(131,12,11,0,71)]
    shell(f,src,rows,6 if d==40 else 5,lambda i,j:HAIR if j%2 else col('4f3026'),cap=True)

def far_body(f):
    # Collar encloses the neck, but the copper chest remains visible rather
    # than a featureless red or green block across the V.
    shell(f,'Orchard worker torso',[(130,32,31,0,0),(225,76,77,0,-8),(337,73,65,0,-4)],5,SKIN)
    shell(f,'Neck and face',[(38,25,30,0,1),(71,44,50,0,1),(93,40,52,0,-5),(123,29,39,0,-18),(148,24,28,0,1)],6,SKIN,cap=True)
    f.make('Neck and face nose','Neck and face',[p(v) for v in [(0,-54,85),(-6,-51,98),(6,-51,98),(0,-69,96),(0,-55,103)]],[(0,1,3),(0,3,2),(1,4,3),(2,3,4)],SKIN)
    shell(f,'Peppered chin',[(99,33,23,0,-30),(122,38,27,0,-30),(144,14,16,0,-41)],5,lambda i,j:GRAY if j==3 else HAIR)
    for s,side in ((1,'Left'),(-1,'Right')):
        f.make('Eyes and pollen dots'+side,'Eyes and pollen dots',[p((s*x,y,t)) for x,y,t in [(8,-53,73),(28,-44,73),(27,-45,79),(8,-54,79)]],[(0,1,2,3)],DARK)
        f.make('Smile'+side,'Smile',[p((s*x,y,t)) for x,y,t in [(0,-63,105),(17,-58,101),(18,-57,104),(0,-63,108)]],[(0,1,2,3)],IVORY)
        for k in (0,1):
            pts=[(s*(29+9*k),-28,46+k*4),(s*(61+7*k),47,19+k*21),(s*(83+10*k),96+8*k,29+27*k+s*4)]
            f.grid('Four antennae'+side+str(k),'Four antennae',[[p((x,y,t+h)) for h in (-1.9,1.9)] for x,y,t in pts],GOLD)
        shell(f,side+' loose sleeve',[(181,18,24,s*102,1),(240,36,43,s*115,4),(328,35,44,s*140,0)],6,CREAM,theta=pi/6)
        shell(f,side+' turned cuff',[(305,39,47,s*141,0),(347,31,36,s*143,-2)],6,lambda i,j:CREAM if i==0 else IVORY,theta=pi/6)
        shell(f,side+' forearm',[(322,28,30,s*140,2),(376,30,32,s*141,-4),(458,16,19,s*159,-20)],5,SKIN)
        shell(f,side+' hand',[(464,17,18,s*159,-25),(495,17,15,s*160,-26),(547,8,7,s*151,-28)],4,SKIN)
        # Preserve baggy breeches in five caliper circles; replicate approved
        # inward motion ease and compressed front/back drape.
        rows=[(399,33,45,39,1),(610,55,77,59,0),(709,65,84,63,9),(760,32,37,65,5)]
        coords=[];n=6
        for t,w,h,x,y in rows:
            ring=[]
            for j in range(n):
                a=(j+.5)*tau/n;X=s*max(4,x+1.16*w*sin(a));Y=y-1.10*h*cos(a);z=930-t;E=ease((545-z)/76)*ease((z-175)/89);X+=(s*66-X)*.26*E;Y*=1-.24*E;ring.append(p((X,Y,t)))
            coords.append(ring)
        f.grid(side+' gathered breeches',side+' gathered breeches',coords,lambda i,j:BROWN if j%3 else HIDE,True)
        shell(f,side+' calf bindings',[(746,35,43,s*65,5),(812,24,28,s*61,4)],5,lambda i,j:BROWN if i==0 else HIDE)
        shell(f,side+' leg and foot',[(797,25,28,s*61,4),(878,22,39,s*62,-16)],5,SKIN)
        src=side+' orchard shoe'
        rs=[(-116,9,879,914),(-91,28,873,925),(-49,31,854,925),(43,19,879,924)]
        coords=[];n=5
        for y,w,t,b in rs:
            ys=(t+b)/2;coords.append([p((s*(62+w*sin(a)-y*.161),y+w*sin(a)*.158,ys-(b-t)*.5*cos(a))) for a in [j*tau/n for j in range(n)]])
        f.grid(src,src,coords,lambda i,j:LEATHER if j in (0,1,4) else DARK,True,True)
        # Preserve independently attached two-root stems, never bridge the
        # transparent wing surfaces into a common rear plate.
        src=side+' wing roots'
        for key in ('fore_root','hind_root'):
            root=1000*(f.rig.matrix_world@f.rig.data.bones[key+('.L' if s>0 else '.R')].head_local)
            x=Vector((s*9,0,0));z=Vector((0,0,9));y=Vector((0,-32,0))
            f.make(src+key,src,[root,root+x+y+z,root+x+y-z,root-x+y-z,root-x+y+z],[(0,1,2),(0,2,3),(0,3,4)],BOUND,explicit=[{'chest':1}]*5)

def build_parts(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    f=Millimetres(rig,old);wings=[film(f,o,d) for o in old if o.name.endswith(' wing')]
    apron(f,d);sash(f,d);tails(f,d);coiffure(f,d)
    if d==120:far_body(f);far_vest(f)
    for o in old:
        if d!=40 or o.name not in MID:bpy.data.objects.remove(o,do_unlink=True);continue
        if o.name not in ('Forest waistcoat','Open linen shirt','Orchard worker torso','Seat'):
            components(o,limit=.008 if o.name in ('Eyes and pollen dots','Smile') or 'embroidery' in o.name else .013)
        decimate(o,MID[o.name]);f.parts.append(o)
    for o in f.parts:
        if 'shoe' in o.name:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if d==120:q.z-=.020*ease((.069-q.z)/.043)
                if q.z<.00005:q.z=.00005
                v.co=inv@q
            o.data.update()
        if o not in wings:
            uv=o.data.uv_layers.active
            for poly in o.data.polygons:
                if o not in old or len({tuple(uv.data[i].uv) for i in poly.loop_indices})<3:
                    normal=o.matrix_world.to_3x3()@poly.normal;axes=[j for j in range(3) if j!=max(range(3),key=lambda j:abs(normal[j]))]
                    for i in poly.loop_indices:
                        q=o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co;uv.data[i].uv=tuple((q[j]+(.16 if j==2 else 1.1))/2.2 for j in axes)
            o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for q in o.data.polygons:q.material_index=0
        for layer in o.data.uv_layers:
            for u in layer.data:u.uv=tuple(min(1.,max(0.,q)) for q in u.uv)
        o.data.calc_loop_triangles();print('PART',d,o.name,len(o.data.loop_triangles))
    n=sum(len(o.data.loop_triangles) for o in f.parts);print('TOTAL',d,n,flush=True)
    assert n<=(5000 if d==40 else 900),n
    return rig,f.parts,wings

def export(d):
    rig,parts,wings=build_parts(d);scene=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT');solid=[o for o in parts if o not in wings]
    for o in solid:o.select_set(True)
    bpy.context.view_layer.objects.active=solid[0];bpy.ops.object.join();merged=bpy.context.object;merged.name=f'332 distance {d}m';assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in (merged,rig,*wings):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig;dest=ROOT/'lod'/f'{d}m'/'332.glb'
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,dest)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):export(d)
