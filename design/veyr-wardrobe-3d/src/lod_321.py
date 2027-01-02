"""321 Above the Herd. Individual Wingfolk scout distance cut.
Preserve the asymmetric plume hat, fitted wind-fastened jacket, four
independent wings and flared, split poppy skirts. Source close rig is immutable.
"""
from pathlib import Path
import bpy,sys,math,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_212 import Fitting,clean
from lod_141 import reduce_part
from lod_112 import components
from finish_fox import ease
from copy_lod_clips import copy_clips
from math import sin,cos,pi,tau,exp
NEAR=ROOT/'rigged/321.glb'
EXPECTED='49f911c7fa92f57f5d1040bf81a2ad8a1869c3f1e52e1b90d3eb0c3d3d13667e'
U=1.82/916
RIG_U=.002047

def p(v):return Vector(v)*U

def col(h):return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in (int(h[i:i+2],16)/255 for i in (0,2,4)))
TEAL,NIGHT,BLUE,HIDE,WALNUT,LEATHER,BRIGHT,GOLD,SILVER,RED,RUST,HAIR,STRAND,SKIN,LIP=[col(h) for h in ('273f44','192930','41595c','75422a','46251e','53342c','815039','e6ab55','ceb6a1','d7441a','a54123','241719','492d23','bb6d49','8c372b')]
COAT=[(305,112,96,0,9),(342,111,94,0,9),(388,109,91,0,7),(420,103,87,0,6),(457,98,84,0,5),(491,88,75,0,4),(527,76,65,0,4),(550,62,54,0,3),(568,55,49,0,2),(583,53,47,0,2),(604,53,48,0,2),(627,54,50,0,1),(649,59,57,0,-1),(670,67,65,0,-5),(690,71,64,0,-5),(706,74,58,0,-2),(724,79,51,0,1),(739,87,47,0,3),(745,82,44,0,4),(751,57,38,0,3),(758,34,32,0,2),(774,32,31,0,2),(780,33,32,0,2)]
MID={'Portrait':360,'Swept dark hair':160,'High neck and riding bodice':370,'Riding breeches':350,'Gold wing apertures':70,'Chased belt buckle':145,'Twin side buckles':100}
for side in ('Left','Right'):
    MID.update({side+' sleeve':200,side+' hand':185,side+' riding boot':300})

def params(rows,z):
    for a,b in zip(rows,rows[1:]):
        if z<=b[0]:
            v=max(0,(z-a[0])/(b[0]-a[0]));return [x+(y-x)*v for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]
def raw(rows,a,z,h=0):
    x,y,c,d=params(rows,z);return Vector((c+(x+h)*sin(a),d-(y+h)*cos(a),z))
def cp(a,z,h=0):return raw(COAT,a,z,h)
def fitcoat(v):
    v=Vector(v);z=v.z*U/RIG_U;f=ease((557-z)/166);v.x*=1+.34*f;v.y*=1+.26*f
    return p(v)
class Scout(Fitting):
    def ribbon(self,name,source,points,w,c,out=Vector((0,-1,0))):
        rows=[]
        for i,v in enumerate(points):
            tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized();a=tangent.cross(out).normalized()
            if a.length<.05:a=tangent.cross(Vector((1,0,0))).normalized()
            rows.append([v+a*w,v-a*w])
        return self.grid(name,source,rows,c,False,False)
    def tube2(self,name,src,points,r,n,col):
        rows=[]
        for i,v in enumerate(points):
            a=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized();b=a.cross(Vector((0,1,0)))
            if b.length<.05:b=a.cross(Vector((1,0,0)))
            b.normalize();c=a.cross(b)
            rad=r[i] if isinstance(r,list) else r
            rows.append([v+rad*(b*cos(j*tau/n)+c*sin(j*tau/n)) for j in range(n)])
        return self.grid(name,src,rows,col,True,True)
    def film(self,o,d):
        grid={}
        for l in o.data.loops:
            u,v=o.data.uv_layers.active.data[l.index].uv;q=o.data.vertices[l.vertex_index]
            grid[round(v*18),round(u*4)]=(o.matrix_world@q.co,{o.vertex_groups[x.group].name:x.weight for x in q.groups if x.weight>1e-8})
        assert len(grid)==95,(o.name,len(grid))
        spans=(0,1,3,5,7,9,11,13,16,18) if d==40 else (0,3,6,9,13,18);width=(0,2,4)
        n=len(width);coords=[];weights=[]
        for i in spans:
            for j in width:q,w=grid[i,j];coords.append(q);weights.append(w)
        faces=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(len(spans)-1) for j in range(n-1)]
        if o.name.startswith('Right'):faces=[x[::-1] for x in faces]
        ob=self.mesh(o.name+' membrane',o.name,coords,faces,(1,1,1),False)
        for v,w in zip(ob.data.vertices,weights):
            for g in list(v.groups):ob.vertex_groups[g.group].remove([v.index])
            for name,val in w.items():
                g=ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name);g.add([v.index],val,'REPLACE')
        for attr in list(ob.data.color_attributes):ob.data.color_attributes.remove(attr)
        ob.data.materials.clear();ob.data.materials.append(o.data.materials[0])
        for l in ob.data.loops:
            i,j=divmod(l.vertex_index,n);ob.data.uv_layers.active.data[l.index].uv=(width[j]/4,spans[i]/18)
        return ob
    def skirt(self,d):
        n=18 if d==40 else 6;vs=(0,.13,.28,.44,.60,.77,.9,1) if d==40 else (0,.5,1)
        for s,side in ((1,'Left'),(-1,'Right')):
            def pt(t,v,h=0):
                a=.35*(1-v)+v*.008+(pi-.61*(1-v)-.016*v)*t
                z0=385+16*sin(2*t*pi)-72*t**1.7+6*sin(3*pi*t)
                z=z0+(573-z0)*v
                q=fitcoat(cp(s*a,z,h+2.06*sin(8*a+v)*(1-v)))
                # Preserve the approved skirt ease around the breeches at saddle lift.
                f=ease((1.10-q.z)/.37);q.x*=1+.035*f;q.y*=1+.03*f
                return q
            src='Split scout coat';ob=self.grid(src+' '+side,src,[[pt(i/n,v) for i in range(n+1)] for v in vs],TEAL,False,False)
            bvh=BVHTree.FromPolygons([v.co for v in ob.data.vertices],[tuple(f.vertices) for f in ob.data.polygons])
            def mark(t,v,h=3):
                q=pt(t,v,h);r=Vector((q.x,q.y,0)).normalized();v=bvh.find_nearest(q)[0];return (v if v is not None else q)+r*h*U
            for u in (0,1):self.ribbon(src+' '+side+' gold edge',src,[mark(u,v,1.2) for v in vs],.0024 if d==40 else .0035,GOLD,Vector((0,-1 if u==0 else 1,0)))
            self.ribbon(src+' '+side+' hem',src,[mark(j/n,0,1.2) for j in range(n+1)],.0024 if d==40 else .0035,GOLD,Vector((0,0,1)))
            # Four floral emblems on actual garment surface, not a random red patch.
            for rear in (False,True):
                src2='Poppy embroidery';u0=.105 if not rear else .895;v0=.438 if not rear else .34
                if d==40:
                    vpath=[(u0-.045,.06),(u0-.015,.18),(u0,v0),(u0-.012,v0+.18),(u0-.043,v0+.28)]
                    self.ribbon(src2+' stem',src2,[mark(u,v,4.0) for u,v in vpath],.0018,GOLD)
                    q=mark(u0,v0,4.4)
                    for i in range(7):
                        a=tau*i/7;uu=u0+.060*cos(a);vv=v0+.11*sin(a);mid=mark(u0+.032*cos(a-.32),v0+.059*sin(a-.32),4.3);tip=mark(uu,vv,4.4);mid2=mark(u0+.032*cos(a+.32),v0+.059*sin(a+.32),4.3)
                        self.mesh(src2+' petal',src2,[q,mid,tip,mid2],[(0,1,2,3)],RED if i%2 else RUST,False)
                    for du,dv in ((.05,.05),(-.045,.12),(.04,.21)):
                        a=mark(u0,v0-.12,4.3);b=mark(u0+du,v0-.12+dv,4.5);self.ribbon(src2+' leaf',src2,[a,a.lerp(b,.55),b],.0025,GOLD)
                else:
                    q=mark(u0,v0,3.8)
                    self.mesh(src2+' poppy',src2,[q]+[mark(u0+.072*cos(i*tau/5),v0+.12*sin(i*tau/5),4.1) for i in range(5)],[(0,i+1,(i+1)%5+1) for i in range(5)],RED,False)
                    self.ribbon(src2+' gold stem',src2,[mark(u0-.02,.13,4),mark(u0,v0,4)],.0026,GOLD)
    def hat(self,d):
        def brim(a,t,h=0):
            x=81*t*sin(a);y=3-84*t*cos(a);return p((x,y,864-6*t*t+.32*x-.12*y+6*t*t*sin(3*a+.16)+h))
        def crown(a,z,x,y,offset,tilt):return p((offset+x*sin(a)*(1+.054*cos(3*a)),4-y*cos(a),z+tilt*sin(a)+5*cos(a)))
        src='Tilted felt hat';n=18 if d==40 else 8
        br=[(.42,-2.1),(1,-1.7),(1,1.7),(.42,2.1)] if d==40 else [(.43,0),(1,0)]
        self.grid(src+' brim',src,[[brim(a*tau/n,t,h) for a in range(n)] for t,h in br],WALNUT,True,False)
        data=[(854,53,53,0,17),(865,54,55,-1,15),(879,50,53,-3,11),(894,43,47,-7,4),(902,34,37,-9,-3),(905,25,29,-10,-6),(898,18,19,-9,-7),(896,6,9,-9,-2)]
        if d==120:data=[data[i] for i in (0,3,7)]
        m=14 if d==40 else 6
        self.grid(src+' crown',src,[[crown(i*tau/m,*row) for i in range(m)] for row in data],BRIGHT,True,True)
        self.grid(src+' russet band',src,[[crown(i*tau/m,z,54.4,56.2,-1,16) for i in range(m)] for z in (862,870)],RUST,True,False)
        src='Russet plumes'
        data=[((74,52,915),14,RUST),((80,91,896),16,RUST),((65,112,873),18,TEAL),((72,128,844),22,WALNUT),((60,86,855),13,TEAL)]
        for i,(q,h,c) in enumerate(data if d==40 else data[:3]):
            a=Vector((27,-18,877));b=Vector(q);bend=Vector((4,4,h));axis=Vector((.52,-.72,.46));n=9 if d==40 else 3
            rows=[]
            for j in range(n):
                t=j/(n-1);q=a.lerp(b,t)+bend*sin(t*pi);v=(b-a+pi*bend*cos(pi*t)).normalized().cross(axis).normalized();w=(6.2 if i<2 else 7.3)*(.03+sin(pi*t)**.77)
                rows.append([p(q+v*w*k) for k in (-1,0,1) if d==40 or k])
            self.grid(src+' '+str(i),src,rows,c,False,False)
        src='Paired antennae'
        for s in (-1,1):
            for k in (0,1) if d==40 else (0,):
                pts=[p((s*x,y,z)) for x,y,z in [(23,-38,864),(36,-45,880),(57,-43,894-8*k),(78,-39,890-13*k),(95,-38,877-23*k),(100-k*4,-36,864-39*k)]]
                if d==40:self.tube2(src+str(s)+str(k),src,pts,[.0035,.0031,.0024,.0019,.0015,.0012],4,GOLD)
                else:self.ribbon(src+str(s),src,pts[::2]+[pts[-1]],.0018,GOLD,Vector((0,-1,0)))
    def braid(self,d):
        route=[(656,51,-56),(678,47,-61),(716,43,-57),(742,42,-39),(756,41,-16),(774,38,12),(796,35,33),(815,27,42),(830,22,39)]
        for s,side in ((1,'Left'),(-1,'Right')):
            src=side+' plait';n=14 if d==40 else 4;pts=[];r=[]
            for j in range(n):
                t=j/(n-1);z=830-174*t-7*sin(pi*t);x,y=params(route,z);pts.append(p((s*x,y,z)));r.append((7.4*(1-.63*t)+2)*U)
            self.tube2(src,src,pts,r,5 if d==40 else 3,HAIR)
            if d==40:
                for k in range(2):
                    q=[v+Vector((s*r[i]*cos(i*.87+k*pi),r[i]*sin(i*.87+k*pi),0)) for i,v in enumerate(pts)]
                    self.ribbon(src+' winding highlights',src,q,.0019,STRAND)
    def fasteners(self,d):
        name='Braided frog fastenings'
        for a,z in [(.13,726),(-.14,699),(-.34,664),(-.39,627)]:
            def pt(x,h,d=6):return p(cp(a+x/params(COAT,z)[0],z+h,d))
            self.ribbon(name+' bar',name,[pt(x,0,8) for x in (-15,0,15)],.0035,GOLD)
            if d==40:
                for s in (-1,1):
                    q=[pt(s*x,h) for x,h in [(13,0),(18,3),(15,5),(12,0),(15,-5),(18,-3),(13,0)]]
                    self.ribbon(name+' knot',name,q,.0025,GOLD)
            else:
                for s in (-1,1):self.mesh(name+' end',name,[pt(s*12,0),pt(s*17,4),pt(s*21,0),pt(s*17,-4)],[(0,1,2,3)],GOLD,False)
    def far(self):
        n=5
        # fitted high neck & raised standing collar, not a tubular shapeless vest.
        for name,rows in [('High neck and riding bodice',[568,627,700,745,778])]:
            self.grid(name,name,[[p(cp(j*tau/n,z,1.3)) for j in range(n)] for z in rows],TEAL,True,True)
        for s in (-1,1):
            self.ribbon('High neck and riding bodice collar edge','High neck and riding bodice',[p(raw([(744,37,35,0,2),(754,34,33,0,2),(767,33,32,0,2),(779,34,33,0,2)],s*a,z,2)) for a,z in [(0,744),(.21,770),(.57,777),(pi,778)]],.0025,GOLD,Vector((0,-1,0)))
        # Belt encircles waist; large pewter medallion remains.
        name='Chased belt buckle';self.grid(name+' leather',name,[[p(cp(j*tau/8,z-4*cos(j*tau/8),5)) for j in range(8)] for z in (561,579)],LEATHER,True,False)
        q=p((0,-61,566));self.mesh(name+' silver disc',name,[q]+[q+p((22*sin(j*tau/8),-2,16*cos(j*tau/8))) for j in range(8)],[(0,j+1,(j+1)%8+1) for j in range(8)],SILVER,False)
        for s,side in ((1,'Left'),(-1,'Right')):
            name='Twin side buckles'
            for z in (605,636):self.mesh(name+str(s)+str(z),name,[p(cp(s*a,z+h,5)) for a,h in [(1.2,-6),(1.54,-6),(1.54,6),(1.2,6)]],[(0,1,2,3)],GOLD,False)
            name=side+' sleeve';rows=[(467,15,17,139,-24),(580,22,25,109,0),(719,21,27,80,3),(739,6,8,79,3)]
            self.grid(name,name,[[p((s*(x+w*sin(a)),y-r*cos(a),z)) for a in (j*tau/4 for j in range(4))] for z,w,r,x,y in rows],TEAL,True,True)
            self.mesh(name+' cuff edge',name,[p((s*x,y,z)) for x,y,z in [(124,-36,468),(155,-36,468),(155,-36,473),(124,-36,473)]],[(0,1,2,3)],GOLD,False)
            name=side+' hand';self.grid(name,name,[[p((s*(x+w*sin(a)),y-r*cos(a),z)) for a in (j*tau/4 for j in range(4))] for z,w,r,x,y in [(377,8,8,137,-26),(409,12,15,141,-25),(468,13,16,139,-24)]],SKIN,True,True)
            # Slimmed riding pants follow approved fit, hidden waistband is
            # continuous while the visible knees and shins stay individual.
            name='Riding breeches';data=[(209,25,26,60,2),(300,30,35,51,-6),(450,42,55,43,4),(540,24,36,28,1)]
            def legrow(z,w,r,x,y,a):
                q=Vector((s*(x+w*sin(a)),y-r*cos(a),z));zz=z*U/RIG_U
                f=ease((482-zz)/93)*ease((zz-48)/52);q.x+=(s*55*RIG_U/U-q.x)*.26*f;q.y*=1-.22*f
                # small hidden upper leg ease for flat coarse coat spans.
                q.y*=1-.07*ease((zz-350)/100)
                return p(q)
            self.grid(name+' '+side,name,[[legrow(z,w,r,x,y,j*tau/5) for j in range(5)] for z,w,r,x,y in data],HIDE,True,True)
            name=side+' riding boot';data=[(.025,18,-99,32),(25,27,-92,32),(57,21,-40,32),(130,20,-21,26),(244,31,-33,33)]
            def foot(w,y,z,x):return p((s*(60+x-y*.108),y+.108*x,z))
            self.grid(name,name,[[foot(w,y,z,x) for x,y in ((-w,lo),(w,lo),(w,hi),(-w,hi))] for z,w,lo,hi in data],lambda i,j:WALNUT if i==0 else GOLD if i==4 and j==1 else LEATHER,True,True)
        name='Riding breeches';self.grid(name+' seat',name,[[p((w*sin(a),3-r*cos(a),z)) for a in (j*tau/6 for j in range(6))] for z,w,r in [(450,66,55),(565,50,45)]],HIDE,True,True)
        # Preserve the scout's face silhouette and hat-below hair at a reduced vertex count.
        name='Portrait';rows=[(777,26,-48,32),(828,45,-49,55),(856,48,-46,61),(882,38,-33,46),(901,15,-9,21)]
        self.grid(name+' face',name,[[p((w*sin(a),(lo+hi)/2-(hi-lo)/2*cos(a),z)) for a in (j*tau/6 for j in range(6))] for z,w,lo,hi in rows],SKIN,True,True)
        self.grid(name+' throat',name,[[p((w*sin(a),y-r*cos(a),z)) for a in (j*tau/4 for j in range(4))] for z,w,r,y in [(737,28,29,1),(782,25,27,4),(811,34,35,5)]],SKIN,True,True)
        self.mesh(name+' nose',name,[p(v) for v in [(-9,-47,827),(0,-65,826),(9,-47,827),(0,-48,843)]],[(0,1,3),(1,2,3),(0,2,1)],SKIN,False)
        for s in (-1,1):self.mesh(name+' eye',name,[p((s*x,y,z)) for x,y,z in [(9,-50,844),(20,-52,849),(31,-44,844),(20,-52,841)]],[(0,1,2,3)],HAIR,False)
        self.mesh(name+' lip',name,[p(v) for v in [(-17,-44,810),(0,-52,813),(17,-44,810),(0,-52,807)]],[(0,1,2,3)],LIP,False)
        name='Swept dark hair';self.grid(name,name,[[p((w*sin(a),y-r*cos(a),z)) for a in (j*tau/5 for j in range(5))] for z,w,r,y in [(799,31,30,30),(835,47,45,19),(893,26,27,7)]],HAIR,True,True)

def build_parts(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for t in rig.animation_data.nla_tracks:t.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    f=Scout(rig,old);wings=[f.film(o,distance) for o in old if o.name.endswith(' wing')]
    f.skirt(distance);f.hat(distance);f.braid(distance);f.fasteners(distance)
    if distance==120:
        f.far();keep={}
        # Apertures are fitted to the actual imported membrane's root pivot.
        # A low gold-edged collar wraps each root independently. In the first
        # dry run flat gold ribbons left a 5 mm gap in the reimport; use closed
        # root-seat volumes that preserve the visible joint at all stroke poses.
        for wing in [o for o in old if o.name.endswith(' wing')]:
            name='Gold wing apertures';key=('fore' if 'long' in wing.name else 'hind')+'_root.'+('L' if wing.name.startswith('Left') else 'R')
            pb=rig.pose.bones[key];q=rig.matrix_world@pb.head
            axis=(rig.matrix_world@pb.tail-q).normalized();a=axis.cross(Vector((0,0,1)))
            if a.length<.05:a=axis.cross(Vector((0,1,0)))
            a.normalize();b=axis.cross(a).normalized()
            rows=[[q+axis*t+r*(a*cos(i*tau/4)+b*sin(i*tau/4)) for i in range(4)] for t,r in ((-.014,.012),(.003,.019),(.017,.014))]
            f.grid(name+' '+wing.name,name,rows,lambda i,j:GOLD if i==1 else NIGHT,True,True)
    else:keep=MID
    for o in old:
        if o.name not in keep:bpy.data.objects.remove(o,do_unlink=True);continue
        if o.name in ('Portrait','Swept dark hair'):components(o,limit=.008 if o.name=='Portrait' else .016)
        if o.name=='Riding breeches':components(o,limit=.018)
        if 'boot' in o.name or 'sleeve' in o.name or 'hand' in o.name:components(o,limit=.011)
        reduce_part(o,keep[o.name]);f.parts.append(o)
        if 'boot' in o.name:
            inv=o.matrix_world.inverted();base=min((o.matrix_world@v.co).z for v in o.data.vertices)
            for v in o.data.vertices:
                q=o.matrix_world@v.co
                if q.z<.025:q.z-=(base-.00005)*ease((.025-q.z)/max(.001,.025-base));v.co=inv@q
    for o in f.parts:
        if o not in wings:
            o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
            for face in o.data.polygons:face.material_index=0
            # Model-scale local projection for newly constructed opaque parts;
            # avoid tall parts exceeding [0,1] UV range.
            if o not in old:
                uv=o.data.uv_layers.active
                for face in o.data.polygons:
                    ax=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(face.normal[j]))]
                    for l in face.loop_indices:
                        q=o.data.vertices[o.data.loops[l].vertex_index].co
                        uv.data[l].uv=tuple((q[j]+(.16 if j==2 else 1.1))/2.2 for j in ax)
        if o.data.validate(verbose=False,clean_customdata=False):print('REPAIRED',o.name)
        clean(o);o.data.calc_loop_triangles();print('PART',distance,o.name,len(o.data.loop_triangles))
    n=sum(len(o.data.loop_triangles) for o in f.parts);print('TOTAL',distance,n,flush=True);assert n<=(5000 if distance==40 else 900),n
    return rig,f.parts,wings

def export(distance):
    rig,parts,wings=build_parts(distance);scene=bpy.context.scene;bpy.ops.object.select_all(action='DESELECT');solids=[o for o in parts if o not in wings]
    for o in solids:o.select_set(True)
    bpy.context.view_layer.objects.active=solids[0];bpy.ops.object.join();merged=bpy.context.object;merged.name=f'321 distance {distance}m';assert merged.find_armature()==rig
    assert not merged.data.validate(verbose=False,clean_customdata=False)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (merged,rig,*wings):o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig;out=ROOT/'lod'/f'{distance}m'/'321.glb';out.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):export(d)
