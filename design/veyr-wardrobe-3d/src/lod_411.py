"""The Pass Guard (411): independently fitted skinned distance cuts.
Retain open rear hood, ivory sight plate, winter kit, bench-weighted hem.
The reviewed close rig is immutable. Blender 5.3.1.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt,exp,copysign
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from copy_lod_clips import copy_clips
from m411 import profile,U as U0,puff
NEAR=ROOT/'rigged/411.glb'
EXPECTED='fb00d44abdf3c1e988e38711496d60e861ef4bf7ede9ad362c2e15f7c0a3b6dc'
U=U0*1000
def p(x,y,z):return Vector((x*U,y*U,(926-z)*U))
RED=(.347,.034,.025); CRIMSON=(.282,.025,.02); SEAM=(.162,.015,.013); TRIM=(.479,.102,.041); BIND=(.287,.12,.047)
GOLD=(.578,.292,.063); THREAD=(.863,.584,.262); CREAM=(.847,.644,.381); BONE=(1.,.831,.515)
VIOLET=(.022,.015,.041); SHADOW=(.009,.006,.016); EYE=(.061,.776,.839); ENAMEL=(.004,.003,.006)
SCARF=(.112,.061,.047); SCARF_DARK=(.054,.027,.026); HOSE=(.058,.041,.053); LEATHER=(.08,.037,.026); SOLE=(.017,.012,.014)
CANVAS=(.672,.413,.205); OAT=(.794,.548,.304); WRAP=(.521,.275,.125)
MID={'Bone toggles':106,'Cross brace harness':165,'Folded wool scarf':160,'Front opening and lower lining':135,
     'Inlaid lenses':120,'Ivory mask and carved ridges':475,'Nape and speckled head':165,
     'Short canvas pack':150,'Side lacing and brass hooks':76,'Sprig on canvas flap':38,'Twin pack straps':80,'Waist strap':70}
FAR={'Short canvas pack':42,'Twin pack straps':12,'Nape and speckled head':48,'Folded wool scarf':40,
     'Front opening and lower lining':20}
for s in ('Left','Right'):
 for n,m,fa in [('gathered trouser leg',165,40),('quilted sleeve',200,48),('riveted knee shell',130,16),
                 ('sawtooth cuff',86,0),('speckled hand and crescent',100,16),('star pocket',132,0),('studded boot',140,0)]:
    MID[s+' '+n]=m;FAR[s+' '+n]=fa
class GuardFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source in ('Ivory mask and carved ridges','Inlaid lenses'):
            explicit=[{'head':1.} for v in coords]
        elif source in ('Short canvas pack','Twin pack straps','Sprig on canvas flap','Side lacing and brass hooks'):
            explicit=[{'pack':1.} for v in coords]
        return super().make(name,source,coords,faces,col,closed,explicit)

COAT=profile([(175,49,49),(192,74,63),(219,87,74,0,1),(256,83,83,0,-5),(278,78,79,0,-4),
              (314,69,67),(336,66,61),(352,74,66),(392,97,81,0,4),(432,114,92,0,9),
              (475,123,101,0,11),(520,129,111,0,9),(560,130,113,0,9)])
def coat(a,t,d=0):
    w,h,_,y,_=COAT(t)
    q=4.4*puff(a*10/tau,(t-175)/68)+d
    z=t+max(0,(t-412)/148)**2*(31*max(0,-cos(a))**4-54*max(0,cos(a))**8+3*cos(a*7))
    k=ease((z-342)/103) # equivalent original waist-5 and downward units
    x=(w+q)*sin(a)*(1+.18*k)
    y=(y-(h+q)*cos(a))*(1+.32*k)
    # The hem is intentionally open, not capped across the thighs.
    return p(x,y,z)
def quilt(f,d):
    n='Quilted guard coat';N=18 if d==40 else 8
    ts=(175,192,218,250,278,314,336,352,392,432,475,515,548,560) if d==40 else (175,215,278,336,395,475,560)
    def shade(i,j):
        a=(j+.5)/N*10;b=((ts[i]+ts[i+1])*.5-175)/68
        k=min(abs(a+b-round(a+b)),abs(a-b-round(a-b)))
        return RED if k>.20 or d==120 else CRIMSON
    f.grid(n,n,[[coat(j*tau/N,t,1.2) for j in range(N)] for t in ts],shade,True,False)
    # Broad stitched binding follows the curved rear seat and raised split front.
    f.grid(n+' curved hem',n,[[coat(j*tau/N,t,2.7) for j in range(N)] for t in (550,560)],TRIM,True,False)
    if d==40:
        for i in range(10):
            for sign in (-1,1):
                tt=(181,220,260,300,340,380,420,460,500,543)
                rows=[[coat((i+sign*(t-175)/68)*tau/10+u,t,2.9) for u in (-.006,.006)] for t in tt]
                # Fine stitching represented by coherent dyed quilt patches, not all 20 raised paths.
                if i%5!=4:f.grid(n+' quilt seam '+str(i),n,rows,SEAM)
FRONT=profile([(0,0,-73,37),(.16,30,-65,53),(.33,50,-54,85),(.53,68,-39,122),
               (.65,76,-36,145),(.72,72,-42,155),(.87,42,-66,179),(1,0,-82,211)])
BACK=profile([(0,0,90,13),(.16,23,71,43),(.33,44,55,80),(.53,62,38,119),
              (.65,74,31,147),(.72,68,31,158),(.87,40,52,174),(1,0,58,183)])
def hood_at(a,t,h=0):
    x1,y1,z1,*_=FRONT(abs(a));x2,y2,z2,*_=BACK(abs(a))
    b=sin(t*pi);q=h+3.45*puff(a*4,t*3)
    x=x1+(x2-x1)*t+min(1,abs(a)*5)*(b*(6+4*sin(5*abs(a)))+q)
    y=y1+(y2-y1)*t
    z=z1+(z2-z1)*t-(q+b*6)*cos(a*pi)
    return p(copysign(x,a),y,z)
def hood(f,d):
    n='Open nape storm hood'
    # Both front and rear arches remain open; the lowered cheek returns are distinct.
    aa=(-1,-.87,-.72,-.65,-.53,-.33,-.16,0,.16,.33,.53,.65,.72,.87,1) if d==40 else (-1,-.72,-.46,0,.46,.72,1)
    tt=(0,.06,.33,.66,.94,1) if d==40 else (0,.24,.77,1)
    f.grid(n,n,[[hood_at(a,t,0) for a in aa] for t in tt],
           lambda i,j:TRIM if i in (0,len(tt)-2) else (RED if (i+j)%3 else CRIMSON))
    if d==40:
        f.grid(n+' lining',n,[[hood_at(a,t,-4) for a in aa] for t in (0,.5,1)],SCARF_DARK)
    for t in (0,1):
        f.grid(n+' hem'+str(t),n,[[hood_at(a,t,h) for a in aa] for h in (-4,1)],SEAM)
    # At the two tapered side returns the lining crosses only the cheek, not the rear opening.
    for s in (-1,1):
            rows=[]
            for v in (0,1):
                row=[]
                for u in ((0,.5,1) if d==40 else (0,1)):
                    q=hood_at(s*(.14+.52*u),.47,-3)
                    q.x*=1-.56*v;q.y+=6*v*U;q.z-=3*v*U
                    row.append(q)
                rows.append(row)
            f.grid(n+' cheek return '+str(s),n,rows,SCARF_DARK)

SPEC=profile([(50,.8,2,0,-63),(54,14,8,0,-64),(66,26,14,0,-64),(80,33,18,0,-64),
              (101,35,20,0,-63),(117,32,19,0,-62),(137,25,16,0,-59),
              (152,17,12,0,-56),(163,7,7,0,-54),(167,.7,3,0,-53)])
def mask_at(u,z,d=0):
    w,h,_,y,_=SPEC(z)
    return p(w*u,y-h*sqrt(max(0,1-u*u))-d,z)
def eye_z(u,v):
    t=min(1,max(0,(u-.15)/.73))
    return 115.6-15.5*t+(v-.5)*19.4*sin(t*pi)**.77
def face(f,d):
    if d==40:return # source sculpted ridges and true slits remain individually reduced
    # True apertures in a rigid head-bound mask, not a solid shell with painted eyes.
    n='Ivory mask and carved ridges'
    us=(0,.15,.515,.88,1)
    for s in (-1,1):
        for k in (0,1):
            rows=[]
            for t in (0,.5,1):
                rows.append([mask_at(s*u,eye_z(u,k)+(167-eye_z(u,k))*t if k else eye_z(u,k)-(eye_z(u,k)-50)*t) for u in us])
            f.grid(n+' half '+str(s)+str(k),n,rows,CREAM)
        for z in (81,94):
            vv=[mask_at(s*u,z-6*sin(pi*u),1.2) for u in (0,.46,.93)]
            # Broad ridge shading, within the accepted shell envelope.
            ribbon(f,n+' ridge'+str(s)+str(z),n,vv,1.8*U,BONE)
        n2='Inlaid lenses'
        corners=[mask_at(s*u,eye_z(u,v),-2.6) for u,v in ((.15,0),(.515,0),(.88,0),(.515,1))]
        f.make(n2+str(s),n2,corners,[(0,1,2),(0,2,3)],ENAMEL)
        q=mask_at(s*.515,eye_z(.515,.5),-1.6)
        f.make(n2+' pupil'+str(s),n2,[q+Vector((0,-.3,4)),q+Vector((3,-.3,0)),q+Vector((0,-.3,-4)),q+Vector((-3,-.3,0))],[(0,1,2,3)],EYE)
def bindings(f,d,s,side):
    n=side+' calf bindings';N=7 if d==40 else 5
    S=profile([(741,47,45,s*64,3),(755,39,42,s*64,4),(780,30,32,s*64,4),(802,25,26,s*64,4),
               (832,22,22,s*64,3),(846,23,22,s*64,3)])
    ts=(741,754,768,782,797,812,830,845) if d==40 else (741,770,802,845)
    def at(a,t):
        w,h,x,y,_=S(t)
        return p(x+(w+1.5)*sin(a),y-(h+1.5)*cos(a),t+3*sin(a+(t-741)/12))
    f.grid(n,n,[[at(j*tau/N,t) for j in range(N)] for t in ts],lambda i,j:CANVAS if i%2==0 else WRAP,True,False)
def foot(f,d,s,side):
    n=side+' studded boot';N=6 if d==40 else 4
    rows=[(819,20,20),(855,23,23),(891,26,32),(914,27,34)]
    shoe=[(-106,7,897),(-92,28,888),(-56,29,880),(-19,25,857),(9,25,866),(34,6,895)]
    if d==120:rows=[rows[j] for j in (0,3)];shoe=[shoe[j] for j in (0,1,3,5)]
    def at(x,y,z):return p(s*(64+x-.142*y),y+.142*x,z)
    f.grid(n+' shaft',n,[[p(s*(64+w*sin(j*tau/N)),3-h*cos(j*tau/N),z) for j in range(N)] for z,w,h in rows],LEATHER,True,True)
    N=6 if d==40 else 4
    def vamp(y,w,z,j):
        a=j*tau/N+pi/4
        return at(w*sin(a),y, z+(926-z)*(1-cos(a))/2 if d==40 else (926 if j in (1,2) else z))
    f.grid(n+' foot',n,[[vamp(y,w,z,j) for j in range(N)] for y,w,z in shoe],lambda i,j:SOLE if j in (1,2) else LEATHER,True,True)
    # All original studded boot surfaces are rigid-bound to the foot; floor is anchored below.
def far_details(f,s,side):
    n=side+' star pocket'
    def at(u,v,d=0):
        a=s*(.885+u/122)
        return coat(a,369+101*v-4*(u/69)**2,d+8+3.2*cos(u*pi/74))
    f.grid(n,n,[[at(u,v) for u in (-32,0,32)] for v in (0,1)],CRIMSON)
    f.grid(n+' flap',n,[[at(u,v,6) for u in (-35,0,35)] for v in (0,.35)],RED)
    for q in (0,pi/2):
        ps=[at(12*sin(q),.64+.16*cos(q),2),at(-12*sin(q),.64-.16*cos(q),2)]
        ribbon(f,n+' star'+str(q),n,ps,1.4*U,THREAD)
    n=side+' sawtooth cuff'
    S=profile([(388,42,45,139,-11),(426,45,47,148,-21)])
    def at(a,t):
        w,h,x,y,_=S(t);q=3.4*puff(a*5/tau,(t-188)/68)+4.2
        return p(s*(x+(w+q)*sin(a)),y-(h+q)*cos(a),t-16*sin(a)*min(1,max(0,(t-214)/182))-5*cos(a))
    N=5
    f.grid(n,n,[[at(j*tau/N,t) for j in range(N)] for t in (388,426)],TRIM,True,False)
def far_pack(f):
    n='Short canvas pack'
    # The source main block extends the full 170 pattern units. Preserve the
    # low mounting, not merely the lid island selected by naive decimation.
    # Perimeter runs around the x/z face then closes over the deep side.
    outline=[(-55,246),(55,246),(72.5,264),(72.5,398),(55,416),(-55,416),(-72.5,398),(-72.5,264)]
    f.grid(n,n,[[p(x,y,z) for x,z in outline] for y in (92,157)],OAT,True,True)
    f.grid(n+' curved cover',n,[[p(x,169-4*abs(x/66),z) for x in (-65,0,65)] for z in (251,307)],CREAM)
    f.grid(n+' lower patch',n,[[p(x,170,z) for x in (-55,0,55)] for z in (340,408)],CANVAS)

def trousers(f,s,side):
    n=side+' gathered trouser leg'
    S=profile([(456,42,45,s*48,7),(502,53,62,s*49,4,2.3),(548,57,65,s*55,4,2.8),
        (577,58,66,s*59,1,3),(616,63,69,s*66,-6,3.7),(642,67,70,s*67,-13,4.2),
        (663,62,68,s*67,-12,4.5),(685,58,62,s*65,-8,3),(697,51,53,s*63,-2,3.1),
        (712,45,49,s*63,3,4),(725,49,47,s*63,6,3.6),(744,35,32,s*64,5,1.3),(762,30,30,s*65,6,2.4)])
    def at(a,t):
        w,h,x,y,m=S(t)
        q=m*(cos(a*10+.006*t)+.43*sin(a*8-.009*t)+.23*sin(a*20-.02*t))
        x=x+(w+q)*sin(a);y=y-(h+q)*cos(a)
        u=exp(-((t-689)/63)**2)
        z=t+u*(8*sin(a*2+.057*t)+5*cos(a*3-.09*t))
        # Same tailored source clearance, with explicitly sampled knee rings so a
        # single far triangle cannot bridge hip directly into the unweighted shin.
        x=62*s+(x-62*s)*(.92-.18*ease((926-z-295)/95))
        y*=1-.28*ease((926-z-298)/97)
        return p(x,y,z)
    ts=(456,548,645,710,762);N=5
    f.grid(n,n,[[at(j*tau/N,t) for j in range(N)] for t in ts],HOSE,True,True)

def far_scarf(f):
    n='Folded wool scarf';N=5
    # Four folds read as layered strips in the one close-fitted collar.
    rows=[(145,57,62,-4),(160,67,72,-3),(181,72,77,-3),(190,62,69,-4)]
    f.grid(n,n,[[p(w*sin(j*tau/N),y-h*cos(j*tau/N),z+26+4*sin(2*j*tau/N)) for j in range(N)] for z,w,h,y in rows],
           lambda i,j:SCARF_DARK if i==1 else SCARF,True,False)
    n='Twin pack straps'
    for s in (-1,1):
        f.grid(n+str(s),n,[[p(s*36+h,180,z) for h in (-8,8)] for z in (306,423)],CANVAS)
        f.make(n+' buckle'+str(s),n,[p(s*36+h,182,z) for h,z in ((-9,352),(9,352),(9,370),(-9,370))],[(0,1,2,3)],BIND)

def mid_lacing(f):
    n='Side lacing and brass hooks'
    for s in (-1,1):
        for k in (-1,1):
            # Two explicit diagonal laces with original eyelet positions.
            rows=[]
            for j in range(6):
                z=274+21*j;y=124+21*k*(-1)**j
                q=p(s*75,y,z)
                rows.append([q+Vector((0,-1.3*U,0)),q+Vector((0,1.3*U,0))])
                f.make(n+' hook'+str(s)+str(k)+str(j),n,
                       [q+Vector((0,h*U,v*U)) for h,v in ((-3,0),(0,3),(3,0),(0,-3))],[(0,1,2,3)],GOLD)
            f.grid(n+' cord'+str(s)+str(k),n,rows,SCARF_DARK)

def far_harness(f):
    n='Cross brace harness'
    for s in (-1,1):
        pts=[(62,-64,316),(57,-86,269),(51,-81,235),(53,-53,198),(64,-11,185),(67,26,190),(57,58,209),(18,92,266)]
        f.grid(n+str(s),n,[[p(s*(x+h),y,z) for h in (-9,9)] for x,y,z in pts],CANVAS)
    f.grid(n+' chest',n,[[p(x,-100+.005*x*x,z) for x in (-49.5,0,49.5)] for z in (243,256)],CANVAS)
    n='Waist strap';N=8
    f.grid(n,n,[[coat(j*tau/N,334+11*cos(j*tau/N)+t,7.5) for j in range(N)] for t in (-6,6)],BIND,True,False)
    n='Bone toggles'
    for t in (220,263,302,358):
        q=coat(0,t,11)
        f.make(n+str(t),n,[q+Vector((x,0,z))*U for x,z in [(-20,-4),(20,-4),(20,4),(-20,4)]],[(0,1,2,3)],CREAM)
    n='Side lacing and brass hooks'
    for s in (-1,1):
        pts=[p(s*75,124+21*(-1)**j,274+21*j) for j in (0,1,4,5)]
        # Reproduce narrow side lacing without detached beads.
        f.grid(n+str(s),n,[[v+Vector((0,j*1.1*U,0)) for j in (-1,1)] for v in pts],SCARF_DARK)
def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=GuardFit(rig,old);quilt(fit,d);hood(fit,d);face(fit,d)
    skip={'Quilted guard coat','Open nape storm hood'}
    if d==40:mid_lacing(fit);skip.add('Side lacing and brass hooks')
    for s,side in ((1,'Left'),(-1,'Right')):
        bindings(fit,d,s,side);skip.add(side+' calf bindings')
        if d==120:
            trousers(fit,s,side);foot(fit,d,s,side);far_details(fit,s,side)
            skip|={side+' '+n for n in ('studded boot','star pocket','sawtooth cuff','gathered trouser leg')}
    if d==120:far_pack(fit);far_scarf(fit);far_harness(fit);skip|={'Ivory mask and carved ridges','Inlaid lenses','Cross brace harness','Waist strap','Bone toggles','Side lacing and brass hooks','Folded wool scarf','Twin pack straps','Short canvas pack'}
    parts=fit.parts;caps=MID if d==40 else FAR
    for o in old:
        name=o.name
        if name in skip or not caps.get(name):
            bpy.data.objects.remove(o,do_unlink=True);continue
        if d==40:
            components(o,limit=.008 if name in ('Ivory mask and carved ridges','Inlaid lenses','Bone toggles','Short canvas pack') or name.endswith(('star pocket','crescent')) else .025)
        else:
            if name.endswith('crescent'):hull(o,rig)
            elif name=='Nape and speckled head':components(o,limit=.023)
            elif name=='Folded wool scarf':components(o,limit=.027)
            elif name in ('Twin pack straps','Front opening and lower lining'):components(o,limit=.018)
            else:components(o,largest_only=True)
        reduce(o,caps[name]);normalize(o);o.data.validate();o.data.calc_loop_triangles()
        if d==120 and name.endswith('crescent'):
            color=o.data.color_attributes.get('Color')
            for v in color.data:v.color=(*VIOLET,1.)
        o['source_section']=name
        print('PART',d,name,len(o.data.loop_triangles),flush=True);parts.append(o)
    # Anchor the rebuilt sole at its actual rest ground after shape sampling/reduction.
    for side in ('Left','Right'):
        group=[o for o in parts if o['source_section']==side+' studded boot']
        floor=min((o.matrix_world@v.co).z for o in group for v in o.data.vertices)
        for o in group:
            iv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co;q.z-=floor;v.co=iv@q
            o.data.update()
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
    mesh=bpy.context.object;mesh.name=f'411 distance {d}m opaque'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in (rig,mesh):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'411.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
