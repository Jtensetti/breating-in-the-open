"""Winter Herdsman: fitted riding-split distance geometry and fleece mantle.
Preserve separate left/right coat panels with the existing saddle rig.
The verified close asset remains immutable.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from copy_lod_clips import copy_clips
from m422 import profile,U as U0
NEAR=ROOT/'rigged/422.glb'
EXPECTED='89097a2743e39d67fc527afecae61f5eecdc34f7e4dcda6c37d66d95c3e75ac9'
U=U0*1000
def p(x,y,z):return Vector((x*U,y*U,(926-z)*U))
VIOLET=(.032,.022,.048);AUB=(.051,.031,.065);TRIM=(.474,.22,.067);RED=(.617,.05,.021)
CREAM=(.799,.497,.242);OAT=(.565,.301,.122);PALE=(.939,.651,.376)
MID={'Chest':170,'Crimson chevron band':100,'Crossed throat cloth':150,'Curled fleece collar':470,
     'Five hammered buttons':95,'Ivory mask':500,'Nape and crown':140,'Overlapping lapel':80,
     'Riding breeches':88,'Rolled brass buckle':80,'Saddle belt':120,'Stardust':0,'Swept brim':180,
     'Tactile ridges':135,'Violet mask seat':140,'Winter spire':120}
FAR={'Chest':38,'Crimson chevron band':0,'Crossed throat cloth':0,'Curled fleece collar':0,
     'Five hammered buttons':0,'Ivory mask':106,'Nape and crown':28,'Overlapping lapel':10,
     'Riding breeches':12,'Rolled brass buckle':0,'Saddle belt':0,'Stardust':0,'Swept brim':0,
     'Tactile ridges':0,'Violet mask seat':12,'Winter spire':24}
for s in ('Left','Right'):
 for n,m,fa in [('ankle boot',64,16),('boot fleece',72,0),('crescent',20,0),
                 ('cuff shoots',48,0),('hand',100,18),('leg',105,36),
                 ('lined skirt',0,0),('open ear',0,0),('scarlet shoots',0,0),
                 ('skirt piping',0,0),('sleeve',135,0),('walking shoe',105,0)]:
    MID[s+' '+n]=m;FAR[s+' '+n]=fa
spread=profile([(404,91,77,0),(423,96,81,1),(460,113,91,1),(501,124,103,1),
                    (555,132,110,2),(613,143,118,3),(680,155,125,4),(753,168,132,6),(801,177,139,7),(842,186,145,8)])
front=profile([(405,-.648),(441,-.589),(496,-.414),(542,-.279),(579,-.126),(646,-.022),(708,.012),(830,.012)])
def fall(s,u,t,d=0):
    a0=front(t)[0]+s*(.004+.487*max(0,(t-569)/261)**1.25)
    a1=s*(pi-.004-.485*max(0,(t-535)/295)**1.05)
    a=a0+u*(a1-a0);k=(t-405)/425
    z=t+k**2*(10-52*(abs(cos(a))**4)-12*cos(a)-22*(abs(u-.5)*2)**8)
    w,h,y,*_=spread(z)
    q=(sin(9*a+.009*t)*1.2+sin(5*a-.018*t))*(.62+1.5*sin(k*pi))
    f=ease((z-412)/112)
    return p((w+d+q)*sin(a)*(1+.23*f),(y-(h+d+q)*cos(a))*(1+.47*ease((z-407)/72)),z)
def skirt(f,d,s,side):
    n=side+' lined skirt'
    # Separate riding panels. Longitudinal stations include the split start and saddle knee; do not close across either thigh.
    ts=(405,442,491,535,569,613,660,700,745,790,830) if d==40 else (405,500,569,650,745,830)
    us=(0,.06,.12,.24,.38,.50,.62,.76,.88,.94,1) if d==40 else (0,.12,.30,.50,.70,.88,1)
    f.grid(n,n,[[fall(s,u,t) for u in us] for t in ts],AUB if s>0 else VIOLET,False,False)
    n=side+' skirt piping'
    for u in (0,1):
        a,b=((ts,0.011) if d==40 else (ts[::2]+(830,),.018))
        a=sorted(set(a))
        f.grid(n+str(u),n,[[fall(s,u+(1-2*u)*v,t,1.8) for v in (0,b)] for t in a],TRIM,False,False)
    f.grid(n+' curved hem',n,[[fall(s,u,t,1.5) for u in us] for t in (824 if d==40 else 817,830)],TRIM,False,False)
    n=side+' scarlet shoots'
    for i,edge in enumerate((.11,.89)):
        # Long upward stem with outward branches, sampled on the actual curved coat geometry.
        sign=1 if i==0 else -1
        seq=(813,767,713,657,604) if d==40 else (814,724,645)
        coords=[[fall(s,edge+sign*(.01*sin(t*.022)+v),t,2.4) for v in (-.009,.009)] for t in seq]
        f.grid(n+str(i),n,coords,RED)
        if d==40:
            for j,t in enumerate((790,748,706,668)):
                a=edge+sign*.012*sin(t*.022)
                for sg in (-1,1):
                    f.grid(n+str(i)+str(j)+str(sg),n,[[fall(s,a+sign*sg*e+h,t-dz,3.8) for h in (-.006,.006)] for e,dz in ((0,0),(.026,22),(.045,42))],RED)
def collar(f,d):
    n='Curled fleece collar'
    # Wide mantle, high on back, drooping away from ivory chin. Scalloped silhouette substitutes curl geometry.
    rows=[]
    for v in (0,.45,.82,1):
        row=[]
        for i in range(12):
            a=i*tau/12;c=cos(a)
            shape=6*sin(8*a+.7*v)+2*sin(17*a+2*v)
            x=(70+84*v+shape+4)*sin(a);y=-(71+33*v+shape*.55+4)*c
            t=198+64*v+5*sin(7*a)+max(0,c)**2.4*(54-46*v)+8*sin(14*a)*v
            rim=ease((abs(x)-71)/61);x*=1+.09*rim;y*=1+.09*rim;t+=11-29*rim
            if v==1:t+=3*cos(5*a)
            row.append(p(x,y,t))
        rows.append(row)
    f.grid(n,n,rows,lambda i,j:PALE if (i+j)%3==0 else (CREAM if i<2 else OAT),True,False)

def accessories(f):
    n='Swept brim'
    # Continuous open two-spoke annulus retains the source tilt, not disconnected brim edges.
    f.grid(n,n,[[p((51+54*v)*sin(a),5-(57+54*v)*cos(a),99+12*v-(31+6*v)*cos(a)+3*sin(3*a-.35)) for a in [i*tau/10 for i in range(10)]] for v in (0,1)],(.098,.036,.024),True,False)
    n='Crimson chevron band'
    f.grid(n,n,[[p((56-10*(1-v)/.24+2)*sin(a),5-(65-10*(1-v)/.24)*cos(a),99-24*(1-v)/.24-32*v*cos(a)) for a in [i*tau/8 for i in range(8)]] for v in (.78,.99)],RED,True,False)
    n='Crossed throat cloth'
    def scarf(a,v):
        c=cos(a);top=172+41*c+9*c*c+4*sin(3*a);bottom=228+24*c+3*sin(a*5)
        return p((56+18*v)*sin(a),-(63+20*v)*c,top+(bottom-top)*v+14)
    f.grid(n,n,[[scarf(j*tau/8,v) for j in range(8)] for v in (0,1)],AUB,True,False)
    n='Saddle belt'
    f.grid(n,n,[[p(105*sin(j*tau/8),-94*cos(j*tau/8),t) for j in range(8)] for t in (382,426)],(.209,.063,.024),True,False)
    n='Rolled brass buckle'
    f.grid(n,n,[[p(x,-104,t) for x in (-19,20,39)] for t in (390,425)],(.665,.332,.06))
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' sleeve'
        # Continuous sleeve with elbow and broad turned cuff; the initial reduced disconnected shoulder/cuff was rejected.
        rows=[(241,22,28,102,0),(276,46,54,118,0),(349,43,47,142,4),(420,40,47,160,-7),(477,39,45,169,-17),(484,35,42,170,-19)]
        f.grid(n,n,[[p(s*x+w*sin(j*tau/5),y-h*cos(j*tau/5),t+10*ease((926-t-632)/62)) for j in range(5)] for t,w,h,x,y in rows],lambda i,j:TRIM if i==4 else VIOLET,True,False)
        n=side+' boot fleece'
        f.grid(n,n,[[p(s*65+45*sin(j*tau/6),51*cos(j*tau/6),t) for j in range(6)] for t in (810,840)],CREAM,True,False)
        n=side+' walking shoe'
        def foot(x,y,z):return p(s*(65+1.105*x-.195*y),y+.116*x,z)
        rows=[(-113,5,901,925),(-91,29,885,925),(-45,27,878,921),(-18,24,863,918),(29,10,893,918)]
        f.grid(n,n,[[foot(x*w,y,z) for x,z in ((-1,t),(1,t),(1,b),(-1,b))] for y,w,t,b in rows],(.098,.036,.024),True,True)
def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Fit(rig,old)
    for s,side in ((1,'Left'),(-1,'Right')):skirt(fit,d,s,side)
    if d==120:collar(fit,d);accessories(fit)
    parts=fit.parts;caps=MID if d==40 else FAR
    for o in old:
        name=o.name
        if not caps.get(name):
            bpy.data.objects.remove(o,do_unlink=True);continue
        # Collar is joined from its connected sculpted base and curls. Keep the main mask plus inset eye geometry.
        components(o,limit=.008 if name in ('Ivory mask','Five hammered buttons','Curled fleece collar') or name.endswith(('crescent','cuff shoots')) else .025)
        reduce(o,caps[name]);normalize(o);o.data.validate();o.data.calc_loop_triangles()
        o['source_section']=name
        print('PART',d,name,len(o.data.loop_triangles),flush=True);parts.append(o)
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        name=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,name
        tagpart(o,labels,name);o.select_set(True)
    total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True)
    for o in parts:
        print('FINAL PART',d,o.name,o['source_section'],len(o.data.loop_triangles),flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'422 distance {d}m opaque'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in (rig,mesh):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'422.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
