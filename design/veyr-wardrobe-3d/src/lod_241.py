"""241 Ferry Bailiff: asymmetric shoulder cape, continuous tail vent,
navy court panels with gilt edging, five ceremonial fastenings, bare scuted crown.
Individually fitted metres-scale construction uses the exact close weights."""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector,Matrix
from math import sin,cos,pi,tau,exp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_211 import Fitted,color,uv_project
from lod_112 import components,reduce,proxy,normalize
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/241.glb'
EXPECTED='d060a6bc9986eda652e38632a4fed81b83b1bf421828c6ee4a2d6626ba8ec497'
MID={'Curled tail':350,'Facial scales and crest':195,'Ferry breeches':240,
'Ferry brooch':100,'Five looped frogs':270,'Head and throat':320,
'Royal half cape':500,'Silk waist knot':245,'Smile and eyes':550,'Standing court collar and coat':410}
FAR={'Curled tail':120,'Facial scales and crest':30,'Ferry breeches':68,
'Ferry brooch':6,'Five looped frogs':30,'Head and throat':174,
'Royal half cape':112,'Silk waist knot':36,'Smile and eyes':56,'Standing court collar and coat':74}
for side in ('Left','Right'):
    for part,cap,far in [('buckle shoe',150,34),('front and back coat panels',340,58),
                        ('scaled hand',120,22),('sleeve',260,36)]:
        MID[f'{side} {part}']=cap;FAR[f'{side} {part}']=far
class Draft(Fitted):
    # Fitted stores input in 211 plate units; 241 is drafted directly in metres.
    def add(self,verts,faces,col):
        super().add([Vector(p)*900/1.12 for p in verts],faces,col)
def strip(b,ps,col):
    b.add([p for pair in ps for p in pair],[(j*2,j*2+1,(j+1)*2+1,(j+1)*2) for j in range(len(ps)-1)],col)
def cp(u,v):
    rows=[(-.089,-.096,.891,-.205,-.068,.749),(-.082,-.028,.914,-.209,-.046,.822),(-.073,.058,.911,-.193,.001,.806),(-.049,.097,.875,-.206,.024,.725),(-.024,.111,.735,-.224,.04,.606),(-.028,.145,.565,-.248,.021,.457),(-.05,.172,.364,-.252,.019,.271),(-.079,.191,.211,-.257,.005,.163),(-.104,.167,.139,-.255,.035,.109)]
    q=v*8;i=min(7,int(q));t=q-i
    a,b,c,d,e,g=[n+(m-n)*t for n,m in zip(rows[i],rows[i+1])]
    fl=.019*sin(14*u+4*v)*(.4+.6*v)
    return Vector((a+(d-a)*u+fl*u-.024*sin(pi*u),b+(e-b)*u*u+.043*sin(u*pi)*v+fl*(1-u),c+(g-c)*u+.036*sin(pi*u)*sin(v*5)+.013*sin(9*u)*v))
def cape(ob,rig,mid):
    b=Draft();us=(0,.06,.22,.38,.55,.72,.90,.96,1) if mid else (0,.1,.4,.75,.9,1)
    vs=[i/(12 if mid else 8) for i in range((12 if mid else 8)+1)]
    n=len(us);verts=[cp(u,v) for v in vs for u in us]
    faces=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(vs)-1) for j in range(n-1)]
    b.add(verts,faces,lambda i:'d4a669' if i%(n-1) in (0,n-2) else '1d3e84')
    # Flat, individually shaped gold leaves close to the cape edge at both tiers.
    if mid:
      for u,d in ((.09,1),(.91,-1)):
        for i in range(10):
          v=.18+.075*i
          leaf=[cp(u,v),cp(u+.09*d,v-.04),cp(u+.055*d,v+.012),cp(u+.025*d,v+.032)]
          b.add([p+Vector((-.006,.003,0)) for p in leaf],[(0,1,2,3)],'e7be80')
    else:
      for u,d in ((.10,1),(.9,-1)):
        for v in (.25,.49,.72):
          b.add([cp(u,v)+Vector((-.005,.003,0)),cp(u+d*.18,v-.05)+Vector((-.005,.003,0)),cp(u+d*.11,v+.026)+Vector((-.005,.003,0))],[(0,1,2)],'d4a669')
    b.apply(ob,rig)
def frogs(ob,rig):
    b=Draft()
    for h,y in [(.644,-.106),(.716,-.099),(.764,-.111),(.813,-.113),(.86,-.102)]:
        b.add([(-.051,y-.004,h),(-.041,y-.008,h+.006),(.041,y-.008,h+.006),(.051,y-.004,h),(.041,y-.008,h-.006),(-.041,y-.008,h-.006)],[(0,1,2,3,4,5)],'f6d69d')
    b.apply(ob,rig)
def headfit(p):
    x,y,z=Vector(p)*(1.16/865)
    return Vector((x*.865,y*.855,.968+(z-.866)*.808))
def eyes(ob,rig):
    b=Draft();u=1.16/865
    for s in (-1,1):
        p=Vector((s*62,-93,750));rot=Matrix.Rotation(s*.56,3,'Z')
        def t(x,y,z):return headfit(p+rot@Vector((s*x,y,z)))
        n=6
        v=[t(0,-29,0)]+[t(cos(j*tau/n)*13-3,-26,sin(j*tau/n)*15) for j in range(n)]
        v.extend(t(cos(j*tau/n)*29,-12,sin(j*tau/n)*27) for j in range(n))
        f=[(0,j+1,(j+1)%n+1) for j in range(n)]
        f.extend((j+1,j+1+n,(j+1)%n+1+n,(j+1)%n+1) for j in range(n))
        b.add(v,f,lambda i:'35241a' if i<n else 'f2b129')
    b.apply(ob,rig)
def panel(ob,rig,s):
    b=Draft()
    def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
    def p(u,v):
        cut=.305*(1-v)**1.5+.027;tailcut=.032+.193*exp(-((v-.323)/.21)**2)
        a=cut+(pi-tailcut-cut)*u;r=1+.031*sin(6*a+.4*v)
        x=s*(.212-.101*v+.022*sin(v*pi))*sin(a)*r;y=-(.163-.067*v+.016*sin(v*pi))*cos(a)*r;z=.212+.448*v+.018*sin(pi*u)*(1-v)
        x+=.049*s*ease((.577-z)/.133)*ease((y-.057)/.057)*ease((.142-abs(x))/.078)
        return Vector((x,y,z))
    us=(0,.06,.32,.61,.94,1);vs=(0,.045,.36,.66,1)
    verts=[p(u,v) for v in vs for u in us];n=len(us)
    faces=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(vs)-1) for j in range(n-1)]
    b.add(verts,faces,lambda i:'d4a669' if i<n-1 or i%(n-1) in (0,n-2) else '222c49')
    b.apply(ob,rig)
def sash(ob,rig):
    b=Draft();b.loft([(.651,.118,.10,0,0),(.71,.117,.1,0,0)],8,'87735a')
    for j in range(2):
      strip(b,[(Vector((.06+j*.031-.019,-.109-.06*v,.673-v*(.289-.046*j))),Vector((.06+j*.031+.019,-.109-.06*v,.663-v*(.289-.046*j)))) for v in (0,.5,1)],'917b5d')
    b.apply(ob,rig)
def head(ob,rig):
    # Rebuild a continuous jaw and crown from the original anatomical hoops.
    # This avoids the disconnected thin triangle left by coarse decimation.
    b=Draft();u=1.16/865;n=10
    rows=[(647,24,-51,9),(669,98,-129,84),(696,119,-150,101),
          (731,109,-124,109),(781,96,-95,99),(817,79,-69,76),(843,42,-36,38),(850,4,-3,4)]
    rings=[[headfit((w*sin(a),lo*cos(a) if cos(a)>0 else -hi*cos(a),z))
            for a in [tau*j/n for j in range(n)]] for z,w,lo,hi in rows]
    b.rings(rings,n,lambda i:'e6c690' if i<2*n else ('9aaa4b' if i<3*n else '72883c'))
    # Insert independent throat under chin; it is weighted to neck/chest by the approved surface.
    b.loft([(headfit((0,0,592)).z,55*u*.865,49*u*.855,0,0),(headfit((0,0,660)).z,54*u*.865,49*u*.855,0,0)],6,'cfa96f')
    b.apply(ob,rig)
def crest(ob,rig):
    b=Draft();u=1.16/865
    for x,y,z,r in [(0,2,849,13),(-38,6,842,11),(38,6,842,11),(0,40,842,12),(0,67,822,11)]:
        v=[headfit((x+r*cos(a),y+r*sin(a),z-5)) for a in [tau*j/4 for j in range(4)]]
        v.append(headfit((x,y,z+r)))
        b.add(v,[(i,(i+1)%4,4) for i in range(4)],'b3ad4c')
    b.apply(ob,rig)
def collar(ob,rig):
    # Continuous high-standing collar keeps Merefolk's recognisable court silhouette.
    # The upper ring deliberately remains open to the throat.
    b=Draft();n=6
    rows=[(.62,.119,.10),(.72,.108,.095),(.83,.132,.107),(.872,.128,.09),(.914,.075,.066),(.952,.092,.080),(.964,.097,.083)]
    verts=[(rx*sin(j*tau/n),-ry*cos(j*tau/n),z) for z,rx,ry in rows for j in range(n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
    b.add(verts,faces,lambda i:'d4a669' if i>=5*n else '222742')
    b.apply(ob,rig)
def sleeve(ob,rig,s):
    b=Draft();b.loft([(.578,.036,.042,s*.201,-.033),(.64,.041,.046,s*.189,-.02),(.73,.043,.046,s*.163,0),(.86,.053,.055,s*.129,0)],5,lambda i:'d4a669' if i<5 else '222c49')
    b.apply(ob,rig)
def shoe(ob,rig,s):
    b=Draft();x=s*.071
    b.loft([(.0001,.043,.082,x,-.035),(.021,.051,.095,x,-.038),(.051,.041,.066,x,-.018),(.098,.04,.05,x,.004)],4,'392b2b',.72)
    b.add([(x-.021,-.08,.054),(x+.021,-.08,.054),(x+.021,-.056,.073),(x-.021,-.056,.073)],[(0,1,2,3)],'d4a669')
    b.apply(ob,rig)
def hand(ob,rig,s):
    b=Draft()
    b.loft([(.445,.015,.025,s*.2,-.038),(.495,.028,.034,s*.216,-.04),(.557,.025,.038,s*.204,-.038)],4,'92a43a')
    b.apply(ob,rig)
def brooch(ob,rig):
    b=Draft();p=Vector((-.09,-.112,.89))
    b.add([p+Vector((.025*cos(j*tau/8),0,.025*sin(j*tau/8))) for j in range(8)]+[p+Vector((0,-.006,0))],[(8,j,(j+1)%8) for j in range(8)],'d4b77a')
    b.apply(ob,rig)
def cut(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    caps=MID if distance==40 else FAR
    bpy.ops.object.select_all(action='DESELECT')
    for ob in list(parts):
        name=ob.name
        if not caps.get(name):
            parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
        if name=='Royal half cape':
            cape(ob,rig,distance==40)
        elif name=='Five looped frogs' and distance==120:
            frogs(ob,rig)
        elif name=='Smile and eyes' and distance==120:
            eyes(ob,rig)
        elif name=='Facial scales and crest' and distance==120:
            crest(ob,rig)
        elif name=='Head and throat' and distance==120:
            head(ob,rig)
        elif name=='Facial scales and crest':
            components(ob,limit=.021 if distance==120 else .014)
        elif name.endswith('coat panels') and distance==120:
            panel(ob,rig,1 if name.startswith('Left') else -1)
        elif distance==120 and 'buckle shoe' in name:
            shoe(ob,rig,1 if name.startswith('Left') else -1)
        elif distance==120 and name.endswith('sleeve'):
            sleeve(ob,rig,1 if name.startswith('Left') else -1)
        elif distance==120 and name.endswith('scaled hand'):
            hand(ob,rig,1 if name.startswith('Left') else -1)
        elif distance==120 and name=='Ferry brooch':
            brooch(ob,rig)
        elif distance==120 and name=='Standing court collar and coat':
            collar(ob,rig)
        elif name=='Ferry breeches':
            components(ob,limit=.02)
        elif name=='Silk waist knot' and distance==120:
            sash(ob,rig)
        else:
            components(ob,limit=.014 if distance==40 else .026)
        reduce(ob,caps[name]);normalize(ob);ob.data.validate()
        if 'shoe' in name:
            for v in ob.data.vertices:
                if v.co.z<0:v.co.z=0
            ob.data.update()
        ob.data.calc_loop_triangles();uv_project(ob)
        assert len(ob.data.polygons)>0,name
        if distance==120:
            ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for f in ob.data.polygons:f.material_index=0
        print('PART',distance,name,len(ob.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('LOD',distance,count,flush=True)
    assert count<=(5000 if distance==40 else 900),count
    for ob in parts:ob.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'241 distance {distance}m';assert mesh.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    for o in (mesh,rig):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'241.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for distance in map(int,args):cut(distance)
