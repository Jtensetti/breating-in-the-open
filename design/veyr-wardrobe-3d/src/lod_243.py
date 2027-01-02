"""243 Off to the Ferry — individually fitted distance variants.

Preserve the child's round face, dorsal crest, asymmetric violet half-cape,
folded rain hood, three wooden toggles, separate moving ferry pouch and curled
balance tail. Rebuild split coat and strap on the approved fitting pattern.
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
from finish_fox import ease,chain
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/243.glb'
EXPECTED='2a8bd8d4767e6ea7511e76e04974f5b8c1aebe51389ea545a954b10bf9584659'
U=.85/900
def col(h):
    return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2],16)/255 for i in (0,2,4)))
SEA,LIGHT,INK,VIOLET,THREAD=[col(h) for h in ('507d97','81a4b1','335770','47446a','efd49f')]
HIDE,TRIM,SOIL,OAK,FIELD,SOLE,BRASS=[col(h) for h in ('794024','b07038','4d2b1d','d29544','504433','302826','bd905c')]
SKIN,LIME,JAW,PUPIL,AMBER,OCHRE=[col(h) for h in ('6b8c37','b5b844','e1c383','251213','ffa625','b9722f')]
CREAM=col('c7ab66')
MID={'Bough brooch':82,'Cream collar':82,'Pale jaw':225,'Round skull':180,'Nape and throat':42,'Seat':60,'Tail socket':50,
     'Tunic lining':100,'Folded hood':320,'Ferry bag':200,'Three toggles':200,'Ticket pocket':120,'Dorsal beads':150}
for side in ('Left','Right'):
    MID.update({f'{side} {k}':v for k,v in {'amber eye':210,'cap sleeve':125,'under sleeve':157,'gathers':190,'ferry boot':160,'gripping hand':185}.items()})

def p(v):return Vector(v)*U
def pose(p0,yaw,v):return Vector(p0)+Euler(yaw).to_matrix()@Vector(v)

class Ferry(Fitting):
    def ribbon(self,name,source,points,w,c,out=Vector((0,-1,0))):
        rows=[]
        for i,v in enumerate(points):
            tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            a=tangent.cross(out).normalized()
            if a.length<.05:a=tangent.cross(Vector((1,0,0))).normalized()
            rows.append([v+a*w,v-a*w])
        return self.grid(name,source,rows,c,False,False)
    def coat_surface(self,a,z,h=0):
        t=(632-z)/360
        r=2.7*math.sin(a*12+z*.007)+h
        return Vector(((84+63*t**1.25+r)*math.sin(a),-(71+51*t**1.2+r)*math.cos(a),z+2*math.cos(8*a)*t))
    def coat(self,d):
        for s,side in ((1,'Left'),(-1,'Right')):
            name=side+' divided coat'
            def panel(u,v,h=0):
                z=632-v*360
                start=.012+max(0,v-.66)*.12
                end=math.pi-.188*min(1,max(0,(v-.70)*15))**.45
                q=self.coat_surface(s*(start+u*(end-start)),z,h)
                # Retain the open tail exit, with extra clearance around the
                # moving socket instead of bridging across the two rear edges.
                q.x+=s*13*ease((q.y-65)/40)*ease((45-abs(q.x))/30)*ease((435-q.z)/80)
                return p(q)
            n=12 if d==40 else 5
            rr=(0,.15,.33,.50,.72,.83,.94,1) if d==40 else (0,.4,.72,1)
            rows=[[panel(j/n,v,2.0 if d==120 else .5) for j in range(n+1)] for v in rr]
            ob=self.grid(name,name,rows,lambda i,j:LIGHT if i==len(rr)-2 else SEA,False,False)
            if d==40:
                for u in (0,.54,1):
                    self.ribbon(name+' seam',name,[panel(u,v,3.8) for v in rr],.0011,INK,Vector((0,-1 if u<.54 else 1,0)))
                for v in (.94,1):
                    self.ribbon(name+' hem',name,[panel(j/n,v,3.3) for j in range(n+1)],.00085,LIGHT,Vector((0,0,1)))
    def cape(self,d):
        def pattern(u,t,depth=0):
            a=-math.pi*u+.29*(1-2*u)
            r=2.2*math.sin(12*a)+depth;k=math.sin(math.pi*u)
            x,y,z=Vector(((96+93*t**.48+r)*math.sin(a),-(83+54*t+r)*math.cos(a),
                       624+20*k**2*(1-t)-110*t*(1-(1-k)**4)+8*math.cos(4*a)*t))
            margin=ease((-x-56)/79)*ease((630-z)/92)
            return p((x*(1+.12*margin),y*(1+.14*margin),z+8*margin))
        n=18 if d==40 else 8;ts=(0,.19,.46,.74,.92,1) if d==40 else (0,.8,1)
        ob=self.grid('Violet shoulder cape','Violet shoulder cape',[[pattern(i/n,t) for i in range(n+1)] for t in ts],
                     lambda i,j:THREAD if i==len(ts)-2 else VIOLET,False,False)
        if d==40:
            tree=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(p.vertices) for p in ob.data.polygons])
            def mark(u,t):
                q=pattern(u,t,2.8);a=tree.find_nearest(q)[0]
                return (a if a is not None else q)+Vector((q.x,q.y,0)).normalized()*.0015
            self.ribbon('Vine border stalk','Vine border',[mark(j/36,.865+.035*math.sin(j*.8)) for j in range(37)],.001,THREAD,Vector((0,0,1)))
            for j in range(2,35,3):
                u=j/36;a=mark(u,.865);b=mark(u+.014,.79);c=mark(u+.025,.73)
                self.mesh('Vine border leaves','Vine border',[a,b+Vector((0,0,.0013)),c,b-Vector((0,0,.0013))],[(0,1,2,3)],THREAD,False)
        else:
            # At 120 m a few gilt triangular leaves remain above broad band.
            for j in range(1,10,2):
                u=j/10
                self.mesh('Vine border leaves','Vine border',[pattern(u,.87,2),pattern(u+.025,.72,2),pattern(u+.052,.87,2)],[(0,1,2)],THREAD,False)
    def tail(self,d):
        path=[Vector(v) for v in [(0,136,334),(0,160,320),(0,185,305)]];radii=[16,16,15]
        for i in range(72):
            t=i/71;a=-math.pi*.63+math.tau*1.52*t;r=53-47*t
            path.append(Vector((12+math.sin(a+.3)*r*.23,218+math.cos(a)*r,353+math.sin(a)*r)))
            radii.append(15-9*t)
        path=[p((-.88*(q.y-136),136+.55*(q.y-136),q.z)) for q in path]
        # Parallel-transport ring planes; retain order through tightly adjacent turns.
        axes=[((path[min(i+1,len(path)-1)]-q).normalized()+(q-path[max(i-1,0)]).normalized()).normalized() for i,q in enumerate(path)]
        a=axes[0].cross(Vector((0,0,1))).normalized();bases=[a]
        for i in range(1,len(path)):
            a=axes[i-1].rotation_difference(axes[i])@a;bases.append(a)
        step=3 if d==40 else 9
        idx=[0,2]+list(range(3,len(path),step))
        if idx[-1]!=len(path)-1:idx.append(len(path)-1)
        n=6 if d==40 else 4
        rows=[];weights=[]
        knots=[0]+[round((len(path)-1)*f) for f in (.055,.15,.27,.39,.56,.75,1.)]
        links=['tail','curl']+['curl_%02d'%i for i in range(2,8)]
        for i in idx:
            a=bases[i];b=axes[i].cross(a)
            rows.append([path[i]+radii[i]*U*(a*math.cos(j*math.tau/n)+b*math.sin(j*math.tau/n)) for j in range(n)])
            k=next(k for k in range(7) if i<=knots[k+1]);ww=chain(links,.52+k+(i-knots[k])/(knots[k+1]-knots[k]))
            weights.extend([ww]*n)
        ob=self.grid('Port spiral','Port spiral',rows,lambda i,j:LIME if j==2 else SKIN,True,True)
        # Exact centreline ring-order weights rather than ambiguous spatial-nearest
        # weighting for the curl's closely spaced separate coils.
        for v,w in zip(ob.data.vertices,weights):
            for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
            for name,val in w.items():
                if val>0:
                    g=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
                    g.add([v.index],val,'REPLACE')
    def strap(self,d):
        def refit(v):
            x,y,z=v
            y-=27*ease((485-z)/92)*ease(-y/91)
            y+=10*ease(y/68)*ease((564-z)/95)
            x+=10*ease((x-87)/35)*ease((85-abs(y))/50)
            return p((x,y,z))
        data=[[(-60,8,635),(-63,-45,609),(-60,-65,580),(-52,-95,555),(-26,-130,508),
                  (2,-142,470),(40,-132,417),(67,-114,396),(82,-122,374)],
              [(-60,8,635),(-55,67,595),(-33,84,559),(3,93,510),(53,92,445),
                  (107,54,393),(133,0,370),(127,-71,368),(114,-105,367)]]
        for i,points in enumerate(data):
            if d==120:points=[points[j] for j in (0,2,4,6,8)]
            points=[refit(v) for v in points];out=Vector((0,-1 if i==0 else 1,.25 if i else 0))
            if d==40:
                rows=[]
                for j,q in enumerate(points):
                    t=(points[min(j+1,len(points)-1)]-points[max(j-1,0)]).normalized();v=t.cross(out).normalized();b=v.cross(t)
                    rows.append([q+U*(8.5*x*v+3*y*b) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))])
                self.grid('Satchel strap '+str(i),'Satchel strap',rows,lambda i,j:TRIM if j in (1,3) else HIDE,True,True)
            else:
                self.ribbon('Satchel strap '+str(i),'Satchel strap',points,8.5*U,HIDE,out)
    def bag(self,d):
        # The square shoulder satchel is attached to its own independently
        # animated bag joint, not collapsed into the coat.
        def bag(x,y,z):
            q=pose((99,-136,354),(0,-.11,.62),(x,y,z))
            return p(q)
        n=8 if d==40 else 4
        data=[(-50,30,13),(-36,38,19),(19,39,21),(32,34,20),(36,29,12)] if d==40 else [(-50,30,13),(-32,39,21),(32,34,20),(36,29,12)]
        self.grid('Ferry bag','Ferry bag',[[bag(w*math.sin(a),-r*math.cos(a),z) for a in ((j+.5)*math.tau/n for j in range(n))] for z,w,r in data],
                  lambda i,j:TRIM if i==0 else HIDE,True,True)
        # A visible cover and brass catch on the front plane of the bag.
        n=6 if d==40 else 3
        self.grid('Ferry bag flap','Ferry bag',[[bag(x,-32 if i==1 else -30,z+(4 if i==1 else 0)*math.cos(x*math.pi/80)) for x in (-38+76*j/n for j in range(n+1))] for i,z in enumerate((-4,33))],
                  HIDE,False,False)
        self.mesh('Ferry bag catch','Ferry bag',[bag(x,-34,z) for x,z in [(-8,-22),(8,-22),(8,-5),(-8,-5)]],[(0,1,2,3)],BRASS,False)
    def toggles(self,d):
        for z in (416,484,554):
            q=self.coat_surface(0,z,24)
            if d==120:
                self.tube('Three toggles peg','Three toggles',[(p((q.x+x,q.y,q.z+x*.08)),r*U,r*U) for x,r in ((-20,5),(20,5))],3,OAK)
                self.mesh('Three toggles mounts','Three toggles',[p(self.coat_surface(a,z+h,7)) for a,h in ((-.58,-4),(.58,-4),(.58,4),(-.58,4))],[(0,1,2,3)],HIDE,False)
            else:
                self.tube('Three toggles peg','Three toggles',[(p((q.x+x,q.y,q.z+x*.08)),r*U,r*U) for x,r in ((-22,4),(-15,7),(15,7),(22,4))],4,OAK)
                for s in (-1,1):
                    self.ribbon('Three toggles mounts','Three toggles',[p(self.coat_surface(s*a,z,7)) for a in (.19,.36,.58)],6*U,HIDE,Vector((0,-1,0)))
                    self.ribbon('Three toggles eye','Three toggles',[p(self.coat_surface(s*a,z+h,11 if a else 22)) for a,h in ((.27,5),(0,5),(0,-5),(.27,-5))],2.2*U,TRIM)
    def hood(self,d):
        # Mid and far cut stay open across the visible neck: separate folded
        # back pouch and low curved roll, not a closed dome over the face.
        data=[(547,13,16,0,131),(567,50,32,0,119),(593,87,52,0,99),(628,108,62,0,72),(659,101,44,0,72),(675,84,33,0,67)]
        if d==40:
            n=10;rs=data
        else:
            n=6;rs=[data[i] for i in (0,2,5)]
        self.grid('Folded hood pouch','Folded hood',[[p((x+w*math.sin(a),y-r*math.cos(a),z)) for a in (j*math.tau/n for j in range(n))] for z,w,r,x,y in rs],
                   lambda i,j:SEA if (i+j)%3 else LIGHT,True,True)
        path=[p((97*math.sin(a),-95*math.cos(a),630-19*math.cos(a)+13*math.sin(2*a)**2)) for a in (-math.pi+2*math.pi*j/(12 if d==40 else 8) for j in range(12 if d==40 else 8))]
        rows=[]
        for i,q in enumerate(path):
            t=(path[(i+1)%len(path)]-path[i-1]).normalized();a=t.cross(Vector((0,0,1))).normalized();b=t.cross(a)
            rows.append([q+11*U*(math.cos(k*math.tau/(4 if d==40 else 3))*a+math.sin(k*math.tau/(4 if d==40 else 3))*b) for k in range(4 if d==40 else 3)])
        rows.append(rows[0]);self.grid('Folded hood roll','Folded hood',rows,LIGHT,True,False)
    def face_far(self):
        # Broad 243-specific crown, protruding muzzle and eyes preserve the
        # child proportions. Muzzle and throat retain pale underside.
        skull=[(661,25,33,-29),(691,87,91,-12),(731,112,104,0),(779,105,100,2),(826,79,67,5),(849,11,11,6)]
        n=7
        self.grid('Round skull','Round skull',[[p((w*math.sin(a),c-r*math.cos(a),z)) for a in (j*math.tau/n for j in range(n))] for z,w,r,c in skull],lambda i,j:SKIN if j%3 else LIME,True,True)
        rows=[(666,28,40,-61),(685,65,56,-69),(713,84,68,-69),(739,72,49,-69),(750,41,23,-60)]
        self.grid('Pale jaw','Pale jaw',[[p((w*math.sin(a),c-r*math.cos(a),z)) for a in (j*math.tau/6 for j in range(6))] for z,w,r,c in rows],lambda i,j:JAW if i<2 else SKIN,True,True)
        sm=[(-77,-100,729),(-45,-126,720),(0,-138,716),(45,-126,720),(77,-100,729)]
        self.ribbon('Pale jaw smile','Pale jaw',[p(v) for v in sm],.00165,PUPIL)
        for s,side in ((1,'Left'),(-1,'Right')):
            name=side+' amber eye'
            def gaze(x,y,z):return p(pose((s*62,-86,769),(0,0,s*.45),(s*x,y,z)))
            n=5;rows=[]
            for rx,rz,y in ((28,29,-10),(13,20,-25)):
                rows.append([gaze(rx*math.cos(a),y,rz*math.sin(a)) for a in (j*math.tau/n for j in range(n))])
            self.grid(name,name,rows,AMBER,True,False)
            self.mesh(name+' pupil',name,rows[-1]+[gaze(-3,-31,0)],[(j,(j+1)%n,n) for j in range(n)],PUPIL,False)
        # Low triangular dorsal bumps on the rounded head, instead of deleting the crest.
        for i in range(4):
            a=-.45+i*.58;y,z=100*math.sin(a),750+98*math.cos(a)
            q=p((0,y,z))
            self.mesh('Dorsal beads','Dorsal beads',[q+p(v) for v in ((-9,-8,-2),(9,-8,-2),(9,8,-2),(-9,8,-2),(0,0,12))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],LIME,False)
    def body_far(self):
        for s,side in ((1,'Left'),(-1,'Right')):
            # Sculpt counted shells fitted from the original profile rows,
            # weighted from their individual garment sections.
            name=side+' ferry boot'
            rows=[]
            for z,w,lo,hi in [(0.055,39,-105,48),(22,45,-109,53),(77,35,-48,32),(164,41,-43,43)]:
                rows.append([p(pose((s*65,0,0),(0,0,s*.14),(x,y,z))) for x,y in ((-w,lo),(w,lo),(w,hi),(-w,hi))])
            self.grid(name,name,rows,lambda i,j:SOLE if i==0 else TRIM if i==3 else FIELD,True,True)
            name=side+' gathers'
            self.grid(name,name,[[p((s*x+w*math.sin(a),y-r*math.cos(a),z)) for a in (j*math.tau/5 for j in range(5))] for z,x,w,r,y in [(146,65,35,38,1),(225,65,62,61,-4),(295,56,55,61,0),(359,51,50,53,0)]],OCHRE,True,True)
            # Original under and cap sleeve are stacked, not one fused arm.
            for name,data in [(side+' under sleeve',[(412,33,34,161,-21),(477,39,41,135,-9),(578,36,39,99,0)]),
                    (side+' cap sleeve',[(477,44,49,133,-6),(588,39,45,95,0),(623,15,21,74,0)])]:
                self.grid(name,name,[[p((s*x+w*math.sin(a),y-r*math.cos(a),z)) for a in (j*math.tau/4 for j in range(4))] for z,w,r,x,y in data],
                          lambda i,j:LIGHT if i==0 else SEA,True,True)
            name=side+' gripping hand'
            self.grid(name,name,[[p((s*x+w*math.sin(a),y-r*math.cos(a),z)) for a in (j*math.tau/4 for j in range(4))] for z,x,w,r,y in [(324,173,10,20,-22),(365,174,19,26,-22),(435,169,16,17,-22)]],SKIN,True,True)
        # Pocket crest and backing less resolved but still a readable hand-sewn shape.
        self.grid('Ticket pocket','Ticket pocket',[[p(self.coat_surface(-.92+.57*u,z,7)) for u in (0,.5,1)] for z in (310,365,395)],lambda i,j:LIGHT if i else SEA,False,False)

def build_parts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    f=Ferry(rig,old);f.coat(distance);f.cape(distance);f.tail(distance);f.strap(distance);f.hood(distance)
    f.bag(distance);f.toggles(distance)
    if distance==120:
        f.face_far();f.body_far()
        keep={'Nape and throat':12,'Seat':12,'Tail socket':12,'Tunic lining':24,'Cream collar':14,'Bough brooch':8}
    else:
        keep={k:v for k,v in MID.items() if k not in ('Folded hood','Ferry bag','Three toggles')}
    for o in old:
        if o.name not in keep:bpy.data.objects.remove(o,do_unlink=True);continue
        if distance==40 and o.name=='Pale jaw':components(o,limit=.007)
        if distance==40 and o.name.endswith('gripping hand'):components(o,limit=.009)
        if o.name=='Dorsal beads':components(o,limit=.01)
        if distance==120 and o.name not in ('Tail socket','Nape and throat','Tunic lining'):components(o,largest_only=True)
        reduce_part(o,keep[o.name]);clean(o);f.parts.append(o)
        if 'ferry boot' in o.name:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if q.z<.00005:q.z=.00005;v.co=inv@q
            base=min((o.matrix_world@v.co).z for v in o.data.vertices)
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if q.z<.015:
                    q.z-=(base-.00005)*ease((.015-q.z)/max(.001,.015-base));v.co=inv@q
    for o in f.parts:
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for q in o.data.polygons:q.material_index=0
        # Welded reduction can retain duplicate polygons; remove those from
        # the authored source mesh before joining so export cannot silently do it.
        if o.data.validate(verbose=False,clean_customdata=False):print('REPAIRED',o.name,flush=True)
        clean(o);o.data.calc_loop_triangles()
        print('PART',distance,o.name,len(o.data.loop_triangles))
    n=sum(len(o.data.loop_triangles) for o in f.parts);print('TOTAL',distance,n,flush=True)
    assert n<=(5000 if distance==40 else 900),n
    return rig,f.parts

def export(distance):
    rig,parts=build_parts(distance);scene=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();merged=bpy.context.object;merged.name=f'243 distance {distance}m';assert merged.find_armature()==rig
    assert not merged.data.validate(verbose=False,clean_customdata=False),'joined mesh changed during validation'
    bpy.ops.object.select_all(action='DESELECT');merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig;out=ROOT/'lod'/f'{distance}m'/'243.glb';out.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):export(d)
