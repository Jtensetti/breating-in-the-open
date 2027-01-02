"""Child-sized rigs for the four Rookery Stair fittings.

Use each child's garment construction and the fledgling body. Resample before
binding so each original panel keeps its cut, pivot and primary colour fields.
No static file is written by this pass.
"""
from pathlib import Path
import importlib
from math import *
from types import FunctionType, SimpleNamespace
import sys
import bpy
from mathutils import Vector as V, Matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import form
import fox_men as pattern
import rook_child
from finish_fox import Fox,rot,mix,ease,chain,SIDES

IDS=('613','623','633','643')
UNIT=tuple(size/910 for size in (1.12,1.17,1.15,1.09))
HIP=(448,408,454,427)
KNEE=(240,269,246,258)
ANKLE=(109,109,128,134)
STANCE=(70,66,58,52)
WAIST=(492,475,516,481)
TOES=('toe_inner','toe','toe_outer','hallux')
STEP=(((-42,-65),(3,-86),(53,-57),(-6,55)),
      ((-32,-61),(7,-87),(44,-54),(-6,48)),
      ((-36,-53),(12,-84),(44,-43),(-1,43)),
      ((-33,-71),(9,-87),(51,-71),(-6,26)))
KNOTS=('Upper linen knot','Middle linen knot','Lower linen knot')
TAIL=['Tail fan '+str(j) for j in (-1,0,1)]
FANS=['flight '+str(i) for i in range(5)]
SKIRTS=('Split dance skirt','Raised overskirt')
LEGS=('Seat and gathered legs','Gathered riding breeches','Dance breeches','rolled knicker')
GAITERS=('shank','scaled foot','scaled shank','ankle')


def compact(code):
    """Run the source cutters with local low-resolution drawing tools."""
    k=IDS.index(code)
    module=importlib.import_module('m'+code)
    if k==0:form.mat('Brushed brass','dca152',.64,.42)
    def ball(p,r,c,n=16,m=10,rot=None):
        wide=max(r) if hasattr(r,'__iter__') else r
        form.ball(p,r,c,min(n,10 if wide>14 else 6),min(m,6 if wide>14 else 4),rot)
    def loft(rows,c,n=32,*args,**kwargs):
        form.loft(rows,c,min(n,16),*args,**kwargs)
    def sample(n,limit,loop=False):
        if n<=limit:return list(range(n))
        return [round(i*(n-1+int(loop))/(limit-1+int(loop))) for i in range(limit)]
    def grid(rows,c,closed=True,cap=True,smooth=True):
        name=form._current
        nu,nv=18,12
        if name in SKIRTS:nu,nv=(81,9) if name==SKIRTS[0] else (80,8)
        elif name=='Quilted mantle':nu,nv=25,17
        elif name.endswith(('notched vest','linen fall')):nu,nv=23,14
        elif name.endswith('web'):nu,nv=15,12
        elif name.endswith('bill'):nu,nv=12,10
        elif name=='Split flowered waistcoat':nu=29
        elif name=='Cheeks':nu=22
        elif name=='Quay flap':nu,nv=19,11
        elif name.endswith('scaled foot'):nu=8
        u=sample(len(rows[0]),nu,closed)
        v=sample(len(rows),nv)
        pattern.grid([[rows[i][j] for j in u] for i in v],
                     (lambda i,j:c(v[i],u[j])) if callable(c) else c,
                     closed=closed,cap=cap,smooth=smooth)
    def patch(rows,c):grid(rows,c,False,False)
    def stripe(path,r,c,sides=5,loop=False):
        name=form._current
        path=list(map(V,path))
        width=max(r) if isinstance(r,(tuple,list)) else r
        if name in SKIRTS and loop:limit=80
        elif name in SKIRTS:limit=81
        else:limit=18 if loop else 14
        ix=sample(len(path),limit,loop)
        pts=[path[i] for i in ix]
        widths=[r[i] for i in ix] if isinstance(r,(tuple,list)) else [r]*len(pts)
        # Decorative stitches, scutes and fine piping become coloured ribbons.
        if (width<=3.35 and not c.startswith('@')) or (name=='Quilted mantle' and width<4):
            if loop:
                pts.append(pts[0])
                widths.append(widths[0])
            rows=[]
            for i,(p,w) in enumerate(zip(pts,widths)):
                tangent=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
                axis=V((p.x,p.y,0)).normalized()
                if name.endswith(('toes','scaled foot')):axis=V((0,0,1))
                if name.endswith(('toe','knee patch')):axis=V((0,-1,0))
                if loop and name.endswith(('scaled shank','ankle')):axis=V((p.x-copysign(STANCE[k],p.x),p.y-5,0)).normalized()
                across=tangent.cross(axis)
                if across.length<.05:across=tangent.orthogonal()
                across.normalize()
                rows.append([p+w*.33*axis+sign*w*across for sign in (-1,1)])
            pattern.patch(rows,c)
        else:
            form.tube(pts,widths,c,min(sides,6 if width>=7 else 4),closed=loop)
    def ring(p,wx,wy,r,c,n=32):
        stripe([V(p)+V((wx*sin(tau*i/12),-wy*cos(tau*i/12),0)) for i in range(12)],r,c,5,True)
    def curve(path,r,c,n=8,steps=4,closed=False):
        if form._current.endswith(' wing'):
            # Retain two support rings on both sides of the elbow and wrist.
            rows=[V(p) for p in path]
            points=[]
            sizes=[]
            for i,(p,q) in enumerate(zip(rows,rows[1:])):
                for t in (0,.25,.75):
                    points.append(p.lerp(q,t))
                    sizes.append(r[i]*(1-t)+r[i+1]*t)
            form.tube(points+[rows[-1]],sizes+[r[-1]],c,10)
        else:form.tube(path,r,c,6)
    count={}
    def vane(p,q,w,c,tip,axis,bend,bars=False):
        prev=form._current
        if prev.endswith(' wing'):
            i=count.get(prev,0)
            count[prev]=i+1
            if i<18:form.section(prev.split()[0]+' flight '+str(min(4,(i%9+1)//2)))
        if prev=='Tail fan':form.section(prev+' '+str(1 if p[0]>9 else -1 if p[0]<-9 else 0))
        direct=V(q)-V(p)
        across=V(axis).normalized()
        normal=across.cross(direct).normalized()
        rows=[]
        n=7 if bars else 4
        for i in range(n+1):
            t=i/n
            centre=V(p)+direct*t+V(bend)*sin(t*pi)
            half=w*(.045+sin(pi*t)**.63)*(1.12-.25*t)
            rows.append([centre-half*across,centre+normal*.29*half,centre+half*across])
        pattern.patch(rows,lambda i,j:tip if i==n-1 or bars and i in (2,4) else c)
        form.section(prev)
    def local(mod,names,extra=None):
        env=dict(vars(mod))
        env.update(ball=ball,loft=loft,grid=grid,patch=patch,stripe=stripe,curve=curve,vane=vane)
        if extra:env.update(extra)
        for name in names:
            fn=getattr(mod,name)
            env[name]=FunctionType(fn.__code__,env,name,fn.__defaults__)
        return SimpleNamespace(**env)
    bird=local(rook_child,['bird']).bird
    if k==0:
        local(module,['build','breeches','feet','quilt','braces'],dict(bird=bird)).build()
    elif k==1:
        cut=local(module,['legs','feet','vest'])
        bird(623)
        cut.legs()
        cut.feet()
        cut.vest()
        pattern.metres(1.17)
    elif k==2:
        rings=local(pattern,['ring','sprig'])
        local(module,['build','legs','jacket','tiers','sash'],
              dict(bird=bird,ring=rings.ring,sprig=rings.sprig)).build()
    else:
        local(module,['build'],dict(bird=bird,ring=ring)).build()

    # A short rear spur carries the hallux behind each swimming web. The
    # underside of the membrane and toe pads share a planar contact patch.
    if k==3:
        for s,side in pattern.SIDES:
            verts=form._parts[side+' web'][0]
            for i,p in enumerate(verts):
                x,y,z=V(p)/UNIT[k]
                if i<15*12:z=max(0,z-6.4)
                elif z<0:z=0
                verts[i]=V((x,y,z))*UNIT[k]
            form.section(side+' hallux')
            form.tube([V(p)*UNIT[k] for p in [(s*52,1,16),(s*49,15,12),(s*46,25,8)]],
                      [r*UNIT[k] for r in (7,6,4)],'8b4526',6)


def through(frame,keys):
    for (f,p),(g,q) in zip(keys,keys[1:]):
        if frame<=g:return p+(q-p)*ease((frame-f)/(g-f))
    return keys[-1][1]


class Bird(Fox):
    verbs=('step_patch','practice_lean','stride_pivot','plant_web')

    def geometry(self,code):
        import surface
        bpy.ops.wm.read_factory_settings(use_empty=True)
        form.reset()
        compact(code)
        group=bpy.data.collections.new(code+' · Rookery Stair')
        bpy.context.scene.collection.children.link(group)
        parts=form.finish(group)
        if code=='623':
            # Stitch the facing to the teal cloth. The static shoulder ellipse
            # sat beyond the vest once the child raised both arms.
            from mathutils.bvhtree import BVHTree
            for sign,side in pattern.SIDES:
                vest=bpy.data.objects[side+' notched vest'].data
                dst=BVHTree.FromPolygons([v.co for v in vest.vertices],[f.vertices[:] for f in vest.polygons])
                u=self.unit
                for v in bpy.data.objects[side+' armhole piping'].data.vertices:
                    x,y,z=v.co/u
                    hit=dst.ray_cast(V((sign*160,y,z))*u,V((-sign,0,0)))[0]
                    if hit is None:hit=dst.find_nearest(v.co)[0]
                    v.co.x=hit.x+u*sign*(1.15+.43*(x*sign-86-14*(z-628)/59))
        surface.prepare(parts)
        root=bpy.data.objects.new(code,None)
        root['plate']=code
        group.objects.link(root)
        ground=min(v.co.z for obj in parts for v in obj.data.vertices)
        self.offset=ground/self.unit
        for obj in parts:
            obj.data.transform(Matrix.Translation((0,0,-ground)))
            obj.parent=root
        bpy.context.view_layer.update()
        count=sum(len(o.data.loop_triangles) for o in parts)
        print('MOTION COPY',code,count,flush=True)
        assert count<=18000
        return root,parts

    def __init__(self,code):
        k=self.k=IDS.index(code)
        self.plate=code
        self.verb=self.verbs[k]
        self.unit=UNIT[k]
        root,self.parts=self.geometry(code)
        self.root=root
        data=bpy.data.armatures.new('Birdfolk')
        rig=self.rig=bpy.data.objects.new('Birdfolk',data)
        root.users_collection[0].objects.link(rig)
        rig.parent=root
        rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def joint(name,parent,a,dest):
            ob=data.edit_bones.new(name)
            ob.head,ob.tail=V(a)*self.unit,V(dest)*self.unit
            self.points[name]=V(a)
            if parent:ob.parent=data.edit_bones[parent]
        hip,knee,ankle,foot,z=HIP[k],KNEE[k],ANKLE[k],STANCE[k],WAIST[k]
        joint('root',None,(0,0,0),(0,0,39))
        joint('hips','root',(0,0,hip),(0,0,z))
        joint('spine','hips',(0,0,z),(0,0,588))
        joint('chest','spine',(0,0,588),(0,0,707))
        joint('neck','chest',(0,0,707),(0,3,762))
        joint('head','neck',(0,3,762),(0,1,846))
        joint('jaw','head',(0,-54,780),(0,-94,769))
        joint('crest','head',(0,-16,851),(0,51,884))
        spread=(57,60,92,59)[k]
        for s,d in SIDES:
            joint('shoulder'+d,'chest',(s*39,0,686),(s*105,1,654))
            joint('upper_arm'+d,'shoulder'+d,(s*105,1,654),(s*(106+spread*.63),10,536))
            joint('forearm'+d,'upper_arm'+d,(s*(106+spread*.63),10,536),(s*(106+spread),17,443))
            joint('hand'+d,'forearm'+d,(s*(106+spread),17,443),(s*(116+spread),23,386))
            for j in range(5):
                joint('fan'+str(j)+d,'hand'+d,(s*(109+spread*.76),-69+j*39,523),
                      (s*(115+spread),-56+j*38,307))
            joint('thigh'+d,'hips',(s*47,0,hip),(s*(foot-3),-12,knee))
            joint('shin'+d,'thigh'+d,(s*(foot-3),-12,knee),(s*foot,8,ankle))
            joint('tarsus'+d,'shin'+d,(s*foot,8,ankle),(s*foot,1,22))
            joint('foot'+d,'tarsus'+d,(s*foot,1,22),(s*foot,-20,13))
            for j,(x,y) in enumerate(STEP[k]):
                joint(TOES[j]+d,'foot'+d,(s*foot,1,18),(s*(foot+x),y,9))
            if k==0:
                for part,parent in (('pad','thigh'),('edge','shin')):
                    joint(part+d,parent+d,(s*67,-68,298),(s*67,-68,217))
            for i in range(2 if k==2 else 1):
                joint('side'+str(i)+d,'hips',(s*93,0,z),(s*133,0,332))
        for i in range(2 if k==2 else 1):
            joint('lap'+str(i),'hips',(0,-75,z),(0,-116,347))
            joint('back'+str(i),'hips',(0,72,z),(0,111,376))
        if k==1:
            for j,(x,h) in enumerate(((15,657),(-11,579),(-36,515))):
                joint('knot'+str(j),'chest' if j==0 else 'spine',(x,-75,h+48),(x,-75,h-5))
        if k>=2:
            joint('ties','lap0',(62,-82,z),(72,-117,359))
        if k==3:
            joint('flap','chest',(-44,-16,713),(-144,0,660))
            joint('corner','flap',(-144,0,660),(-212,0,613))
        for j in (-1,0,1):
            joint('tail'+str(j),'hips',(j*19,64,432),(j*53,174,278))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in data.bones}
        ends=dict(self.points)
        for _,d in SIDES:ends['foot'+d]=self.points['tarsus'+d]
        self.step_chain=SimpleNamespace(points=ends)
        self.bind()
        rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        k=self.k
        x,y,z=p
        d='.L' if name.startswith('Left') or (not name.startswith('Right') and x>=0) else '.R'
        s=1 if d=='.L' else -1
        if name=='Swept crest':return mix('head','crest',ease((y+22)/65))
        if name=='Throat':return chain(['chest','neck','head'],(z-690)/40)
        if name.endswith(' eye') or name in ('Upper bill','Cheeks'):return {'head':1}
        if name=='Lower bill':return {'jaw':1}
        if name.startswith('Tail fan'):return {'tail'+name.split()[-1]:1}
        if ' flight ' in name:return {'fan'+name[-1]+d:1}
        if name.endswith((' wing','linen armhole')):
            if z>=579:return chain(['chest','shoulder'+d,'upper_arm'+d],(abs(x)-78)/26)
            return chain(['upper_arm'+d,'forearm'+d,'hand'+d],(560-z)/82+.15)
        foot=STANCE[k]
        if name.endswith(('middle toe','hallux','inner toe','outer toe')):
            return {('hallux' if name.endswith('hallux') else 'toe_inner' if 'inner' in name else
                     'toe_outer' if 'outer' in name else 'toe')+d:1}
        if (name.endswith(('toes','scaled foot','web')) and z<37) or 'hooked claw' in name:
            dx=s*x-foot
            if k==3:
                u=(dx*83/max(11,3-y)-9)/42
                return chain(['toe_inner'+d,'toe'+d,'toe_outer'+d],1+u)
            if y>11:return {'hallux'+d:1}
            if y>-9:return {'foot'+d:1}
            j=min(range(3),key=lambda j:abs(atan2(dx,-y)-atan2(STEP[k][j][0],-STEP[k][j][1])))
            return {TOES[j]+d:1}
        if name.endswith(GAITERS[k]):
            return mix('foot'+d,'tarsus'+d,ease((z-15)/29))
        if name.endswith(('ribbed cuff','wrapped shin','rolled trouser cuff')):
            return mix('tarsus'+d,'shin'+d,ease((z-ANKLE[k]+18)/36))
        if name=='Seat' or name=='Feather socket':return {'hips':1}
        if name.endswith((LEGS[k],'knee patch','trouser stitches')):
            if z>=KNEE[k]+51:
                shared=ease((z-HIP[k]+98)/60)*(1-ease(abs(x)/32))
                return mix('hips','thigh'+d,(1-shared)*ease((HIP[k]+21-z)/87))
            if z>KNEE[k]-73:
                bend=ease((z-KNEE[k]+47)/94)
                pad=0
                if k==0 and name.endswith('knee patch'):
                    pad=ease((-y-38)/34)*ease((z-186)/40)*ease((292-z)/33)
                weights={'thigh'+d:bend*(1-pad),'shin'+d:(1-bend)*(1-pad),
                         'pad'+d:bend*pad,'edge'+d:(1-bend)*pad}
                return {bone:q for bone,q in weights.items() if q>0}
            return mix('tarsus'+d,'shin'+d,ease((z-ANKLE[k]+17)/35))
        if name in KNOTS:
            j=KNOTS.index(name)
            parent='chest' if j==0 else 'spine'
            return mix(parent,'knot'+str(j),ease((-y-(71,73,71)[j])/20))
        if name in ('Two fringed falls','Reef knot') and z<495:
            return mix('hips','ties',ease((495-z)/50))
        if name=='Quay flap' or name=='Shoulder pin':
            return chain(['chest','flap','corner'],(abs(x)-57)/73)
        if name.endswith(('Quilted mantle','notched vest','linen fall','golden sprig',
                          'vented hem',*SKIRTS)) and z<WAIST[k]:
            n='1' if name==SKIRTS[1] else '0'
            reach=ease((WAIST[k]-z)/(49 if k!=2 else 60))
            along=ease((abs(y)-2)/30) if k==0 else ease((abs(y)-9)/52)
            return {j:q for j,q in {'hips':1-reach,'side'+n+d:reach*(1-along),
                          ('lap' if y<0 else 'back')+n:reach*along}.items() if q>0}
        return chain(['hips','spine','chest'],(z-WAIST[k]+18)/77)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        k=self.k
        f=t*64
        p=t*tau
        turning=clip=='turn'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        climb=work and k==0
        saddle=work and k==1
        dance=work and k==2
        water=work and k==3
        press=ease(t/.48)*(1-ease((t-.72)/.28)) if saddle else 0
        stride=sin(pi*min(t/.62,1))**2 if dance else 0
        sweep=ease((t-.14)/.86) if turning else ease((t-.37)/.63) if dance else 0
        yaw=(127 if dance else 90)*sweep
        patch=through(f,[(0,0),(15,0),(18,1),(21,1),(25,0),(64,0)]) if climb else 0
        curl=through(f,[(0,0),(32,0),(38,1),(41,1),(46,0),(64,0)]) if climb else 0
        plant=ease((t-.11)/.27) if water else 0
        transfer=ease((t-.44)/.41) if water else 0
        lift=sin(pi*min(t/.38,1))**2 if water else 0
        tuck=sin(pi*t)**2 if climb else 0
        lean=(9 if run else 4 if gait else 1.5)+44*press+17*tuck+6*stride+5*transfer
        delta=V((5*cos(p) if gait else 0,0,-6+1.6*sin(p)))
        if gait:delta.z-=11+3*cos(p*2)
        if turning or dance:delta.z-=16*sin(pi*sweep)**2+15*stride
        if climb:
            delta.y=through(f,[(0,0),(15,-6),(18,-14.9),(21,-14.9),(22,-8),(24,22),(28,-24),(35,-61),(43,-102),(51,-175),(59,-296),(64,-337)])
            delta.z=through(f,[(0,-6),(11,-37),(18,-86),(21,-86),(28,-16),(42,-18),(52,59),(58,145),(64,181)])
        if saddle:delta+=V((2*press,24*press,-83*press))
        if water:delta+=V((-14*lift+39*transfer,-32*transfer,-7*plant))
        pose={'hips':rot(z=yaw),'spine':rot(x=.54*lean,z=2*sin(p)),
              'chest':rot(x=.46*lean,z=1.6*sin(p)),
              'neck':rot(x=-.45*lean,z=2*sin(p)),
              'head':rot(x=-.38*lean+2*cos(p)+7*tuck,z=4*sin(p)+10*sin(pi*sweep)),
              'jaw':rot(x=4+3*sin(p-.32)+6*tuck+5*stride),
              'crest':rot(x=4*sin(p-.35)+5*press,y=3*sin(2*p-.6),z=2*cos(p))}
        lead=0
        for s,d in SIDES:
            u=(t+(0 if s==1 else .5))%1
            q=u*tau
            end=self.points['tarsus'+d].copy()
            tilt=rot()
            angle=0
            grip=0
            if gait:
                span=64 if run else 42
                floor=.43 if run else .56
                if u<floor:end.y+=span*(2*u/floor-1)
                else:
                    flight=(u-floor)/(1-floor)
                    grip=sin(pi*flight)**2
                    end.y+=span*cos(pi*flight)
                    end.z+=(58 if run else 32)*grip
            if turning or dance:
                phase=min(1.,max(0.,2*sweep-(0 if s>0 else 1)))
                foot=self.points['foot'+d]
                angle=(127 if dance else 90)*ease(phase)-yaw
                end+=rot(z=angle*.57)@foot-foot
                grip=sin(pi*phase)**2
                end.z+=35*grip
                if dance:
                    end.y-=s*107*stride
                    end.z+=29*stride*(s>0)
            if saddle:end+=V((35*s*press,-38*press,0))
            if water and s>0:end+=V((12*plant,-67*plant,50*lift))
            if climb:
                if s>0:
                    end.y=through(f,[(0,8),(20,-26),(25,-30),(28,-140),(33,-250),(39,-302),(64,-302)])
                    end.z=through(f,[(0,109),(20,121),(26,363),(31,373),(38,296),(64,296)])+18.09*curl+.87*curl*(1-curl)
                else:
                    end.y=through(f,[(0,8),(43,8),(53,-75),(59,-268),(64,-339)])
                    end.z=through(f,[(0,109),(43,109),(53,343),(58,378),(64,296)])
            a,c,h=Fox.leg(self.step_chain,d,delta,end,V((s*(.035+.45*press),-1,0)))
            if climb and s>0 and f<28:
                thigh=through(f,[(0,-2),(12,-34),(18,-43),(21,-43),(22,-41),(28,-84)])
                shin=through(f,[(0,3),(12,33),(18,35),(21,35),(28,31)])
                blend=1-ease((f-6)/5)+ease((f-21)/7)
                a=rot(x=thigh).slerp(a,blend)
                c=rot(x=shin-thigh).slerp(c,blend)
                h=(a@c).inverted()
            if angle:h=h@rot(z=.66*angle)
            pose['thigh'+d],pose['shin'+d],pose['tarsus'+d]=a,c,h@tilt
            pose['foot'+d]=rot(x=4*grip)
            for i,toe in enumerate(TOES):
                toe_curl=10*curl if climb and s>0 else 0
                toe_splay=s*(i-1)*7*plant if water and s>0 and i<3 else 0
                pose[toe+d]=rot(x=(8*grip+toe_curl)*(1 if i!=3 else -1),z=toe_splay)
            if k==0:
                for name in ('pad','edge'):
                    pose[name+d]=rot(x=5*patch if s>0 else 0)
            open_wing=12+3*sin(q-.65)+9*gait+18*press+19*tuck+24*stride+8*sin(pi*sweep)-8*transfer
            pose['shoulder'+d]=rot(y=-s*(2+.28*open_wing))
            pose['upper_arm'+d]=rot(x=6+3*sin(q)-18*press,y=-s*(3+.72*open_wing))
            pose['forearm'+d]=rot(x=5+9*sin(pi*sweep)+10*transfer,y=s)
            pose['hand'+d]=rot(x=4+1.8*sin(q-.4),y=s*3)
            for j in range(5):
                pose['fan'+str(j)+d]=rot(x=(j-2)*(1+open_wing*.16)+2*sin(q-.3*j),
                                           y=-s*(1+.07*open_wing+(j-2)*1.4*stride))
            lead=min(lead,degrees(a.to_euler().x))
            for i in range(2 if k==2 else 1):
                pose['side'+str(i)+d]=rot(x=1.6*sin(q-.48),y=-s*(5+4*gait+9*press+stride*(6+4*i)))
        for j in (-1,0,1):
            pose['tail'+str(j)]=rot(x=6+3*gait+3*sin(p-.5)+15*press+7*stride+5*tuck,
                                     y=-j*(4+9*press+12*stride+1.5*sin(p-.54)))
        for i in range(2 if k==2 else 1):
            pose['lap'+str(i)]=rot(x=(1.34 if climb else .94)*lead-3+1.4*sin(p-.47)-i*(2+stride*3))
            pose['back'+str(i)]=rot(x=2.1*sin(p-.73)+3+i*(2+stride*3))
        if k==1:
            for j in range(3):pose['knot'+str(j)]=rot(x=10*press)
        if k>=2:pose['ties']=rot(x=-3+2*sin(p-.58),y=3*cos(p-.2))
        if k==3:
            pose['flap']=rot(y=17+1.5*sin(p-.3)+4*sin(pi*sweep)+7*gait)
            pose['corner']=rot(y=12+2*sin(p-.65))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Bird(plate)
        rig.animate()
        rig.save()
