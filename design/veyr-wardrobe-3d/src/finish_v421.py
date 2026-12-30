"""V421. Reduced Harbour Buyer with five sprung pendants and a three-link fall.

Run with Blender -b --python-exit-code 1 -P src/finish_v421.py -- V421.
The editable study stays untouched. Secondary motion is integrated before export.
"""
from pathlib import Path
from math import sin, cos, pi, tau, sqrt
from functools import lru_cache
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_horn_women import Horn,CUT,rot,ease,mix,chain,SIDES

CUT['V421']=(1.86/910,63,117,166,172,'procession')
FALL=['shoulder_silk','silk_mid','silk_edge']
XS=(-83,-43,0,43,83)
SEALS=['seal_%02d'%i for i in range(1,6)]
DURATION={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36,'action_V421_procession':64}


@lru_cache(None)
def response(clip):
    # Eight independent angular springs. Driver is the acceleration of
    # a periodic torso excursion. Integrate at 120 Hz, sample at 30 Hz.
    n=DURATION[clip]*4
    dt=1/120
    omega=tau/(n*dt)
    excursion={'idle-loop':.001,'walk-loop':.012,'run-loop':.014,'turn':.008,
               'action_V421_procession':.037}[clip]
    x=[0.]*8
    v=x.copy()
    frames=[]
    for i in range(13*n+1):
        p=i*omega*dt
        if i>=12*n and i%4==0:frames.append(tuple(x))
        for k in range(8):
            # Seal cords vary in effective length and damping. The lower
            # silk links also respond to deflection of the preceding link.
            length=(.132,.144,.158,.171,.188,.37,.45,.50)[k]
            freq=sqrt(9.81/length)
            damping=.24+.035*k
            accel=excursion*omega**2*(sin(p)+.21*cos(2*p))
            force=accel/length
            if k>5:force+=.68*freq**2*x[k-1]
            v[k]+=dt*(force-2*damping*freq*v[k]-freq**2*sin(x[k]))
            x[k]+=dt*v[k]
            stop=(.154 if k<5 else .105)
            if abs(x[k])>stop:
                x[k]=stop if x[k]>0 else -stop
                v[k]*=-.14
    return frames


class Buyer(Horn):
    def accessories(self,bone):
        arm=self.rig.data.edit_bones
        for s,d in SIDES:
            # Move the elbow and grip onto this figure's broad, forward arms.
            a,b,c=V((s*117,0,695)),V((s*166,-6,565)),V((s*172,-53,430))
            for joint,start,end in [('upper_arm',a,b),('forearm',b,c),('hand',c,c+V((s*5,-11,-76)))]:
                j=arm[joint+d]
                self.points[joint+d]=start
                j.head=start*self.unit
                j.tail=end*self.unit
                if joint!='hand':
                    for i,f in enumerate((.27,.68),1):
                        twist=arm[joint+'_twist'+str(i)+d]
                        twist.head=start.lerp(end,f)*self.unit
                        twist.tail=start.lerp(end,f+.25)*self.unit
            grip=arm['Grip'+d[1:]]
            grip.head=(c+V((s*2,-10,-42)))*self.unit
            grip.tail=grip.head+V((0,-34,0))*self.unit
        for name,x in zip(SEALS,XS):
            y=-103+23*(x/83)**2
            bone(name,'hips',(x,y,537),(x,y-51,462))
        anchors=[(-142,0,690),(-202,0,507),(-224,0,272),(-232,0,42)]
        for i,name in enumerate(FALL):
            bone(name,FALL[i-1] if i else 'chest',anchors[i],anchors[i+1])
        bone('wrap','hips',(0,-94,521),(0,-110,339))

    def fit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            for v in o.data.vertices:
                p=tr@v.co/self.unit
                if name.endswith('gathers'):
                    # Take volume out of the inner seam while keeping the outer billow.
                    side=1 if name.startswith('Left') else -1
                    p.x=side*(65+(side*p.x-65)*(.85-.085*ease((p.z-214)/82)))
                    p.y*=.72-.11*ease((p.z-210)/105)
                    p.z-=15*ease((p.z-187)/130)
                if name=='West fall':
                    q=ease((682-p.z)/264)
                    p.x-=59*ease((684-p.z)/135)
                    p.y+=26*q*ease((p.y-6)/38)
                    p.z+=37*ease((380-p.z)/360)
                if name=='Cross wrap':
                    p.y*=1+.60*ease((445-p.z)/74)
                    p.x*=1+.10*ease((448-p.z)/74)
                if name=='Sash':
                    # Rear pleats rise behind the sash. Keep its lower folds outside the wrap.
                    back=ease((p.y+14)/53)
                    p.y+=back*13
                    p.x*=1+.044*back
                if name=='Brocade':
                    p.x*=.93
                if name.endswith(' arm'):
                    p.z-=34*ease((p.z-581)/70)
                    p.x+=(1 if p.x>0 else -1)*31*ease((p.z-575)/43)
                if name.endswith((' arm',' hand')):
                    p.x+=(1 if p.x>0 else -1)*10*ease((615-p.z)/172)
                v.co=inv@(p*self.unit)
            if name.endswith(' shoe'):o.name=name.replace('shoe','sole')
            if name in ('Porcelain','Gold repairs','Left lens','Right lens','Night crown','Nape'):continue
            ratio=(.50 if name.startswith('House seal') else .61 if name.endswith(('hand','arm','sole'))
                   else .46 if name.endswith(('gathers','sleeve')) else .16)
            mod=o.modifiers.new('Motion cut','DECIMATE')
            mod.ratio=ratio
            bpy.context.view_layer.objects.active=o
            bpy.ops.object.modifier_apply(modifier=mod.name)
            o.data.validate()
            o.data.update()
            if name.endswith(' shoe'):
                low=min((tr@v.co).z for v in o.data.vertices)
                for v in o.data.vertices:v.co.z-=low

    def weights(self,name,p):
        d='.L' if name.startswith('Left') else '.R'
        z=p.z
        if name.startswith('House seal'):return {SEALS[int(name[-1])-1]:1}
        if name=='West fall':return chain(['chest']+FALL,(696-z)/193+.46)
        if name=='Cross wrap':return mix('hips','wrap',ease((523-z)/122))
        if name=='Brocade':return chain(['hips','spine','chest'],(z-534)/64)
        if name=='Sash':return {'hips':1}
        if name in ('Hood','Collar','Folded back'):return {'chest':1}
        if name=='Nape':return chain(['chest','neck','head'],(z-708)/50)
        if name.endswith(' sleeve'):return mix('chest','upper_arm'+d,ease((710-z)/90))
        if name.endswith(' arm'):return mix('upper_arm'+d,'forearm'+d,ease((603-z)/78))
        if name.endswith(' hand'):return mix('forearm'+d,'hand'+d,ease((431-z)/30))
        if name.endswith(' sole'):return {'foot'+d:1}
        if name.endswith(' gathers'):
            if z>=293:return mix('thigh'+d,'hips',ease((z-293)/91))
            if z>=163:return mix('shin'+d,'thigh'+d,ease((z-198)/95))
            return mix('foot'+d,'shin'+d,ease((z-65)/63))
        return {'head':1}

    def motion(self,clip,t):
        p=t*tau
        walk=clip=='walk-loop'
        run=clip=='run-loop'
        parade=clip.startswith('action_')
        turn=clip=='turn'
        stride=82 if run else 70 if walk else 64 if parade else 0
        dip=17 if run else 13 if walk else 10 if parade else 5
        delta=V((6*cos(p),0,-dip-2.8*cos(2*p)))
        yaw=90*ease(t) if turn else 0
        pose={'hips':rot(z=yaw),'spine':rot(1.7*sin(p),0,1.9*sin(p)),
              'chest':rot(-1.3*sin(p),0,1.1*sin(p)),
              'neck':rot(z=2*sin(p)),'head':rot(2*sin(p),0,(16 if parade else 7)*sin(p)),
              'wrap':rot(-3-1.6*cos(2*p))}
        for s,d in SIDES:
            u=(t+(.5 if s<0 else 0))%1
            q=u*tau
            foot=self.points['foot'+d].copy()
            contact=.38 if run else .54
            if stride:
                if u<contact:foot.y+=stride*(2*u/contact-1)
                else:
                    phase=pi*(u-contact)/(1-contact)
                    foot.y+=stride*cos(phase)
                    foot.z+=(48 if run else 38 if walk else 29)*sin(phase)**2
            a,b,c=self.leg(d,delta,foot,V((s*.115,-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=a,b,c
            swing=(9 if run else 6 if walk else 4 if parade else 1.2)*cos(q)
            pose['upper_arm'+d]=rot(swing-3,-s*(5 if s>0 else 3.2))
            pose['forearm'+d]=rot(-6+2*sin(q))
            pose['hand'+d]=rot(1.8*sin(q-.4))
        sample=response(clip)[round(t*DURATION[clip])]
        for name,r in zip(SEALS+FALL,sample):
            pose[name]=rot(r*180/pi)
        return delta,pose


if __name__=='__main__':
    buyer=Buyer('V421')
    buyer.rig.name=buyer.rig.data.name='Shadowfolk'
    buyer.rig['lineage']='Shadowfolk'
    buyer.animate()
    buyer.save()
