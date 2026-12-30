"""Child-size fittings for the four Dry Nave plates."""
from pathlib import Path
import math
from math import sin, cos, pi, tau
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import build, form, surface, nave_child
from finish_nave_women import Nave
from finish_bear import Bear
from finish_elf import Child
from finish_fox import SIDES, ease, rot, chain, mix
from finish_glade_young import reduce

UNITS=dict(zip(('413','423','433','443'),[v/910 for v in (1.22,1.265,1.235,1.295)]))
UPPER='Joined shoulders sleeves wrists and palms'
LOWER='Joined seat and gathered legs'
HOOD='Folding hood'


def cut(code):
    """Sample both states from the original parametric cloth. Freeze the same points on each."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pack=surface.prepare
    stripe,ball,grid,patch=[getattr(nave_child,k) for k in ('stripe','ball','grid','patch')]

    def trim(parts):
        import bmesh
        for o in parts:
            if o.name==HOOD or o.name.startswith('Joined'):continue
            mesh=bmesh.new()
            mesh.from_mesh(o.data)
            bmesh.ops.remove_doubles(mesh,verts=mesh.verts[:],dist=.000004)
            bmesh.ops.dissolve_degenerate(mesh,edges=mesh.edges[:],dist=.000001)
            mesh.to_mesh(o.data)
            mesh.free()
            o.data.update()
        reduce(parts,(UPPER,LOWER,HOOD,'fingers','Shell mask','obsidian eye'))

    def stars(p,r,c,n=16,m=10,rot=None):
        if form._current=='Night crown':
            if type(r) in (float,int):
                if r<1.6:return
                n,m=4,3
            elif r[0]>50:n,m=20,14
            else:n,m=8,6
        else:n,m=7,4
        return ball(p,r,c,n,m,rot)

    def fold(rows,c,**kwargs):
        return grid([line[::2] for line in rows[::3]],c,**kwargs)

    def shell(rows,c):
        step=4 if len(rows[0])==33 else 2
        lines=rows[::2] if len(rows)>2 else rows
        return patch([line[::step] for line in lines],c)

    def piping(pts,r,c,n=5,loop=False):
        if form._current==HOOD:
            if len(pts)==2 or r==2.1:return
            return stripe(pts[::2] if loop else pts[::4],r,c,4,loop)
        step=13 if len(pts)>75 else 4
        inds=sorted(set(list(range(0,len(pts),step))+[len(pts)-1]))
        if n==6 and len(pts)==26:return
        return stripe([pts[i] for i in inds], [r[i] for i in inds] if isinstance(r,list) else r,c,4,loop)

    if code=='443':
        import m443
        mark=m443.stripe
        def braid(pts,*args,**kwargs):
            if form._current.endswith(' tall boot') and len(pts)==30:
                # The toe welt is built into the sole below this line.
                return
            return mark(pts,*args,**kwargs)
        m443.stripe=braid

    try:
        nave_child.stripe,nave_child.ball,nave_child.grid,nave_child.patch=piping,stars,fold,shell
        surface.prepare=trim
        return (*build.model(code)[:2],UNITS[code])
    finally:
        if code=='443':m443.stripe=mark
        surface.prepare=pack
        nave_child.stripe,nave_child.ball,nave_child.grid,nave_child.patch=stripe,ball,grid,patch

# Hips, knee, ankle spread, shoulder, elbow, wrist, work clip.
CUT={
    '413':(446,252,55,(86,0,668),(135,-1,569),(161,-14,436),'sledge'),
    '423':(449,252,56,(83,0,671),(139,-6,565),(169,-16,435),'button'),
    '433':(448,245,58,(90,0,669),(134,-10,567),(141,-21,466),'climb'),
    '443':(447,250,57,(83,0,671),(122,-6,565),(151,-16,435),'rail'),
}


class Nipper(Nave):
    def __init__(self,code):
        self.plate=code
        self.k=int(code[1])
        self.root,self.parts,self.unit=cut(code)
        self.hip,self.knee,self.stance,shoulder,elbow,wrist,self.verb=CUT[code]
        self.shoulder,self.elbow,self.wrist=[p[2] for p in (shoulder,elbow,wrist)]
        self.floor,self.waist,self.chest,self.neck,self.mask=910,526,626,707,757
        self.fit()
        self.arm_rows={}
        if self.k in (2,4):
            body=bpy.data.objects[UPPER]
            assert len(body.data.vertices)==294+2*384
            for i,v in enumerate(body.data.vertices):
                if i>=294:
                    p=body.matrix_world@v.co/self.unit
                    self.arm_rows[tuple(p)]=((i-294)%384)//16
        count=sum(len(obj.data.loop_triangles) for obj in self.parts)
        print('NAVE',code,count,flush=True)
        assert count<=18000
        arm=bpy.data.armatures.new('Shadowfolk')
        self.rig=bpy.data.objects.new('Shadowfolk',arm)
        self.rig['motion_owner']='baked'
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,70))
        bone('hips','root',(0,0,self.hip),(0,0,self.waist))
        bone('spine','hips',(0,0,self.waist),(0,0,self.chest))
        bone('chest','spine',(0,0,self.chest),(0,0,self.neck))
        bone('neck','chest',(0,0,self.neck),(0,0,self.mask))
        bone('head','neck',(0,0,self.mask),(0,0,875))
        bone('Seat','hips',(0,18,self.hip-45),(0,18,self.hip-15))
        for s,d in SIDES:
            a,b,c=[V((s*p[0],p[1],p[2])) for p in (shoulder,elbow,wrist)]
            bone('shoulder'+d,'chest',(s*29,0,self.shoulder+5),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-5),-9,self.knee)
            ankle=(s*self.stance,0,53)
            self.half_hip=44
            bone('thigh'+d,'hips',(s*self.half_hip,0,self.hip),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-53,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-53,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
        self.auxiliary(bone)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def auxiliary(self,bone):
        h=self.hip
        for s,d in SIDES:
            bone('lap'+d,'hips',(s*54,-54,h+39),(s*72,-98,h-114))
            bone('vent'+d,'hips',(s*54,56,h+38),(s*72,97,h-114))
        if self.k==1:
            bone('bag','spine',(0,89,594),(0,106,502))
        if self.k==2:
            bone('pinch','hand.L',(163,-34,404),(158,-44,384))
            bone('finger','hand.L',(163,-28,384),(159,-34,350))
        if self.k==3:
            bone('knot','hips',(68,-65,525),(80,-92,407))
        if self.k==4:
            bone('knot','hips',(-51,-65,526),(-71,-104,392))
            bone('cape','upper_arm.R',(-88,0,657),(-141,0,553))

    def lap(self,name,z):
        return name in ('Blue snow coat','Snow coat border','Rear apron','Front apron','Flour scatter') or \
               name.endswith(('riding skirt','galloping foal','lapped panel')) or \
               name in ('Offset facing','Horn toggles') and z<515

    def fit(self):
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            if name==HOOD:continue
            if self.k==2 and name=='Left fingers':
                # The thumb starts further up the palm. Classify once in the
                # rest pose so its complete rings close together.
                nodes={v.index:[] for v in obj.data.vertices}
                for edge in obj.data.edges:
                    a,b=edge.vertices
                    nodes[a].append(b)
                    nodes[b].append(a)
                pts=[tr@v.co/self.unit for v in obj.data.vertices]
                seed=max(nodes,key=lambda i:pts[i].z)
                group,queue=set(),[seed]
                for i in queue:
                    if i in group:continue
                    group.add(i)
                    queue.extend(nodes[i])
                self.thumb={tuple(pts[i]) for i in group}
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                s=1 if x>0 else -1
                if name=='Canal collar':
                    # Tuck the return inside the short cape at the nape.
                    y-=19*ease((y-28)/49)*ease((-x+22)/40)
                    x*=1-.235*ease((-x+21)/52)
                    y*=1-.18*ease((-x+35)/42)*ease((-y+35)/52)
                elif name in ('Oiled half cape','Pale branch'):
                    y+=10*ease((y-15)/65)
                elif name=='Folded sash':
                    w=ease((565-z)/31)
                    x*=1+.128*w
                    y*=1+.16*w
                elif self.k==3 and name=='Apron knot':
                    y-=7
                elif name=='Cross wound sash':
                    x*=1.082
                    y*=1.12
                elif self.k==4 and name.endswith('lapped panel'):
                    w=ease((516-z)/98)
                    settle=ease((z-489)/41)
                    x*=1+.11*w-.04*settle
                    y*=1+.28*w-.03*settle
                elif name=='Pier knot':
                    y-=17
                elif name=='Riding cowl':
                    z-=17*ease((-y-12)/47)
                elif self.lap(name,z):
                    w=ease((516-z)/98)
                    x*=1+.11*w
                    y*=1+.28*w
                    if self.k==3:
                        y*=1+.19*w
                        x*=1+.14*w
                elif name.endswith(('baker breeches','tucked breeches','breeches','quilt stitching')):
                    x=s*56+(x-s*56)*.89
                    y*=.85
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '):d='.R'
        if name.startswith('Left '):d='.L'
        if name in ('Shell mask','Mask lining','Night crown') or name.endswith('obsidian eye'):
            return {'head':1.}
        if name in ('Throat',HOOD):
            return chain(['chest','neck','head'],(z-704)/24)
        if name in ('Canal collar','Sun pin','Folded kerchief','Laurel selvage','Riding cowl','River pin','Shoulder wrap'):
            return {'chest':1}
        if name in ('Pale branch','Oiled half cape'):
            return mix('chest','cape',ease((-x-62)/51)*ease((695-z)/45))
        if name in ('Rear satchel','Rear lock'):return {'bag':1.}
        if name in ('Chest satchel','Chest lock'):return {'spine':1.}
        if name.endswith('horn button'):
            return {'chest':1.} if name.startswith('First') else {'spine':1.}
        if name in ('Pier knot','Apron knot'):
            return mix('hips','knot',ease((519-z)/68))
        if name in ('Folded sash','Cross wound sash','Red girth','Trouser seat','Seat lining','Seat'):return {'hips':1.}
        if name.endswith(('snow gaiter','knee repair','side darning','tucked breeches','breeches','quilt stitching','stocking','boot','boot and bindings','ash clog')):
            if z>=self.hip-76:return mix('hips','thigh'+d,ease((self.hip+30-z)/74))
            if z<103:return mix('foot'+d,'shin'+d,ease((z-52)/48))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+30)/62))
        if self.lap(name,z) and z<524:
            front=(1. if y<0 else 0.) if self.k==3 else ease((77-y)/154)
            drop=ease((525-z)/66) if self.k==3 else ease((500-z)/117)
            return {'hips':1-drop,'lap'+d:front*drop,'vent'+d:(1-front)*drop}
        if name==LOWER or (name==UPPER and self.sleeve):
            return Child.weights(self,name,p)
        if name.endswith(('sleeve','elbow darn','cuff braid','glove binding')):
            return Bear.weights(self,'sleeve',p)
        if name.endswith(('mitten','red star','open hand','moon inlay','fingers','crescent')):
            if self.k==2 and d=='.L':
                if tuple(p) in self.thumb:return mix('hand.L','pinch',ease((404-z)/17))
                return mix('hand.L','finger',ease((383-z)/22))
            return {'hand'+d:1.}
        return chain(['hips','spine','chest'],(z-self.waist)/((self.chest-self.waist)*.5))

    def pinch(self,pose,progress,grip):
        # Solve the two links in chest space so leaning towards the button
        # preserves the pinch. Guide the elbow outwards over the coat vent.
        a,b,c=[self.points[k+'.L'] for k in ('upper_arm','forearm','hand')]
        from mathutils import Quaternion
        button=V((59,-82-17*(1-grip)-29*(1-progress)**.45,666))
        held=V((165,-40,364))-c
        direction=V((-.81,.34,.47)).normalized()
        reach=Quaternion(direction,math.radians(-126))@held.rotation_difference(direction)
        target=button-reach@held-a
        u=target.normalized()
        r=target.length
        l,h=(b-a).length,(c-b).length
        along=(r*r+l*l-h*h)/(2*r)
        pole=V((1,-.85,-.97))
        bend=(pole-u*pole.dot(u)).normalized()
        elbow=u*along+bend*math.sqrt(l*l-along*along)
        arm=(b-a).rotation_difference(elbow)
        forearm=(c-b).rotation_difference(target-elbow)
        for key,q in [('upper_arm.L',arm),('forearm.L',arm.inverted()@forearm),('hand.L',forearm.inverted()@reach)]:
            pose[key]=pose[key].slerp(q,progress)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        seat,pinch,step,bridge=[work and self.k==i for i in range(1,5)]
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau
        progress=ease(t) if turn else 0
        reach=90*progress
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=10*sin(pi*progress)**2
        w=sin(pi*t)**2 if work else 0
        low=ease((t-.05)/.69) if seat else 0
        fold=ease((t-.04)/.41)*ease((1-t)/.27) if pinch else 0
        ascend=ease((t-.44)/.43) if step else 0
        look=ease((t-.05)/.41)*ease((1-t)/.29) if bridge else 0
        if seat:delta=V((0,152*low,-6-131*low))
        if pinch:delta=V((9*w,0,-7-8*w))
        if step:delta=V((17*sin(p),-47*ease(t/.45)-135*ascend,-6-19*w+127*ascend))
        if bridge:delta=V((-12*look,17*look,-6-9*look))
        lean=10 if run else 3.5 if gait else 1.4
        torso=(9 if run else 4)*sin(p)
        if seat:lean=11*w-14*low
        if pinch:lean=7*fold
        if step:lean=5+9*w
        if bridge:
            lean=14*look
            torso=29*look
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torso),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torso),
              'neck':rot(x=-.22*lean+.45*cos(p)+2.5*fold+2.4*look,z=1.6*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+8*fold+9*look,
                         z=(9 if turn else 3)*sin(p)+look*10)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            pole=V((s*.09,-1,0))
            if gait:
                contact=.42 if run else .60
                span=(84 if run else 58)*(.76 if self.k==1 else 1)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(52 if run else 29)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-reach
                end.x+=s*25*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=16*sin(pi*phase)**2
                sole=rot(z=foot_angle)
            if seat:end.y-=34*low
            if step:
                start=(0 if s==1 else .43)
                rise=ease((t-start)/.24)
                advance=ease((t-start-.17)/.24)
                end.z+=rise*(127+47*sin(pi*advance))
                end.y-=185*advance
            if bridge:end.y+=s*31*look
            a,b,c=self.leg(d,delta,end,pole)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(19 if run else 12)*cos(q) if gait else 2*sin(q)
            bend=(20 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=[12,15,16,13][self.k-1]
            roll=3*sin(q-.15)
            yaw=0
            if seat:
                swing=-54*low
                bend+=28*low
                yaw=-s*13*low
            if step:
                swing+=25*sin(q)
                spread+=17*w
            if bridge:
                spread+=6*look
                swing-=37*look
                bend+=26*look
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,yaw-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            wave=sin(q-.5)
            front=18 if run else 12 if gait else 8
            back=10 if gait else 4
            if step:
                front+=59*ease((t-start+.05)/.25)*ease((start+.86-t)/.34)
            pose['lap'+d]=rot(x=-front-63*low**.7+1.4*wave)
            pose['vent'+d]=rot(x=back+58*low+2.2*wave)
        if self.k==1:
            pose['bag']=rot(x=2.2*sin(p-.32))
        if self.k==2:
            grip=ease((t-.46)/.1)*ease((.74-t)/.12) if pinch else 0
            if pinch:self.pinch(pose,fold,grip)
            pose['pinch']=rot(y=-9*grip)
            pose['finger']=rot(y=10*grip)
        if self.k in (3,4):
            pose['knot']=rot(x=-17-(28*w if step else 0),y=4*sin(p-.25))
        if self.k==4:pose['cape']=rot(y=1.6*sin(p-.45))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Nipper(plate)
        wearer.animate()
        wearer.save()
