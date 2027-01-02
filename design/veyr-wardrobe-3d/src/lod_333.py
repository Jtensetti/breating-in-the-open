"""333 On the Way to the Harvest Festival — purpose-built weighted distance shells.

Olive gathered skirt, striped apron and its patch pocket retain individually
fitted scalloped profiles; mustard festival tailoring and tied copper curls
survive at both tiers. The original four amber vanes remain independent.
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
from finish_fox import ease,chain
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/333.glb';EXPECTED='720aa9fd061ef6926e5c73de36b0a2965bd327d6da65e36386c614da944b3c32'
U=1290/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def c(h):
    rgb=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb)
SAFFRON,EDGE,SUN=map(c,('ca791c','8d4617','f1bb53'))
FLAX,CREAM,MADDER=map(c,('ddbc91','f9dfae','b55135'))
GREEN,LEAF,BUD=map(c,('676727','3d5429','dd5018'))
OAK,SOLE,CORD,GOLD=map(c,('6b3f2a','412a20','bf8246','bb8545'))
HAIR,GLINT,SKIN=map(c,('9a3816','d86a26','e5a078'))
MID={'Centre buttons':80,'Cheeks and nose bridge':210,'Cream underblouse':80,'Curled crown':235,'Neck':36,'Petticoat':70,'Smile and eyes':225,'Woven waistband':70,'Wrapped knot':150}
FAR={'Centre buttons':8,'Cheeks and nose bridge':44,'Cream underblouse':16,'Curled crown':42,'Neck':6,'Petticoat':24,'Smile and eyes':14,'Woven waistband':6,'Wrapped knot':26}
for side in ('Left','Right'):
    for key,mid,far in [('back embroidery',68,8),('bound slot',95,14),('ear',66,4),('feelers',80,12),('festival sleeve',210,40),('flower spray',66,10),('hand',115,26),('knotted laces',40,4),('side clasps',95,12),('side straps',80,8),('wrist flower',40,4)]:
        MID[side+' '+key]=mid;FAR[side+' '+key]=far

class FestivalFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source in ('Gathered skirt','Striped apron','Square patch pocket','Petticoat'):
            explicit=[]
            for v in coords:
                x,y,z=Vector(v)/U
                if z>=517:
                    explicit.append(chain(['hips','spine','chest'],(z-507)/91));continue
                t=math.atan2(x,-y)*8/tau%8;j=math.floor(t);q=t-j
                low=ease((356-z)/97);reach=ease((517-z)/69)
                weights={'hips':1-reach}
                for h,w in ((j%8,1-q),((j+1)%8,q)):
                    weights['hem_'+str(h)]=reach*w*(1-low);weights['edge_hem_'+str(h)]=reach*w*low
                explicit.append({k:v for k,v in weights.items() if v>0})
        return super().make(name,source,coords,faces,col,closed,explicit)

def skirt_pt(a,t,h=0):
    wave=sin(a*16+.38*t)
    r=(2+7*t)*wave+2*t*cos(7*a)+h
    return p((89+71*t+r)*sin(a),-(74+43*t+r)*cos(a),529-334*t+t*(4*wave+5*cos(3*a)))
def apron_pt(a,t,h=0):
    r=12+h+2.6*cos(a*38)-min(12,max(0,12-160*t))
    return skirt_pt(a,.045+.757*t-.178*t*a*a,r)
def skirts(f,d):
    n='Gathered skirt';N=24 if d==40 else 10
    ts=(0,.16,.37,.59,.79,.95,1) if d==40 else (0,.33,.95,1)
    f.grid(n,n,[[skirt_pt(j*tau/N,t) for j in range(N)] for t in ts],lambda i,j:c('c1a556') if i==len(ts)-2 else c('716d2a') if j%4==0 else GREEN,True,False)
    n='Striped apron';N=20 if d==40 else 8
    ts=(0,.10,.31,.57,.84,.955,1) if d==40 else (0,.20,.955,1)
    # True warp direction: alternating vertical madder and flax, matching
    # the concept and the approved close export; outer hem remains cream.
    f.grid(n,n,[[apron_pt(-.8+1.6*j/N,t) for j in range(N+1)] for t in ts],lambda i,j:CREAM if i==len(ts)-2 else ((MADDER,CREAM,FLAX,CREAM)[j%4] if d==40 else (MADDER,FLAX)[j%2]))
    n='Square patch pocket';N=6 if d==40 else 1
    ts=(.245,.27,.39,.47,.495) if d==40 else (.245,.29,.495)
    def q(t,j):return apron_pt(-.717+.576*j/N,t,.5+7*sin(pi*j/N)+2.4)
    f.grid(n,n,[[q(t,j) for j in range(N+1)] for t in ts],lambda i,j:CREAM if i in (0,len(ts)-2) else c('c8a47a'))
    if d==40:
        n='Gathered skirt'
        for i in range(24):
            a=i*tau/24
            pts=[skirt_pt(a,.925,2),skirt_pt(a+.036,.91,2),skirt_pt(a+.059,.89,2)]
            ribbon(f,n+' stem'+str(i),n,pts,1.4*U,c('e9cb74'))

def shoes(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' ribbed stocking'
    rows=[(60,22,25),(90,21,24),(120,24,28),(166,30,34),(209,28,30),(261,31,34),(321,37,42),(411,44,55),(458,41,49)]
    if d==120:rows=[rows[j] for j in (0,2,5,8)]
    N=10 if d==40 else 4
    def at(a,z,w,h):
        i=ease((z-192)/60)
        return p((s*49+w*sin(a))*(1-.23*i),-h*cos(a)*(1-.29*i),z)
    f.grid(n,n,[[at(j*tau/N,z,w,h) for j in range(N)] for z,w,h in rows],lambda i,j:c('b48d62') if j%3 else c('ccb18e'),True,False)
    n=side+' ankle boot';rows=[(0,30,63,-29),(10,35,67,-29),(26,34,64,-28),(44,28,42,-10),(64,26,30,-2),(86,27,30,-1)]
    if d==120:rows=[rows[j] for j in (0,1,3,5)]
    N=10 if d==40 else 4
    def shoe(a,z,w,h,y):
        x=w*sin(a);y=y-h*cos(a);return p(s*(49+x-y*.12),y+x*.12,z)
    f.grid(n,n,[[shoe(j*tau/N,z,w,h,y) for j in range(N)] for z,w,h,y in rows],lambda i,j:SOLE if i==0 else OAK,True,True)

def jacket(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' mustard jacket'
    rows=[(506,107,94),(520,102,90),(539,88,78),(565,81,69),(604,82,66),(658,91,63),(690,88,57),(704,80,54),(720,46,43),(745,42,44)]
    if d==120:rows=[rows[j] for j in (0,3,6,9)]
    N=12 if d==40 else 5
    def pt(t,z,w,h,r=0):
        cut=.014+max(0,(560-z)/60)**1.9*.83+max(0,(z-663)/85)**1.13*.89
        a=s*(cut+(pi-cut)*t)
        return p((w+r)*sin(a),-(h+r)*cos(a),z)
    f.grid(n,n,[[pt(j/N,z,w,h) for j in range(N+1)] for z,w,h in rows],SAFFRON)
    ribbon(f,n+' binding',n,[pt(0,z,w,h,2) for z,w,h in rows],1.6*U,SUN)

def hair(f,d):
    n='Curled crown'
    N=16 if d==40 else 6
    # Close scalp opening has a scalloped fringe and extends to the nape;
    # separate gathered knot is not swallowed by a cap enclosing the face.
    ts=(.035,.18,.37,.57,.79,1) if d==40 else (.05,.38,.72,1)
    def cap(a,t):
        b=.04+(1.94-.97*cos(a)+.11*sin(5*a))*t
        r=1.19+.03*cos(7*a)*sin(pi*t/2)
        return p(r*59*sin(a)*sin(b),5-r*69*cos(a)*sin(b),819+1.14*76*cos(b)+4*sin(a*7)*sin(pi*t))
    f.grid(n,n,[[cap(j*tau/N,t) for j in range(N)] for t in ts],lambda i,j:GLINT if (i+j)%5==0 else HAIR,True,False)
    if d==40:
        # The curved cap carries ten low scalloped ringlets rather than torn
        # disconnected decimation remnants; every ringlet follows this fringe.
        for j in range(18):
            a=tau*j/10 if j<10 else tau*(j-10)/8+.17;v=cap(a,.79+(.07 if j%2 else 0) if j<10 else .46+.06*(j%2));normal=Vector((sin(a),-cos(a),.25)).normalized();u=normal.cross(Vector((0,0,1))).normalized();w=normal.cross(u).normalized()
            radius=(10.5+2*sin(2.8*j))*U;ring=[v+radius*(u*cos(k*tau/5)+w*sin(k*tau/5)) for k in range(5)]
            f.make(n+' curl'+str(j),n,[v+normal*radius*.70,*ring],[(0,1+k,1+(k+1)%5) for k in range(5)],GLINT if j%4==0 else HAIR)
    # Explicit rear knot and green narrow bow/tails, fit to separate old skin controls.
    n='Wrapped knot';N=10 if d==40 else 6
    rows=[(798,16,20,78),(809,38,38,80),(829,48,42,79),(850,34,35,76),(864,14,16,77)]
    if d==120:rows=[rows[j] for j in (0,2,4)]
    f.grid(n+' bun',n,[[p(w*sin(j*tau/N),y+h*cos(j*tau/N),z) for j in range(N)] for z,w,h,y in rows],lambda i,j:GLINT if j%4==0 else HAIR,True,False)
    for s in (-1,1):
        pts=[p(0,106,805),p(s*28,111,810),p(s*22,112,792),p(0,104,806),p(s*10,100,771),p(s*18,107,740)]
        if d==120:pts=[pts[j] for j in (0,1,3,5)]
        ribbon(f,n+' bow'+str(s),n,pts,3.8*U,c('697238'))

def far_face(f):
    n='Smile and eyes'
    for s in (-1,1):
        f.make(n+' sclera'+str(s),n,[p(s*9,-59,819),p(s*20,-64,825),p(s*33,-55,819),p(s*20,-65,814)],[(0,1,2,3)],CREAM)
        f.make(n+' iris'+str(s),n,[p(s*15,-65,819),p(s*22,-67,824),p(s*28,-61,819),p(s*22,-65,815)],[(0,1,2,3)],c('301a17'))
    f.make(n+' smile',n,[p(-22,-59,789),p(0,-65,783),p(22,-59,789),p(0,-65,786)],[(0,1,2,3)],c('7c3123'))

def socket(f,s):
    side='Left' if s>0 else 'Right';n=side+' bound slot'
    f.grid(n,n,[[p(s*(47+r*14*sin(j*tau/6)),89,660+r*25*cos(j*tau/6)) for j in range(6)] for r in (.64,1)],GOLD,True,False)
    for j in (0,1):
        x0=47-4*j;z0=669-17*j
        root=f.rig.matrix_world@f.rig.data.bones[('fore_root' if j==0 else 'hind_root')+('.L' if s>0 else '.R')].head_local*1000
        start=p(s*x0,89,z0)
        f.make(n+' hinge'+str(j),n,[start+Vector((-4,0,-4)),start+Vector((4,0,-4)),root+Vector((4,0,0)),root+Vector((-4,0,0))],[(0,1,2,3)],GOLD)

def hand_reduce(ob,cap):
    # The plate's touch-clasp action needs the distal finger contact contour.
    # Bias reduction toward palm and noncontact regions, not the source fingertips.
    g=ob.vertex_groups.new(name='temporary distal preservation')
    for v in ob.data.vertices:
        q=ob.matrix_world@v.co;z=q.z*1000/U
        s=1 if ob.name.startswith('Left') else -1
        distance=(q*1000/U-Vector((s*135,-19,367))).length
        w=.02+.98*ease((distance-1.6)/13)
        g.add([v.index],w,'REPLACE')
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Finger contour preservation','DECIMATE');mod.ratio=cap/len(ob.data.loop_triangles);mod.use_collapse_triangulate=True;mod.vertex_group=g.name;mod.vertex_group_factor=8 if cap>=30 else 5
    bpy.ops.object.modifier_move_up(modifier=mod.name);bpy.ops.object.modifier_apply(modifier=mod.name)
    ob.vertex_groups.remove(ob.vertex_groups['temporary distal preservation']);ob.data.update();ob.data.calc_loop_triangles()

def hand_parts(ob,d):
    # The close hand contains six disconnected, individually sculpted shells.
    # Allocate actual triangles to each shell rather than allowing all of the
    # decimation allowance to collapse the wrist/palm while protecting tips.
    import bmesh
    n=ob.name;bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
    bm.verts.index_update();groups=[];seen=set()
    for v in bm.verts:
        if v in seen:continue
        q=[v];seen.add(v)
        for w in q:
            for e in w.link_edges:
                u=e.other_vert(w)
                if u not in seen:seen.add(u);q.append(u)
        pp=[ob.matrix_world@v.co*1000 for v in q];groups.append((set(v.index for v in q),max(v.z for v in pp),min(v.y for v in pp),sum(v.y for v in pp)/len(pp)))
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    out=[]
    for k,(ids,z,y,cy) in enumerate(groups):
        part=ob.copy();part.data=ob.data.copy();part.name=n+' shell '+str(k);bpy.context.scene.collection.objects.link(part)
        bm=bmesh.new();bm.from_mesh(part.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in ids],context='VERTS');bm.to_mesh(part.data);bm.free();part.data.update();part.data.calc_loop_triangles()
        touch=(z<600 and -38<cy<-24)
        if z>640:cap=42 if d==40 else 16
        elif y<-67:cap=16 if d==40 else 4
        elif touch:cap=36 if d==40 else 14
        else:cap=18 if d==40 else 4
        if touch:hand_reduce(part,cap)
        else:reduce(part,cap)
        normalize(part);part.data.validate();part.data.calc_loop_triangles()
        if len(part.data.loop_triangles):part['source_section']=n;out.append(part)
        else:bpy.data.objects.remove(part,do_unlink=True)
    print('HAND SHELLS',n,d,[len(q.data.loop_triangles) for q in out],flush=True)
    return out

def hardware(f,s,d):
    n=('Left' if s>0 else 'Right')+' side clasps'
    src=f.byname[n];coords=[src.matrix_world@v.co*1000 for v in src.data.vertices]
    for z in (552,579,606):
        cloud=[q for q in coords if abs(q.z/U-z)<12]
        if z==552:
            # Original distal stud points on the approved close silhouette,
            # selected by the plate's existing clasp-reach pose analysis.
            q0=Vector((87.42,-101.52,780.79) if s>0 else (-89.10,-99.62,782.51))
            tip=min(cloud,key=lambda q:(q-q0).length)
        else:tip=min(cloud,key=lambda q:q.y)
        centroid=sum(cloud,Vector())/len(cloud)
        corner=[]
        N=8 if d==40 else 4
        for j in range(N):
            dx,dz=cos(tau*j/N),sin(tau*j/N)
            corner.append(max(cloud,key=lambda q:dx*(q.x-centroid.x)+dz*(q.z-centroid.z)-.04*abs(q.y-centroid.y)))
        corner=list(dict.fromkeys(tuple(x) for x in corner));N=len(corner)
        f.make(n+' stud'+str(z),n,[tip,*corner],[(0,i+1,(i+1)%N+1) for i in range(N)],GOLD)

def feelers(f,s):
    n=('Left' if s>0 else 'Right')+' feelers'
    for j in range(2):
        pts=[(35,-32,864),(53,-41,896-12*j),(80,-39,919-31*j),(119+16*j,-13,903-38*j)]
        ribbon(f,n+' arch'+str(j),n,[p(s*x,y,z) for x,y,z in pts],[2.5*U,1.9*U,1.5*U,1.3*U],c('9c5424'))

def sprays(f,s,d):
    side='Left' if s>0 else 'Right';src=side+' mustard jacket'
    from mathutils.bvhtree import BVHTree
    parts=[o for o in f.parts if o.get('source_section')==src]
    obs=parts[0];obs.data.calc_loop_triangles();tree=BVHTree.FromPolygons([obs.matrix_world@v.co*1000 for v in obs.data.vertices],[tuple(t.vertices) for t in obs.data.loop_triangles],all_triangles=True)
    for back in (False,True):
        n=side+(' back embroidery' if back else ' flower spray')
        def q(x,z):
            original=p(s*x,0,z);origin=Vector((original.x,500 if back else -500,original.z));ray=Vector((0,-1 if back else 1,0));hit=tree.ray_cast(origin,ray)[0]
            return (hit if hit else p(s*x,67 if back else -61,z))-ray*2.7
        stemx=13 if back else 39
        basez=548 if back else 621;topz=690 if back else 683
        pts=[q(stemx+(3 if back else -10)*t,basez+(topz-basez)*t) for t in (0,.5,1)]
        ribbon(f,n+' stem',n,pts,1.8*U,LEAF)
        for j in range(2):
            z=basez+(topz-basez)*(.25+.26*j);x=stemx+(3 if back else -10)*(.25+.26*j);tip=x+10*(1 if j%2 else -1)
            f.make(n+' leaf'+str(j),n,[q(x,z),q(tip,z+12),q(x,z+7)],[(0,1,2)],LEAF)
        x=stemx+(3 if back else -10);z=topz
        f.make(n+' blossom',n,[q(x,z-8),q(x-8,z),q(x,z+9),q(x+8,z)],[(0,1,2,3)],BUD)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=FestivalFit(rig,old);skirts(fit,d);hair(fit,d)
    skip={'Gathered skirt','Striped apron','Square patch pocket','Curled crown','Wrapped knot'}
    for s,side in ((1,'Left'),(-1,'Right')):
        shoes(fit,s,d);jacket(fit,s,d);hardware(fit,s,d)
        skip|={side+' ankle boot',side+' ribbed stocking',side+' mustard jacket',side+' side clasps'}
    if d==120:
        far_face(fit);skip.add('Smile and eyes')
        for s,side in ((1,'Left'),(-1,'Right')):
            socket(fit,s);feelers(fit,s);sprays(fit,s,d)
            n=side+' knotted laces'
            for v in (-1,1):ribbon(fit,n+str(v),n,[p(s*(49+v*11+5),-62,46),p(s*(49-v*11+5),-48,57)],2*U,CORD)
            skip.add(n)
            skip|={side+' bound slot',side+' feelers',side+' side clasps',side+' back embroidery',side+' flower spray'}
            n=side+' wrist flower';fit.make(n,n,[p(s*126,-49,481),p(s*132,-54,499),p(s*138,-50,481),p(s*132,-53,486)],[(0,1,2,3)],BUD);skip.add(n)
    parts=fit.parts;wings=[];caps=MID if d==40 else FAR
    for o in old:
        name=o.name
        if name.endswith('wing'):
            membrane(o,d);wings.append(o);continue
        if name in skip or not caps.get(name):
            bpy.data.objects.remove(o,do_unlink=True);continue
        if name.endswith(' hand'):
            parts.extend(hand_parts(o,d));bpy.data.objects.remove(o,do_unlink=True);continue
        if d==40:
            components(o,limit=.008 if name.endswith(('clasps','straps')) or name in ('Smile and eyes','Curled crown') else .015)
        else:
            if name.endswith('hand'):components(o,limit=.008)
            elif name.endswith(('clasps','straps','feelers','flower spray','back embroidery','knotted laces','wrist flower')) or name=='Centre buttons':components(o,limit=.001)
            else:components(o,largest_only=True)
        reduce(o,caps[name])
        normalize(o);o.data.validate();o.data.calc_loop_triangles()
        if not len(o.data.loop_triangles):bpy.data.objects.remove(o,do_unlink=True);continue
        o['source_section']=name
        print('PART',d,name,len(o.data.loop_triangles),flush=True);parts.append(o)
    if d==120:
        from mathutils.bvhtree import BVHTree
        head=next(o for o in parts if o['source_section']=='Cheeks and nose bridge')
        tree=BVHTree.FromPolygons([head.matrix_world@v.co for v in head.data.vertices],[tuple(t.vertices) for t in head.data.loop_triangles],all_triangles=True)
        for o in parts:
            if o['source_section']!='Smile and eyes':continue
            for v in o.data.vertices:
                q=o.matrix_world@v.co;hit,norm,idx,dist=tree.ray_cast(Vector((q.x,-1,q.z)),Vector((0,1,0)))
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
    mesh=bpy.context.object;mesh.name=f'333 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,*wings]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'333.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
