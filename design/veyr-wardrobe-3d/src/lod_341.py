"""341 — At the Turn of the Tide. Individual sea-silk wrap and mantle distance cuts.
The original close rig stays immutable. Re-draft the asymmetric wardrobe using
its own pattern and approved Glade fitting, preserving four independent vanes.
"""
from pathlib import Path
import sys,math,json,hashlib,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,tau,pi,exp
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,tagpart,bounded_uv,membrane,ribbon
from lod_112 import components,reduce,normalize,hull
from finish_fox import ease
from copy_lod_clips import copy_clips
from m341 import profile
NEAR=ROOT/'rigged/341.glb';EXPECTED='3fbd11dc9108b059671f7b98c58d803cc57927a10250b07c3db60ea962de58c1'
U=1.872;R=1.959
SKIN=(.318,.086,.034);JADE=(.019,.093,.080);TEAL=(.030,.131,.119);DEEP=(.009,.048,.057);GOLD=(.86,.50,.14);CREAM=(.565,.571,.333);PEARL=(.82,.73,.51);HAIR=(.88,.75,.57);BROWN=(.11,.031,.013)
SKIRT='Trailing wrap and high step opening';SASH='Crossed pale sash';CAPE='Clasped shoulder fall';TOP='Lapped sea silk';HAIRNAME='Gathered curls'
MID={'Adjustable gold lacing':150,'Clavicles and back':250,'Eyes and pollen dots':200,HAIRNAME:380,TOP:470,'Neck and face':340,'Paired drop earrings':54,'Smile':90}
for side in ('Left','Right'):
 for part,n in [('arm',190),('feelers',90),('hand',155),('leg',245),('strapped sandal',210)]:MID[side+' '+part]=n
FAR={'Clavicles and back':26,'Neck and face':50,'Smile':6,'Eyes and pollen dots':16}
for side in ('Left','Right'):
 for part,n in [('arm',32),('hand',20),('leg',44),('strapped sandal',28)]:FAR[side+' '+part]=n

def p(x,y,t):return Vector((x*U,y*U,(923-t)*U))
def fitted(q,kind):
    z=q.z/R;f=ease((531-z)/173);q.x*=1+.29*f;q.y*=1+.46*f
    if kind==SASH:q.x*=1.11;q.y*=1.17
    return q
skirt=profile([(319,63,55),(342,71,64),(380,85,75),(410,90,81),(455,93,82),(521,93,78),(591,92,77),(670,92,80),(728,94,83),(786,90,78),(844,87,72)])
torso=profile([(143,28,28),(157,55,36),(172,82,47),(193,86,57),(218,81,72),(238,82,78),(258,77,75),(279,70,68),(301,64,55),(319,62,54),(345,67,58),(357,72,61)])
def hem(a):return 827-170*abs(sin((a-pi)/2))**.87+9*sin(a*7)
def drape(u,v,h=0):
    slit=min(1,max(0,(v-.205)*1.33));a=.71+.31*slit+.092*sin(slit*pi)+(tau-1.45*slit**1.62)*u
    # exact source left/right angular limits, including irregular edge
    left=.71+.31*slit+.092*sin(slit*pi);right=.71+tau-1.14*slit**1.62;a=left+(right-left)*u
    t=322+v*(hem(a)-322);w,r,*_=skirt(t)
    q=h+3.4*sin(11*a+8*v)+1.85*sin(23*a+5*v)+2.7*sin(6*a-19*v)+3.65*sin(49*v-10*cos(a))*(1-v)
    return fitted(p((w+q)*sin(a),4-(r+q)*cos(a),t),SKIRT)
def far_ease(q,d):
    if d==120:
        f=.11*ease((-q.x-43)/65)*ease((q.z-440)/220)*ease((1120-q.z)/220);q.x*=1+f;q.y*=1+f
    return q
def liner(u,v):
    a=1.23+.16*v+u*(tau-1.10-.51*v);t=443+v*(hem(a)+29-443);r=2.2*sin(12*a+4*v)+1.4*cos(16*a-5*v)
    return fitted(p((82+r)*sin(a),4-(70+r)*cos(a),t),SKIRT)
def skirts(f,d):
    N=20 if d==40 else 8;ts=(0,.13,.25,.43,.58,.73,.86,.96,1) if d==40 else (0,.23,.53,.80,1)
    f.grid(SKIRT+' outer',SKIRT,[[far_ease(drape(j/N,v,1.3 if d==40 else 3.5),d) for j in range(N+1)] for v in ts],lambda i,j:JADE if (i+j)%3 else TEAL)
    for u in (0,1):ribbon(f,SKIRT+' opening gold',SKIRT,[far_ease(drape(u,v,3.8),d) for v in ts],2.2 if d==40 else 3.5,GOLD)
    ribbon(f,SKIRT+' hem',SKIRT,[far_ease(drape(j/N,1,3.2),d) for j in range(N+1)],2.3 if d==40 else 3.4,GOLD)
    if d==40:
        f.grid(SKIRT+' underlap',SKIRT,[[liner(j/12,v) for j in range(13)] for v in (0,.3,.62,1)],DEEP)
        ribbon(f,SKIRT+' under-hem',SKIRT,[liner(j/12,1) for j in range(13)],2.2,GOLD)
    else:
        f.grid(SKIRT+' underlap',SKIRT,[[far_ease(liner(j/6,v),d) for j in range(7)] for v in (0,1)],DEEP)
def sashes(f,d):
    N=14 if d==40 else 8
    for k in range(3 if d==40 else 2):
        def band(u,v):
            a=u*tau;t=299+k*12+v*18+(-1)**k*(11+3*k)*sin(a);x,y,*_=torso(t);q=8+2*sin(v*pi)+1.2*sin(v*4*pi+4*a)
            return fitted(p((x+q)*sin(a),-(y+q)*cos(a),t),SASH)
        f.grid(SASH+' cross '+str(k),SASH,[[band(j/N,v) for j in range(N)] for v in (0,.5,1) if d==40] if d==40 else [[band(j/N,v) for j in range(N)] for v in (0,1)],CREAM,True,False)
    for k in (0,1):
        def stream(u,v):return fitted(p(-40+(u-.5)*(20+9*v)-v*14+7*k+5*sin(v*7),-67-6*k-20*sin(pi*v*.79)+3*sin(10*u+3*v)-6*v,347+v*(199-52*k)+28*v*(u-.5)),SASH)
        f.grid(SASH+' loose end'+str(k),SASH,[[stream(u,v) for u in (0,.5,1)] for v in (0,.2,.4,.6,.8,1)] if d==40 else [[stream(u,v) for u in (0,1)] for v in (0,.4,.75,1)],PEARL if k==0 else CREAM)
def cape_point(u,t,h=0):
    a=-.91+u*4.74;edge=272+31*sin(a)+7*sin(6*a);r=27+32*t+3.1*sin(7*a+.7*t)+2*cos(4*a+4*t)
    return p(-72-27*t-(r+h)*sin(a),-(r+11+h)*cos(a),157+(edge-157)*t-9*sin(pi*t)+sin(a)*6)
def mantle(f,d):
    N=14 if d==40 else 5;ts=(0,.19,.4,.64,.82,.95,1) if d==40 else (0,.43,.80,1)
    f.grid(CAPE,CAPE,[[cape_point(j/N,t) for j in range(N+1)] for t in ts],lambda i,j:GOLD if i==len(ts)-2 else TEAL if (i+j)%3 else JADE)
    if d==40:
        for u in (0,1):ribbon(f,CAPE+' edge',CAPE,[cape_point(u,t,1.5) for t in ts],3.2,GOLD)
        for u in (.24,.65):
            ribbon(f,CAPE+' vine',CAPE,[cape_point(u+.02*sin(t*9),t,3.2) for t in (.25,.4,.55,.72,.90)],2.2,GOLD)
            for i in range(4):
                t=.39+.13*i
                for s in (-1,1):f.make(CAPE+' leaf',CAPE,[cape_point(u,t,3.5),cape_point(u+s*.042,t-.01,3.5),cape_point(u+s*.075,t-.12,3.5),cape_point(u+s*.035,t-.10,3.5)],[(0,1,2,3)],GOLD)
    else:
        for u in (.24,.65):ribbon(f,CAPE+' sprig',CAPE,[cape_point(u,.30,4),cape_point(u-.04,.6,4),cape_point(u+.035,.86,4)],3.8,GOLD)
    q=p(-33,-54,166);f.make(CAPE+' clasp',CAPE,[q]+[q+Vector((18*sin(j*tau/8),0,18*cos(j*tau/8))) for j in range(8)],[(0,j+1,(j+1)%8+1) for j in range(8)],GOLD)
def far_top(f):
    def wrap(a,t,d=0):
        w,r,*_=torso(t);stage=max(0,min(1,(t-145)/92));inward=exp(-((t-239)/40)**2)*max(0,cos(a))**1.4;k=d+stage*(1.15*sin(11*a+.071*t)+.85*sin(22*a-.05*t)+.6*sin(8*a));x=(w+k)*sin(a);y=-(r+k)*cos(a)+inward*(15*exp(-(x/16)**2)-6*exp(-((abs(x)-35)/24)**2));return p(x,y,t)
    for s in (-1,1):
        def panel(u,v):
            t=153+v*202;a0=.94*(1-min(1,v*1.95))-.82*max(0,(v-.48)*2.1);a1=2.19+.966*min(1,v*1.76);a=a0+(a1-a0)*u;return wrap(s*a,t,2.5 if s==-1 else 0)
        f.grid(TOP+str(s),TOP,[[panel(u,v) for u in (0,.14,.5,1)] for v in (0,.26,.49,.8,1)],TEAL if s==1 else JADE)
        ribbon(f,TOP+' golden neckline',TOP,[panel(0,v)+Vector((0,-2,0)) for v in (0,.26,.49,.8,1)],2.6,GOLD)
        # Distinct shoulder bridge, preserving low back opening.
        f.grid(TOP+' shoulder',TOP,[[p(s*(35+u*25+sin(v*pi)*7),-32+65*v,169-16*sin(v*pi)+6*u) for u in (0,1)] for v in (0,.5,1)],JADE)
    n='Adjustable gold lacing'
    for s in (-1,1):
        for t in (264,300,335,369):
            y=-26;x=s*(72 if t<340 else 82);q=p(x,y,t);f.make(n,n,[q+Vector((-5,-2,0)),q+Vector((0,-3,6)),q+Vector((5,-2,0)),q+Vector((0,-3,-6))],[(0,1,2,3)],GOLD)
def far_hair(f):
    # Cropped ivory rounded crown, rear curl scallops instead of a featureless sphere.
    rows=[(10,16,24,0),(24,38,47,5),(49,47,56,8),(78,49,61,12),(115,24,37,18)]
    f.grid(HAIRNAME,HAIRNAME,[[p(w*sin(a),y-r*cos(a),t+2*sin(3*a)) for a in [ease((t-45)/40)*1.01+(tau-2*ease((t-45)/40)*1.01)*j/7 for j in range(8)]] for t,w,r,y in rows],lambda i,j:HAIR if (i+j)%3 else PEARL)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];wings=[o for o in old if o.name.endswith('wing')];f=Fit(rig,old)
    for o in wings:membrane(o,d)
    skirts(f,d);sashes(f,d);mantle(f,d)
    if d==120:
        far_top(f);far_hair(f)
        for s,side in ((1,'Left'),(-1,'Right')):
            n=side+' feelers'
            for k in (0,1,2):
                pts=[p(s*x,y,t) for x,y,t in [(29,-27,48+k*2),(42,-38,29+k*7),(61,-43,18+k*10),(78+k*9,-37,32+k*18)]]
                ribbon(f,n+str(k),n,pts,[2.8,2.1,1.6,1.2],GOLD)
            n=side+' strapped sandal'
            # two broad gold straps across the actual fitted foot
            for yy,zz in ((-100,32),(-34,75)):
                pts=[Vector((s*65-30,yy,zz-8)),Vector((s*65,yy-6,zz+9)),Vector((s*65+30,yy,zz-8))]
                ribbon(f,n+' binding',n,pts,3.4,GOLD)
    parts=list(f.parts);caps=MID if d==40 else FAR
    for o in old:
        if o in wings:continue
        n=o.name
        if n not in caps:bpy.data.objects.remove(o,do_unlink=True);continue
        if d==40:components(o,limit=.006 if n in ('Eyes and pollen dots','Smile') else .011)
        else:
            if n.endswith('hand'):hull(o,rig)
            elif n in ('Eyes and pollen dots','Smile') or n.endswith('feelers'):components(o,limit=.007)
            else:components(o,largest_only=True)
        reduce(o,caps[n]);normalize(o)
        if n.endswith('strapped sandal'):
            # Preserve the measured contact plane after component reduction.
            W=o.matrix_world;inv=W.inverted();low=min((W@v.co).z for v in o.data.vertices)
            for v in o.data.vertices:
                q=W@v.co;q.z-=low*ease((.065-q.z)/max(.001,.065-low));v.co=inv@q
            o.data.update()
        o['source_section']=n;parts.append(o)
    if d==120:
        head=next(o for o in parts if o['source_section']=='Neck and face')
        tree=BVHTree.FromPolygons([head.matrix_world@v.co for v in head.data.vertices],[tuple(t.vertices) for t in head.data.loop_triangles],all_triangles=True)
        for o in parts:
            if o['source_section'] not in ('Eyes and pollen dots','Smile'):continue
            for v in o.data.vertices:
                q=o.matrix_world@v.co;hit,_,_,_=tree.ray_cast(Vector((q.x,-1,q.z)),Vector((0,1,0)))
                if hit:v.co.y=(o.matrix_world.inverted()@hit).y-.0022
            o.data.update()
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for face in o.data.polygons:face.material_index=0
        o.data.calc_loop_triangles();tagpart(o,labels,o['source_section']);o.select_set(True);print('PART',d,o.name,len(o.data.loop_triangles),flush=True)
    total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'341 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,*wings]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig;out=ROOT/'lod'/f'{d}m'/'341.glb'
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
