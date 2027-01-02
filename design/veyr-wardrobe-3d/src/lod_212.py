"""Distance cuts for plate 212, A Break by the Cableway.

All fitting is performed on independent in-memory copies of the accepted close
rig. The orange two-panel vest, rounded belly, split braces and spiral tail
are explicit section-specific shapes, not a uniform decimation of the actor.
"""
from pathlib import Path
import math,sys,hashlib
from collections import defaultdict
import bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_141 import reduce_part
from lod_112 import components
from finish_fox import ease
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/212.glb'
EXPECTED='e3bceb031f9ca84644dfda39423f7fce14f9d16d796238d0f3f7cdec6bd426f4'
U=1.12/900
GREEN=(.175,.220,.033); MOSS=(.105,.157,.021); LIGHT=(.314,.347,.040); CREAM=(.839,.658,.279)
TAN=(.745,.521,.227); TAN_SHADE=(.539,.323,.122); HIDE=(.100,.053,.027)
RUST=(.440,.082,.014); ORANGE=(.723,.209,.040); DARKORANGE=(.227,.041,.007)
DUCK=(.120,.076,.053); DARK=(.045,.030,.021); BRASS=(.434,.246,.065)
MID={'Buttonhole welt':40,'Canvas seat':210,'Central back strap and keepers':125,
     'Fly and slanted pocket welts':36,'Hardware belt':145,'Line coil':90,
     'Muzzle and throat':305,'Olive scales':86,'Nuchal knobs':80,
     'Pale scar above left eye':26,'Smile and eyes':385,'Speckled breast and belly':280}
for side in ('Left','Right'):
    MID.update({f'{side} {k}':v for k,v in {
        'ankle binding':120,'bellows pocket':52,'cargo trouser':225,'darned knee':54,
        'front brace':170,'grip':155,'patchwork':28,'pebbled arm':200,'rear brace':68,
        'seat pocket':34,'splayed foot':155,'vest pocket':40}.items()})

def clean(ob):
    # Avoid an occasional UV extrapolation at a welded, collapsed corner.
    for layer in ob.data.uv_layers:
        for c in layer.data:
            c.uv=tuple(min(1.,max(0.,q)) for q in c.uv)
    ob.data.update()

class Fitting:
    def __init__(self,rig,original):
        self.rig=rig;self.original=original;self.sources={o.name:o for o in original}
        self.parts=[];self.samples={}
    def table(self,source):
        if source not in self.samples:
            old=self.sources[source];kd=KDTree(len(old.data.vertices));ww=[]
            for v in old.data.vertices:
                kd.insert(old.matrix_world@v.co,v.index)
                ww.append({old.vertex_groups[g.group].name:g.weight for g in v.groups if g.weight>1e-8})
            kd.balance();self.samples[source]=(kd,ww)
        return self.samples[source]
    def mesh(self,name,source,coords,faces,col,closed=True,material='Dyed surfaces'):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p) for p in coords],[],faces);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh)
        if closed:assert all(e.is_manifold for e in bm.edges),name
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        mesh.materials.append(bpy.data.materials[material])
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            face.use_smooth=True
            a,b=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(face.normal[j]))]
            c=col(face.index) if callable(col) else col
            for loop in face.loop_indices:
                p=mesh.vertices[mesh.loops[loop].vertex_index].co
                uv.data[loop].uv=(.5+p[a]*.5,.1+p[b]*.6)
                attr.data[loop].color=(*c,1)
        ob=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(ob)
        ob.parent=self.rig;ob.matrix_world=Matrix.Identity(4)
        groups={}
        for v in mesh.vertices:
            kd,weights=self.table(source(v.co) if callable(source) else source)
            blend=defaultdict(float)
            for _,idx,dist in kd.find_n(v.co,3):
                for key,w in weights[idx].items():blend[key]+=w/(.001+dist)**2
            ranked=sorted(blend.items(),key=lambda x:x[1],reverse=True)[:4]
            tot=sum(w for _,w in ranked)
            for key,w in ranked:
                if key not in groups:groups[key]=ob.vertex_groups.new(name=key)
                groups[key].add([v.index],w/tot,'REPLACE')
        ob.modifiers.new('Skin','ARMATURE').object=self.rig
        self.parts.append(ob)
        return ob
    def grid(self,name,source,rows,col,closed=True,cap=True):
        n=len(rows[0]);f=[];c=[]
        for i in range(len(rows)-1):
            for j in range(n if closed else n-1):
                k=(j+1)%n;f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
                c.append(col(i,j) if callable(col) else col)
        if cap:
            f.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
            c.extend([c[0],c[-1]])
        return self.mesh(name,source,sum(rows,[]),f,lambda i:c[i],closed and cap)
    def loft(self,name,source,rows,n,col):
        return self.grid(name,source,[[(x+rx*math.sin(math.tau*j/n),
             y-ry*math.cos(math.tau*j/n),z) for j in range(n)] for z,x,y,rx,ry in rows],col)
    def tube(self,name,source,rows,n,col):
        rings=[]
        for i,(p,w,d) in enumerate(rows):
            p=Vector(p)
            t=(Vector(rows[min(i+1,len(rows)-1)][0])-Vector(rows[max(0,i-1)][0])).normalized()
            a=t.cross(Vector((0,1,0)))
            if a.length<.05:a=t.cross(Vector((1,0,0)))
            a.normalize();b=t.cross(a).normalized()
            rings.append([p+w*a*math.cos(j*math.tau/n)+d*b*math.sin(j*math.tau/n) for j in range(n)])
        return self.grid(name,source,rings,col)
    def patch(self,name,source,coords,col):
        return self.mesh(name,source,coords,[(0,1,2,3)],col,False)
    def vest(self,distance):
        # The two original front panels end at the armholes; the shoulder
        # bridge is a separate grid. Resample those exact drafting equations,
        # including the close fit's armhole correction.
        outline=[(388,149,137,0,-8),(433,142,135,0,-14),(471,135,137,0,-16),
             (501,128,132,0,-14),(544,119,115,0,-7),(587,133,109,0,-1),
             (611,140,96,0,1),(629,140,86,0,6),(649,131,89,0,5),(667,127,82,0,4)]
        def shell(a,z,h):
            for u,v in zip(outline,outline[1:]):
                if z<=v[0]:break
            t=max(0,min(1,(z-u[0])/(v[0]-u[0])))
            w,r,x,y=[p+(q-p)*t for p,q in zip(u[1:],v[1:])]
            h+=1.3*(.7*math.sin(a*7+.06*z)+.27*math.sin(a*3-.19*z))
            return Vector((x+(w+h)*math.sin(a),y-(r+h)*math.cos(a),z))
        for sign,side in ((1,'Left'),(-1,'Right')):
            def raw(u,v,back=False):
                z=405+v*250+(1-v)**3*(34 if back else 8)*math.cos(1.57*u)
                z+=(-7 if back else 2)*math.sin(2.4*u)-v**3*9*u
                h=max(0,min(1,(z-470)/165));spread=.804*math.sin(h*math.pi*.882)**.66
                a=(math.pi*(1-u)+(math.pi*.5+spread)*u) if back else ((.633+.040*v+.028*math.sin(6.7*v))*(1-u)+(math.pi*.5-spread)*u)
                p=shell(sign*a,z,1.6*math.sin(8*a+.034*z))
                p.x+=sign*3*v**4*u;p.z-=v**5*(5+u+8*u*u)
                if back:p.y+=max(0,1-u)*12*v**5
                return p
            def refit(p):
                x,y,z=p*U
                x-=math.copysign(.044,x)*ease((abs(x)*1000-98)/63)*ease((z*1000-687)/61)*ease((101-abs(y)*1000)/51)
                return (x,y,z)
            rr=(0,.08,.23,.39,.56,.71,.87,1) if distance==40 else (0,.26,.56,.79,1)
            cc=(0,.09,.38,.72,.92,1) if distance==40 else (0,.45,1)
            for back in (False,True):
                self.grid(side+(' back panel' if back else ' open front panel'),side+' open vest',
                  [[refit(raw(u,v,back)) for u in cc] for v in rr],
                  lambda i,j: ORANGE if distance==40 and (j==0 and not back or i==0) else RUST if (i+j)%3 else (.49,.096,.018),
                  False,False)
            def bridge(u,v):
                p=raw(u,1);q=raw(u,1,True)
                return p.lerp(q,v)+Vector((sign*(13+2*u),0,5-2*u))*math.sin(math.pi*v)
            vv=(0,.33,.67,1) if distance==40 else (0,.5,1)
            self.grid(side+' sewn shoulder bridge',side+' open vest',
              [[refit(bridge(u,v)) for u in cc] for v in vv],RUST,False,False)
    def tail(self,distance):
        # Route along original chirality and spiral pitch, with enough samples
        # at the tightest curl to avoid the chord cutting through the socket.
        path=[(0,89,372),(0,114,370),(0,140,362),(-12,156,350),(-14,166,337)]
        radii=[18,18,17,16,15]
        for j in range(50):
            t=j/49;r=36-31*t;a=math.pi+math.tau*1.38*t
            path.append((20+r*math.cos(a),173+19*t,331+r*math.sin(a)));radii.append(14-.184*j)
        ids=[0,2,4]+list(range(5,len(path),3 if distance==40 else 6))
        if ids[-1]!=len(path)-1:ids.append(len(path)-1)
        self.tube('Spiral gripping tail','Spiral tail',[(Vector(path[j])*U,radii[j]*U,radii[j]*U) for j in ids],
          5 if distance==40 else 4,lambda i,j:LIGHT if j in (0,1) else GREEN)
    def far(self):
        # Replace the scale islands with a coherent crown and jaw shell. The
        # ring shape is the specific m212 skull under its original scale.
        skull=[(683,22,-45,10),(688,45,-71,34),(699,64,-91,53),(710,78,-108,72),
           (723,89,-120,82),(732,94,-125,88),(737,97,-126,91),(744,98,-125,94),
           (754,97,-118,95),(767,94,-105,97),(780,90,-94,95),(798,88,-83,90),
           (814,84,-76,87),(832,78,-69,80),(846,71,-61,71),(858,55,-48,60),
           (867,34,-32,37),(871,15,-18,20),(873,3,-3,4)]
        rings=[]
        for i in (0,4,8,12,16,18):
            z,w,lo,hi=skull[i]
            row=[]
            for j in range(8):
                a=j*math.tau/8;c=math.cos(a)
                y=lo*c**.86 if c>0 else -hi*c
                x=w*math.copysign(abs(math.sin(a))**.92,math.sin(a))
                q=z+13*math.exp(-((i-6)/3.3)**2)*math.exp(-((math.acos(c)-.85)/.32)**2)
                x*=1.145+.063*math.exp(-((q-802)/68)**2)
                row.append((x*U,y*U*1.076+.006,(q-23)*U))
            rings.append(row)
        self.grid('Olive skull and rounded pale jaw','Muzzle and throat',rings,
                  lambda i,j:CREAM if i<2 and j in (0,1,6,7) else LIGHT if i==2 and j in (0,7) else MOSS)
        self.loft('Short neck','Muzzle and throat',[(.758,0,0,.088,.085),(.858,0,.005,.092,.096)],6,GREEN)
        # Belly has a cream front panel and olive sides. Its original weight
        # field is sampled from the actual shoulder and abdomen.
        body=[(400,108,97,0,-12),(433,117,112,0,-20),(492,118,115,0,-22),
              (556,104,96,0,-11),(608,116,92,0,1),(651,83,74,0,4),(692,64,69,0,4)]
        rows=[]
        for z,w,d,x,y in body:
            row=[]
            for j in range(8):
                a=math.tau*j/8
                X,Y,Z=Vector((x+w*math.sin(a),y-d*math.cos(a),z))*U
                X+=math.copysign(.047,X)*ease((abs(X)*1000-100)/38)*ease((Z*1000-623)/85)*ease((808-Z*1000)/50)*ease((71-abs(Y)*1000)/51)
                row.append((X,Y,Z))
            rows.append(row)
        self.grid('Bare rounded belly','Speckled breast and belly',rows,
               lambda i,j:CREAM if i<4 and j in (0,7) else GREEN if j in (0,1,6,7) else MOSS)
        ob=self.sources['Canvas seat'];components(ob,largest_only=True);reduce_part(ob,34);clean(ob);self.parts.append(ob)
        self.grid('Pelvic belt','Hardware belt',
            [[(.165*math.sin(a*math.tau/8),-.007-.151*math.cos(a*math.tau/8),z) for a in range(8)] for z in (.491,.521)],HIDE,True,False)
        # Eye lenses: coherent closed, low-profile pupil/amber volumes.
        for sign,side in ((1,'Left'),(-1,'Right')):
            e=(0,0,sign*.56)
            from mathutils import Euler
            R=Euler(e).to_matrix();center=Vector((sign*52,-77,787))
            def eyept(p):
                x,y,z=p; p=center+R@Vector((sign*x*.89,y,z))
                w=1.145+.063*math.exp(-((p.z-802)/68)**2)
                return Vector((p.x*w*U,p.y*1.076*U+.006,(p.z-23)*U))
            n=5
            rows=[]
            for radius,depth in ((24,-10),(12,-23)):
                rows.append([eyept((radius*math.cos(math.tau*j/n),depth,radius*math.sin(math.tau*j/n))) for j in range(n)])
            self.grid(side+' amber eye','Smile and eyes',rows,
               lambda i,j:(.716,.212,.005) if i==0 else (.997,.479,.012),True,False)
            self.mesh(side+' pupil','Smile and eyes',rows[-1]+[eyept((-3,-29,0))],
                      [(j,(j+1)%n,n) for j in range(n)],(.067,.023,.007),False)
        # Four crest nodules, not a smooth alien head.
        for x,y,z in [(0,.035,1.058),(0,.109,1.017)]:
            d=.012
            coords=[(x-d,y,z),(x+d,y,z),(x,y-d,z),(x,y+d,z),(x,y,z+d),(x,y,z-d)]
            fs=[(4,0,2),(4,2,1),(4,1,3),(4,3,0),(5,2,0),(5,1,2),(5,3,1),(5,0,3)]
            self.mesh('Crest knob '+str(z),'Nuchal knobs',coords,fs,GREEN)
        self.patch('Pale scar','Pale scar above left eye',[(.023,-.113,.983),(.015,-.115,.989),(.067,-.062,1.025),(.075,-.061,1.02)],(.723,.356,.181))
        # Trousers, limbs and toes retain each named skin palette. Close
        # shell reductions use the original weighted surfaces.
        for sign,side in ((1,'Left'),(-1,'Right')):
            for suffix,budget in (('cargo trouser',44),('pebbled arm',44)):
                ob=self.sources[side+' '+suffix]
                components(ob,largest_only=True);reduce_part(ob,budget);clean(ob);self.parts.append(ob)
            # Rounded, grasping hand with a broad fingertip bulge. Source-
            # fitted skin keeps the accepted reach endpoint and hand joint.
            self.loft(side+' broad grip',side+' grip',
                [(.355,sign*.246,-.027,.023,.030),(.395,sign*.247,-.031,.033,.047),
                 (.478,sign*.239,-.026,.028,.034)],5,GREEN)
            # Continuous bare foot to wrapped ankle: the previous one-ring
            # surviving ankle decoration left an actual silhouette gap.
            # Use six rings, two weight fields and an open trouser cuff.
            footrows=[(0,sign*.099,-.059,.075,.103),(.027,sign*.099,-.056,.073,.105),
                      (.053,sign*.094,-.032,.053,.077),(.081,sign*.091,0,.041,.045),
                      (.128,sign*.090,0,.041,.047),(.178,sign*.091,.002,.050,.051)]
            self.loft(side+' continuous foot and binding',
               lambda p:side+(' splayed foot' if p.z<.07 else ' ankle binding'),
               footrows,6,lambda i,j:GREEN if i<2 else DARK if i%2 else (.084,.053,.038))
            # Pouch becomes an anchored short wedge instead of a detached
            # outside plane. Inner edge overlaps the cargo trouser.
            v=[(sign*x,y,z) for x in (.160,.198) for y,z in
                 [(-.060,.259),(0,.265),(.004,.368),(-.066,.375)]]
            self.mesh(side+' cargo pocket wedge',side+' bellows pocket',v,
                [(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],DUCK,False)
            # Pale braces fitted to actual centre lines; retain forward and Y
            # straps independently from the lifting orange panels.
            front=[(51,-129,412),(53,-146,466),(56,-131,525),(66,-105,587),(84,-89,638),(98,-14,666),(90,72,652)]
            rear=[(90,72,652),(60,106,618),(5,123,557)]
            def bracerow(seq,back):
                rr=[]
                for x,y,z in seq:
                    x*=sign
                    row=[]
                    for s in (-1,1):
                        a,b,c=Vector((x+12*s,y,z))*U
                        b+=.010*max(-1,min(1,b*1000/58))*ease((c*1000-514)/119)
                        c+=.006*ease((c*1000-761)/56)
                        if not back and len(rr)==0:
                            b=-.007-.151+abs(a)*(.151/.165)*(math.sqrt(2)-1)
                            c=.505
                        row.append((a,b,c))
                    rr.append(row)
                return rr
            self.grid(side+' taut breast brace',side+' front brace',bracerow(front,False),TAN,False,False)
            self.grid(side+' rear brace',side+' rear brace',bracerow(rear,True),TAN,False,False)
        # Central Y ending at the waist, below and clear of the spiral root.
        rows=[]
        for y,z in [(119,569),(123,539),(130,457),(135,438),(111,410)]:
            row=[]
            for x in (-12,12):
                a,b,c=Vector((x,y,z))*U;b+=.016*ease((702-c*1000)/123)
                row.append((a,b,c))
            rows.append(row)
        self.grid('Central rear Y strap','Central back strap and keepers',rows,TAN_SHADE,False,False)
        # Flat doubled face of the tiny ring retains the brown loop in the
        # silhouette without spending 36 triangles on an invisible back.
        center=Vector((.137,-.130,.451));outer=[];inner=[]
        for j in range(6):
            a=math.tau*j/6
            outer.append(center+Vector((.024*math.cos(a),0,.043*math.sin(a))))
            inner.append(center+Vector((.015*math.cos(a),0,.034*math.sin(a))))
        self.mesh('Hip line loop','Line coil',outer+inner,
           [(j,(j+1)%6,(j+1)%6+6,j+6) for j in range(6)],TAN_SHADE,False)
        # Subtle smiling line against the rounded pale jaw. Sample the
        # actual polygonal skull face at its nearer mouth-level band.
        skullmesh=next(o for o in self.parts if o.name=='Olive skull and rounded pale jaw')
        from mathutils.bvhtree import BVHTree
        tree=BVHTree.FromPolygons([v.co for v in skullmesh.data.vertices],
                [tuple(p.vertices) for p in skullmesh.data.polygons])
        lip=[]
        for x in (-.078,-.039,0,.039,.078):
            z=.884+.010*(x/.078)**2
            q,n,_,dist=tree.ray_cast(Vector((x,-.4,z)),Vector((0,1,0)))
            if q is not None:lip.append([q+Vector((0,-.0015,-.0017)),q+Vector((0,-.0015,.0017))])
        if len(lip)>1:self.grid('Small mouth line','Smile and eyes',lip,(.067,.023,.007),False,False)

def fit_ladder_palms(rig,parts):
    """Match the actual rung reach to the fixed 32 mm gauge used by the near
    model. Move only the broad distant hand skin, never the skeleton."""
    scene=bpy.context.scene
    action=bpy.data.actions['action_212_ladder']
    rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    for iteration in range(2):
        minima={}
        for frame in range(65):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            for s in ('Left','Right'):
                ob=next(o for o in parts if o.name==s+' broad grip')
                ev=ob.evaluated_get(graph)
                for i,v in enumerate(ev.data.vertices):
                    p=ev.matrix_world@v.co;v2=Vector((0,p.y+.218,p.z-1.101))
                    d=v2.length-.016
                    if s not in minima or d<minima[s][0]:
                        bone=rig.pose.bones['hand.'+s[0]]
                        inv=(rig.matrix_world@bone.matrix@bone.bone.matrix_local.inverted()).to_3x3().inverted()
                        minima[s]=(d,i,inv@v2.normalized(),frame)
        for side,(d,i,vec,frame) in minima.items():
            ob=next(o for o in parts if o.name==side+' broad grip')
            print('Rung fit',iteration,side,frame,d*1000,flush=True)
            if .0015<=d<=.0035:continue
            base=ob.data.vertices[i].co.copy();delta=vec*(.0025-d)
            for v in ob.data.vertices:
                f=max(0.,1-(v.co-base).length/.12)
                v.co+=delta*f*f
            ob.data.update()
    rig.animation_data.action=None
    for bone in rig.pose.bones:bone.matrix_basis.identity()
    scene.frame_set(0)
    bpy.context.view_layer.update()

def make(distance):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR))
    scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    original=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=Fitting(rig,original);fit.vest(distance);fit.tail(distance)
    if distance==40:
        for ob in original:
            if ob.name in MID:
                reduce_part(ob,MID[ob.name]);clean(ob)
                if ob.name.endswith('splayed foot'):
                    inv=ob.matrix_world.inverted()
                    for v in ob.data.vertices:
                        p=ob.matrix_world@v.co
                        if p.z<0:p.z=0;v.co=inv@p
                fit.parts.append(ob)
    else:
        fit.far();fit_ladder_palms(rig,fit.parts)
    for o in original:
        if o not in fit.parts:bpy.data.objects.remove(o,do_unlink=True)
    for o in fit.parts:
        o.data.calc_loop_triangles()
        print('PART',distance,o.name,len(o.data.loop_triangles),flush=True)
    count=sum(len(o.data.loop_triangles) for o in fit.parts)
    print('TOTAL',distance,count,flush=True)
    assert count <= (5000 if distance==40 else 900),count
    bpy.ops.object.select_all(action='DESELECT')
    for o in fit.parts:o.select_set(True)
    bpy.context.view_layer.objects.active=fit.parts[0];bpy.ops.object.join()
    merged=bpy.context.object;merged.name=f'212 distance {distance}m'
    assert merged.find_armature()==rig
    bpy.ops.object.select_all(action='DESELECT')
    merged.select_set(True);rig.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{distance}m'/'212.glb'
    out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
       export_yup=True,export_extras=True,export_skins=True,export_animations=True,
       export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
       export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)

if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):make(d)
