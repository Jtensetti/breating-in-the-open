"""The bellows treader. Fit a separate skinned copy of the checked original."""
from pathlib import Path
import sys
from math import sin,cos,pi,tau,sqrt
import bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox,SIDES,rot,ease,mix,chain
from functools import lru_cache
DUR={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36}
U=1.89/915
@lru_cache(None)
def spring(clip,n):
    # Four short hem oscillators, entrained to a periodic pelvis excursion.
    a={'idle-loop':.32,'walk-loop':1.,'run-loop':1.4,'turn':.8}.get(clip,1.7)
    x=[0.]*4;v=x.copy();out=[]
    for i in range(10*n*4+1):
        if i>=9*n*4 and i%4==0:out.append(tuple(q*180/pi for q in x))
        for k in range(4):
            v[k]+=(a*sin(i*tau/(4*n)+k*.32)-9*v[k]-(46+6*k)*x[k])/120
            x[k]=max(-.13,min(.13,x[k]+v[k]/120))
    return out

class Treader(Fox):
    unit=U;plate='V312';verb='tread_bellows'
    def __init__(self):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend/V312.blend'),load_ui=False,use_scripts=False)
        self.root=bpy.data.objects[self.plate];self.parts=list(self.root.children)
        scores={o:len(o.data.loop_triangles)**.78*(1.3 if o.name.endswith(('checked tail','crescent hand','leggings')) or 'mask' in o.name else 1.) for o in self.parts};total=sum(scores.values())
        for o in self.parts:
            bpy.context.view_layer.objects.active=o
            mod=o.modifiers.new('Close mesh reduction','DECIMATE');mod.ratio=min(1.,17400*scores[o]/total/len(o.data.loop_triangles));mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_apply(modifier=mod.name);o.data.validate();o.data.update()
        self.fit()
        arm=bpy.data.armatures.new('Shadowfolk');self.rig=bpy.data.objects.new('Shadowfolk',arm)
        self.root.users_collection[0].objects.link(self.rig);self.rig.parent=self.root;self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig;bpy.ops.object.mode_set(mode='EDIT');self.points={}
        def bone(n,parent,p,q):
            b=arm.edit_bones.new(n);b.head=V(p)*U;b.tail=V(q)*U
            if parent:b.parent=arm.edit_bones[parent]
            self.points[n]=V(p)
        bone('root',None,(0,0,0),(0,0,70));bone('hips','root',(0,0,475),(0,0,575));bone('spine','hips',(0,0,575),(0,0,672));bone('chest','spine',(0,0,672),(0,0,773));bone('neck','chest',(0,0,773),(0,0,820));bone('head','neck',(0,0,820),(0,0,910))
        bone('hood','chest',(0,38,745),(0,63,807))
        for s,d in SIDES:
            a,b,c=V((s*105,1,730)),V((s*152,0,604)),V((s*175,-17,484))
            bone('shoulder'+d,'chest',(s*35,0,735),a)
            bone('upper_arm'+d,'shoulder'+d,a,b);bone('forearm'+d,'upper_arm'+d,b,c);bone('hand'+d,'forearm'+d,c,c+V((s*4,-12,-75)))
            bone('Grip'+d[1:],'hand'+d,c+V((0,-10,-35)),c+V((0,-35,-35)))
            bone('thigh'+d,'hips',(s*48,0,477),(s*51,-6,257));bone('shin'+d,'thigh'+d,(s*51,-6,257),(s*73,1,65));bone('foot'+d,'shin'+d,(s*73,1,65),(s*78,-76,14));bone('toe'+d,'foot'+d,(s*78,-76,14),(s*83,-112,10));bone('Sole'+d,'foot'+d,(s*73,-50,0),(s*76,-82,0))
            bone('tail'+d,'hips',(s*76,34,568),(s*104,72,430));bone('tail_tip'+d,'tail'+d,(s*104,72,430),(s*113,88,319));bone('lapel'+d,'hips',(s*43,-61,571),(s*65,-96,448))
        bpy.ops.object.mode_set(mode='OBJECT');self.rest={j.name:j.matrix_local.to_quaternion() for j in arm.bones};self.bind();self.rig.animation_data_create();bpy.context.scene.render.fps=30
    def fit(self):
        for o in self.parts:
            m=o.matrix_world.copy();inv=m.inverted();name=o.name
            for v in o.data.vertices:
                x,y,z=m@v.co/U;s=1 if x>0 else -1
                if name.endswith('checked tail'):
                    f=ease((575-z)/175);x*=1.13+.32*f;y*=1.15+.35*f
                    side=1 if name.startswith('Left') else -1
                    x+=side*11*ease((35-abs(x))/35)*ease((y-28)/42)
                elif name.endswith('pointed lapel'):
                    f=ease((574-z)/100);y-=12*f
                elif name=='Gathered hood':
                    # Outer funnel stays fixed at shoulders, flared side ridges frame the mask.
                    f=ease((z-748)/70);x*=1+.09*f;y*=1+.10*f;z-=13*f
                elif name.endswith('leggings'):
                    f=ease((540-z)/100)*ease((z-70)/80);x=s*(abs(x)*(.97-.06*f));y*=.93
                else:continue
                v.co=inv@(V((x,y,z))*U)
    def weights(self,name,p):
        x,y,z=p;d='.L' if name.startswith('Left') else '.R' if name.startswith('Right') or x<0 else '.L'
        if name in ('Ivory mask','Horn mask seat','Wild rose cheeks','Blue pin lights') or name.endswith('open ear'):return {'head':1.}
        if name=='Nape and speckled head':return chain(['chest','neck','head'],(z-745)/42)
        if name=='Gathered hood':return mix('chest','hood',ease((y-8)/55)*ease((z-730)/63))
        if name.endswith('shoulder cap'):return mix('chest','upper_arm'+d,ease((abs(x)-58)/47))
        if name.endswith('balloon sleeve'):
            if z>=686:return mix('chest','upper_arm'+d,ease((730-z+20)/64))
            return mix('forearm'+d,'upper_arm'+d,ease((z-562)/83))
        if name.endswith('cuff'):return mix('forearm'+d,'hand'+d,ease((493-z)/13))
        if name.endswith('crescent hand'):return {'hand'+d:1.}
        if name.endswith('soft shoe'):return mix('foot'+d,'shin'+d,ease((z-50)/61))
        if name.endswith(('leggings','kneeband')):
            if z>=380:return mix('hips','thigh'+d,ease((490-z)/85))
            return mix('shin'+d,'thigh'+d,ease((z-224)/65))
        if name in ('Seat','Woven belt'):return {'hips':1.}
        if name.endswith('checked tail'):
            f=ease((568-z)/90);g=ease((432-z)/105);return {'hips':1-f,'tail'+d:f*(1-g),'tail_tip'+d:f*g}
        if name.endswith('pointed lapel'):return mix('hips','lapel'+d,ease((577-z)/65))
        return chain(['hips','spine','chest'],(z-575)/55)
    def motion(self,clip,t):
        p=t*tau;act=clip.startswith('action');gait=clip in ('run-loop','walk-loop');run=clip=='run-loop';turn=clip=='turn'
        drives=spring(clip,DUR.get(clip,64))[round(t*DUR.get(clip,64))]
        a=ease(min(t,1-t)/.26) if act else 0
        delta=V((0,0,-6+sin(p)*2-8*a));yaw=90*ease(t) if turn else 0
        if gait:delta.z=-14-(7 if run else 4)*cos(2*p)
        if act:delta.x=10*sin(p)*a
        lean=(5 if gait else 1)+6*a
        pose={'hips':rot(z=yaw),'spine':rot(lean*.53),'chest':rot(lean*.47),'neck':rot(-lean*.4),'head':rot(-lean*.4,z=3*sin(p)*a),'hood':rot(x=drives[0]*.37)}
        for s,d in SIDES:
            u=(t+(0 if s>0 else .5))%1;q=u*tau;foot=self.points['foot'+d].copy()
            if gait:
                span=59 if run else 44;contact=.45 if run else .54
                if u<contact:foot.y+=span*(2*u/contact-1)
                else:w=pi*(u-contact)/(1-contact);foot.y+=span*cos(w);foot.z+=(50 if run else 32)*sin(w)**2
            if turn:
                ang=90*ease(max(0,min(1,2*t-(0 if s>0 else 1))));foot=rot(z=ang-yaw)@foot;foot.x+=s*25*sin(pi*t)**2;foot.z+=25*sin(pi*ang/90)**2
            if act:
                # Alternating pedal action, stance leg carries the weight.
                lift=(.5+.5*cos(q))*a if s<0 else 0
                if s<0:foot.y-=45*a;foot.z+=105*lift
            aa,b,c=self.leg(d,delta,foot,V((s*.22,-1,0)))
            if turn:c=c@rot(z=ang-yaw)
            pose.update({'thigh'+d:aa,'shin'+d:b,'foot'+d:c})
            pose['upper_arm'+d]=rot((13 if gait else 1)*cos(q)-16*a,-s*(15+4*a));pose['forearm'+d]=rot(-8-18*a+2*sin(q));pose['hand'+d]=rot(z=s*sin(q))
            # Keep the lifted tail panels outboard of the pedal path; short
            # gathered ends have controlled spring deflection.
            pitch=aa.to_euler().x*180/pi
            pose['tail'+d]=rot(x=5+pitch*.45+drives[1],y=-s*(5+10*a))
            pose['tail_tip'+d]=rot(x=3+drives[2],y=-s*(4+5*a))
            pose['lapel'+d]=rot(x=min(0,pitch*.45)-5-7*a+drives[3],y=-s*2)
        return delta,pose
if __name__=='__main__':
    t=Treader();t.animate();t.save()
