"""312 Glacier Pilot: separately skinned distance cuts with four UV-fit membranes.

Preserve each wing's own bone chain, transparent atlas and material; replace the
tiny far garment islands with explicit low-spoke geometry and broad webbing.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy
from mathutils import Vector,Matrix
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_231 import Millimetres
from lod_112 import components,reduce,hull,normalize
from lod_211 import uv_project
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/312.glb'
EXPECTED='dbfaf345c94e6045680bb3bf528ff6d2fb0509b0a418dc4b80c0b2308775f74f'
U=1800/913
def p(x,y,z):return Vector((x*U,y*U,(926-z)*U))
RED=(.356,.0369,.0152); DARKRED=(.17,.022,.012); COPPER=(.266,.032,.0085); RUST=(.38,.068,.018)
SKIN=(.604,.235,.105); GOLD=(.716,.283,.0185); TAN=(.799,.565,.314); CREAM=(.905,.679,.361); LEATHER=(.067,.033,.022); STRAP=(.135,.063,.033); OCHRE=(.651,.323,.087); SADDLE=(.072,.04,.023)
MID={'Central ladder buckle':24,'Centre back webbing':32,'Chest pouch anchors':18,'Dark saddle seat':68,
'Diamond quilted flight coat':360,'Eyes and pollen dots':130,'Fringed scarf end':110,'Front pouch':155,
'Gold flight harness':155,'Neck and face':285,'Pouch lid and fastening':140,'Right thigh cargo pocket':95,
'Rolled storm scarf':205,'Sensory antennae':150,'Smile':68,'Windswept copper hair':360}
FAR={'Central ladder buckle':8,'Centre back webbing':10,'Chest pouch anchors':0,'Dark saddle seat':16,
'Diamond quilted flight coat':62,'Eyes and pollen dots':28,'Fringed scarf end':14,'Front pouch':42,
'Gold flight harness':42,'Neck and face':60,'Pouch lid and fastening':24,'Right thigh cargo pocket':10,
'Rolled storm scarf':40,'Sensory antennae':32,'Smile':8,'Windswept copper hair':58}
for s in ('Left','Right'):
 for part,mid,far in [('cuff',70,12),('hand',100,20),('ochre flight trousers',205,38),
  ('padded sleeve',220,30),('reinforced wing apertures',75,14),('side closures',75,12),
  ('tall boot and crossed straps',210,38)]:
    MID[s+' '+part]=mid;FAR[s+' '+part]=far

def membrane(ob,d):
    old=ob.data;uv=old.uv_layers.active;lookup={}
    for l in old.loops:
        u,v=uv.data[l.index].uv
        lookup[(round(u*4),round(v*18))]=(l.vertex_index,(u,v))
    assert len(lookup)==95,(ob.name,len(lookup))
    rows=[0,1,3,5,7,9,11,13,15,17,18] if d==40 else [0,1,3,5,8,11,14,18]
    cols=list(range(5)) if d==40 else [0,2,4]
    remap=[lookup[c,r] for r in rows for c in cols];n=len(cols);faces=[]
    for j in range(len(rows)-1):
        for i in range(n-1):
            a=j*n+i; faces.extend([(a,a+1,a+n+1),(a,a+n+1,a+n)])
    gn=[g.name for g in ob.vertex_groups]
    weights=[[(g.group,g.weight) for g in old.vertices[k].groups] for k,uv in remap]
    mesh=bpy.data.meshes.new(ob.name+' sampled membrane');mesh.from_pydata([old.vertices[k].co+Vector((0,.004*min(1,r/3) if d==120 and 'lesser' in ob.name else 0,0)) for (k,_),r in zip(remap,[r for r in rows for c in cols])],[],faces);mesh.update()
    mesh.materials.append(old.materials[0]);uv=mesh.uv_layers.new(name='UVMap')
    for f in mesh.polygons:
        f.use_smooth=True
        for i in f.loop_indices:uv.data[i].uv=remap[mesh.loops[i].vertex_index][1]
    ob.data=mesh
    for name in gn:ob.vertex_groups.new(name=name)
    for i,groups in enumerate(weights):
        for g,w in groups:
            if w>0:ob.vertex_groups[g].add([i],w,'REPLACE')
    normalize(ob);mesh.calc_loop_triangles()
    ob['source_sections']=json.dumps({1:ob.name})
    # original material is double-sided alpha BLEND; keep the packed image.
    print('MEMBRANE',ob.name,d,len(mesh.loop_triangles),flush=True)

class Fit(Millimetres):
 def make(self,name,source,*args,**kwargs):
    ob=super().make(name,source,*args,**kwargs);ob['source_section']=source;return ob

def ribbon(f,name,src,points,width,col,n=2):
    rows=[]
    for i,pos in enumerate(points):
        pos=Vector(pos);direction=Vector(points[min(i+1,len(points)-1)])-Vector(points[max(0,i-1)])
        v=direction.cross(Vector((0,1,0))).normalized()
        if v.length<.05:v=direction.cross(Vector((1,0,0))).normalized()
        w=width[i] if isinstance(width,list) else width
        rows.append([pos-v*w,pos+v*w])
    return f.grid(name,src,rows,col)
def antennae(f,d):
    name='Sensory antennae'
    js=range(4) if d==40 else (0,2)
    for s in (-1,1):
        for j in js:
            x,y,z=[(78,99,19),(91,106,38),(91,91,57),(76,77,79)][j]
            pts=[p(s*32,14,54),p(s*(39+2*j),40,45+5*j),p(s*(52+3*j),63,29+9*j),p(s*(64+3*j),y-13,17+11*j),p(s*x,y,z+3*s)]
            ribbon(f,name+str(s)+str(j),name,pts,[3.2,2.7,2.5,2.2,2.0],RUST if j in (0,2) else DARKRED)
            # Crossed flat ribbons remain visible in profile; omit costly pollen beads.
            rows=[]
            for point,r in zip(pts,(3.2,2.7,2.5,2.2,2)):
                rows.append([point+Vector((0,-r,0)),point+Vector((0,r,0))])
            if d==40:f.grid(name+' profile'+str(s)+str(j),name,rows,COPPER)

def far_harness(f):
    name='Gold flight harness'
    for s in (-1,1):
        for j,(coords,w) in enumerate([
          ([(7,-84,239),(22,-81,220),(36,-72,202),(47,-63,187),(59,-46,172),(64,-28,162)],16),
          ([(64,-28,162),(67,0,155),(67,38,172),(62,53,190)],16),
          ([(43,59,170),(25,66,201),(6,75,232)],13)]):
            ribbon(f,name+str(s)+str(j),name,[p(s*x,y,z) for x,y,z in coords],w,GOLD)
    ribbon(f,name+' central',name,[p(0,-85,233),p(0,-84,247),p(0,-79,265),p(0,-74,286)],19,GOLD)
    name='Centre back webbing'
    ribbon(f,name,name,[p(0,69,231),p(0,71,256),p(0,66,280),p(0,59,344),p(0,63,361)],16,GOLD)

def far_hair(f):
    n='Windswept copper hair'
    # Build swept cap closed surface, leaving the face exposed; ears are in the near-face component.
    rows=[(11,10,26,2),(27,34,48,3),(43,44,55,14),(65,42,37,29),(88,35,29,30),(112,15,14,23)]
    f.grid(n+' cap',n,[[p(w*sin(j*tau/6),y-h*cos(j*tau/6),z) for j in range(6)] for z,w,h,y in rows],
        lambda i,j:COPPER if j%2 else RUST,True,True)
    # Thin swept-back locks follow the source crown, distinct from the cap.
    for s in (-1,1):
        ribbon(f,n+' lock'+str(s),n,[p(s*16,-44,37),p(s*30,-26,25),p(s*42,20,40),p(s*51,65,56),p(s*38,82,63)],[12,14,13,9,2],COPPER)
def boot_geo(f,s,d):
    name=('Left' if s>0 else 'Right')+' tall boot and crossed straps'
    if d==120:
        # Continuous low-spoke shaft and shoe: the sole and forward toe are
        # retained, unlike component-only reduction of the ankle shaft.
        rows=[(0,-224,73,53,35),(38,-221,78,59,45),(92,-125,69,55,47),(248,-44,45,40,40),(452,-69,76,64,63)]
        rr=[]
        for z,front,back,wf,wb in rows:
            rr.append([(s*(118+wf*(1 if i else -1)-.117*front),front,z) for i in range(2)]+[(s*(118+wb*(1 if i else -1)-.117*back),back,z) for i in (1,0)])
        f.grid(name,name,rr,lambda i,j:LEATHER if i not in (2,3) else STRAP,True,True)
        return
    from m312 import profile
    profile_=profile([(693,32,35,s*60,1),(718,31,34,s*60,1),(751,28,30,s*60,1),(794,19,22,s*60,0),(822,20,22,s*60,0),(854,24,26,s*60,-3),(885,25,31,s*60,-5),(898,26,34,s*60,-6)])
    def shaft(t,a,d=0):
        w,h,x,y,_=profile_(t);return p(x+(w+d)*sin(a),y-(h+d)*cos(a),t)
    n=10
    f.grid(name+' shaft',name,[[shaft(t,j*tau/n) for j in range(n)] for t in (693,714,750,794,822,854,898)],LEATHER,True,True)
    # Actual articulated toe and heel contour, low ankle ring nearest original weight.
    rows=[(-113,5,904,925),(-101,23,890,925),(-70,31,884,925),(-29,25,864,916),(0,24,871,916),(26,16,886,917)]
    n=6
    f.grid(name+' foot',name,[[p(s*(60+w*sin(j*tau/n)-.117*y),y+.116*w*sin(j*tau/n),
        top+(bottom-top)*(1-cos(j*tau/n))*.5)-Vector((0,0,2)) for j in range(n)] for y,w,top,bottom in rows],LEATHER,True,True)
    for k,t in enumerate((721,795,848)):
        n=8
        f.grid(name+' wrap'+str(k),name,[[shaft(t+7*sin(j*tau/n+.06*t)+r,j*tau/n,3.8) for j in range(n)] for r in (-5,5)],STRAP,True,False)
def mid_coat(f):
    from m312 import profile
    n='Diamond quilted flight coat'
    guide=profile([(149,32,31,0,2),(158,59,46,0,1),(173,96,55,0,2),(184,99,59,0,1),(207,92,64,0,-1),
      (239,85,69,0,-5),(264,77,64,0,-2),(284,70,58,0,-1),(310,65,56,0,0),(341,64,54,0,1),
      (368,69,59,0,3),(391,78,66,0,3),(410,86,74,0,4),(437,95,82,0,6)])
    def point(t,u,d=0):
        w,h,x,y,_=guide(t);split=.011+.106*max(0,(t-384)/53);a=split+u*(tau-2*split)
        r=d+5.4*abs(sin(pi*(a*10/tau+(t-161)/54))*sin(pi*(a*10/tau-(t-161)/54)))**.68
        r+=2.8*sin(9*a+.06*t)*max(0,(t-354)/83)+1.4*cos(5*a-.11*t)
        hem=max(0,(t-357)/80)**1.39;z=t-hem*(31*sin(a)**2+36*max(0,-cos(a))**2.5)
        return p(x+(w+r)*sin(a),y-(h+r)*cos(a),z)
    N=20;ts=(149,162,183,213,243,272,310,341,384,420,437)
    f.grid(n,n,[[point(t,j/N) for j in range(N+1)] for t in ts],
        lambda i,j:RED if (i+j)%3 else (.31,.032,.014))
    f.grid(n+' hem',n,[[point(t,j/N,-1 if t==437 else 1) for j in range(N+1)] for t in (431,437)],DARKRED)
def mid_scarf(f):
    n='Rolled storm scarf';N=12
    # Merge four rolls into continuous stacked folds rather than detached sliver stitches.
    rings=[(1460,119,128,-10),(1488,137,150,-15),(1511,127,138,-10),(1533,145,147,-11),(1554,132,142,-6),(1576,104,121,-10),(1605,74,82,-8)]
    f.grid(n,n,[[(w*sin(j*tau/N),y-h*cos(j*tau/N),z+8*sin(j*tau/N+z*.007)) for j in range(N)] for z,w,h,y in rings],
       lambda i,j:RED if i%2 else DARKRED,True,False)
    n='Fringed scarf end'
    def tassel(u,v,d=0):
        w=13+4*v;x=47+9*v+w*u;y=-80-10*sin(pi*v)+u*4+1.5*cos(9*u+3*v)-d
        return p(x,y,154+102*v+4*u)
    f.grid(n,n,[[tassel(u,v) for u in (-1,-.5,0,.5,1)] for v in (0,.25,.5,.75,1)],RED)
    for j in range(9):
        q=tassel(j/4-1,1);f.make(n+str(j),n,[q+Vector((-2,0,0)),q+Vector((2,0,0)),q+Vector((2,1,-29)),q+Vector((-2,1,-29))],[(0,1,2,3)],TAN if j%2 else RED)
def mid_hair(f):
    n='Windswept copper hair';N=12
    # Retain this cropped, back-swept cap, with explicit differently angled copper locks.
    rows=[(10,9,24,2),(18,26,34,2),(29,36,47,4),(40,42,45,12),(60,42,33,27),(81,39,26,31),(104,32,21,28),(113,16,11,23)]
    f.grid(n+' cap',n,[[p(w*sin(j*tau/N),y-h*cos(j*tau/N),z) for j in range(N)] for z,w,h,y in rows],
       lambda i,j:COPPER if j%2 else RUST,True,True)
    for s in (-1,1):
        for j in range(4):
            q=j/3
            ribbon(f,n+' lock'+str(s)+str(j),n,[p(s*(7+18*q),-37+11*q,37+15*q),p(s*(29+5*q),-28,27+19*q),p(s*(43-5*q),2,42+22*q),p(s*(48-7*q),34,43+27*q),p(s*(43-7*q),77,48+38*q)],[8,11,9,7,2],COPPER if j%2 else RUST)
def bounded_uv(ob):
    uv=ob.data.uv_layers.active or ob.data.uv_layers.new(name='UVMap')
    for f in ob.data.polygons:
        axis=max(range(3),key=lambda j:abs(f.normal[j]));a,b=[i for i in range(3) if i!=axis]
        for li in f.loop_indices:
            v=ob.data.vertices[ob.data.loops[li].vertex_index].co
            uv.data[li].uv=((v[a]+.8)/3.2,(v[b]+.8)/3.2)
def far_small(f):
    n='Rolled storm scarf';rings=[]
    for z,w,h,y in [(1464,121,121,-8),(1544,147,150,-9),(1606,73,83,-4)]:
        rings.append([(w*sin(j*tau/8),y-h*cos(j*tau/8),z+8*sin(j*tau/8)) for j in range(8)])
    f.grid(n,n,rings,lambda i,j:RED if i==0 else DARKRED,True,False)
    n='Fringed scarf end'
    def tassel(u,v):
        w=13+4*v;x=47+9*v+w*u;y=-80-10*sin(pi*v)+u*4+1.5*cos(9*u+3*v)
        return p(x,y,154+102*v+4*u)
    f.grid(n,n,[[tassel(u,v) for u in (-1,0,1)] for v in (0,.5,1)],RED)
    for j in range(3):
        q=tassel(j-1,1);f.make(n+str(j),n,[q+Vector((-4,0,0)),q+Vector((4,0,0)),q+Vector((4,0,-31)),q+Vector((-4,0,-31))],[(0,1,2,3)],TAN)
    n='Central ladder buckle'
    # Flat gold rectangular rim and ladder; one chest-locked geometry section.
    for i,(a,b,c,d) in enumerate([(-27,1229,-27,1284),(27,1229,27,1284),(-27,1229,27,1229),(-27,1284,27,1284),(-25,1255,25,1255)]):
        ax,az,bx,bz=a,b,c,d
        if ax==bx:pts=[(ax-3,141,az),(ax+3,141,az),(bx+3,141,bz),(bx-3,141,bz)]
        else:pts=[(ax,141,az-3),(bx,141,bz-3),(bx,141,bz+3),(ax,141,az+3)]
        f.make(n+str(i),n,pts,[(0,1,2,3)],GOLD)
    for sign,side in ((1,'Left'),(-1,'Right')):
        n=side+' side closures'
        for i,z in enumerate((1063,1118,1177,1235,1290)):
            x=sign*(123+(2-i)*6)
            f.make(n+str(i),n,[(x-sign*28,-83,z-4),(x+sign*28,-69,z-4),(x+sign*28,-69,z+4),(x-sign*28,-83,z+4)],[(0,1,2,3)],GOLD)
        n=side+' reinforced wing apertures'
        # Rest-space chest pad with open ring perimeter (no fictitious bridge to wing).
        rows=[]
        for r in (.64,1):
            rows.append([(sign*(98+39*r*sin(j*tau/6)),130,1451+46*r*cos(j*tau/6)) for j in range(6)])
        f.grid(n,n,rows,lambda i,j:GOLD if j in (0,1,5) else LEATHER,True,False)
    n='Eyes and pollen dots'
    for s in (-1,1):
        # The same small human-like paired eyes, dark brow and pale lens with central iris.
        q=[(s*15,-109,1695),(s*34,-109,1703),(s*55,-93,1698),(s*34,-107,1688)]
        f.make(n+' lens'+str(s),n,q,[(0,1,2,3)],(.82,.71,.50))
        f.make(n+' iris'+str(s),n,[(s*29,-111,1696),(s*35,-112,1702),(s*43,-105,1697),(s*35,-109,1689)],[(0,1,2,3)],(.08,.023,.013))
        f.make(n+' brow'+str(s),n,[(s*13,-101,1714),(s*34,-106,1721),(s*58,-87,1712),(s*34,-107,1716)],[(0,1,2,3)],(.075,.018,.009))
def tagpart(ob,labels,source):
    a=ob.data.attributes.new('_SECTION','FLOAT','POINT');a.data.foreach_set('value',[float(labels[source])]*len(a.data))
def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Fit(rig,old);antennae(fit,d)
    skip={'Sensory antennae'}
    for sgn,side in ((1,'Left'),(-1,'Right')):boot_geo(fit,sgn,d);skip.add(side+' tall boot and crossed straps')
    if d==40:
        mid_coat(fit);mid_scarf(fit);mid_hair(fit);skip|={'Diamond quilted flight coat','Rolled storm scarf','Fringed scarf end','Windswept copper hair'}
    if d==120:
        far_harness(fit);far_hair(fit);far_small(fit);skip|={'Gold flight harness','Centre back webbing','Windswept copper hair','Rolled storm scarf','Central ladder buckle','Eyes and pollen dots','Left side closures','Right side closures','Fringed scarf end','Left reinforced wing apertures','Right reinforced wing apertures'}
    parts=fit.parts;wings=[];caps=MID if d==40 else FAR
    for o in old:
        name=o.name
        if name.endswith('wing'):
            membrane(o,d);wings.append(o);continue
        if name in skip or not caps.get(name):
            bpy.data.objects.remove(o,do_unlink=True);continue
        if d==40:
            components(o,limit=.008 if name in ('Eyes and pollen dots','Gold flight harness','Central ladder buckle') else .04 if name.endswith(('cuff','boots','crossed straps','closures')) else .025)
        else:
            if name.endswith('hand'):hull(o,rig)
            elif name in ('Pouch lid and fastening','Front pouch','Central ladder buckle','Eyes and pollen dots','Neck and face','Rolled storm scarf','Smile','Fringed scarf end') or name.endswith('apertures') or name.endswith('side closures'):
                components(o,limit=.014 if name not in ('Pouch lid and fastening','Central ladder buckle','Eyes and pollen dots','Smile') else .005)
            else:components(o,largest_only=True)
        reduce(o,caps[name]);normalize(o);o.data.validate();o.data.calc_loop_triangles()
        o['source_section']=name
        print('PART',d,name,len(o.data.loop_triangles),flush=True);parts.append(o)
    if d==120:
        from mathutils.bvhtree import BVHTree
        head=next(o for o in parts if o['source_section']=='Neck and face')
        face=BVHTree.FromPolygons([head.matrix_world@v.co for v in head.data.vertices],[tuple(t.vertices) for t in head.data.loop_triangles],all_triangles=True)
        for o in parts:
            if o['source_section']!='Eyes and pollen dots':continue
            for v in o.data.vertices:
                pnt=o.matrix_world@v.co;hit,norm,idx,dist=face.ray_cast(Vector((pnt.x,-1,pnt.z)),Vector((0,1,0)))
                if hit:v.co.y=(o.matrix_world.inverted()@hit).y-(.0036 if 'iris' in o.name else .0021)
            o.data.update()
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        name=o['source_section'];bounded_uv(o)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        # The imported mesh color layer is always Color; ensure all parts share it.
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,name
        tagpart(o,labels,name);o.select_set(True)
    total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'312 distance {d}m opaque'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,*wings]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'312.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
