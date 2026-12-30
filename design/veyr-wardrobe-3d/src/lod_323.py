"""323 Along the Herding Path — two independent skinned cuts of the young rider.

The vented coral panels follow this child's own width and curved hem formula.
The buff hat, two separate ribbons, pale leafy stems and folded four wing vanes
retain the original lineage and occupation silhouette.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy
from mathutils import Vector
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon,membrane
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/323.glb';EXPECTED='3094e6411c71be7c7b28c754a82eadba95d88bfda0574a330da64f8ef0ccbc33'
U=1260/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
CORAL=(.515,.0887,.0513); WELT=(.231,.0369,.0222); PEACH=(.716,.2195,.0976)
BUFF=(.651,.381,.156); CREAM=(.930,.738,.434); LEAF=(.847,.546,.235)
SKIN=(.332,.0802,.0262); HAIR=(.0296,.011,.0086); BARK=(.122,.0409,.0144)
NAVY=(.0369,.0356,.0704); BOOT=(.188,.0685,.032); GOLD=(.55,.27,.078)
UPPER='Joined shoulders sleeves wrists and palms';LOWER='Joined seat and gathered legs'
MID={'Cheeks and nose bridge':300,'Curled crown':350,'Diagonal binding':95,'Domed buttons':110,'Felt hat':350,
 'Hat band and trailing ribbons':130,'High collar':100,LOWER:355,UPPER:620,'Linen undershirt':85,'Neck':50,'Smile and eyes':310}
FAR={'Cheeks and nose bridge':44,'Curled crown':45,'Diagonal binding':16,'Domed buttons':0,'Felt hat':75,
 'Hat band and trailing ribbons':28,'High collar':18,LOWER:62,UPPER:124,'Linen undershirt':18,'Neck':8,'Smile and eyes':20}
for s in ('Left','Right'):
 for part,mid,far in [('boot and bindings',180,34),('bound slot',100,12),('chin tie',70,12),('ear',66,6),('feelers',90,12),
 ('fingers',65,14),('meadow embroidery',90,16),('saddle skirt',240,60),('waist straps',90,12)]:
    MID[s+' '+part]=mid;FAR[s+' '+part]=far

class ChildFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source.endswith(('saddle skirt','meadow embroidery')):
            explicit=[]
            for v in coords:
                x,y,z=Vector(v)/U
                if z>=517:
                    from finish_fox import chain
                    explicit.append(chain(['hips','spine','chest'],(z-507)/91));continue
                t=math.atan2(x,-y)*8/tau%8;j=math.floor(t);q=t-j
                low=ease((356-z)/97);reach=ease((517-z)/69)
                weights={'hips':1-reach}
                for h,w in ((j%8,1-q),((j+1)%8,q)):
                    weights['hem_'+str(h)]=reach*w*(1-low);weights['edge_hem_'+str(h)]=reach*w*low
                explicit.append({k:v for k,v in weights.items() if v>0})
        return super().make(name,source,coords,faces,col,closed,explicit)

def panel(s,u,t,h=0):
    a0=.20*t-.41*s*(1-t);a1=pi-.28*t*t;a=a0+(a1-a0)*u
    r=1.5*t*cos(14*a+.4*s)+h
    w=102+30*t+r+5*sin(pi*t);d=82+22*t+r+4*sin(pi*t)
    x=s*w*sin(a);y=-d*cos(a);z=520-(206-38*cos(a)-10*sin(3*a))*t
    extra=ease((519-z)/143);x*=1+.08*extra;y*=1+.22*extra
    return p(x,y,z)

def skirts(f,d):
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' saddle skirt'
        N=16 if d==40 else 6
        ts=(0,.08,.23,.39,.55,.72,.86,.956,1) if d==40 else (0,.28,.62,.94,1)
        f.grid(n,n,[[panel(s,j/N,t) for j in range(N+1)] for t in ts],lambda i,j:WELT if i==len(ts)-2 or (d==40 and j in (0,N-1)) else CORAL)
        # Reconstruct the leafy stem from actual local cloth UV, sharing the
        # exact skirt weight formula at all corresponding parameters.
        n=side+' meadow embroidery'
        def leaf(u,t):return panel(s,1-u,t,2.1 if d==40 else 3.8)
        ts=(.90,.80,.69,.58,.47,.36,.33) if d==40 else (.90,.68,.44,.33)
        f.grid(n+' stem',n,[[leaf(.094+.018*sin((.9-t)*14.4)+w,t) for w in (-.009,.009)] for t in ts],LEAF)
        nleaves=6 if d==40 else 3
        for i in range(nleaves):
            t=.88-i*(.091 if d==40 else .155)
            for b in (-1,1):
                u=.094+.018*sin((.9-t)*14.4);size=1-i*.061 if b==1 else .66
                tip=u+.075*b*size
                f.make(n+str(i)+str(b),n,[leaf(u,t),leaf((u+tip)*.5-.018,t-.052),leaf(tip,t-.13*size),leaf((u+tip)*.5+.018,t-.052)],[(0,1,2,3)],LEAF)
        if d in (40,120):
            for i in range(3):
                u=.1+.05*i;t=.91-.026*i
                f.make(n+' basal'+str(i),n,[leaf(u,t),leaf(u+.035,t-.045),leaf(u+.07,t-.02),leaf(u+.035,t+.01)],[(0,1,2,3)],CREAM)

def hats(f,d):
    n='Felt hat';N=18 if d==40 else 8
    def edge(a,t):return p((69+40*t)*sin(a),5-(76+39*t)*cos(a),863+24*cos(a)-t*(25-6*cos(a)+4*cos(2*a)+4*sin(3*a)))
    f.grid(n+' brim',n,[[edge(j*tau/N,t) for j in range(N)] for t in ([0,.35,.76,.95,1] if d==40 else [0,1])],lambda i,j:LEAF if i==3 or d==120 and i==1 else BUFF,True,False)
    rows=[(71,78,859,24),(74,79,870,24),(72,76,886,21),(69,73,907,16),(55,59,921,13),(32,34,929,6),(1,1,928,1)]
    if d==120:rows=[rows[j] for j in (0,2,4,6)]
    f.grid(n+' crown',n,[[p(w*sin(a),5-dp*cos(a),z+v*cos(a)+2*sin(4*a)) for a in [tau*i/N for i in range(N)]] for w,dp,z,v in rows],BUFF,True,False)
    n='Hat band and trailing ribbons'
    N=12 if d==40 else 8
    f.grid(n+' band',n,[[p(w*sin(a),4-dp*cos(a),z+24*cos(a)) for a in [tau*i/N for i in range(N)]] for w,dp,z in [(76,81,862),(75,81,880)]],CORAL,True,False)
    for s in (-1,1):
        def tail(t,u):return p(s*(9+14*t+10*u),96+min(34,124*t)+3*cos(pi*u)+4*sin(t*6),838-t*(101+9*s)+4*u*t+13*sin(min(t*10,pi)))
        ts=[0,.18,.4,.6,.8,1] if d==40 else [0,.43,1]
        f.grid(n+' tail'+str(s),n,[[tail(t,u) for u in (-1,1)] for t in ts],CORAL)
        n2=('Left' if s>0 else 'Right')+' chin tie'
        pts=[p(s*72,-19,873),p(s*62,-20,819),p(s*49,-41,787),p(s*25,-48,757),p(0,-48,741)]
        ribbon(f,n2,n2,pts if d==40 else [pts[j] for j in (0,2,4)],3.8*U,LEAF)
        ribbon(f,n2+' bow',n2,[p(0,-49,741),p(s*20,-55,745),p(s*29,-58,733),p(s*14,-57,731),p(0,-52,741),p(s*9,-59,724),p(s*13,-63,701-s*6)] if d==40 else [p(0,-49,741),p(s*23,-57,737),p(0,-52,741),p(s*13,-63,701-s*6)],3.6*U,LEAF)

def boots(f,s,d):
    n=('Left' if s>0 else 'Right')+' boot and bindings'
    profile=[(0,30,69,-38),(13,36,74,-38),(39,33,59,-25),(69,26,30,-2),(99,26,27,0),(132,30,32,0),(160,35,38,0),(184,38,40,0),(172,37,39,0)]
    # Match the tall riding boot height and extended shaft from the approved rig.
    profile=[(z,w,dp,y) for z,w,dp,y in ((0,30,69,-38),(13,36,74,-38),(39,33,59,-25),(69,26,30,-2),(99,26,27,0),(132,30,32,0),(160,35,38,0),(186,38,40,0),(201,37,39,0))]
    if d==120:profile=[profile[j] for j in (0,2,4,6,8)]
    def foot(a,z,w,dp,y,extra=0):
        x=(w+extra)*sin(a);y=y-(dp+extra)*cos(a)
        return p(s*(55+x-y*.12),y+x*.12,z)
    N=12 if d==40 else 4
    f.grid(n,n,[[foot(j*tau/N,z,w,dp,y) for j in range(N)] for z,w,dp,y in profile],
       lambda i,j:(.067,.049,.043) if (i>=2 if d==120 else i>3) else BOOT,True,True)
    if d==40:
        for z in (175,190):
            f.grid(n+' strap'+str(z),n,[[foot(j*tau/N,z+k,38,40,0,2.4) for j in range(N)] for k in (-4,4)],GOLD,True,False)

def far_hair(f):
    n='Curled crown'
    # Face opening along the front; dark, tightly cropped scalloped cap with
    # cheek-side curl shells. Do not fill the child's face with a hull.
    N=8
    rows=[(1030,48,64),(1092,95,108),(1199,89,101),(1243,52,54)]
    f.grid(n,n,[[(w*sin(1.10+(tau-2.20)*j/N),-h*cos(1.10+(tau-2.20)*j/N)+8,z+5*sin(j*2.7)) for j in range(N+1)] for z,w,h in rows],HAIR)
def far_small(f):
    n='Smile and eyes'
    for s in (-1,1):
        f.make(n+' lens'+str(s),n,[(s*19,-90,1139),(s*35,-90,1146),(s*47,-84,1139),(s*34,-89,1135)],[(0,1,2,3)],CREAM)
        f.make(n+' iris'+str(s),n,[(s*28,-92,1139),(s*34,-92,1144),(s*41,-87,1139),(s*34,-91,1135)],[(0,1,2,3)],HAIR)
    f.make(n+' smile',n,[(-22,-94,1094),(0,-102,1089),(22,-94,1094),(0,-102,1091)],[(0,1,2,3)],BARK)
    n='High collar'
    f.grid(n,n,[[p(w*sin(j*tau/6),-h*cos(j*tau/6),z) for j in range(6)] for z,w,h in ((697,63,59),(751,42,37))],CORAL,True,False)
    n='Domed buttons'
    for i,(x,y,z) in enumerate([(88,-60,969),(63,-75,922),(23,-92,880),(-5,-102,836),(-29,-105,789),(-52,-114,741)]):
        f.make(n+str(i),n,[(x-5,y,z),(x,y-2,z+5),(x+5,y,z),(x,y-2,z-5)],[(0,1,2,3)],GOLD)
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' bound slot'
        f.grid(n,n,[[p(s*(47+r*14*sin(j*tau/6)),61,656+r*25*cos(j*tau/6)) for j in range(6)] for r in (.64,1)],GOLD,True,False)
        for j in (0,1):
            x0=47-4*j;z0=665-17*j;y0=80+32*j
            # Explicit pad-to-hinge strip finishes at actual named wing root.
            root=f.rig.matrix_world@f.rig.data.bones[('fore_root' if j==0 else 'hind_root')+('.L' if s>0 else '.R')].head_local*1000
            start=p(s*x0,61,z0)
            f.make(n+' hinge'+str(j),n,[start+Vector((-4,0,-4)),start+Vector((4,0,-4)),root+Vector((4,0,0)),root+Vector((-4,0,0))],[(0,1,2,3)],GOLD)
        n=side+' waist straps'
        for z in (754,794):
            pts=[(s*76,-82,z),(s*121,11,z),(s*105,47,z)]
            ribbon(f,n+str(z),n,pts,7,BARK)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=ChildFit(rig,old);skirts(fit,d);hats(fit,d)
    skip={'Felt hat','Hat band and trailing ribbons'}
    for s,side in ((1,'Left'),(-1,'Right')):
        skip|={side+' saddle skirt',side+' meadow embroidery',side+' chin tie',side+' boot and bindings'}
        boots(fit,s,d)
    if d==120:
        far_hair(fit);far_small(fit)
        skip|={'Curled crown','Smile and eyes','High collar','Domed buttons','Left bound slot','Right bound slot','Left waist straps','Right waist straps'}
    parts=fit.parts;wings=[];caps=MID if d==40 else FAR
    for o in old:
        name=o.name
        if name.endswith('wing'):
            # Both vanes share the original Wingfolk UV grid, but each child
            # keeps its own cut/weights; no change to the original close.
            membrane(o,d);wings.append(o);continue
        if name in skip or not caps.get(name):
            bpy.data.objects.remove(o,do_unlink=True);continue
        if d==40:
            components(o,limit=.012 if name in ('Smile and eyes','Curled crown') else .035 if name.endswith(('waist straps','bound slot')) else .025)
        else:
            if name.endswith('fingers'):hull(o,rig)
            elif name in ('Smile and eyes','Cheeks and nose bridge') or name.endswith('feelers'):components(o,limit=.009)
            else:components(o,largest_only=True)
        reduce(o,caps[name]);normalize(o);o.data.validate();o.data.calc_loop_triangles()
        o['source_section']=name
        print('PART',d,name,len(o.data.loop_triangles),flush=True);parts.append(o)
    if d==120:
        from mathutils.bvhtree import BVHTree
        head=next(o for o in parts if o['source_section']=='Cheeks and nose bridge')
        tree=BVHTree.FromPolygons([head.matrix_world@v.co for v in head.data.vertices],[tuple(t.vertices) for t in head.data.loop_triangles],all_triangles=True)
        for o in parts:
            if o['source_section']!='Smile and eyes':continue
            for v in o.data.vertices:
                pnt=o.matrix_world@v.co;hit,norm,idx,dist=tree.ray_cast(Vector((pnt.x,-1,pnt.z)),Vector((0,1,0)))
                if hit:v.co.y=(o.matrix_world.inverted()@hit).y-(.0036 if 'iris' in o.name else .0021)
            o.data.update()
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        name=o['source_section']
        if d==120:
            import bmesh
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,name
        tagpart(o,labels,name);o.select_set(True)
    total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'323 distance {d}m opaque'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,*wings]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'323.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
