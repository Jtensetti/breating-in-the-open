"""The Jam Maker: independently fitted distance models for the squat action.

The striped panels follow their approved warp-cut pattern, the olive skirt is
shortened as in the accepted rig, and the skewed spiral uses its ring-order
weights. Refit the far kerchief, blouse, laces and side gathers in plate units.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_221 import Fitting,UNIT as SOURCE_U
from lod_111 import decimate
from lod_112 import components,hull
from finish_fox import ease,chain
from copy_lod_clips import copy_clips
from m231 import profile
NEAR=ROOT/'rigged/231.glb'
EXPECTED='697f12cb6c4e8a475df6b102328d12ea0f9dd7f4105003e0bb7bdbe151cd9b85'
U=1.278
RED=(.242,.015,.021);WINE=(.13,.012,.017);MADDER=(.347,.03,.032)
GOLD=(.651,.27,.032);CORD=(.68,.319,.056);OCHRE=(.723,.287,.016);KER=(.738,.262,.004)
OLIVE=(.087,.08,.016);MOSS=(.136,.12,.021);CREAM=(1,.871,.672);SILK=(1,.745,.361)
GREEN=(.392,.413,.06);DARK=(.242,.27,.033);FERN=(.188,.279,.041);LIME=(.651,.571,.082);JAW=(.863,.591,.254)
AMBER=(1,.479,.007);PUPIL=(.07,.023,.012);LEATHER=(.191,.056,.021);OAK=(.065,.025,.012)
MID={'Claret bodice':340,'Claret underskirt':150,'Crown spines':90,'Facial scales':110,'Head and throat':340,
     'Knotted kerchief':300,'Laced placket':215,'Muslin neckline':100,'Olive skirt':270,'Smile and eyes':510,
     'Striped back panel':176,'Striped front apron':176,'Tail opening':74}
FAR={'Head and throat':50,'Left ankle':20,'Right ankle':20,'Left forearm and digits':24,'Right forearm and digits':24,
     'Left shoe':26,'Right shoe':26,'Claret underskirt':40,'Olive skirt':48,'Left puff sleeve':32,'Right puff sleeve':32,
     'Tail opening':14}
for side in ('Left','Right'):
    MID.update({side+' ankle':100,side+' forearm and digits':175,side+' puff sleeve':230,side+' shoe':170,
                side+' shoulder':65,side+' side gather':240})

class Millimetres(Fitting):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        return super().make(name,source,[Vector(p)/1000/SOURCE_U for p in coords],faces,col,closed,explicit)

def p(v):return Vector((v[0]*U,v[1]*U,(923-v[2])*U))

def tail(f,d):
    ps=[Vector(v) for v in [(-90,94,554),(-96,119,567),(-99,136,587),(-97,150,609),(-98,163,632)]];rs=[20,19,17,15.8,15.5]
    for i in range(81):
        a=-2.43+.116*i;r=54*math.exp(-i*.023)
        ps.append(Vector((-136-.83*r*math.cos(a),215+.78*r*math.cos(a),609-r*math.sin(a))))
        rs.append(15.1*math.exp(-i*.018))
    ps=[p(v) for v in ps];rs=[r*U for r in rs]
    steps=[0,2,4,8,14,21,28,36,45,56,len(ps)-1]
    inds=[0,1,2,3,4,6,9,12,16,20,24,28,32,36,40,44,48,52,56,60,64,68,72,76,80,85] if d==40 else [0,2,4,9,15,21,28,35,42,49,56,63,70,78,85]
    n=6 if d==40 else 4
    axes=[]
    for i,q in enumerate(ps):
        axes.append(((ps[min(i+1,len(ps)-1)]-q).normalized()+(q-ps[max(i-1,0)]).normalized()).normalized())
    u=axes[0].cross(Vector((0,0,1))).normalized();bases=[u]
    for i in range(1,len(ps)):u=axes[i-1].rotation_difference(axes[i])@u;bases.append(u)
    rows=[];weights=[]
    for i in inds:
        u=bases[i];v=axes[i].cross(u);r=rs[i]*(1.02 if d==40 else 1.04)
        rows.append([ps[i]+r*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)])
        k=next(k for k,end in enumerate(steps[1:]) if i<=end);w=chain(['tail_'+str(j) for j in range(10)],k+(i-steps[k])/(steps[k+1]-steps[k])-.5);weights.extend([w]*n)
    f.grid('Prehensile tail','Prehensile tail',rows,lambda i,j:LIME if j==2 else GREEN,True,True,explicit=weights)

def panels(f):
    # 7 warp strips at far distance, with the original rear cut shifted away from the tail port.
    rows=[(645,89,85,0),(562,124,151,2),(444,144,191,4),(318,154,199,6),(259,157,202,8)]
    for rear,name in ((False,'Striped front apron'),(True,'Striped back panel')):
        def point(a,z,w,h,j):
            x=w*a;y=h*(1-.226*a*a)+2*math.cos(3*(a+1)*5.5+.4*j);z+=12*a*a*j/8
            if rear:
                x,y=x*.82+12,y+15
                x+=42*ease((y-78)/50)*ease((560-z)/101)*ease((-x-15)/88)
            else:y=-y
            # Slight ease towards the centre of the back panel where its outer
            # margin clears the root of the tail after the original refit.
            if rear:x+=5*ease((-x+38)/100)*ease((560-z)/140)
            return (x,y,z)
        f.grid(name,name,[[point(2*i/7-1,z,w,h,j) for i in range(8)] for z,w,h,j in rows],lambda i,j:OCHRE if j%2==0 else OLIVE)

def cap(f):
    name='Knotted kerchief'
    hood=profile([(43,6,7,0,12,0),(48,42,55,0,12,.02),(59,72,81,0,12,.48),(73,88,96,0,12,.78),
         (98,101,109,0,12,1.08),(126,112,118,0,10,1.25),(151,116,112,0,12,1.45),(174,109,102,0,11,1.69),
         (188,98,90,0,10,1.92),(198,81,77,0,7,2.38),(203,65,68,0,7,3.10)])
    def scarf(u,z,d=0):
        w,h,_,y,a=hood(z);t=(z-43)/160;q=a+2*u*(math.pi-a)
        r=d+min(1,t*3)*(2.6*math.cos(9*q+5*t)+1.4*math.sin(13*q-9*t)+3.6*math.sin(4*q-7*t))
        return p(((w+r)*math.sin(q),y-(h+r)*math.cos(q),z+1.5*math.sin(6*q)*t+4*math.sin(3*q)*t*t))
    us=[0,.08,.28,.5,.72,.92,1]
    f.grid(name,name,[[scarf(u,z,1.5) for u in us] for z in (44,79,131,185,202)],lambda i,j:OCHRE if j in (0,5) else KER)
    for s,side in ((1,'L'),(-1,'R')):
        def ribbon(u,v):return p((s*(6+42*v+(u-.5)*(7+27*math.sin(math.pi*v)**.84)),84+32*v+11*math.sin(math.pi*v)+10*math.cos(math.pi*u),199+90*v+7*math.sin(4*v)))
        f.grid(name+' knot end '+side,name,[[ribbon(u,v) for u in (0,.5,1)] for v in (0,.55,1)],lambda i,j:KER if j==0 else OCHRE)
    q=p((0,84,198));f.loft(name+' knot',name,[(q.z-13,12,10,0,q.y),(q.z+14,11,10,0,q.y)],4,OCHRE)

def eyes(f):
    def tr(x,y,z):return p((.856*x,.81*y-14,230-.867*(z-647)))
    for s,side in ((1,'L'),(-1,'R')):
        q=Vector((s*64,-94,750));yaw=Matrix.Rotation(s*.56,3,'Z')
        def t(x,y,z):return tr(*(q+yaw@Vector((s*x,y,z))))
        n=5;v=[t(0,8,0)]+[t(math.cos(j*math.tau/n)*29,-12,math.sin(j*math.tau/n)*27) for j in range(n)]
        v += [t(-4+math.cos(j*math.tau/n)*13,-26,math.sin(j*math.tau/n)*15) for j in range(n)]+[t(-4,-31,0)]
        faces=[(0,1+(j+1)%n,1+j) for j in range(n)]
        faces.extend((1+j,1+(j+1)%n,1+n+(j+1)%n,1+n+j) for j in range(n));faces.extend((1+n+j,1+n+(j+1)%n,1+2*n) for j in range(n))
        f.make('Smile and eyes '+side,'Smile and eyes',v,faces,lambda i:FERN if i<n else AMBER if i<2*n else PUPIL,True)
    smile=[(-90,-97,708),(-54,-137,702),(0,-151,702),(54,-137,702),(90,-97,708)]
    f.make('Smile and eyes lip','Smile and eyes',[tr(x,y,z+h) for x,y,z in smile for h in (-1.6,1.6)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(4)],PUPIL)

def bodice(f):
    # The close head and throat has two shells. Keep a separate continuous
    # throat at the far tier instead of dropping the smaller neck island.
    f.loft('Head and throat neck','Head and throat',[(757,103,87,0,-12),(840,77,62,0,-6),(924,65,68,0,0)],5,GREEN)
    name='Claret bodice'
    def pt(t,a,w,h,x,y):return p((x+w*math.sin(a),y-h*math.cos(a),t-max(0,(342-t)/38)*(58*math.sin(a)**4+52*max(0,-math.cos(a))**2-19)+max(0,(t-405)/44)*(31*max(0,math.cos(a))**9-14*math.sin(a)**2-13*math.exp(-math.sin(a)**2*30))))
    n=8
    f.grid(name,name,[[pt(t,j*math.tau/n,w,h,0,y) for j in range(n)] for t,w,h,y in [(304,96,87,-13),(344,96,84,-11),(389,82,74,0),(449,115,98,2)]],lambda i,j:RED,True,True)
    # Cream neckline, two claret shoulder straps and contrast lacing.
    f.grid('Muslin neckline','Muslin neckline',[[p((x,-101+37*(x/90)**2,z+9*(x/90)**2)) for x in (-83,-42,0,42,83)] for z in (288,304)],CREAM)
    for s,side in ((1,'Left'),(-1,'Right')):
        f.grid(side+' shoulder',side+' shoulder',[[p((s*(x+w),y,z)) for w in (-10,10)] for x,y,z in [(72,-75,313),(78,-20,244),(73,39,257),(65,58,297)]],RED)
    for t in (319,349,379):
        for s in (-1,1):
            f.make('Laced placket '+str(t)+str(s),'Laced placket',[p((x,y,z)) for x,y,z in [(s*22,-102,t),(s*26,-102,t),(s*-22,-88,t+30),(s*-26,-88,t+30)]],[(0,1,2,3)],CORD)
    for x,y,z,r in [(0,-16,48,9),(0,-54,58,7.8),(0,-78,79,6),(-25,-13,50,6.4),(25,-13,50,6.4)]:
        f.make('Crown spines '+str(x)+str(y),'Crown spines',[p((x-r,y,z+6)),p((x+r,y,z+6)),p((x,y+r,z+8)),p((x,y,z-15))],[(0,1,2),(0,3,1),(1,3,2),(2,3,0)],GOLD,True)

def gathers(f):
    # Individual radial gathers drop from the brass button. Keep the rear edge
    # short enough that the tail can rotate into the opening during the squat.
    for s,side in ((1,'Left'),(-1,'Right')):
        name=side+' side gather'
        rows=[[(s*x,y,z) for x,y,z in row] for row in [[(85,-109,606),(138,-94,581),(174,-5,467),(142,92,574),(91,117,612)],[(105,-125,434),(176,-88,393),(208,1,366),(173,91,399),(100,133,425)],[(122,-125,329),(173,-93,312),(198,10,295),(176,95,307),(112,137,327)]]]
        if s<0:rows[0][-2]=(-131,85,585);rows[1][-2]=(-153,75,415)
        f.grid(name,name,rows,lambda i,j:MOSS if j%2==0 else OLIVE)
        x,y,z=s*175,-16,470
        f.make(name+' button',name,[(x,y,z+11),(x+s*8,y-10,z),(x+s*9,y,z-11),(x+s*8,y+10,z),(x+s*13,y,z)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],GOLD)

def build_parts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Millimetres(rig,old);tail(fit,distance)
    if distance==120:panels(fit);cap(fit);eyes(fit);bodice(fit);gathers(fit)
    budget=MID if distance==40 else FAR;parts=fit.parts
    for o in old:
        if o.name not in budget:bpy.data.objects.remove(o,do_unlink=True);continue
        if distance==40:
            if o.name.endswith('ankle'):components(o,largest_only=True)
            elif o.name.endswith('forearm and digits'):components(o,limit=.034)
        if distance==120:
            if o.name.endswith('shoe') or o.name.endswith('forearm and digits'):hull(o,rig)
            elif o.name in ('Head and throat','Claret underskirt','Olive skirt') or o.name.endswith('puff sleeve') or o.name.endswith('ankle'):components(o,largest_only=True)
        decimate(o,budget[o.name]);parts.append(o)
        if o.name.endswith('shoe'):
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if q.z<.00005:q.z=.00005;v.co=inv@q
            o.data.update()
    for o in parts:
        for layer in o.data.uv_layers:
            for uv in layer.data:uv.uv=tuple(min(1.,max(0.,q)) for q in uv.uv)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for q in o.data.polygons:q.material_index=0
        if o.name.endswith('.001'):o.name=o.name[:-4]
        o.data.calc_loop_triangles();print('PART',distance,o.name,len(o.data.loop_triangles))
    n=sum(len(o.data.loop_triangles) for o in parts);print('TOTAL',distance,n,flush=True)
    assert n<=(5000 if distance==40 else 900),n
    return rig,parts

def export(distance):
    rig,parts=build_parts(distance);scene=bpy.context.scene
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();merged=bpy.context.object;merged.name=f'231 distance {distance}m';assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT');merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    dest=ROOT/'lod'/f'{distance}m'/'231.glb';dest.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,dest)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):export(d)
