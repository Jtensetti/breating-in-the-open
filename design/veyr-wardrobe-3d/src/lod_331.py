"""331 The Pollen Festival: fitted, skinned authored distance meshes.

Preserve each amber membrane, the lifted marigold's asymmetric pattern, cream
sleeve gathers, madder stripe, left/right hip bows and blooming dark curls.
The close export is immutable. New cloth vertices use the original weighting
formula from Glade.fit/weights, not a generic weighted skirt shell.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,tau,pi,exp,atan2
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon,membrane
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from copy_lod_clips import copy_clips
from m331 import profile
NEAR=ROOT/'rigged/331.glb';EXPECTED='23a65e5eb4715ac2bc4902053661e855e415c6200fe7d84dae142474a9cfd052'
U=1.823; RIG_U=1.897
def p(x,y,z):return Vector((x*U,y*U,(923-z)*U))
RED=(.188,.017,.027); WINE=(.082,.010,.017); SKIN=(.485,.153,.06); GOLD=(.847,.423,.074)
BRONZE=(.527,.216,.044); CREAM=(.982,.784,.539); LACE=(1.,.880,.644); PALE=(.855,.584,.342)
STRIPE=(.468,.058,.032); SAFFRON=(.680,.250,.019); AMBER=(.855,.356,.025); SUN=(1.,.565,.125)
HAIR=(.047,.015,.011); CURL=(.102,.023,.010); SHINE=(.258,.068,.026); ROSE=(.768,.279,.238); BLOOM=(1.,.68,.521)
LEAF=(.12,.122,.024); SOLE=(.089,.025,.014); LIP=(.266,.032,.019); PUPIL=(.013,.006,.006)
SKIRTS={'Saffron underskirt','Gathered marigold skirt','Striped apron','Striped back drape','Burgundy gathering bows'}
MID={'Antennae':90,'Apple blossoms':145,'Brass eyelets and laces':100,'Burgundy bodice':410,'Cascading curls':315,'Eyes and pollen dots':205,
 'Face and earrings':345,'Gathered curls':355,'Gold and rose embroidery':190,'Neck and shoulders':110,'Side buckles':35,'Smile':45,'Wing sockets':75}
FAR={'Face and earrings':40,'Neck and shoulders':24,'Burgundy bodice':52,'Gold and rose embroidery':0,'Wing sockets':0,'Side buckles':0}
for s in ('Left','Right'):
 for name,mi,fa in [('arm',176,40),('embroidered slipper',148,0),('leg',150,42),('muslin sleeve',230,40),('shoulder',85,10)]:
    MID[s+' '+name]=mi;FAR[s+' '+name]=fa

class FestivalFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source in SKIRTS:
            explicit=[]
            for q in coords:
                x,y,z=Vector(q)/RIG_U
                f=ease((529-z)/106);u=ease((59-y)/110)
                explicit.append({'hips':1-f,'front':u*f,'rear':(1-u)*f})
        if source=='Wing sockets':explicit=[{'chest':1.} for q in coords]
        return super().make(name,source,coords,faces,col,closed,explicit)

DIM=profile([(0,62,55,0),(.09,76,65,1),(.2,97,81,4),(.36,111,93,6),
    (.57,119,99,6),(.78,125,108,7),(1,132,108,8)])
def fold(a,t,level=0,d=0):
    """Own atlas pattern: same unequal tie heights and independent fold fans as m331."""
    x,y,h,*_=DIM(t)
    def delta(q):return atan2(sin(q),cos(q))
    P=delta(a-.97);Q=delta(a+1.21)
    left=exp(-abs(P/.915)**1.7);right=exp(-abs(Q/.74)**1.74)
    front=max(0,cos(a));back=max(0,-cos(a));lift=1.03*left+.47*right
    z=337+(383-146*left-24*right)*t-14*front*t+15*front*right*t
    if level==1:z-=(49+31*back+6*sin(3*a-1.5))*t
    if level==2:
        z=340+(241-126*left-79*right)*t
        z+=6*sin(3*a+5*t)*t+7*sin(4*t+12*a)*sin(pi*t)
    z+=7.8*sin(10*a+1.2*level)*t**2+3.16*sin(17*a+2*t)*t+5.1*sin(6*a+t*3)*t
    fan=sin(14*a+.012*z+1.25*level)+.47*sin(23*a+3*t)+.32*sin(8*a+4*t)
    gathers=sin(10*atan2((t-.64)*2.8,P)+1.2*t)+sin(8*atan2((t-.65)*2.5,Q)-t)
    r=(2.7+4.8*t)*fan+4.5*gathers*lift*sin(pi*t)
    if level==1:r+=11+4.5*sin(6*pi*t+3.1*lift)
    if level==2:
        r=24+3.1*fan+4.8*sin(6.7*pi*t+3*lift-1.6*sin(a))+3*gathers*lift
        r+=5.92*cos(5.5*pi*t+2.1*sin(a)+7.1*lift)*sin(pi*t)
    r=d+r*min(1,t*3.1)
    return (x+r)*sin(a),h-(y+r)*cos(a),z

def skirts(f,d):
    for level,name in ((0,'Saffron underskirt'),(1,'Gathered marigold skirt')):
        # In the far skirt, explicitly sample both gathers, front/back and the
        # nearby hem minima rather than uniformly using only six strips.
        if d==40:
            angles=[j*tau/24 for j in range(24)];ts=(0,.15,.37,.65,.97,1)
            angles[10]=2.49;angles[17]=4.435
        else:
            angles=[j*tau/14 for j in range(14)];ts=(0,.42,1)
            angles[6]=2.49;angles[10]=4.435
        def point(a,t):
            # A few millimetres of skirt-lining ease compensate for the chord
            # cut in the far circumference while retaining both unequal lifts.
            r=(1.5 if d==40 else 6.5)*sin(pi*t)
            if d==120:r+=2.2*t
            x,y,z=fold(a,t,level,r)
            if level==1:z+=4.2*exp(-((a-2.49)/.20)**2)*t*t
            return p(x,y,z)
        f.grid(name,name,[[point(a,t) for a in angles] for t in ts],
               lambda i,j:SUN if d==40 and i==len(ts)-2 else AMBER if level else SAFFRON,True,False)
    for rear,name in ((0,'Striped apron'),(1,'Striped back drape')):
        def panel(u,v):
            half=(1.19-.34*v+.04*sin(pi*v)) if not rear else (1.21-.11*v)
            a=(2*u-1)*half+rear*pi+.11*sin(pi*v)*sin(2.4*pi*v+.6*rear)
            x,y,z=fold(a,v,2,2.33*sin(8*pi*u+v)+(5.0*sin(pi*v)+2.5*v if d==120 else 0))
            # Approved close motion copy increased the panel width and depth.
            return p(x*1.025,y*1.04,z)
        if d==40:
            us=[0]
            for i in range(8):us.extend([(i+.25)/8,(i+.57)/8,(i+1)/8])
            ts=(0,.25,.51,.78,1)
        else:
            # At 120m use five readable madder bands instead of the dense
            # fabric micro-repeat; preserve contrast in typical pixel footprint.
            us=[0,.14,.23,.39,.48,.64,.73,.89,1]
            ts=(0,.5,1)
        f.grid(name,name,[[panel(u,v) for u in us] for v in ts],
               lambda i,j:STRIPE if (j%3==1 if d==40 else j%2==1) else CREAM)
    name='Burgundy gathering bows'
    for s in (-1,1):
        x=s*(115 if s>0 else 123);y=-70 if s>0 else -61;z=481 if s>0 else 527
        for j in (-1,1):
            pts=[p(x,y,z),p(x+18*j,y-6,z+8),p(x+23*j,y-8,z+23),p(x+16*j,y-6,z+24),p(x,y-4,z+1)]
            ribbon(f,name+' loop'+str(s)+str(j),name,pts if d==40 else [pts[0],pts[2],pts[4]],4.2*U,RED)
            pts=[p(x,y,z),p(x+6*j,y-6,z+16),p(x+9*j,y-9,z+38),p(x+13*j,y-10,z+72+j*8)]
            ribbon(f,name+' tail'+str(s)+str(j),name,pts if d==40 else [pts[0],pts[-1]],5.2*U,RED)

def sleeves(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' muslin sleeve'
    dims=profile([(169,15,27,s*83,0,1.3),(184,30,39,s*84,-1,1.76),
          (206,35,42,s*92,-1,2.1),(225,36,41,s*94,-2,2.45),(243,43,48,s*100,-2,2.8),
          (257,45,51,s*103,-1,3.8),(271,40,47,s*105,-1,3.2),(282,29,35,s*106,-1,2.5),
          (288,27,32,s*107,-1,.87),(298,32,38,s*110,-2,2.71),(312,39,39,s*113,-3,4)])
    def point(a,t):
        w,h,x,y,m=dims(t)
        r=(2.0 if d==40 else 4.5)+m*(.52*cos(12*a+.006*t)+.18*sin(10*a-.009*t))
        return p(x+(w+r)*sin(a),y-(h+r)*cos(a),t+5*cos(3*a+.031*t)-min(1,max(0,(t-240)/50))*8*s*sin(a))
    N=12 if d==40 else 6
    ts=(169,187,226,257,282,288,309,312) if d==40 else (169,257,288,312)
    rows=[[point(j*tau/N,t) for j in range(N)] for t in ts]
    f.grid(n,n,rows,lambda i,j:LACE if i>=len(ts)-3 else PALE,True,False)

def far_bodice(f):
    n='Burgundy bodice'
    dims=profile([(235,85,78,0,-18),(248,84,78,0,-16),(261,82,72,0,-10),
          (276,74,65,0,-6),(299,65,58,0,-1),(318,62,54,0,0),(332,68,60,0,-2),(351,77,71,0,-4),(364,83,78,0,-6)])
    def edge(a):return 16*exp(-sin(a)**2*15)*cos(a)-19*sin(a)**4-39*max(0,-cos(a))
    def point(a,t):
        w,h,x,y,m=dims(t);r=4.5
        zz=t-max(0,t-321)*.61*sin(a)**2+11*max(0,cos(a))**4*max(0,(t-335)/29)+edge(a)*max(0,(278-t)/43)
        return p((w+r)*sin(a),y-(h+r)*cos(a),zz)
    N=8
    f.grid(n,n,[[point(j*tau/N,t) for j in range(N)] for t in (235,261,305,364)],RED,True,False)
    n='Neck and shoulders'
    # Tuck the skin under the opaque stay: reconstruct only exposed neck and
    # upper chest, following the original scoop at front and raised back edge.
    dims2=profile([(106,24,24,0,5),(125,26,26,0,3),(140,25,25,0,1),(156,31,34,0,0),
         (163,56,41),(172,84,48),(185,88,52),(198,88,59,0,-6),(211,85,69,0,-10),
         (226,83,77,0,-13),(242,81,78,0,-16),(256,78,72,0,-13),(268,73,62,0,-5),(291,62,54),(338,54,49)])
    def skin(a,t):
        if t==999:t=235+edge(a)+10
        x,y,_,cy,_=dims2(t)
        return p((x-2)*sin(a),cy-(y-2)*cos(a),t)
    f.grid(n,n,[[skin(j*tau/6,t) for j in range(6)] for t in (106,156,185,999)],SKIN,True,False)

def far_shoes(f,s):
    n=('Left' if s>0 else 'Right')+' embroidered slipper'
    # Continuous low heel and round toe closed shell, not a hull of loose
    # embroidery and the foot. Each sole follows the source's floor level.
    rows=[(-116,7,903,923),(-84,33,893,923),(-18,25,881,923),(49,16,876,923)]
    def pt(y,w,top,bt,j):
        a=tau*j/4+pi/4
        x=w*sin(a)*1.17
        z=bt if j in (1,2) else top
        return p(s*(51+x-.172*y),.88*y+.172*x,z)
    f.grid(n,n,[[pt(*row,j) for j in range(4)] for row in rows],lambda i,j:SOLE if j in (1,2) else RED,True,True)

def far_hair(f):
    n='Gathered curls'
    # Face opening with scalloped broad crown and swept back curls.
    rows=[(17,9,15,20),(35,58,66,8),(76,67,61,26),(105,62,54,38)]
    # Close the crown; a front-skirt volume must not reveal a bald scalp.
    f.grid(n+' crown',n,[[p((w+4*sin(3*a))*sin(a),y-(h+3*cos(4*a))*cos(a),z+5*sin(3*a)) for a in [tau*j/6 for j in range(6)]] for z,w,h,y in rows],
           lambda i,j:CURL if j%2==0 else HAIR,True,True)
    n='Cascading curls'
    # Sculpted curved back-shell of broad ringlet ridges, face open, with two
    # independent trailing side curls and rear volume down to both shoulders.
    arc=[1.06+(tau-2.12)*j/5 for j in range(6)]
    rows=[(74,67,57,27),(113,86,61,26),(158,73,44,5),(201,47,24,1)]
    f.grid(n+' woven curls',n,[[p((w+5*cos(4*a))*sin(a),y-(h+4*cos(4*a))*cos(a),z+8*sin(3*a)) for a in arc] for z,w,h,y in rows],
           lambda i,j:HAIR if j%2 else CURL)
    for s in (-1,1):
        pts=[p(s*45,-23,76),p(s*63,-29,115),p(s*54,-38,149),p(s*47,-48,177)]
        ribbon(f,n+' front ringlet'+str(s),n,pts,[18,22,18,3],CURL)
    n='Apple blossoms'
    for s in (-1,1):
        for x,y,z,r in [(49,-27,52,16),(58,39,68,15)]:
            # Low broad petal discs with central pollen-coloured diamond.
            point=p(s*x,y-6,z)
            corners=[p(s*(x+r*cos(j*tau/5)),y-6,z+r*sin(j*tau/5)) for j in range(5)]
            f.make(n+str(s)+str(y),n,[point]+corners,[(0,j+1,(j+1)%5+1) for j in range(5)],
                   lambda j:BLOOM if j%2 else ROSE)
    n='Antennae'
    for s in (-1,1):
        pts=[p(s*x,y,z) for x,y,z in [(36,-30,49),(64,-38,17),(90,-44,18)]]
        ribbon(f,n+str(s),n,pts,3.8,BRONZE)

def laces(f,d):
    n='Brass eyelets and laces'
    # Golden X path over burgundy front; broad contrast, not tiny rings.
    for z in ((245,271,297,323,344) if d==40 else (245,276,307,337)):
        for s in (-1,1):
            pts=[p(s*18,-105+max(0,z-263)*.45,z),p(-s*18,-103+max(0,z-263)*.45,z+23)]
            ribbon(f,n+str(z)+str(s),n,pts,2.8,GOLD)

def far_details(f):
    n='Gold and rose embroidery'
    ribbon(f,n+' stem',n,[p(0,81,237),p(0,68,295),p(0,62,340)],2.3,GOLD)
    n='Wing sockets'
    for s,side in ((1,'L'),(-1,'R')):
        # An aperture ring and two intentional hinge links end at measured
        # named joint roots. Links are chest weights, never wing-tip weights.
        ang=[j*tau/4 for j in range(4)]
        f.grid(n+side,n,[[p(s*(38+r*13*sin(a)),55,195+r*16*cos(a)) for a in ang] for r in (.64,1)],BRONZE,True,False)
        for k in ('fore','hind'):
            root=f.rig.matrix_world@f.rig.data.bones[k+'_root.'+side].head_local*1000
            c=p(s*38,55,195)
            f.make(n+k+side,n,[c+Vector((-4,0,-4)),c+Vector((4,0,-4)),root+Vector((4,0,0)),root+Vector((-4,0,0))],[(0,1,2,3)],BRONZE)
    n='Eyes and pollen dots'
    for s in (-1,1):
        def patch(k,pts,c):f.make(n+k+str(s),n,[p(s*x,y,z) for x,y,z in pts],[(0,1,2,3)],c)
        patch(' lens',[(7,-50,81),(18,-57,75),(29,-46,80),(18,-57,84)],LACE)
        patch(' iris',[(13,-55,80),(18,-58,76),(22,-54,79),(18,-57,84)],PUPIL)
        patch(' brow',[(7,-50,72),(18,-55,68),(28,-46,71),(18,-55,72)],CURL)
    n='Smile'
    f.make(n,n,[p(-14,-49,107),p(0,-56,108),p(14,-49,107),p(0,-55,110)],[(0,1,2,3)],LIP)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=FestivalFit(rig,old);skirts(fit,d);laces(fit,d)
    skip=set(SKIRTS)|{'Brass eyelets and laces'}
    for s,side in ((1,'Left'),(-1,'Right')):sleeves(fit,s,d);skip.add(side+' muslin sleeve')
    if d==120:
        far_hair(fit);far_bodice(fit);far_details(fit)
        skip|={'Burgundy bodice','Neck and shoulders','Gathered curls','Cascading curls','Apple blossoms','Antennae','Brass eyelets and laces','Wing sockets','Eyes and pollen dots','Smile'}
        for s,side in ((1,'Left'),(-1,'Right')):far_shoes(fit,s);skip.add(side+' embroidered slipper')
    if d==40:
        for s,side in ((1,'L'),(-1,'R')):
            n='Wing sockets'
            for k in ('fore','hind'):
                root=fit.rig.matrix_world@fit.rig.data.bones[k+'_root.'+side].head_local*1000
                c=p(s*38,55,195)
                fit.make(n+k+side,n,[c+Vector((-3,0,-3)),c+Vector((3,0,-3)),root+Vector((3,0,0)),root+Vector((-3,0,0))],[(0,1,2,3)],BRONZE)
    parts=fit.parts;wings=[];caps=MID if d==40 else FAR
    for o in old:
        name=o.name
        if name.endswith('wing'):
            membrane(o,d);wings.append(o);continue
        if name in skip or not caps.get(name):
            bpy.data.objects.remove(o,do_unlink=True);continue
        if d==40:components(o,limit=.008 if name in ('Eyes and pollen dots','Apple blossoms','Gold and rose embroidery','Brass eyelets and laces','Wing sockets') else .022)
        else:
            if name.endswith('arm'):components(o,limit=.03)
            elif name.endswith('shoulder'):components(o,limit=.012)
            else:components(o,largest_only=True)
        reduce(o,caps[name]);normalize(o);o.data.validate();o.data.calc_loop_triangles()
        if 'slipper' in name:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if q.z<0:q.z=0;v.co=inv@q
            o.data.update()
        o['source_section']=name
        print('PART',d,name,len(o.data.loop_triangles),flush=True);parts.append(o)
    if d==120:
        head=next(o for o in parts if o['source_section']=='Face and earrings')
        tree=BVHTree.FromPolygons([head.matrix_world@v.co for v in head.data.vertices],[tuple(t.vertices) for t in head.data.loop_triangles],all_triangles=True)
        for o in parts:
            if o['source_section'] not in ('Eyes and pollen dots','Smile'):continue
            for v in o.data.vertices:
                pnt=o.matrix_world@v.co;hit,norm,idx,dist=tree.ray_cast(Vector((pnt.x,-1,pnt.z)),Vector((0,1,0)))
                if hit:v.co.y=(o.matrix_world.inverted()@hit).y-(.0036 if 'iris' in o.name else .0021)
            o.data.update()
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        name=o['source_section']
        # Reproject triangles, not quad normals; all triangle UVs are nonzero.
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,name
        tagpart(o,labels,name);o.select_set(True)
    total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'331 distance {d}m opaque'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,*wings]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'331.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
