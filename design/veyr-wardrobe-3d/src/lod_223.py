"""Distance cuts for the fully clothed Knytling child, At the Well (223).

Individually refit the felt hat, raised scarlet hem, gold fronds, diagonal
buttons and curl from the accepted child's pattern and rig.
"""
import math,sys,hashlib
from pathlib import Path
import bpy
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_212 import Fitting,clean
from lod_141 import reduce_part
from lod_112 import components
from finish_fox import ease
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/223.glb'
EXPECTED='3f9f3b349e5c91aa2edc540c390af9d7cf69ad88f0917ac9d45c2b9796bf341f'
U=.85/900
GREEN=(.162,.262,.041); OLIVE=(.238,.254,.026); PEAR=(.328,.392,.042)
CREAM=(.753,.546,.227);RED=(.402,.018,.009); BIND=(.527,.056,.019); GARNET=(.138,.011,.009)
GOLD=(.839,.485,.067);BRASS=(.539,.242,.027); TAN=(.672,.413,.205)
FELT=(.168,.067,.013);UMBER=(.356,.125,.033);BROWN=(.216,.089,.040)
DARK=(.053,.019,.013);SHALE=(.084,.051,.038)
BUDGET40={'Hidden hat lining':40,'Nape and throat':42,
   'Pale jaw':220,'Round skull':180,'Seat':68,'Shirt facing':30,'Sloping placket':155,
   'Split linen shirt':245,'Tail socket':50,'V collar':70}
for label in ('Low','Lower middle','Upper middle','High'):BUDGET40[label+' brass button']=60
for side in ('Left','Right'):
    BUDGET40.update({side+' '+k:v for k,v in {'amber eye':218,'forearm':28,
        'gathered sleeve':245,'gripping hand':335,'patched knee':68,'quilted trousers':188,
        'turnback boot':205}.items()})

def fit_profile(rows,z):
    for a,b in zip(rows,rows[1:]):
        if z<=b[0]:
            t=max(0,min(1,(z-a[0])/(b[0]-a[0])))
            return [x+(y-x)*t for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]

class Child(Fitting):
    def coat(self,distance):
        # Original asymmetric hem includes its separately verified rear-lift
        # correction; no strip spans the spiral route.
        profile=[(328,132,100),(382,122,98),(464,100,86),(518,89,80),
                 (569,96,79),(603,99,70),(615,88,63),(638,57,51),(657,54,50)]
        def cut(a,z,h=0):
            w,d=fit_profile(profile,z);h+=1.2*math.sin(12*a+z*.017)
            return Vector(((w+h)*math.sin(a),-(d+h)*math.cos(a),z))
        def hem(a):
            return 333+15*abs(math.cos(a))**2+48*math.exp(-((a+.5)/.43)**2)+20*math.exp(-((abs(a)-math.pi)/.41)**2)
        def refit(p):
            x,y,z=p*U
            if y>0:z+=.014*ease((390-z*1000)/46)*ease((68-abs(x)*1000)/45)
            return Vector((x,y,z))
        n=20 if distance==40 else 10
        zs=(328,347,380,422,464,518,569,603,638,657) if distance==40 else (328,392,464,569,638,657)
        angles=[-math.pi+j*math.tau/n for j in range(n)]
        rows=[[refit(cut(a,z+(hem(a)-328)*max(0,(464-z)/136))) for a in angles] for z in zs]
        wrap=self.grid('Scarlet wrap shell','Scarlet wrap jacket',rows,
              lambda i,j:BIND if i==0 and distance==40 else RED,True,False)
        # Match the actual reduced shell surface, not the invisible original
        # curved panel: embroidery stays on its skinned cloth facets.
        tree=BVHTree.FromPolygons([v.co for v in wrap.data.vertices],[tuple(p.vertices) for p in wrap.data.polygons])
        def on_coat(a,z,bias=.0008):
            p=refit(cut(a,z,1.8))
            ray=Vector((math.sin(a),-math.cos(a),0))
            q,_,_,_=tree.ray_cast(p+ray*.12,-ray,.24)
            return (q if q is not None else p)+ray*bias
        def ribbon(name,source,points,w,col):
            rows=[]
            for i,p in enumerate(points):
                t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
                a=t.cross(Vector((0,1,0))).normalized()
                rows.append([p+w*a,p-w*a])
            self.grid(name,source,rows,col,False,False)
        # Gold twin fern scrolls are explicit fitted back motifs. At far
        # keep a central stroke and the three broadest pinnae per side.
        for sign,side in ((1,'Left'),(-1,'Right')):
            def stem(z):return .399+.105*math.cos((z-432)/38)
            zz=(438,470,510,550,585,610) if distance==40 else (440,495,550,610)
            pts=[on_coat(math.pi-sign*stem(z),z) for z in zz]
            ribbon(side+' gold stem',side+' fern scroll',pts,.0019 if distance==40 else .0027,GOLD)
            for k,z in enumerate((450,475,500,525,552,578) if distance==40 else (460,510,560)):
                for t in (-1,1):
                    a=stem(z);extent=.24-k*.013
                    q=on_coat(math.pi-sign*a,z,.001)
                    p=on_coat(math.pi-sign*(a+t*extent),z+20,.001)
                    r=on_coat(math.pi-sign*(a+t*extent*.48),z+14,.001)
                    width=.0032 if distance==40 else .0037
                    self.mesh(side+' fern leaflet '+str(k)+str(t),side+' fern scroll',
                        [q,r+Vector((0,0,width)),p,r-Vector((0,0,width))],[(0,1,2,3)],GOLD,False)
            if distance==40:
                pts=[on_coat(math.pi-sign*(.297+.137*(1-i/9)*math.cos(i*.95)),448-16*(1-i/9)*math.sin(i*.95)) for i in range(10)]
                ribbon(side+' fern scroll foot',side+' fern scroll',pts,.0016,GOLD)
        if distance==120:
            slope=[(383,-.647),(408,-.71),(451,-.74),(499,-.65),(544,-.48),(574,-.01),(605,.35),(639,.94),(656,1.32)]
            zs=(383,445,521,580,630,656)
            self.grid('Diagonal binding','Sloping placket',
              [[on_coat(fit_profile(slope,z)[0]+q,z,.0017) for q in (-.06,.06)] for z in zs],BIND,False,False)
    def hat(self,distance):
        # The brim follows the original drooping rear edge, crooked crown and
        # faded red band. Different ring colors are integrated into the shell.
        def hat(a,j):
            c=math.cos(a);fold=.87*math.sin(a*3+.6)+.55*math.cos(2*a-.7)
            wave=6*math.sin(3*a)+8*math.sin(2*a+.44)
            z,r,d,dx,dy,fx=[
              (764+57*c+wave,146,153,0,0,4),(777+47*c+wave*.72,136,135,0,1,3),
              (792+41*c,121,119,0,2,2),(807+34*c,113,113,-2,3,2),
              (825+27*c,106,108,-3,6,3),(846+18*c,101,103,-4,9,5),
              (854+11*c,96,98,-2,13,7),(868+9*c,91,93,4,10,9),
              (880+8*fold,81,76,6,8,14),(899+7*fold,61,55,7,5,11),
              (897+5*fold,45,34,8,3,8),(885+6*fold,26,17,7,0,5),(882,6,5,6,0,1)][j]
            z+=min(j,6)*(1.7*math.sin(a+.7)+.77*math.sin(3*a+1))
            z-=max(0,j-6)*2.5;dx-=max(0,j-5)*2.1
            z+=11*math.sin(a-.7)*max(0,min(1,(j-6)/3))*min(1,(12-j)/2)
            return Vector((dx+(r+fx*fold)*math.sin(a),dy-(d+fx*fold)*c,z))*U
        n=16 if distance==40 else 8
        ring=(0,1,2,4,6,8,10,12) if distance==40 else (0,2,4,7,9,12)
        rows=[[hat(math.tau*j/n,k) for j in range(n)] for k in ring]
        self.grid('Crooked sun brim and felt crown','Crushed felt',rows,
             lambda i,j:BIND if ring[i]==2 else UMBER if i==0 else FELT,True,False)
        # Top cap closes the small hole rather than leaving a floating ring.
        self.mesh('Felt crown top','Crushed felt',rows[-1],[tuple(range(n))],FELT,False)
    def spiral(self,distance):
        path=[Vector((0,106,313)),Vector((-1,117,308)),Vector((-3,128,301))]
        rr=[19,18.3,18]
        for i in range(78):
            a=math.pi*.95+i*.126;r=59-i*.704
            path.append(Vector((-51-r*math.cos(a)*.808,167+r*math.cos(a)*.59,279+r*math.sin(a))))
            rr.append(16-i*.144)
        ids=[0,2]+list(range(3,len(path),4 if distance==40 else 10))
        if ids[-1]!=len(path)-1:ids.append(len(path)-1)
        self.tube('Skew spiral','Spiral tail',[(path[j]*U,rr[j]*U,rr[j]*U) for j in ids],
          5 if distance==40 else 4,lambda i,j:PEAR if j%2==0 else GREEN)
    def far(self):
        for name,budget in [('Round skull',52),('Nape and throat',12),('Seat',16),('Tail socket',12)]:
            ob=self.sources[name];components(ob,largest_only=True);reduce_part(ob,budget);clean(ob);self.parts.append(ob)
        # Lower jaw/muzzle form stays broad and pale; two fitted lenses
        # replace hundreds of details under the hat brim.
        self.loft('Pale rounded jaw','Pale jaw',[(.628,0,-.061,.046,.039),
             (.652,0,-.064,.079,.062),(.682,0,-.068,.088,.063),(.710,0,-.067,.080,.052),
             (.721,0,-.067,.060,.041)],6,lambda i,j:CREAM if i<2 else GREEN)
        for sign,side in ((1,'Left'),(-1,'Right')):
            R=Euler((0,0,sign*.45)).to_matrix();center=Vector((sign*63,-86,766))
            def eyept(p):x,y,z=p;return (center+R@Vector((sign*x,y,z)))*U
            n=5;rows=[]
            for r,d in ((25,-10),(13,-24)):
                rows.append([eyept((r*math.cos(math.tau*j/n),d,r*math.sin(math.tau*j/n))) for j in range(n)])
            self.grid(side+' amber lens',side+' amber eye',rows,(.939,.42,.015),True,False)
            self.mesh(side+' dark pupil',side+' amber eye',rows[-1]+[eyept((-3,-31,0))],
                      [(j,(j+1)%n,n) for j in range(n)],(.07,.03,.007),False)
        # Linen hem and collar continue all the way through the scarlet coat
        # body and cover the child's torso; no exposed skin or open gaps.
        self.grid('Closed shirt underlayer','Split linen shirt',
           [[(.104*math.sin(j*math.tau/8),-.007-.086*math.cos(j*math.tau/8),z+(.046 if z<.33 else .018)*max(0.,-math.cos(j*math.tau/8))**3) for j in range(8)]
             for z in (.304,.355)],TAN,True,False)
        self.loft('Collar','V collar',[(.57,0,0,.053,.05),(.615,0,0,.047,.048)],5,TAN)
        for label in ('Low','Lower middle','Upper middle','High'):
            source=label+' brass button';old=self.sources[source]
            pts=[old.matrix_world@v.co for v in old.data.vertices]
            c=sum(pts,Vector())/len(pts)
            # Round domed brass disk, weight source remains rigid chest/spine.
            n=5;rows=[]
            radial=Vector((c.x,c.y,0)).normalized();a=radial.cross(Vector((0,0,1))).normalized()
            for r,d in ((.0105,-.0015),(.0095,.0045)):
                rows.append([c+d*radial+r*a*math.cos(j*math.tau/n)+Vector((0,0,r*math.sin(j*math.tau/n))) for j in range(n)])
            self.grid(label+' brass dome',source,rows,BRASS,True,True)
        for sign,side in ((1,'Left'),(-1,'Right')):
            for suffix,budget in (('quilted trousers',42),):
                ob=self.sources[side+' '+suffix];components(ob,largest_only=True);reduce_part(ob,budget);clean(ob);self.parts.append(ob)
            # Coherent sleeve shell with the broad gold cuff edge. Shoulder
            # and bent elbow retain their individual measured shape.
            sl=[(.374,.148,-.007,.040,.040),(.42,.131,-.006,.035,.038),
                (.459,.119,-.002,.036,.038),(.522,.095,0,.035,.034),(.57,.074,0,.026,.027)]
            self.loft(side+' broad scarlet sleeve',side+' gathered sleeve',
                      [(z,sign*x,y,w,d) for z,x,y,w,d in sl],4,
                      lambda i,j:GOLD if i==0 else RED)
            self.loft(side+' small closed grip',side+' gripping hand',
               [(.271 if sign>0 else .280,sign*.152,-.019,.018,.022),(.309,sign*.156,-.017,.026,.034),
                (.396,sign*.148,-.009,.020,.023)],4,GREEN)
            # Broad, cuffed boots retain the foot/instep/calf silhouette in
            # a single closed shape. Ring angles account for the original
            # outward toe tilt.
            rr=[(0,-.031,.043,.071),(.024,-.031,.043,.070),(.048,-.010,.038,.049),
               (.080,0,.031,.034),(.120,0,.043,.044),(.166,0,.040,.043)]
            rows=[]
            R=Euler((0,0,sign*.14)).to_matrix()
            for z,y,w,d in rr:
                rows.append([Vector((sign*.064,0,0))+R@Vector((w*math.sin(j*math.tau/5),y-d*math.cos(j*math.tau/5),z)) for j in range(5)])
            self.grid(side+' joined turnback boot',side+' turnback boot',rows,
             lambda i,j:DARK if i==0 else UMBER if i>=4 else (.141,.04,.017))
def make(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    original=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Child(rig,original);fit.coat(distance);fit.hat(distance);fit.spiral(distance)
    if distance==40:
        for ob in original:
            if ob.name in BUDGET40:
                if ob.name.endswith('quilted trousers'):
                    # Remove the isolated tiny quilt-piping islands before collapse.
                    components(ob,largest_only=True)
                reduce_part(ob,BUDGET40[ob.name]);clean(ob)
                if ob.name.endswith('turnback boot'):
                    inv=ob.matrix_world.inverted()
                    for v in ob.data.vertices:
                        p=ob.matrix_world@v.co
                        if p.z<0:p.z=0;v.co=inv@p
                fit.parts.append(ob)
    else:fit.far()
    for ob in original:
        if ob not in fit.parts:bpy.data.objects.remove(ob,do_unlink=True)
    for o in fit.parts:
        o.data.calc_loop_triangles();print('PART',distance,o.name,len(o.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in fit.parts)
    print('TOTAL',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    bpy.ops.object.select_all(action='DESELECT')
    for o in fit.parts:o.select_set(True)
    bpy.context.view_layer.objects.active=fit.parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'223 distance {distance}m';assert merged.find_armature()==rig
    merged.data.validate(verbose=True);merged.data.update()
    bpy.ops.object.select_all(action='DESELECT');merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'223.glb'
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):make(d)
