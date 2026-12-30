"""412 The Rope Maker — fitted distance meshes, rigid carved mask,
tucked cowl, wearer-left pocket and Y-brace. Preserve approved close rig."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt,exp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix
from copy_lod_clips import copy_clips
from m411 import profile
NEAR=ROOT/'rigged/412.glb';EXPECTED='1cab534d84f6eae1e8c0b04e08d924a71b316994330d304536c77184025a61d6'
U=1.902/710*1000
def p(x,y,z):return Vector((x*U,y*U,(716-z)*U))
SKIN=(.041,.022,.054);NIGHT=(.020,.012,.030);VIOLET=(.07,.043,.09)
BONE=(.855,.658,.429);IVORY=(1.,.871,.672);TAN=(.456,.258,.117)
ORANGE=(.578,.117,.027);ORANGE_EDGE=(.807,.254,.063);RUST=(.38,.074,.022)
BELT=(.054,.026,.022);TAB=(.178,.063,.025);GOLD=(.474,.188,.042)
SLATE=(.112,.095,.100);WELT=(.429,.216,.089);CLOTH=(.181,.127,.100)
WOOL=(.279,.178,.13);BUFF=(.418,.279,.181);SHADOW=(.127,.08,.06);BOOT=(.067,.033,.028);SOLE=(.023,.014,.016)

# Separate named priorities, not uniform ratio. Face openings and draped cowl
# need many more triangles than simple brace surfaces or small brass fasteners.
MID={'Azure sockets':145,'Carved mask':730,'Mask seat':105,'Nape and speckled head':300,
     'Tucked cowl':550,'Violet torso':210,'Gathered waist and fly':180,
     'Gusseted thigh pocket':130,'Flap and stud':75,'Y back brace':130}
for s in ('Left','Right'):
 for sec,k in [('bare arm',210),('billowed trouser',235),('buckle boot',230),('crescent hand',156),
               ('cross bindings',180),('front brace',100),('open jerkin',260)]:MID[s+' '+sec]=k
FAR={'Azure sockets':24,'Carved mask':100,'Mask seat':28,'Nape and speckled head':54,
     'Gathered waist and fly':24,'Violet torso':40}
for s in ('Left','Right'):
    FAR[s+' crescent hand']=32

class RopeFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source in ('Carved mask','Mask seat','Azure sockets'):explicit=[{'head':1.}]*len(coords)
        if source.endswith('buckle boot'):explicit=[{'foot.'+source[0]:1.}]*len(coords)
        if source=='Tucked cowl':
            explicit=[mix('chest','nape',ease((Vector(v).y/U-15)/30)) for v in coords]
        return super().make(name,source,coords,faces,col,closed,explicit)

def body(f,name,rows,n,col,phase=0):
    # Closed, individually fitted cross sections. Odd rows turn half a spoke
    # only when called for by the measured rolled cuff contour.
    q=[]
    for z,rx,ry,cx,cy in rows:
        a=[tau*j/n+phase for j in range(n)]
        q.append([p(cx+rx*sin(k),cy-ry*cos(k),z) for k in a])
    return f.grid(name,name,q,col,True,True)

def cowl(f,d):
    # Exact original cloth pattern, including accepted fitting clearance
    # at mask center and raised/widened shoulder rolls.
    name='Tucked cowl'
    def at(a,v,offset=0):
        q=sin(5*pi*v+1.35*sin(2*a+.35)+.5*sin(5*a))
        rx=26+61*v+2*sin(v*pi);ry=28+24*v+9*sin(v*pi)
        x=(rx+3*q+offset)*sin(a);y=-(ry+3*q+offset)*cos(a)
        z=88+44*v+(28+2*v)*abs(cos(a))**3*cos(a)+(11+11*v)*max(0,-cos(a))**3+4*sin(3*a+5*v)
        z+=19*max(0,cos(a))**1.57*(1-v)**1.37-4*q
        outer=ease((abs(x)-14)/23)
        z+=9*ease((-y-8)/18)-outer*(6+10*ease((abs(x)-38)/25))
        y*=1+.27*outer*ease((-y-12)/17);x*=1+.065*outer
        # Refined central gap keeps rigid chin clear as head pitches down.
        z+=2.0*ease((-y-15)/30)*(1-ease((abs(x)-15)/24)) if d==120 else 0
        return p(x,y,z)
    n=20 if d==40 else 7
    vs=(0,.06,.19,.33,.41,.58,.66,.83,.94,1) if d==40 else (0,.23,.49,.76,1)
    f.grid(name,name,[[at(tau*j/n,v) for j in range(n)] for v in vs],
           lambda i,j:BUFF if i%2==0 else WOOL,True,False)
    if d==40:
        for i,v in enumerate((.06,.36,.66,.94)):
            f.grid(name+' roll '+str(i),name,[[at(tau*j/n,w,1.3) for j in range(n)] for w in (v,v+.028)],BUFF,True,False)

def vest(f,s,d):
    side='Left' if s>0 else 'Right';name=side+' open jerkin'
    outer=profile([(116,71,37),(138,78,43),(166,71,49),(189,66,45),(210,62,41),(238,63,45),(258,67,48)])
    def at(u,v,d=0):
        a=.347+.065*v+(pi-.347-.065*v)*u
        z=128+v*(109+9*sin(a)**2-8*cos(a))+(60*exp(-((a-pi/2)/.57)**4)+8*cos(a))*(1-v)
        x,y,*_=outer(z);x-=10*sin(a)**6;y+=5.5*max(0,cos(a))**2*exp(-((z-165)/33)**2)
        d+=1.3*sin(16*a+v*1.7)+.63*cos(21*a-2*v)
        return p(s*(x+d)*sin(a),-(y+d)*cos(a),z)
    us=(0,.035,.15,.29,.45,.60,.77,.90,1) if d==40 else (0,.19,.47,.73,1)
    vs=(0,.035,.22,.46,.72,.95,1) if d==40 else (0,.48,.93,1)
    f.grid(name,name,[[at(u,v) for u in us] for v in vs],
        lambda i,j:ORANGE_EDGE if i==len(vs)-2 or j==0 else ORANGE if j%3 else RUST)
    if d==40:
        for v in (.45,.56):
            f.make(name+' closure'+str(v),name,[at(.014,v-.02,4),at(.067,v-.02,4),at(.067,v+.02,4),at(.014,v+.02,4)],[(0,1,2,3)],GOLD)

def braces(f,d):
    outer=profile([(116,71,37),(138,78,43),(166,71,49),(189,66,45),(210,62,41),(238,63,45),(258,67,48)])
    strap=profile([(124,42,-35),(155,34,-41),(176,31,-41),(192,30,-37),(213,30,-36),(242,31,-33),(258,31,-31),(282,31,-35)])
    for s,side in ((1,'Left'),(-1,'Right')):
        name=side+' front brace'
        def at(z,u):
            x,y,*_=strap(z);return p(s*(x+10*u-5),y+4*u-1.6,z)
        rows=(124,155,192,242,258,282) if d==40 else (124,176,242,282)
        f.grid(name,name,[[at(z,u) for u in (0,1)] for z in rows],BELT)
        f.grid(name+' button',name,[[at(z,u)+Vector((0,-3,0)) for u in (0,1)] for z in (273,282)],GOLD)
        name='Y back brace'
        def back(u,v):
            x=40*(1-v)+11*u-5.5;z=122+74*v+5*u;w,h,*_=outer(z);y=h*sqrt(max(0,1-(x/w)**2))+3.5
            return p(s*x,y,z)
        f.grid(name+' '+side,name,[[back(u,v) for u in (0,1)] for v in (0,.32,.68,1) if d==40] if d==40 else
                [[back(u,v) for u in (0,1)] for v in (0,.5,1)],BELT)
    name='Y back brace';h=profile([(191,49),(211,45),(237,49.5),(243,49),(254,38),(268,36),(279,42)])
    zz=(191,211,237,254,279) if d==40 else (191,238,279)
    f.grid(name+' trunk',name,[[p(x,h(z)[0]+3,z) for x in (-5.7,5.7)] for z in zz],BELT)
    f.make(name+' joining buckle',name,[p(x,53,z) for x,z in [(0,183),(-10,192),(-6,204),(6,204),(10,192)]],[(0,1,2,3,4)],TAB)
    f.make(name+' lower pin',name,[p(x,48,z) for x,z in [(-5,270),(5,270),(5,279),(-5,279)]],[(0,1,2,3)],GOLD)

def pocket(f,d):
    # Source fit moved this wearer-left gusset x+4, y-4. Keep separate skin
    # weighting from the gusset joint and a continuous three-sided pocket.
    def at(u,v,h=0):
        a=.36+1.23*u;z=366+82*v+3*sin(pi*u)
        return p(43+(41+h+3*v)*sin(a),-2-(51+h+2*v)*cos(a),z)
    n='Gusseted thigh pocket'
    us=(0,.16,.42,.69,1) if d==40 else (0,.5,1)
    vs=(0,.25,.58,1) if d==40 else (0,.58,1)
    f.grid(n,n,[[at(u,v) for u in us] for v in vs],CLOTH)
    for u in (0,1):
        f.grid(n+' gusset'+str(u),n,[[at(u,v,h) for h in (0,-10)] for v in vs],SLATE)
    f.grid(n+' base',n,[[at(u,1,h) for u in us] for h in (0,-10)],SLATE)
    n='Flap and stud'
    f.grid(n,n,[[at(u,v*(.24+.05*sin(pi*u)**5),1+3*v) for u in us] for v in (0,.45,1)],WELT)
    f.make(n+' pin',n,[at(u,v,8) for u,v in ((.41,.2),(.5,.12),(.59,.2),(.5,.28))],[(0,1,2,3)],GOLD)

def boots(f,s,d):
    name=('Left' if s>0 else 'Right')+' buckle boot'
    if d==40:
        # Keep the actual source boot shape and preserve its sole in decimation.
        return
    # Low-spoke shell with an actual pointed forefoot and wide flat heel,
    # measured from the long wrapped boot in the source draft.
    rows=[(655,15,18,40,0),(693,24,49,47,-21),(706,25,51,48,-21),(716,24,50,48,-21)]
    body(f,name,[(z,rx*1.17,ry,s*x,y) for z,rx,ry,x,y in rows],6,lambda i,j:SOLE if i>=3 else BOOT)

def leggings(f,s,d):
    name=('Left' if s>0 else 'Right')+' cross bindings'
    body(f,name,[(551,27,29,s*42,0),(607,22,25,s*41,1),(650,16,19,s*40,0),(667,19,21,s*41,0)],6,
         lambda i,j:WOOL if (i+j)%3 else BUFF)

def trousers(f,s,d):
    name=('Left' if s>0 else 'Right')+' billowed trouser'
    rows=[(289,25,31,25*s,0,1),(307,29,39,30*s,1,2.4),(344,37,48,35*s,3,4),(389,38,47,38*s,4,4),
          (426,39,47,40*s,1,4.4),(456,39,46,45*s,-2,5),(493,44,55,51*s,0,6),(524,42,50,50*s,3,7.1),(545,37,48,47*s,3,5.6),(556,31,37,43*s,2,4),(565,21,26,42*s,1,2.8)]
    sample=profile(rows)
    def at(t,a):
        w,h,x,y,m=sample(t);q=exp(-((t-514)/56)**2)
        r=m*((1-q)*(.96*cos(a*9+.019*t*s)+.42*sin(a*5-.039*t)) + q*(.71*sin(4*a-s*t*.105)+.47*sin(2*a+s*t*.167)+.3*cos(6*a-.08*t)))
        # Retain bilateral separation; fitted source waist overlap remains internal.
        xx=x+(w+r)*(1.12 if d==120 else 1)*sin(a)
        yy=y-(h+r)*cos(a)
        return p(xx,yy,t)
    ts=(289,344,426,493,545,565) if d==120 else tuple(r[0] for r in rows)
    # Eight spokes mid, five far; use explicit side silhouette ring position.
    N=6 if d==120 else 12
    f.grid(name,name,[[at(t,tau*j/N) for j in range(N)] for t in ts],SLATE,True,True)

def arms(f,s,d):
    name=('Left' if s>0 else 'Right')+' bare arm'
    rows=[(129,13,13,70,0),(150,20,24,73,0),(239,12,16,81,3),
          (276,18,20,92,-3),(319,11,13,103,-10),(363,9,10,108,-17)]
    body(f,name,[(z,rx,ry,s*x,y) for z,rx,ry,x,y in rows],5,SKIN,pi/2)

def far_mask(f):
    n='Carved mask'
    guide=profile([(9,1,2,0,-24),(13,14,9,0,-24),(25,23,16,0,-27),
      (42,27,19,0,-30),(57,26,18,0,-32),(77,20,15,0,-34),
      (91,13,11,0,-36),(102,4,6,0,-38),(104,.75,2,0,-39)])
    def at(u,z,d=0):
        w,h,_,y,_=guide(z)
        return p(u*w,y-h*sqrt(max(0,1-u*u))-d,z)
    for sign in (-1,1):
        def eye(u,v,d=0):
            t=min(1,max(0,(u-.16)/.65))
            return at(sign*u,61-9.2*t+(v-.5)*15.9*sin(t*pi)**.75,d)
        us=(0,.16,.44,.69,.81,1)
        for k in (0,1):
            def face(u,v):
                t=min(1,max(0,(u-.16)/.65))
                z=61-9.2*t+(k-.5)*15.9*sin(t*pi)**.75
                return at(sign*u,z+((104 if k else 9)-z)*v)
            f.grid(n+str(sign)+str(k),n,[[face(u,v) for u in us] for v in (0,.48,1)],
                   lambda i,j:BONE if j!=4 else TAN)
            # At this band tactile ridges are narrow raised stripes, not islands.
        for z,r in ((30,11),(42,10)):
            # Keep stripe fitted to the same face silhouette.
            f.grid(n+' brow '+str(sign)+str(z),n,[[at(sign*u,z-r*(1-u*u)**.84+h,1.8) for h in (-1.6,1.6)] for u in (0,.48,.95)],IVORY)
        q='Azure sockets'
        # Narrow recessed black window with a small gold-free cyan lens.
        f.make(q+' recess'+str(sign),q,[eye(u,v,-3.1) for u,v in ((.16,.5),(.44,0),(.65,0),(.81,.5),(.65,1),(.44,1))],[(0,1,5),(1,2,5),(5,2,4),(2,3,4)],(.002,.003,.008))
        f.make(q+' iris'+str(sign),q,[eye(u,v,-1.7) for u,v in ((.33,.5),(.43,.17),(.54,.5),(.43,.83))],[(0,1,2,3)],(.004,.25,.347))
def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=RopeFit(rig,old);skip=set()
    # Fit the parts where decimating trims tears ribbons or closes sight strips.
    cowl(fit,d);braces(fit,d);pocket(fit,d)
    skip|={'Tucked cowl','Left front brace','Right front brace','Y back brace','Gusseted thigh pocket','Flap and stud'}
    for s,side in ((1,'Left'),(-1,'Right')):
        vest(fit,s,d);skip.add(side+' open jerkin')
        if d==120:
            for fn in (boots,leggings,trousers,arms):fn(fit,s,d)
            skip|={side+' '+n for n in ('buckle boot','cross bindings','billowed trouser','bare arm')}
    if d==120:
        far_mask(fit);skip|={'Carved mask','Azure sockets'}
    parts=fit.parts;caps=MID if d==40 else FAR
    for ob in old:
        name=ob.name
        if name in skip or not caps.get(name):
            bpy.data.objects.remove(ob,do_unlink=True);continue
        if d==120 and name.endswith('crescent hand'):
            hull(ob,rig)
        elif name in ('Azure sockets','Carved mask','Nape and speckled head','Violet torso') or name.endswith('crescent hand'):
            # Preserve significant source mask relief, actual lenses and distal digits.
            components(ob,limit=.008 if d==40 else .018)
        else:components(ob,limit=.016 if d==40 else .024)
        reduce(ob,caps[name]);normalize(ob);ob.data.validate();ob.data.calc_loop_triangles()
        ob['source_section']=name
        print('PART',d,name,len(ob.data.loop_triangles),flush=True);parts.append(ob)
    # Correct sole to exact source floor; far shoe is rigid foot weighted.
    for side in ('Left','Right'):
        group=[o for o in parts if o['source_section']==side+' buckle boot']
        floor=min((o.matrix_world@v.co).z for o in group for v in o.data.vertices)
        for o in group:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
            o.data.update()
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        name=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o)
        # Keep source two opaque dye/hardware categories, no new texture.
        for b in o.data.polygons:
            if b.material_index>=len(o.data.materials):b.material_index=0
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,name
        tagpart(o,labels,name);o.select_set(True)
    total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'412 distance {d}m'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'412.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
