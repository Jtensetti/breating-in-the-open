"""Under the Jetty: fitted oilskin, folded hood, split wraps and coil distance cuts.

The original Canal rig and exact baked movements remain unchanged. The shoulder
cape, folded hood and rope each follow their own original fitted coordinates.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_231 import Millimetres
from lod_111 import decimate
from lod_112 import components,hull
from finish_fox import ease,chain
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/242.glb';EXPECTED='7469c945c6122baa0cf6bdfa9255f7a59136d8fc8e07f0316fdb48477f44fad7'
U=1120/900
OIL=(.468,.147,.007);WEAR=(.665,.238,.015);VINE=(1,.753,.366);FLAX=(.539,.323,.122);HEMP=(.429,.184,.042);HIDE=(.1,.053,.027)
SLATE=(.061,.058,.082);TRIM=(.1,.095,.133);CREAM=(.863,.665,.392);OAT=(.533,.319,.133);ROUGH=(.141,.063,.034);BROWN=(.084,.053,.038)
SKIN=(.503,.296,.026);LIME=(.753,.485,.032);FERN=(.381,.25,.022);JAW=(.871,.701,.527);SPOT=(.13,.089,.063);BRASS=(.434,.246,.065);AMBER=(1,.479,.007);PUPIL=(.067,.023,.007)
MID={'Canal brooch':82,'Granite spots and nuchal knobs':200,
     'Mottled cheek pebbles':100,'Muzzle and throat':300,'Seat and shoulders':92,'Smile and eyes':440,'Tail socket':48,
     'Cropped oilskin':500,'Canal vine':100}
FAR={'Seat and shoulders':14,'Tail socket':16}
for side in ('Left','Right'):
    MID.update({side+' dock boot':160,side+' full sleeve':210,side+' mottled hand':175,side+' slate wrap':190,side+' tucked breeches':150,side+' turned boot cuff':105})
    FAR.update({side+' full sleeve':34,side+' mottled hand':24,side+' tucked breeches':28,side+' turned boot cuff':14})

def p(v):return Vector(v)*U

def tube(f,name,src,rows,n,col):
    rs=[]
    for i,(q,r) in enumerate(rows):
        q=Vector(q);t=(Vector(rows[min(i+1,len(rows)-1)][0])-Vector(rows[max(i-1,0)][0])).normalized();a=t.cross(Vector((0,1,0)))
        if a.length<.05:a=t.cross(Vector((1,0,0)))
        a.normalize();b=t.cross(a).normalized();rs.append([q+r*(a*math.cos(j*math.tau/n)+b*math.sin(j*math.tau/n)) for j in range(n)])
    return f.grid(name,src,rs,col,True,True)

def tail(f,d):
    line=[(0,70,359),(0,104,358),(-8,132,343),(-6,156,321)]
    for j in range(55):
        t=j/54;a=math.pi+math.tau*1.41*t;r=44-37*t;line.append((36+r*math.cos(a),174+24*t,323+r*math.sin(a)))
    rs=[20,19,18,17]+[17-.218*j for j in range(55)];ps=[p(v) for v in line];rs=[r*U for r in rs]
    steps=[0,2,4]+[4+round((len(line)-5)*q/8) for q in range(1,9)]
    inds=[0,2,4,7,10,13,16,19,22,25,28,31,34,37,40,43,46,49,52,55,58] if d==40 else [0,2,4,9,14,19,24,29,34,40,46,52,58]
    n=6 if d==40 else 4;axes=[]
    for i,q in enumerate(ps):axes.append(((ps[min(i+1,len(ps)-1)]-q).normalized()+(q-ps[max(i-1,0)]).normalized()).normalized())
    u=axes[0].cross(Vector((0,0,1))).normalized();bases=[u]
    for i in range(1,len(ps)):u=axes[i-1].rotation_difference(axes[i])@u;bases.append(u)
    rows=[];weights=[]
    for i in inds:
        u=bases[i];v=axes[i].cross(u);r=rs[i]*1.025;rows.append([ps[i]+r*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)])
        k=next(k for k,end in enumerate(steps[1:]) if i<=end);w=chain(['tail_'+str(j) for j in range(10)],k+(i-steps[k])/(steps[k+1]-steps[k])-.5);weights.extend([w]*n)
    f.grid('Speckled coil','Speckled coil',rows,lambda i,j:SPOT if (i+j*2)%9==0 else LIME if j==2 else SKIN,True,True,explicit=weights)

def ropes(f,d):
    n=16 if d==40 else 8;k=4 if d==40 else 3
    for h in (0,1):
        def ring(j,i):
            a=j*math.tau/n;b=i*math.tau/k
            w=126+3*math.sin(a*3+2*h);r=137+3*math.cos(a*3+.4);z=431+25*h+5*math.cos(a*2+h*2)+7*math.sin(a+.84*h)
            q=11.4*math.cos(b)
            return p(((w+q)*math.sin(a),-(r+q)*math.cos(a)-2,z+11.4*math.sin(b)))
        f.grid('Double rope belt '+str(h),'Double rope belt',[[ring(j,i) for j in range(n)] for i in range(k)],lambda i,j:FLAX if (i+j)%3!=0 else HEMP,True,False,True)
        rows=[(p((64+8*h+8*t*(2*h-1),-137-9*h-10*t,437-(84+41*h)*t)),r*U) for t,r in [(0,13),(.45,11),(1,11),(1.2,12)]]
        tube(f,'Knotted rope ends '+str(h),'Knotted rope ends',rows if d==40 else [rows[i] for i in (0,2,3)],6 if d==40 else 4,lambda i,j:HEMP if (i+j)%3==0 else FLAX)

def far_cloth(f,distance):
    def cape(a,v):
        w=114+110*v+28*math.sin(v*math.pi);drop=117+15*math.sin(a)+13*math.cos(a-.35)**2-87*math.exp(-((a+.18)/.77)**2)-67*math.exp(-((a-math.tau+.18)/.77)**2)
        z=620+18*math.sin(a*.5)**2-v*drop+6*math.sin(3*a)*v;fold=(4+v*6)*math.sin(11*a+.9*v)+2*math.sin(22*a);y=128+22*v+7*math.cos(3*a)+fold*.8
        x,y,z=p(((w+fold)*math.sin(a),-y*math.cos(a)+2,z));x*=1+.10*ease((abs(x)-98)/99);y*=1+.12*ease((abs(x)-85)/77)
        return (x,y,z)
    # The border remains on the actual cape surface. The two sides have
    # independent oilskin controls rather than a single rigid shoulder plate.
    angles=[-.199+math.tau*j/10 for j in range(11)];rows=[0,.58,.88,1]
    if distance==120:f.grid('Cropped oilskin','Cropped oilskin',[[cape(a,v) for a in angles] for v in rows],lambda i,j:VINE if i==2 else OIL if i==0 else WEAR)
    def hood(a,v):
        back=.5-.5*math.cos(a);w=79+19*v+5*math.sin(5*v*math.pi)*back;r=91+24*v+(.4+.6*v)*51*back
        z=626+39*back-41*v*back+22*math.sin(v*math.pi)+8*math.sin(5*a+v*3)+9*math.cos(v*5*math.pi);q=5*math.sin(5*a+4*v)+6*math.sin(5*v*math.pi)
        x,y,z=p(((w+q)*math.sin(a),-(r+q)*math.cos(a),z));return ((.88 if distance==40 else .82)*x,y*(1.04 if distance==40 else 1),z-14*ease((z-747)/54))
    n=16 if distance==40 else 8
    f.grid('Folded hood','Folded hood',[[hood(a*math.tau/n,v) for a in range(n)] for v in ((0,.19,.4,.6,.77,1) if distance==40 else (0,.4,.77,1))],lambda i,j:WEAR if i%2 else OIL,True,False)
    def surf(rows,a,z,h=0):
        for u,v in zip(rows,rows[1:]):
            if z<=v[0]:break
        t=max(0,min(1,(z-u[0])/(v[0]-u[0])));w,r,x,y=[a+(b-a)*t for a,b in zip(u[1:],v[1:])]
        return p((x+(w+h)*math.sin(a),y-(r+h)*math.cos(a),z))
    outline=[(268,144,122,0,0),(310,135,118,0,0),(366,127,116,0,-1),(422,107,104,0,-2),(474,104,99,0,-3),(494,114,112,0,-6),(522,108,109,0,-5),(555,100,103,0,-3),(595,99,99,0,-3),(626,94,86,0,2),(654,73,71,0,3)]
    def refit(q,linen=False):
        x,y,z=q;x*=1+.39*ease((546-z)/83)
        if y>61 and abs(x)<96 and linen:x+=21*(1 if x>=0 else -1)*ease((y-65)/40)*ease((80-abs(x))/42)
        if y<0:y*=1+.32*ease((501-z)/89)
        return (x,y,z)
    for s,side in ((1,'Left'),(-1,'Right')):
        def overlap(u,v):
            end=306+31*s*math.cos(4.5*u+.46)+121*math.exp(-((u-.985)/.111)**2);z=634-(634-end)*v
            front=.617-1.09*min(1,v*3.27)+.168*math.sin(v*5.36);a=front+u*(math.pi+.056-front)
            offset=2.74*math.sin(a*12-z*.058)+1.58*math.sin(a*21+z*.082)+(14 if s<0 else 3)*max(0,math.cos(a))
            z+=19*math.exp(-((u-.935)/.109)**2)*v**6
            return refit(surf(outline,s*a,z,offset))
        if distance==120:f.grid(side+' slate wrap',side+' slate wrap',[[overlap(u,v) for u in (0,.18,.43,.70,.9,1)] for v in (0,.35,.72,1)],lambda i,j:SLATE if s==1 else TRIM)
    linen=[(229,135,118,0,-1),(266,129,107,0,-2),(332,114,106,0,-2),(391,108,97,0,-2),(464,99,87,0,-3),(568,95,87,0,0),(620,81,73,0,-3),(646,57,62,0,-5)]
    def fall(u,v):
        z=632-v*(375+11*math.cos(u*math.tau*4)+7*math.sin(u*math.tau*9)+6*math.cos(u*math.tau));slot=.221*math.sqrt(max(0,1-((z-359)/26)**2));a=(2*u-1)*(math.pi-slot)
        x,y,z=refit(surf(linen,a,z,(2+3*v)*math.sin(20*a+.02*z)),True)
        y+=35*ease((-x-35)/75)*ease((y-10)/60)*ease((z-360)/80)*ease((650-z)/120)
        return (x,y,z)
    # Include the exact tail socket row so the slit remains an opening rather
    # than a bridge through the active tail on the low-poly shirt.
    n=14 if distance==40 else 8
    f.grid('Linen undershirt','Linen undershirt',[[fall(j/n,v) for j in range(n+1)] for v in ((0,.25,.47,.60,.70,.74,.80,.88,1) if distance==40 else (0,.47,.74,1))],CREAM)
    q=p((-28,-150,613));n=8
    if distance==120:f.make('Canal brooch','Canal brooch',[q]+[q+Vector((21*U*math.cos(j*math.tau/n),2*U,20*U*math.sin(j*math.tau/n))) for j in range(n)],[(0,j+1,(j+1)%n+1) for j in range(n)],BRASS)

def far_eyes(f):
    def tr(x,y,z):
        w=1.069+.093*math.exp(-((z-737)/51)**2);return p((x*w,1.03*y-15/U,z-16+.018*y))
    # Broad skull plus uninterrupted pale throat, with a coherent mottled
    # surface rather than a cloud of detached tiny scutes.
    data=[(688,45,-71,34),(723,89,-120,82),(744,98,-125,94),(798,88,-83,90),(846,71,-61,71),(871,15,-18,20)]
    n=6
    def skull(z,w,lo,hi,a):
        c=math.cos(a);return tr(w*math.copysign(abs(math.sin(a))**.92,math.sin(a)),lo*c if c>0 else -hi*c,z)
    f.grid('Muzzle and throat','Muzzle and throat',[[skull(z,w,lo,hi,j*math.tau/n) for j in range(n)] for z,w,lo,hi in data],lambda i,j:JAW if i<2 and j in (0,1,4,5) else (.33,.22,.07) if i>2 and (i+j)%3==0 else SKIN,True,True)
    f.loft('Muzzle and throat neck','Muzzle and throat',[(740,60,56,0,-12),(826,57,57,0,-12),(881,75,80,0,-12)],4,JAW)
    for s,side in ((1,'L'),(-1,'R')):
        q=Vector((s*54,-75,786));yaw=Matrix.Rotation(s*.56,3,'Z')
        def t(x,y,z):return tr(*(q+yaw@Vector((s*x*.89,y,z))))
        n=5;v=[t(0,8,0)]+[t(math.cos(j*math.tau/n)*25,-12,math.sin(j*math.tau/n)*24) for j in range(n)]+[t(-4+math.cos(j*math.tau/n)*11,-26,math.sin(j*math.tau/n)*13) for j in range(n)]+[t(-4,-31,0)]
        faces=[(0,1+(j+1)%n,1+j) for j in range(n)]+[(1+j,1+(j+1)%n,1+n+(j+1)%n,1+n+j) for j in range(n)]+[(1+n+j,1+n+(j+1)%n,1+2*n) for j in range(n)]
        f.make('Smile and eyes '+side,'Smile and eyes',v,faces,lambda i:SKIN if i<n else AMBER if i<2*n else PUPIL,True)
    sm=[(-75,-81,744),(-48,-114,737),(0,-126,737),(48,-114,737),(75,-81,744)]
    f.make('Smile and eyes lip','Smile and eyes',[tr(x,y,z+h) for x,y,z in sm for h in (-1.6,1.6)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(4)],PUPIL)

def far_boots(f):
    for s,side in ((1,'Left'),(-1,'Right')):
        name=side+' dock boot'
        rows=[]
        for z,w,lo,hi in [(0.05,42,-134,55),(36,48,-132,55),(82,41,-43,45),(198,46,-46,53)]:
            rows.append([(s*(87+x-.19*y),y+.18*x,z) for x,y in ((-w,lo),(w,lo),(w,hi),(-w,hi))])
        f.grid(name,name,rows,lambda i,j:BROWN if i==0 else ROUGH,True,True)

def build_parts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    f=Millimetres(rig,old);tail(f,distance);ropes(f,distance)
    far_cloth(f,distance)
    if distance==120:far_eyes(f);far_boots(f)
    budget=MID if distance==40 else FAR;parts=f.parts
    for o in old:
        if o.name not in budget:bpy.data.objects.remove(o,do_unlink=True);continue
        if distance==40 and o.name.endswith('mottled hand'):components(o,limit=.026)
        if distance==120:
            if o.name.endswith('mottled hand') or o.name.endswith('dock boot'):hull(o,rig)
            elif o.name not in ('Muzzle and throat','Tail socket'):components(o,largest_only=True)
        decimate(o,budget[o.name]);parts.append(o)
        if distance==120 and o.name=='Right tucked breeches':
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co; fac=1-.18*ease((q.z*1000-325)/80)
                q.x=-.079+(q.x+.079)*fac;q.y*=fac;v.co=inv@q
            o.data.update()
        if o.name.endswith('dock boot'):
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
    n=sum(len(o.data.loop_triangles) for o in parts);print('TOTAL',distance,n,flush=True);assert n<=(5000 if distance==40 else 900),n
    return rig,parts

def export(distance):
    rig,parts=build_parts(distance);scene=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();merged=bpy.context.object;merged.name=f'242 distance {distance}m';assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT');merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig;dest=ROOT/'lod'/f'{distance}m'/'242.glb';dest.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,dest)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):export(d)
