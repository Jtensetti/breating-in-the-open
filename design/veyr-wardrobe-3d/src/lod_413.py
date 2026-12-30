"""413 school run: fitted snow coat, ridged ivory aperture mask, mustard hood
with named fold morphs, paired satchels, patches, striped cuffs and mittens.
The already approved close rig and its exact animation samples remain separate.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,chain,mix
from copy_lod_clips import copy_clips
from fox_men import profile as sample_profile
def profile(rows):return lambda z:sample_profile(rows,z)
NEAR=ROOT/'rigged/413.glb';EXPECTED='920eba2db381be3d31e6389f573dafa9e26a4cb9acd1f11eff8f8a589563e8a8'
U=1220/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
BLUE=(.054,.091,.175);SHADE=(.024,.033,.078);OCHRE=(.565,.223,.019);CREAM=(.93,.687,.413);RED=(.376,.041,.016);YARN=(.863,.497,.168);HIDE=(.171,.053,.019);EDGE=(.342,.117,.038);STRAP=(.418,.056,.023);DARKRED=(.191,.019,.012);BROWN=(.178,.08,.032);SOLE=(.063,.023,.014);GOLD=(.651,.314,.058);BONE=(.922,.716,.44);RIDGE=(1.,.871,.584);DARK=(.021,.014,.045);INK=(.003,.002,.01);GLOW=(.191,.831,1.)
MID={'Shell mask':660,'Mask lining':66,'Night crown':105,'Throat':36,'Sun pin':65,'Joined seat and gathered legs':450}
FAR={'Mask lining':18,'Night crown':18,'Throat':6,'Joined seat and gathered legs':100}
for side in ('Left','Right'):
    MID.update({side+' obsidian eye':75,side+' knee repair':80,side+' mitten':110,side+' elbow darn':48,side+' side darning':26,side+' red star':28})
    FAR.update({})
COAT='Blue snow coat';BORDER='Snow coat border';HOOD='Folding hood';LEGS='Joined seat and gathered legs'
class SchoolFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source in (COAT,BORDER):
        explicit=[]
        for v in coords:
            x,y,z=Vector(v)/U
            if z<524:
                front=ease((77-y)/154);drop=ease((500-z)/117);d='.L' if x>=0 else '.R'
                explicit.append({k:v for k,v in {'hips':1-drop,'lap'+d:front*drop,'vent'+d:(1-front)*drop}.items() if v>0})
            else:explicit.append(chain(['hips','spine','chest'],(z-526)/50))
    elif source in ('Shell mask','Mask lining','Night crown') or source.endswith('obsidian eye'):explicit=[{'head':1.} for v in coords]
    elif source in ('Rear satchel','Rear lock'):explicit=[{'bag':1.} for v in coords]
    elif source in ('Chest satchel','Chest lock'):explicit=[{'spine':1.} for v in coords]
    elif source in ('Shoulder wrap','Sun pin'):explicit=[{'chest':1.} for v in coords]
    elif source=='Red girth':explicit=[{'hips':1.} for v in coords]
    elif source==HOOD:explicit=[chain(['chest','neck','head'],(Vector(v).z/U-704)/24) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
CP=profile([(363,126,97,0,0),(388,124,96,0,0),(423,117,91,0,0),(468,111,85,0,0),(540,91,78,0,0),(566,88,73,0,0),(632,94,69,0,0),(670,95,64,0,0),(696,80,54,0,0),(713,44,42,0,0)])
def coat(a,z,r=0):
    w,h,_,y=CP(z);rr=r+max(0,(560-z)/197)*3*cos(10*a+.008*z);ex=ease((516-z)/98)
    return p((w+rr)*sin(a)*(1+.11*ex),(y-(h+rr)*cos(a))*(1+.28*ex),z)
def coat_geo(f,d):
    N=20 if d==40 else 8;ts=(363,369,375,381,388,423,468,540,566,632,670,696,713) if d==40 else (363,377,468,566,670,713)
    f.grid(COAT,COAT,[[coat(j*tau/N,z) for j in range(N)] for z in ts],BLUE,True,False)
    N=20 if d==40 else 8
    ts=(365,370,375,380,384) if d==40 else (365,372,380)
    f.grid(BORDER,BORDER,[[coat(j*tau/N,z,2.0) for j in range(N)] for z in ts],lambda i,j:(YARN,RED,YARN,CREAM)[i] if d==40 else RED if i==0 else CREAM,True,False)
    for j in range(20 if d==40 else 2):
        a=(j+.5)*tau/(20 if d==40 else 2)
        f.make(BORDER+' sprig '+str(j),BORDER,[coat(a-.07,385,3),coat(a,404,3),coat(a+.07,385,3)],[(0,1,2)],YARN)
        if d==40:
            for k in (-1,1):f.make(BORDER+' branch '+str(j)+str(k),BORDER,[coat(a,390,3),coat(a+k*.10,398,3),coat(a+k*.08,392,3)],[(0,1,2)],CREAM)
    N=16 if d==40 else 6
    f.grid('Red girth','Red girth',[[coat(j*tau/N,z,9) for j in range(N)] for z in (536,554)],STRAP,True,False)
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' red harness'
        for k in (-1,1):
            def pt(t,u):
                x=12+t*56+u*10;y=84-37*t-5*u*t+6*sin(pi*t)
                return p(s*x,k*y,558+125*t-u*5)
            ts=(0,.23,.5,.74,1) if d==40 else (0,.5,1)
            f.grid(n+str(k),n,[[pt(t,u) for u in (-1,1)] for t in ts],STRAP)
        if d==40:ribbon(f,n+' shoulder',n,[p(s*68,y,683+5*cos(y*.03)) for y in range(-48,49,12)],8*U,STRAP)

def sleeves(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' blue sleeve';N=12 if d==40 else 5
    guide=profile([(438,35,36,s*160,-12),(454,42,43,s*160,-11),(480,43,43,s*157,-9),(511,37,39,s*150,-5),(554,35,36,s*139,-2),(610,32,35,s*113,0),(662,32,35,s*89,0),(683,28,30,s*80,0),(699,11,14,s*62,0)])
    def pt(a,z,r=0):
        w,h,x,y=guide(z);return p(x+(w+r)*sin(a),y-(h+r)*cos(a),z)
    ts=(438,454,480,511,554,610,662,683,699) if d==40 else (438,458,511,610,683,699)
    f.grid(n,n,[[pt(j*tau/N,z) for j in range(N)] for z in ts],BLUE,True,False)
    ts=(452,457,462,466) if d==40 else (452,464)
    f.grid(n+' trim',n,[[pt(j*tau/N,z,2) for j in range(N)] for z in ts],lambda i,j:RED if i==1 else YARN,True,False)
    for j in range(8 if d==40 else 3):
        a=(j+.5)*tau/(8 if d==40 else 3);f.make(n+' sprig'+str(j),n,[pt(a-.09,467,3),pt(a,489,3),pt(a+.09,467,3)],[(0,1,2)],YARN)
    if d==120:
        n=side+' elbow darn'
        f.make(n,n,[pt(s*(pi/2+a),z,2.2) for a,z in [(-.55,562),(.55,562),(.55,610),(-.55,610)]],[(0,1,2,3)],EDGE)
        n=side+' mitten';N=5
        f.grid(n,n,[[p(s*162+w*sin(a),y-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,w,h,y in ((343,7,9,-20),(368,21,24,-18),(420,18,19,-15),(449,18,20,-12))],CREAM,True,True)
        n=side+' red star'
        for j in range(4):
            a=j*pi/2;f.make(n+str(j),n,[p(s*183,-18+q*sin(a)+w*cos(a),388+q*cos(a)-w*sin(a)) for q,w in ((0,-2),(18,0),(0,2))],[(0,1,2)],RED)

def legs(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' boot and bindings';N=10 if d==40 else 4
    rows=[(0,30,69,-38),(6,35,73,-38),(13,36,74,-38),(31,36,70,-35),(49,30,45,-14),(69,26,30,-2),(101,25,27,0),(164,23,26,0)]
    if d==120:rows=[rows[j] for j in (0,2,4,7)]
    def point(a,z,w,h,y):
        x=w*sin(a);y=y-h*cos(a);xx=s*(55+x-y*.12);yy=y+x*.12
        if z>=92:xx=s*55+.69*(xx-s*55);yy*=.71
        return p(xx,yy,z)
    f.grid(n,n,[[point(a,*row) for a in [tau*j/N for j in range(N)]] for row in rows],lambda i,j:SOLE if i==0 else HIDE,True,True)
    n=side+' snow gaiter';N=10 if d==40 else 4
    rows=[(89,35,38),(105,39,42),(116,39,42),(132,38,42),(153,44,47),(175,42,46),(183,32,39)] if d==40 else [(89,36,39),(105,39,43),(116,39,43),(132,38,42),(183,32,39)]
    f.grid(n,n,[[p(s*55+w*sin(a),-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,w,h in rows],lambda i,j:RED if i==1 else CREAM if i<3 else BROWN,True,False)
    if d==120:
        n=side+' knee repair';N=6
        v=[p(s*57,-70,247)]+[p(s*57+36*sin(j*tau/N),-68+(36*sin(j*tau/N))**2*.009+(46*cos(j*tau/N))**2*.0038,247+46*cos(j*tau/N)) for j in range(N)]
        f.make(n,n,v,[(0,1+j,1+(j+1)%N) for j in range(N)],(.397,.07,.032) if s<0 else (.141,.15,.184))

def satchel(f,k,d):
    prefix='Chest' if k<0 else 'Rear';n=prefix+' satchel';z=534+5*k
    def box(cx,cy,cz,sx,sy,sz,col):
        v=[p(cx+i*sx,cy+j*sy,cz+l*sz) for i in (-1,1) for j in (-1,1) for l in (-1,1)]
        f.make(n,n,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],col,True)
    box(0,k*95,z,45.5,20.5,45,HIDE);box(0,k*113,z+23,47.5,7,22,EDGE)
    if d==40:
        ribbon(f,n+' chevrons',n,[p(x,k*122,z+10+10*(j%2)) for j,x in enumerate(range(-36,37,9))],1.7*U,YARN)
    else:
        f.make(n+' chevron',n,[p(-23,k*122,z+16),p(0,k*122,z+24),p(23,k*122,z+16),p(0,k*122,z+21)],[(0,1,2,3)],YARN)
    n=prefix+' lock';N=8 if d==40 else 4
    pts=[p(0,k*124,z-5)]+[p(12*sin(j*tau/N),k*121,z-5+11*cos(j*tau/N)) for j in range(N)]
    f.make(n,n,pts,[(0,i+1,(i+1)%N+1) for i in range(N)],GOLD)

def shoulder(f,d):
    n='Shoulder wrap';N=16 if d==40 else 6
    def at(a,t):
        r=76+19*t+5*sin(6*a+t)+5*sin(pi*t);return p(r*sin(a),-r*cos(a),722-39*t-15*cos(a)**4-21*t*max(0,-cos(a))**4)
    ts=(0,.2,.4,.6,.8,.96,1) if d==40 else (0,.46,.94,1)
    f.grid(n,n,[[at(tau*j/N,t) for j in range(N)] for t in ts],lambda i,j:RED if i==len(ts)-2 else OCHRE,True,False)
    if d==120:
        n='Sun pin';f.make(n,n,[p(-15,-108,683),p(0,-108,698),p(15,-108,683),p(0,-108,668),p(0,-110,683)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],GOLD)

def hood(f,d):
    n=HOOD;N=18 if d==40 else 8
    path=profile([(0,-62,68,700,721,68),(.18,-70,111*.84,705,793,80),(.36,-74,111,708,865,85),(.56,-77,111*.74,710,906,86),(.76,-80,21,713,922,82),(1,-73,-46,718,910,71)])
    ts=(0,.15,.30,.48,.65,.82,.94,1) if d==40 else (0,.30,.56,.82,.96,1)
    def point(a,t,down=False):
        ca,sa=cos(a),sin(a);wave=3*sin(7*a+6*t)+2*sin(12*a-7*t);b=(1-ca)*.5
        if down:
            r=68+20*sin(pi*t)+wave;return p(sa*r,-ca*r+34*b*t,708+14*t+b*(39*t-12)+5*sin(t*pi*5+a*2))
        fr,back,lo,hi,r=path(t);return p(sa*(r+wave),fr*(1-b)+back*b+wave*b,lo*(1-b)+hi*b+wave*b)
    angles=[tau*j/N for j in range(N)];ob=f.grid(n,n,[[point(a,t) for a in angles] for t in ts],lambda i,j:DARKRED if i==len(ts)-2 else OCHRE,True,False)
    # The low-poly hood samples the same source pattern at the same parameters.
    # Retain two manual states and exact names, not an automatic rebake.
    ob.shape_key_add(name='Basis');low=ob.shape_key_add(name='Lowered');clear=ob.shape_key_add(name='Clearance')
    for v,(t,a) in enumerate((t,a) for t in ts for a in angles):
        x=point(a,t)/U;y=point(a,t,True)/U
        low.data[v].co=y*U/1000;w=max(0,min(1,(x.z-716)/172))
        r=Vector(((x.x+y.x)*.5*(1+.37*sin(w*pi)),(x.y+y.y)*.5+w*(100-.42*x.y),.53*x.z+.47*y.z+80*w*w))
        clear.data[v].co=r*U/1000
    return ob

def mask(f,d):
    n='Shell mask';w=56
    rows=[(738,2,3,0,-61),(746,15,12,0,-57),(775,w*.66,28,0,-53),(803,w*.92,38,0,-51),(830,w,40,0,-48),(849,w*.97,39,0,-45),(871,w*.74,29,0,-44),(888,w*.38,15,0,-41),(893,2,3,0,-38)]
    guide=profile(rows)
    def face(x,z,d=0):
        width,h,_,y=guide(z);return p(x*width,y-h*sqrt(max(0,1-x*x))-d,z)
    for s,side in ((1,'Left'),(-1,'Right')):
        def eye(t,k,d=0):return face(s*(.19+.595*t),801+12*t+(k-.5)*19*sin(pi*t)**.62,d)
        for k in (0,1):
            def point(u,v):
                t=max(0,min(1,(u-.19)/.595));z=801+12*t+(k-.5)*19*sin(pi*t)**.62;return face(s*u,z+((891 if k else 740)-z)*v)
            us=(0,.19,.49,.785,1.);vs=(0,.53,1.)
            f.grid(n+str(s)+str(k),n,[[point(u,v) for u in us] for v in vs],BONE)
        for j in range(3):
            pts=[face(s*t*.92,826+12*j+13*(1-t*t),1.6) for t in (0,.5,1)]
            ribbon(f,n+' ridge'+str(s)+str(j),n,pts,2.1*U,RIDGE)
        n1=side+' obsidian eye'
        f.make(n1,n1,[eye(t,k,-2.5) for t,k in ((0,0),(.5,0),(1,0),(.5,1))],[(0,1,2,3)],INK)
        q=eye(.45,.5,-1.2);f.make(n1+' glow',n1,[q+Vector((0,-1,4)),q+Vector((4,-1,0)),q+Vector((0,-1,-4)),q+Vector((-4,-1,0))],[(0,1,2,3)],GLOW)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=SchoolFit(rig,old)
    coat_geo(f,d);shoulder(f,d);h=hood(f,d)
    for s in (-1,1):sleeves(f,s,d);legs(f,s,d);satchel(f,s,d)
    if d==120:mask(f,d)
    parts=f.parts;caps=MID if d==40 else FAR
    for ob in old:
        n=ob.name
        if not caps.get(n):bpy.data.objects.remove(ob,do_unlink=True);continue
        components(ob,limit=.01);reduce(ob,caps[n]);normalize(ob);ob.data.validate();ob.data.calc_loop_triangles();ob['source_section']=n;parts.append(ob)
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
    main=next(o for o in parts if o!=h);bpy.context.view_layer.objects.active=main;bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'413 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,h]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'413.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
