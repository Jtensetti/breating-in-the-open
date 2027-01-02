"""432 Coppersmith: sectional skin-preserving apron pattern, lacing and folded hood.
The copper-sheet bearing surface stays smooth. Accepted close rig is immutable.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from finish_fox import ease
from copy_lod_clips import copy_clips
from m432 import profile,U as U0
NEAR=ROOT/'rigged/432.glb'
EXPECTED='2fe53d828557be9d8635ffe3ec783a15ad6c490abd62acbdfb00808e0f292e83'
U=U0*1000
def p(x,y,z):return Vector((x*U,y*U,(927-z)*U))
LEATHER=(.168,.053,.025);STAIN=(.065,.018,.010); EDGE=(.413,.141,.051);LACE=(.468,.175,.04)
COAL=(.037,.026,.027); SEAM=(.082,.051,.042)
RUST=(.309,.038,.013); BROWN=(.184,.019,.009); RED=(.423,.063,.016); LIGHT=(.485,.074,.019); GOLD=(.839,.371,.063)
IVORY=(.913,.73,.527);BONE=(1.,.847,.631); SKIN=(.038,.022,.051); EYE=(.147,.815,.956); INK=(.004,.002,.007)
CREAM=(.888,.665,.376); COPPER=(.503,.171,.042)
MID={'Blue pin lights':145,'Charcoal work jacket':290,'Horn mask seat':115,'Ivory mask':500,'Knotted sash ends':180,
     'Nape and speckled head':165,'Rust folded hood':510,'Seat':100,'Striped sash':0}
FAR={'Blue pin lights':0,'Charcoal work jacket':66,'Horn mask seat':16,'Ivory mask':0,'Knotted sash ends':0,
     'Nape and speckled head':48,'Rust folded hood':0,'Seat':25,'Striped sash':0}
for side in ('Left','Right'):
 for n,m,fa in [('button cuff',62,0),('crescent hand',165,24),('gathered breeches',165,40),('jacket sleeve',210,0),('open ear',28,8),('protective boot',0,0)]:
    MID[side+' '+n]=m;FAR[side+' '+n]=fa

# Hip/waist expansion reproduces the accepted fitted near pattern (finish_nave_men.Diver.fit).
def hide(a,z,d=0):
    v=max(0,(z-380)/320)
    q=d+2*sin(7*a+.018*z)+.93*cos(13*a-.013*z)
    rx=103+45*v**.72
    ry=79+28*v
    f=ease((z-370)/112)
    return p((rx+q)*sin(a)*(1+.26*f),-(ry+q)*cos(a)*(1+.42*f),z)
def apron(f,d):
    for direction,n in ((0,'Carrying face'),(pi,'Rear apron')):
        limit=pi/2-.103
        us=(-1,-.84,-.64,-.42,-.22,0,.22,.42,.64,.84,1) if d==40 else (-1,-.68,-.34,0,.34,.68,1)
        vs=(0,.13,.28,.45,.62,.77,.91,1) if d==40 else (0,.28,.54,.79,1)
        def panel(u,v,offset=0):
            a=u*limit
            hem=691+17*cos(a)**3+4*sin(5*a+direction)-7*(direction>0)
            return hide(a+direction,380+(hem-380)*v,offset)
        # Long continuous scuffed hide. No protruding hardware at the bearing face.
        f.grid(n,n,[[panel(u,v) for u in us] for v in vs],lambda i,j:LEATHER if (i+j)%5 else (.149,.045,.02))
        if d==40:f.grid(n+' stitched hem',n,[[panel(u,v,1.0) for u in us]for v in (.978,1)],EDGE)
        if d==40:
            for u in (-1,1):
                f.grid(n+' side binding '+str(u),n,[[panel(u-(u*.018*k),v,1.0) for k in (0,1)] for v in vs],STAIN)
            # Flattened scratch marks as thin dyed strips, not projecting buckles.
            for j,(u0,u1,v0,v1) in enumerate(((-.66,.35,.59,.79),(-.32,.53,.72,.54),(-.15,.62,.27,.39))):
                f.grid(n+' scored hide '+str(j),n,[[panel(u0+(u1-u0)*t+q,v0+(v1-v0)*t+0.006*sin(t*9+j),1.1)for q in (-.006,.006)]for t in (0,.33,.67,1)],EDGE if j!=1 else STAIN)
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' side lacing'
        for j in range(6):
            t=424+40*j
            if d==40:
                for k in (-1,1):
                    a=s*(pi/2+k*.241)
                    # small eyelet dye remaining side-facing
                    f.grid(n+' eyelet'+str(j)+str(k),n,[[hide(a+w,t+z,2.4)for w in (-.026,.026)] for z in (-3.9,3.9)],STAIN)
            for k in (-1,1):
                steps=(0,.34,.67,1) if d==40 else (0,1)
                f.grid(n+' cross'+str(j)+str(k),n,[[hide(s*(pi/2+k*.241*(1-2*u))+a,t+40*u,.35+3.4*sin(pi*u)+1.2) for a in ((-.019,.019) if d==40 else (-.026,.026))]for u in steps],LACE if k==1 else EDGE)
def far_hood(f):
    n='Rust folded hood'
    # Continuous four fold rings and deep rear V keep the lowered hood read in profile.
    def hood(a,v):
        side=sin(a);front=max(0,cos(a));back=max(0,-cos(a))
        q=sin(5.5*pi*v+1.4*sin(2*a+.6)+.45*sin(5*a))
        wave=3.5*sin(3*a+v*5);r=sin(v*pi)
        rx=53+40*v+10*r;ry=49+27*v+13*r+14*v*back
        z=133+27*v+front**2*(35-10*v)+back**3*(-14+75*v)-14*(1-front)*(1-v)**.8
        z+=15*back**12*v+4*abs(side)*sin(2*pi*v)+wave
        d=5.3*q+2*sin(4*a+v*2)
        x=(rx+d)*side;y=-(ry+d)*cos(a)
        z=z-4.1*q+17-24*ease((abs(x)-34)/45)
        y*=1+.11*ease((-y-35)/31)
        return p(x,y,z)
    f.grid(n,n,[[hood(j*tau/10,v)for j in range(10)]for v in (0,.24,.50,.74,1)],lambda i,j:RUST if i%2==0 else RED,True,False)
def far_face(f):
    o=profile([(12,1,1,0,-29),(15,15,12,0,-30),(25,29,20,0,-30),
        (41,39,28,0,-31),(61,43,33,0,-34),(80,42,35,0,-37),
        (98,38,34,0,-41),(117,31,29,0,-46),(133,21,21,0,-51),
        (144,9,10,0,-55),(146,.7,1,0,-56)])
    def face(u,z,d=0):
        w,h,_,y,_=o(z);return p(u*w,y-h*sqrt(max(0,1-u*u))-d,z)
    def ez(u,v):
        t=max(0,min(1,(u-.255)/.477))
        return 78-1.6*t+(v-.5)*18*sqrt(4*t*(1-t))
    n='Ivory mask'
    for s in (-1,1):
        for k in (0,1):
            us=(0,.255,.49,.732,1)
            f.grid(n+str(s)+str(k),n,[[face(s*u,ez(u,k)+(v*((146 if k else 12)-ez(u,k))))for u in us]for v in (0,.58,1)],IVORY)
        for t in (35,58):
            f.grid(n+' raised ridge'+str(t)+str(s),n,[[face(s*u,t+3*cos(1.7*pi*u)+q,2)for u in (0,.47,.94)]for q in (-.65,.65)],BONE)
        n2='Blue pin lights'
        f.make(n2+' hole'+str(s),n2,[face(s*u,ez(u,v),-4.2)for u,v in ((.255,0),(.49,0),(.732,0),(.49,1))],[(0,1,3),(1,2,3)],INK)
        q=face(s*.49,ez(.49,.5),-2.6)
        f.make(n2+' iris'+str(s),n2,[q+Vector((0,-.8,4)),q+Vector((3.2,-.8,0)),q+Vector((0,-.8,-4)),q+Vector((-3.2,-.8,0))],[(0,1,2,3)],EYE)
def sash(f,d):
    n='Striped sash'
    N=12 if d==40 else 8
    # Broad layered woven waistband: actual wrap path returned to coherent rings.
    def wrap(a,v,j):
        z=322+18*j+24*v+6*sin(2*a+j*1.8)+3*sin(3*a-.65*j)
        r=99+2.6*j+4.6*sin(pi*v)+2*sin(2*a+j)
        return p(r*sin(a),-(r-23)*cos(a),z)
    if d==40:
        for j in range(4):
            f.grid(n+' wrap'+str(j),n,[[wrap(a,v,j)for a in [q*tau/N for q in range(N)]]for v in (0,.25,.5,.75,1)],lambda i,k:(BROWN,RED,GOLD,RUST)[i],True,False)
    else:
        f.grid(n,n,[[p((r+2*sin(2*j*tau/N+i))*sin(j*tau/N),-(r-23)*cos(j*tau/N),t+2*sin(j*tau/N+i))for j in range(N)]for i,(t,r) in enumerate(((321,99),(340,105),(358,106),(378,108),(397,109)))],lambda i,j:(RUST,(.50,.16,.027),RUST,RED)[i] if j%3 else BROWN,True,False)
def mid_boots(f):
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' protective boot';N=8
        rows=[(795,31,34,82,0),(812,34,38,82,0),(833,36,41,82,0),(845,31,38,82,1),(858,34,40,83,0),(878,34,50,91,-18)]
        f.grid(n+' shaft',n,[[p(s*x+w*sin(j*tau/N),y-h*cos(j*tau/N),t)for j in range(N)]for t,w,h,x,y in rows],lambda i,j:STAIN if i!=2 else LEATHER,True,False)
        # Separate fitted toe and heel box-shaped rings; copper cap follows first three stations.
        rows=[(-122,28,888,927),(-102,37,882,927),(-77,37,881,927),(-43,32,866,925),(-4,30,869,927),(24,30,892,927),(42,17,899,927)]
        f.grid(n+' copper capped shoe',n,[[p(s*(95+x*w-.10*(y+40)),y+.04*s*x*w,z)for x,z in ((-1,t),(1,t),(1,b),(-1,b))]for y,w,t,b in rows],lambda i,j:COPPER if i<2 and j<3 else STAIN,True,True)
def far_clothes(f):
    n='Charcoal work jacket'
    for i,(t,y) in enumerate(((198,-61),(229,-74),(264,-79),(299,-79))):
        q=p(1,y,t)
        f.make(n+' button'+str(i),n,[q+Vector((0,-2,4)),q+Vector((4,-2,0)),q+Vector((0,-2,-4)),q+Vector((-4,-2,0))],[(0,1,2,3)],COPPER)
    n='Knotted sash ends'
    for j in (0,1):
        def fall(u,v):
            x=59-12*v+30*j*v+37*(u-.5);z=360+(141+44*j)*v+5*sin(pi*u);zz=max(z,380)
            radius=103+45*((zz-380)/320)**.72;a=math.asin(x/radius)
            for _ in range(3):a+=.008*(x-hide(a,zz)[0]/U/(1+.26*ease((zz-370)/112)))
            y=hide(a,zz)[1]/U/(1+.42*ease((zz-370)/112))-17+8.8*j-2.2*cos(4*pi*u+v)
            k=ease((z-370)/112)
            return p(x+61*k,y*(1+.45*k)-13,z+38*max(0,(v-.85)/.15))
        f.grid(n+str(j),n,[[fall(u,v)for u in (0,.5,1)]for v in (0,.48,1)],lambda i,j:RUST if j else RED)
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' jacket sleeve'
        rows=[(188,18,24,112,0),(221,34,45,120,0),(277,34,43,135,2),(333,40,44,150,7),(400,37,42,165,-5),(437,24,27,174,-14)]
        f.grid(n,n,[[p(s*x+w*sin(j*tau/5),y-h*cos(j*tau/5),t)for j in range(5)]for t,w,h,x,y in rows],COAL,True,False)
        n=side+' button cuff'
        f.grid(n,n,[[p(s*x+w*sin(j*tau/5),y-h*cos(j*tau/5),t)for j in range(5)]for t,w,h,x,y in ((416,33,35,171,-9),(452,30,34,175,-16))],SEAM,True,False)
        n=side+' protective boot'
        # Continuous closed shaft and copper toe footprint in original ground plane.
        rows=[(795,32,34,82,0),(843,34,41,82,0),(870,31,42,85,-5),(906,39,82,95,-39),(927,39,82,95,-39)]
        f.grid(n,n,[[p(s*x+w*sin(j*tau/6),y-h*cos(j*tau/6),t)for j in range(6)]for t,w,h,x,y in rows],lambda i,j:COPPER if i==3 and j in (0,5) else STAIN,True,True)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Fit(rig,old);apron(fit,d);sash(fit,d)
    if d==120:far_hood(fit);far_face(fit);far_clothes(fit)
    else:mid_boots(fit)
    parts=fit.parts;caps=MID if d==40 else FAR
    for o in old:
        n=o.name
        if not caps.get(n):
            bpy.data.objects.remove(o,do_unlink=True);continue
        components(o,limit=.006 if n in ('Ivory mask','Blue pin lights','Charcoal work jacket') or n.endswith(('hand','cuff')) else .025)
        reduce(o,caps[n]);normalize(o);o.data.validate();o.data.calc_loop_triangles()
        o['source_section']=n;parts.append(o)
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,n
        tagpart(o,labels,n);o.select_set(True)
    total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True)
    for o in parts:print('PART',d,o.name,o['source_section'],len(o.data.loop_triangles),flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'432 distance {d}m opaque'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section'in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in (rig,mesh):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'432.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
