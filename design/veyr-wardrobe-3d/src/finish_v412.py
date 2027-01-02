"""V412 memorial guest. Layered sleeves open on a measured ceremonial bow."""
from pathlib import Path
from math import sin,cos,pi,tau,sqrt
from functools import lru_cache
import sys,bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_horn_women import Horn,CUT,rot,ease,mix,chain,SIDES
UNIT=1.88212335/910
CUT['V412']=(UNIT,47,94,119,145,'memorial')
DUR={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36,'action_V412_memorial':64}

@lru_cache(None)
def flutter(clip):
    n=DUR[clip]*4;dt=1/120;f=tau/(n*dt);x=[0.]*4;v=x.copy();out=[]
    for i in range(10*n+1):
        p=i*dt*f
        if i>=9*n and i%4==0:out.append(tuple(x))
        for j in range(4):
            exc=(.01 if clip=='idle-loop' else .034 if clip=='walk-loop' else .052)*f*f*sin(p+.7*j)
            v[j]+=dt*(exc-(8+j)*v[j]-(42+3*j)*x[j])
            x[j]=max(-.071,min(.071,x[j]+dt*v[j]))
    return out

class Memorial(Horn):
    def accessories(self,bone):
        arm=self.rig.data.edit_bones
        def put(name,start,end):
            j=arm[name];j.head=V(start)*self.unit;j.tail=V(end)*self.unit;self.points[name]=V(start)
        for name,a,b in [('hips',(0,0,490),(0,0,590)),('spine',(0,0,590),(0,0,663)),
          ('chest',(0,0,663),(0,0,765)),('neck',(0,0,765),(0,0,807)),('head',(0,0,807),(0,0,880))]:put(name,a,b)
        for s,d in SIDES:
            a,b,c=V((s*91,0,749)),V((s*120,-7,617)),V((s*143,-79,465))
            for k,start,end in [('upper_arm',a,b),('forearm',b,c),('hand',c,c+V((s*3,-8,-76)))]:
                put(k+d,start,end)
                if k!='hand':
                    for i,f in enumerate((.27,.68),1):put(k+'_twist'+str(i)+d,start.lerp(end,f),start.lerp(end,f+.25))
            put('shoulder'+d,(s*20,0,750),a)
            put('Grip'+d[1:],c+V((0,-10,-44)),c+V((0,-42,-44)))
            a,b,c=V((s*44,0,484)),V((s*47,-5,270)),V((s*47,0,54))
            put('thigh'+d,a,b);put('shin'+d,b,c);put('foot'+d,c,(s*47,-70,15));put('toe'+d,(s*47,-70,15),(s*49,-96,12))
            put('Sole'+d,(s*47,-50,0),(s*47,-80,0))
            bone('lily'+d,'chest',(s*144,17,563),(s*186,12,360))
            bone('lily_tip'+d,'lily'+d,(s*186,12,360),(s*193,23,113))
            bone('fall'+d,'hips',(s*158,34,512),(s*208,79,302))
            bone('fall_tip'+d,'fall'+d,(s*208,79,302),(s*210,98,49))
            bone('stole'+d,'hips',(s*42,-70,601),(s*91,-91,310))
        bone('train','hips',(0,74,592),(0,143,300))
        bone('train_tip','train',(0,143,300),(0,220,43))
        bone('cascade','hips',(0,-101,596),(0,-119,260))

    def fit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy(); inv=tr.inverted()
            for v in o.data.vertices:
                p=tr@v.co/self.unit;s=(1 if p.x>=0 else -1)
                if name.endswith(('half stole','outer fall')) or name=='Train':
                    t=ease((590-p.z)/170)
                    p.x*=1+.17*t;p.z+=37*ease((265-p.z)/265)
                    if name=='Train':p.y+=30*t*ease((p.y+5)/70)
                    if name.endswith('half stole'):
                        p.y+=46*ease((560-p.z)/92)*ease((p.z-250)/95)*ease((abs(p.x)-85)/40)
                        p.y-=69*ease((121-abs(p.x))/39)*ease((590-p.z)/70)
                        p.y-=69*ease((427-p.z)/110)
                        p.x+=s*25*ease((452-p.z)/102)
                if name in ('Midnight cascade',):p.y-=36*ease((590-p.z)/160);p.z+=23*ease((320-p.z)/80)
                if name.endswith('mourning boot'):
                    s=1 if name.startswith('Left') else -1
                    p.x=s*(47+(s*p.x-47)*.76);p.y*=.86
                if name.endswith(('lily lining','lilies')):
                    p.x+=s*14*ease((566-p.z)/165)
                if name.endswith('layered sleeve'):
                    p.x+=s*5*ease((760-p.z)/170)
                v.co=inv@(p*self.unit)
            ratio=.15 if name.endswith(('layered sleeve','lilies','crescent hand','mourning boot','lily lining')) else .115 if name in ('Oval mask with two tactile crests','Train','Nape and speckled head') else .095
            mod=o.modifiers.new('Motion cut','DECIMATE');mod.ratio=ratio
            bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);o.data.validate();o.data.update()
            if name.endswith('mourning boot'):
                low=min((tr@v.co).z for v in o.data.vertices)
                for v in o.data.vertices:v.co.z-=low

    def weights(self,name,p):
        x,y,z=p;d='.L' if name.startswith('Left') or not name.startswith('Right') and x>=0 else '.R'
        if name in ('Dark mask seat','Inlaid lenses','Oval mask with two tactile crests'):return {'head':1}
        if name=='Nape and speckled head':return mix('neck','head',ease((z-751)/64))
        if name.endswith('folded lapel'):return {'chest':1}
        if name=='Black sash':return {'hips':1}
        if name=='Midnight cascade':return mix('hips','cascade',ease((616-z)/128))
        if name=='Train':return chain(['hips','train','train_tip'],(601-z)/191)
        if name.endswith('half stole'):return mix('hips','stole'+d,ease((595-z)/137))
        if name.endswith(('lily lining','lilies')):return chain(['chest','lily'+d,'lily_tip'+d],(564-z)/145)
        if name.endswith('outer fall'):return chain(['hips','fall'+d,'fall_tip'+d],(512-z)/155)
        if name.endswith('mourning boot'):
            if z>=310:return mix('thigh'+d,'hips',ease((z-310)/145))
            if z>=130:return mix('shin'+d,'thigh'+d,ease((z-230)/78))
            return mix('foot'+d,'shin'+d,ease((z-52)/65))
        if name.endswith(('layered sleeve','bare arm')):
            if z>=650:return mix('chest','upper_arm'+d,ease((759-z)/100))
            return mix('upper_arm'+d,'forearm'+d,ease((656-z)/83))
        if name.endswith('crescent hand'):return mix('forearm'+d,'hand'+d,ease((465-z)/35))
        return chain(['hips','spine','chest'],(z-590)/68)

    def motion(self,clip,t):
        p=t*tau;walk=clip=='walk-loop';run=clip=='run-loop';action=clip.startswith('action_');turn=clip=='turn'
        stride=62 if run else 42 if walk else 0
        dip=sin(pi*t)**2 if action else 0
        lean=33*dip
        delta=V((2*cos(p),0,-(12 if run else 8 if walk else 3)-2*cos(2*p)-9*dip))
        pose={'hips':rot(z=90*ease(t) if turn else 0),'spine':rot(.50*lean+.8*sin(p)),'chest':rot(.50*lean-.8*sin(p)),
              'neck':rot(-.26*lean),'head':rot(-.2*lean+2*sin(p),0,3*sin(p)),
              'train':rot(x=-2-2*sin(p)), 'train_tip':rot(x=-1), 'cascade':rot(-10)}
        sample=flutter(clip)[round(t*DUR[clip])]
        for j,(s,d) in enumerate(SIDES):
            u=(t+(.5 if s<0 else 0))%1;q=u*tau
            foot=self.points['foot'+d].copy();contact=.44 if run else .54
            if stride:
                if u<contact:foot.y+=stride*(2*u/contact-1)
                else:
                    phase=pi*(u-contact)/(1-contact);foot.y+=stride*cos(phase);foot.z+=(33 if run else 22)*sin(phase)**2
            a,b,c=self.leg(d,delta,foot,V((s*.19,-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=a,b,c
            swing=(8 if run else 5 if walk else 1.4)*cos(q)
            pose['upper_arm'+d]=rot(swing,-s*7)
            pose['forearm'+d]=rot(-5+2*sin(q));pose['hand'+d]=rot(0)
            if action:
                A,B,C=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
                target=(C+V((s*19,-15,0))).lerp(V((s*23,-211,702)),dip)-A
                target.y-=36*sin(pi*dip)
                l,h=(B-A).length,(C-B).length
                r=min(target.length,l+h-.03);direction=target.normalized()
                along=(r*r+l*l-h*h)/(2*r)
                pole=V((s*.90,.25,-1));bend=(pole-direction*pole.dot(direction)).normalized()
                elbow=direction*along+bend*sqrt(max(0,l*l-along*along))
                upper=(B-A).rotation_difference(elbow);fore=(C-B).rotation_difference(direction*r-elbow)
                pose['upper_arm'+d]=upper;pose['forearm'+d]=upper.inverted()@fore
                pose['hand'+d]=fore.inverted()@rot(-60*dip,0,s*7*dip)
            r=sample[j]*180/pi;f=sample[j+2]*180/pi
            reveal=ease((t-(.08 if j==0 else .22))/.24)-ease((t-(.48 if j==0 else .62))/.24) if action else 0
            pose['lily'+d]=rot(x=-3-18*reveal+r, y=-s*(5+6*reveal),z=s*(3+8*reveal))
            pose['lily_tip'+d]=rot(x=.6*r,y=-s*(3+4*reveal))
            pose['fall'+d]=rot(x=-4+20*reveal+f,y=-s*(7+10*reveal))
            pose['fall_tip'+d]=rot(x=.5*f+6*reveal,y=-s*(3+4*reveal))
            pose['stole'+d]=rot(x=1+3*dip+.5*f,y=-s*(5+4*dip))
        return delta,pose

if __name__=='__main__':
    model=Memorial('V412');model.rig.name=model.rig.data.name='Shadowfolk'
    model.rig['lineage']='Shadowfolk'
    model.animate();model.save()

