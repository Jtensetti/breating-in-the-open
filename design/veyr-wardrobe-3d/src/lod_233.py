"""Distance cuts for Market Day: child Knytling in embroidered Hearthbound cap.

Keep the open threadable leather eye, independent toggle shuttle, divided
striped apron, bow, leaf motifs, and carved clog silhouette in the reduced cuts.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector,Euler
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_212 import Fitting,clean
from lod_141 import reduce_part
from lod_112 import components
from finish_fox import ease
from copy_lod_clips import copy_clips
from lod_223 import fit_profile
NEAR=ROOT/'rigged/233.glb'
EXPECTED='20ae192b79a9854149ac498b66a5c136a8820a2ec54a89baae42f86ac568b89c'
U=.85/900
GREEN=(.235,.296,.034);CREAM=(.896,.694,.423);TEA=(.716,.539,.301)
PETAL=(1,.753,.429);STEM=(.591,.292,.065);STRAW=(.831,.509,.156)
BRICK=(.171,.016,.009);RUSSET=(.275,.036,.019);WINE=(.093,.014,.010)
EDGE=(.418,.067,.016);TWILL=(.144,.102,.020);KHAKI=(.25,.168,.037);OAK=(.418,.122,.025)
HIDE=(.125,.038,.014);WOOD=(.68,.296,.060);LOOP=(.279,.074,.030)
BUD40={'Nape and throat':42,'Pale jaw':200,'Round skull':180,'Seat':68,
       'Cream apron bow':140,'Apron waistband':60,'Market shirt':140,'Tail socket':44,
       'Lower loop':56,'Upper loop':56,'Lower toggle':40,'Upper toggle':40,'Middle toggle':94}
for s in ('Left','Right'):
    BUD40.update({s+' '+k:v for k,v in {'amber eye':195,'ankle':72,'carved clog':150,'cuff':60,
               'deep turn-up':90,'leggings':110,'gathered sleeve':170,'gripping hand':255}.items()})

def rotate(p):return (Vector((0,5,755))+Euler((-.7,.07,.02)).to_matrix()@Vector(p))*U

class Market(Fitting):
    def ribbon(self,name,source,points,w,col,normal=Vector((0,1,0))):
        rows=[]
        for i,p in enumerate(points):
            t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            a=t.cross(normal).normalized()
            if a.length<.05:a=t.cross(Vector((1,0,0))).normalized()
            rows.append([p+w*a,p-w*a])
        self.grid(name,source,rows,col,False,False)
    def cap(self,d):
        def cap(a,z,r):
            if d==120:r*=1.08 if z<100 else 1.0
            return rotate((r*math.sin(a),-r*math.cos(a)*.981,z))
        def gore(a,z,r):return cap(a,z,r*(1-.086*(.5+.5*math.cos(a*8))**3))
        # Cap crown and wide pitched brim are one visible cut plus a separate
        # brim shell. At 40m keep eight broad gathering lines; far use alternating
        # gore colour bands approximating these without relief.
        crown=[(12,117),(26,127),(50,129),(68,121),(96,96),(115,68),(128,39),(132,15),(131,4)]
        rr=crown[::2] if d==40 else [crown[i] for i in (0,4,8)]
        n=12 if d==40 else 8
        self.grid('Gathered russet crown','Gathered cap',[[gore(j*math.tau/n,z,r) for j in range(n)] for z,r in rr],
                  lambda i,j:BRICK if j%2==0 else RUSSET,True,True)
        nr=16 if d==40 else 8
        rows=[(-16,113),(-8,132),(8,136),(23,134),(29,127),(28,112)] if d==40 else [(-13,127),(8,136),(29,127)]
        brim=self.grid('Embroidered brim shell','Embroidered brim',[[cap(j*math.tau/nr,z,r) for j in range(nr)] for z,r in rows],
            lambda i,j:BRICK if i in (0,len(rows)-2) else RUSSET,True,False)
        tree=BVHTree.FromPolygons([v.co for v in brim.data.vertices],[tuple(p.vertices) for p in brim.data.polygons])
        origin=rotate((0,0,0))
        def oncap(a,z):
            p=cap(a,8+z,136-z*z*.012)
            q,e,_,_=tree.find_nearest(p);normal=(p-origin).normalized()
            # Offset along the brim's own surface, not a projected world plane.
            return q+normal*.0012 if q is not None else p
        for k in range(10 if d==40 else 6):
            a=math.tau*(k+.5)/(10 if d==40 else 6)
            centre=oncap(a,0)
            for i in range(6 if d==40 else 4):
                t=i*math.tau/(6 if d==40 else 4)
                p=oncap(a+.12*math.sin(t),15*math.cos(t));side=oncap(a+.067*math.sin(t+.5),9*math.cos(t+.5))
                self.mesh('Cap flower petal','Embroidered brim',[centre,side,p],[(0,1,2)],PETAL,False)
            if d==40:
                self.ribbon('Cap leafy vine','Embroidered brim',[oncap(a+.13+j*.083,4*math.sin(j)) for j in range(4)],.0014,STEM,(centre-origin).normalized())
    def apron(self,d):
        pal=[(.83,.64,.38),(.62,.42,.24),(.89,.68,.39),(.49,.22,.11),
             (.72,.42,.22),(.86,.61,.32),(.91,.70,.41),(.49,.31,.17),
             (.80,.57,.30),(.96,.80,.52),(.75,.49,.25),(.40,.32,.24)]
        for s,side in ((1,'Left'),(-1,'Right')):
            def cut(t,u):
                a=2.56*t;r=3.1*math.cos(28*a+.38*u)+2.4*math.sin(13*a+.2*u)
                x=s*(100+65*u**.76+r)*math.sin(a);y=-(86+50*u**.77+r)*math.cos(a)
                z=442-226*u+u*7*math.sin(a)
                y*=1+.09*ease((425-z)/113)
                return Vector((x,y,z))*U
            n=16 if d==40 else 6
            us=(0,.13,.31,.52,.78,.91,1) if d==40 else (0,.96,1)
            rows=[[cut(j/n,u) for j in range(n+1)] for u in us]
            self.grid(side+' striped divided apron',side+' divided apron',rows,
               lambda i,j:EDGE if i==len(us)-2 and d==120 else pal[j%len(pal)],False,False)
            if d==40:
                for j in range(n):
                    q=cut((j+.5)/n,.915);a=cut(j/n,.88);b=cut((j+1)/n,.88)
                    delta=Vector((q.x,q.y,0)).normalized()*.0012
                    self.mesh('Apron embroidered leaf',side+' divided apron',[q+delta,a+delta,b+delta],[(0,1,2)],EDGE,False)
    def vest(self,d):
        profile=[(418,112,98),(444,109,96),(467,100,86),(508,94,83),(560,92,81),
                 (590,93,78),(617,94,73),(634,89,67),(649,61,57),(655,51,53)]
        def front(s,t,z,delta=0):
            w,h=fit_profile(profile,z)
            a0=.101+max(0,(z-591)/71)*.81+max(0,(450-z)/32)*.093
            a1=1.57-.53*max(0,math.sin(math.pi*min(1,max(0,(z-472)/184))))**.48
            a=a0+(a1-a0)*t
            return Vector((s*(w+delta)*math.sin(a),-(h+delta)*math.cos(a),z+max(0,(454-z)/36)*(11*t+12*(1-t)**8)))*U
        def back(t,z,delta=0):
            w,h=fit_profile(profile,z)
            a=t*(1.57-.53*max(0,math.sin(math.pi*min(1,max(0,(z-472)/184))))**.48)
            return Vector(((w+delta)*math.sin(a),(h+delta)*math.cos(a),z+max(0,(454-z)/36)*(17-6*t*t)))*U
        rr=(418,440,467,508,560,590,617,634,655) if d==40 else (418,485,590,655)
        cc=(0,.1,.36,.67,.9,1) if d==40 else (0,.48,1)
        for s,side in ((1,'Left'),(-1,'Right')):
            ob=self.grid(side+' cut waistcoat',side+' waistcoat',[[front(s,t,z,4.0 if d==120 else 0) for t in cc] for z in rr],
                 lambda i,j: STEM if d==40 and j in (0,len(cc)-2) else BRICK,False,False)
            tree=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
            def on(t,z):
                p=front(s,t,z,3.8);q,_,_,_=tree.find_nearest(p)
                return (q if q is not None else p)+Vector((0,-.0012,0))
            zz=(449,480,512,544,579,618) if d==40 else (455,521,580,620)
            self.ribbon('Front leafy stalk',side+' waistcoat',[on(.51,z) for z in zz],.0018,STEM,Vector((0,-1,0)))
            for z in ((453,480,510,540,570,600) if d==40 else (470,528,585)):
                for q in (-1,1):
                    a,b,c=on(.51,z),on(.51+q*.17,z+11),on(.51+q*.28,z+23)
                    self.mesh('Front leaf',side+' waistcoat',[a,b+Vector((0,0,.0027)),c,b-Vector((0,0,.0027))],[(0,1,2,3)],STRAW,False)
            # Bridge preserves the individually cut arm opening.
            self.grid(side+' shoulder join','Waistcoat back',[[back(s,z),front(s,1,z)] for z in (634,655)],BRICK,False,False)
        c=(-1,-.8,-.4,0,.4,.8,1) if d==40 else (-1,-.5,0,.5,1)
        ob=self.grid('Back waistcoat','Waistcoat back',[[back(t,z,7.0 if d==120 else 0) for t in c] for z in rr],
                     lambda i,j:STEM if i==0 and d==40 else BRICK,False,False)
        tree=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
        def on(t,z):
            p=back(t,z,3.28);q,_,_,_=tree.find_nearest(p)
            return (q if q is not None else p)+Vector((0,.0013,0))
        zz=(460,485,510,535,560,585,614) if d==40 else (460,535,614)
        self.ribbon('Rear flower stalk','Flower on back',[on(0,z) for z in zz],.0021,STEM)
        for i,z in enumerate((462,487,512,537,562) if d==40 else (467,515,562)):
            for s in (-1,1):
                a,b,c=on(0,z),on(s*.16,z+10),on(s*.30,z+22)
                self.mesh('Rear leaf','Flower on back',[a,b+Vector((0,0,.0036)),c,b-Vector((0,0,.0036))],[(0,1,2,3)],STRAW,False)
        for j in range(6 if d==40 else 4):
            t=math.tau*j/(6 if d==40 else 4)
            self.mesh('Rear blossom petal','Flower on back',[on(0,614),on(.09*math.sin(t+.6),614+10*math.cos(t+.6)),on(.17*math.sin(t),614+17*math.cos(t))],[(0,1,2)],PETAL,False)
    def curl(self,d):
        path=[Vector((0,101,357)),Vector((3,113,336)),Vector((5,127,313)),Vector((1,139,300))]
        size=[18.4,17.2,15.8,14.4]
        for i in range(57):
            a=-.78+1.49*math.tau*i/56;r=53-47*i/56
            path.append(Vector((-30-.68*r*math.sin(a),180+.733*r*math.sin(a),330-r*math.cos(a))))
            size.append(14-9*i/56)
        ids=[0,2]+list(range(3,len(path),4 if d==40 else 10))
        if ids[-1]!=len(path)-1:ids.append(len(path)-1)
        self.tube('Oblique spiral','Curl',[(path[j]*U,size[j]*U,size[j]*U) for j in ids],5 if d==40 else 4,
                  lambda i,j:(.301,.342,.048) if j%2 else (.497,.497,.112))
    def closures(self,d):
        # The central leather eye is deliberately open and concentric with
        # the accepted shuttle's lateral animation. Preserve a polygonal
        # torus rather than collapsing the hole or using a filled plate.
        for key,z,y in (('Middle',522,-101),):
            n=14 if d==40 else 10;m=5 if d==40 else 3
            points=[]
            for j in range(n):
                a=math.tau*j/n
                for k in range(m):
                    b=math.tau*k/m;r=10.30+1.75*math.cos(b)
                    points.append(Vector((1.75*math.sin(b),y+r*math.cos(a),z+r*math.sin(a)))*U)
            faces=[(j*m+k,j*m+(k+1)%m,((j+1)%n)*m+(k+1)%m,((j+1)%n)*m+k) for j in range(n) for k in range(m)]
            self.mesh(key+' open circular eye',key+' loop',points,faces,LOOP)
            for s in (-1,1):
                for sign in (-1,1):
                    p=[Vector((s*x,Y,522+sign*Z))*U for x,Y,Z in [(28,-74,4),(24,-86,10),(10,-95,11),(0,-101,10)]]
                    if d==40:self.tube('Leather eye strap','Middle loop',[(a,.0019,.0019) for a in p],4,LOOP)
                    else:self.ribbon('Leather eye anchor','Middle loop',[p[0],p[-1]],.0018,LOOP,Vector((0,-1,0)))
        if d==120:
            for label,z,y in [('Lower',465,-99),('Upper',578,-91)]:
                self.tube(label+' carved peg',label+' toggle',[(Vector((x,y,z))*U,r*U,r*U) for x,r in [(-27,6),(27,6)]],3,WOOD)
                self.ribbon(label+' leather mount',label+' loop',[Vector((x,y+3,z))*U for x in (-30,0,30)],.0025,HIDE,Vector((0,-1,0)))
            self.tube('Middle shuttle peg','Middle toggle',[(Vector((x,-101,522))*U,r*U,r*U) for x,r in [(-27,3),(0,5.1),(27,3)]],4,WOOD)
    def far(self):
        for name,budget in [('Round skull',40),('Nape and throat',12),('Seat',12),('Tail socket',12),('Market shirt',24)]:
            ob=self.sources[name];components(ob,largest_only=True);reduce_part(ob,budget);clean(ob);self.parts.append(ob)
        self.loft('Pale rounded jaw','Pale jaw',[(.628,0,-.061,.046,.039),
             (.652,0,-.064,.079,.062),(.683,0,-.068,.088,.063),(.720,0,-.067,.06,.044)],5,
              lambda i,j:(.753,.546,.227) if i<2 else GREEN)
        for s,side in ((1,'Left'),(-1,'Right')):
            R=Euler((0,0,s*.45)).to_matrix();center=Vector((s*57,-86,760))
            def eyept(p):x,y,z=p;return (center+R@Vector((s*x,y,z)))*U
            n=4;rows=[]
            for r,dep in ((25,-10),(13,-24)):
                rows.append([eyept((r*math.cos(math.tau*j/n),dep,r*math.sin(math.tau*j/n))) for j in range(n)])
            self.grid(side+' amber lens',side+' amber eye',rows,(.939,.42,.015),True,False)
            self.mesh(side+' pupil',side+' amber eye',rows[-1]+[eyept((-3,-31,0))],[(j,(j+1)%n,n) for j in range(n)],(.07,.03,.007),False)
            ob=self.sources[side+' leggings'];components(ob,largest_only=True);reduce_part(ob,26);clean(ob);self.parts.append(ob)
            self.loft(side+' broad turn-up',side+' deep turn-up',[(.109,s*.057,.002,.046,.044),
                          (.136,s*.057,.002,.046,.044)],4,KHAKI)
            self.loft(side+' short scaled ankle',side+' ankle',[(.047,s*.057,0,.024,.024),
                         (.115,s*.057,0,.027,.027)],4,GREEN)
            # Gathered sleeves and cuff deliberately cover the whole forearm.
            self.loft(side+' cream gathered sleeve',side+' gathered sleeve',
                      [(z,s*x,y,w,h) for z,x,y,w,h in [(.385,.152,-.012,.025,.025),(.43,.145,-.009,.041,.039),
                          (.467,.135,-.005,.044,.041),(.524,.107,0,.032,.039),(.587,.078,0,.022,.025)]],4,
                      lambda i,j:TEA if i==0 else CREAM)
            self.loft(side+' hand proxy',side+' gripping hand',[(.287 if s>0 else .301,s*.150,-.017,.018 if s>0 else .015,.023 if s>0 else .018),
                      (.321 if s>0 else .329,s*.154,-.02,.024 if s>0 else .020,.031 if s>0 else .022),(.398,s*.149,-.013,.018,.022)],4,GREEN)
            # Stocky carved clogs follow blunt upturned toes.
            R=Euler((0,0,s*.22)).to_matrix()
            rr=[(-.103,.025,.016,.058),(-.081,.039,0,.059),(-.040,.041,.001,.063),(.048,.020,.013,.055)]
            rows=[]
            for y,w,b,t in rr:
                rows.append([Vector((s*.0567,0,0))+R@Vector((w*1.4142*math.sin((j+.5)*math.tau/4),y,(b+t)/2+(t-b)*1.4142*math.cos((j+.5)*math.tau/4)/2)) for j in range(4)])
            self.grid(side+' carved clog',side+' carved clog',rows,lambda i,j:HIDE if j==0 else OAK)
        # Rebuild cream bow as two broad loop strips and two independently
        # skinned tails, preserving their asymmetry and side of the curl.
        for s in (-1,1):
            p=[Vector((s*x,y,z))*U for x,y,z in [(0,91,446),(19,110,440),(38,115,424),(53,114,409),(46,101,399),(22,94,418),(0,89,439)]]
            self.ribbon('Bow loop','Cream apron bow',[p[j] for j in (0,2,3,4,6)],.009,CREAM)
            p=[Vector((s*x,y,z))*U for x,y,z in [(5,99,444),(22,108,422),(33,112,396),(40,107,362),(43,96,344+s*7)]]
            self.ribbon('Apron hanging tie','Cream apron bow',[p[j] for j in (0,2,4)],.010,TEA)
        self.loft('Bow knot','Cream apron bow',[(.408,0,.098,.012,.012),(.435,0,.098,.011,.011)],4,CREAM)

def make(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    original=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Market(rig,original);fit.cap(distance);fit.apron(distance);fit.vest(distance);fit.curl(distance);fit.closures(distance)
    if distance==40:
        for ob in original:
            if ob.name in BUD40:
                reduce_part(ob,BUD40[ob.name]);clean(ob)
                if ob.name.endswith('clog'):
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
    count=sum(len(o.data.loop_triangles) for o in fit.parts);print('TOTAL',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    bpy.ops.object.select_all(action='DESELECT')
    for o in fit.parts:o.select_set(True)
    bpy.context.view_layer.objects.active=fit.parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'233 distance {distance}m';assert merged.find_armature()==rig
    merged.data.validate(verbose=True);merged.data.update()
    bpy.ops.object.select_all(action='DESELECT');merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'233.glb'
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
        export_yup=True,export_extras=True,export_skins=True,export_animations=True,
        export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
        export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):make(d)
