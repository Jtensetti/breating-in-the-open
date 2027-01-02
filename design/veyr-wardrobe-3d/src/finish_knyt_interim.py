"""Rig the charge pack, fan and shipping company studies."""
from pathlib import Path
import sys
import math
import bpy
from math import sin,cos,tau,pi
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_knyt_women import Knytw,chain,mix,SIDES,ease,rot,pulse
from s202 import fan_tip
from knyt_interim import TAIL_SHAPE,w


class Interim(Knytw):
    def __init__(self,plate):
        key=int(plate[1])
        old=w.TAIL[key]
        try:
            w.TAIL[key]=TAIL_SHAPE[key]
            path=w.tail_path(key)[0]
        finally:
            w.TAIL[key]=old
        super().__init__(plate,accessories=self.fittings,spiral=path)
        self.verb={1:'charge_coil',2:'reach_below_ribbons',4:'procession'}[key]

    def bind(self):
        # The braid and brocade are sewn into the hem. They flex with it.
        if self.k==4:
            cloth=next(m for o in self.parts if o.name=='Jacket body'
                       for m in o.data.materials if m.name!='Hardware')
            for o in self.parts:
                if o.name in ('Front diagonal sash','Front pearls','Rear diagonal sash','Rear pearls'):
                    tr=o.matrix_world.copy()
                    for v in o.data.vertices:
                        pt=tr@v.co/self.unit
                        extra=ease((653-pt.z)/112)*.09
                        pt.x*=1+extra
                        pt.y*=1+extra
                        v.co=tr.inverted()@(pt*self.unit)
                if o.name not in ('Coat braid','Gold brocade','Front diagonal sash','Rear diagonal sash'):continue
                for i,m in enumerate(o.data.materials):
                    if m.name=='Hardware':o.data.materials[i]=cloth
        super().bind()

    def fittings(self,bone):
        if self.k==1:
            bone('battery','chest',(0,105,601),(0,128,510))
            bone('collar','chest',(0,47,618),(0,79,685))
        if self.k==2:
            for s,d in SIDES:
                for j in range(3):
                    a=fan_tip(s,j)
                    bone('drop'+str(j)+d,'head',a,a+V((0,0,-46)))
                bone('ribbon'+d,'head',(s*19,133,782),(s*43,150,620))
                bone('ribbon_tip'+d,'ribbon'+d,(s*43,150,620),(s*66,164,437))
                bone('point'+d,'hips',(s*55,-75,437),(s*83,-98,303))
                bone('rear'+d,'hips',(s*55,77,437),(s*83,94,303))
        if self.k==4:
            bone('plume','head',(0,-113,889),(82,-32,1025))
            bone('plume_mid','plume',(82,-32,1025),(160,38,991))
            bone('plume_tip','plume_mid',(160,38,991),(223,100,855))
            bone('silk','hips',(0,-33,478),(0,-189,92))
            bone('silk_rear','hips',(0,33,478),(0,161,87))
    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left') else '.R'
        if name in ('Goggle frames','Saddler fan','Brim','Turban','Pleated hat','Rose'):
            return {'head':1.}
        if name=='High collar' and self.k==1:return {'collar':1.}
        if name in ('Battery','Pack charge'):return {'battery':1.}
        if name in ('Power strip','Webbing','Company ship','Riding collar','High collar','Ruby pin'):
            return {'chest':1.}
        if 'drop ' in name:return {'drop'+name[-1]+d:1.}
        if name.endswith('ribbon'):return mix('ribbon'+d,'ribbon_tip'+d,ease((680-z)/118))
        if name.endswith('coat point'):
            return mix('rear'+d,'point'+d,ease((48-y)/99))
        if name=='Belt':return {'hips':1.}
        if name=='White plume':
            return chain(['plume','plume_mid','plume_tip'],(x-45)/77)
        if name in ('Jacket body','Coat braid','Gold brocade','Vent bezel','Rear diagonal sash','Rear pearls',
                    'Front diagonal sash','Front pearls') and self.k==4:
            if z>=462:return chain(['hips','spine','chest'],(z-462)/67)
            front=ease((90-y)/174)
            w=ease((465-z)/149)
            # Preserve the embroidered socket on the returning cloth.
            w*=1-ease((y-81)/46)*ease((161-abs(x))/70)*ease((204-abs(233-z))/94)
            return {'hips':1-w,'silk':front*w,'silk_rear':(1-front)*w}
        if name.endswith('trouser inset'):return {'thigh'+d:1.}
        if name in ('Jacket body','Zip','Cross fastening'):
            return chain(['hips','spine','chest'],(z-self.hip)/67)
        return super().weights(name,p)

    def motion(self,clip,t):
        p=t*tau
        act=clip.startswith('action_')
        jog=clip=='run-loop'
        march=act and self.k==4
        gait=jog or clip=='walk-loop' or march
        turn=clip=='turn'
        pivot=ease(t) if turn else 0
        level=pulse(t,.05,.43,.65,.95) if act else 0
        coil,reach,parade=[level if self.k==i else 0 for i in (1,2,4)]
        lean=(5.1 if jog else 2.7 if gait else 1.2)+10*reach
        angle=sin(p)*(5 if gait else 2)+7*reach
        delta=V((0,0,-4+1.5*sin(p)))
        if gait:
            delta.x=7*cos(p)
            delta.z-=(21 if jog else 13)+(5 if jog else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*pivot)
            delta.z-=17*sin(pi*pivot)**2
        pose={'hips':rot(z=90*pivot),'spine':rot(x=.54*lean,z=.42*angle),
              'chest':rot(x=.46*lean+.6*sin(p-.32),z=.58*angle),
              'neck':rot(x=-.31*lean+.5*cos(p),z=2.3*sin(p)),
              'head':rot(x=-.35*lean+sin(p-.55)-8*coil,z=4*sin(p)+15*reach)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                planted=.43 if jog else .60
                span=(69 if jog else 46) if self.k==4 else (84 if jog else 58)
                if u<planted:end.y+=span*(2*u/planted-1)
                else:
                    flight=(u-planted)/(1-planted)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if jog else 23)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*pivot-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-90*pivot
                end.x+=s*52*sin(pi*pivot)**2
                end=rot(z=foot_angle)@end
                end.z+=26*sin(pi*phase)**2
            a,b,c=self.leg(d,delta,end,V((s*.12,-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if jog else 11)*cos(q) if gait else 1.3*sin(q)
            bend=(19 if jog else 6)+(5 if gait else 1.1)*sin(q)
            spread=9+9*reach+4*coil
            roll=3*sin(q-.15)
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend-9*coil,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            if self.k==2:
                for j in range(3):
                    pose['drop'+str(j)+d]=rot(x=(3+13*reach)*sin(2*p-.45*j-.3*s),
                                               y=(1+4*reach)*cos(2*p-.45*j-.4*s))
                pose['ribbon'+d]=rot(x=9+2*sin(p-.51)+6*reach,y=-3*s+1.5*cos(p))
                pose['ribbon_tip'+d]=rot(x=3+3*sin(p-1)+6*reach,y=4*sin(q-.86))
                pose['point'+d]=rot(x=-(27 if jog else 19 if gait or turn else 7)+3*sin(q-.75),y=-2*s)
                pose['rear'+d]=rot(x=(14 if gait or turn else 4)+1.2*sin(q-.72))
        for i,key in enumerate(self.tail_names):
            stroke=sin(p-.39*i)
            pose[key]=rot(x=1.6*stroke,z=(4 if i<2 else 1.2)*stroke)
        if self.k==1:
            pose['battery']=rot(x=.65*sin(p-.61))
            pose['collar']=rot(x=2.2*sin(p-.38))
            # Roll the coiled end about the outgoing horizontal axis below the battery.
            pose['tail_0']=rot(x=-9*coil,y=360*ease((t-.05)/.90) if act else 2*sin(p))
        if self.k==2:
            # Progressively release the curl by reducing each local bend.
            prior=Q()
            for i,key in enumerate(self.tail_names):
                a,b=self.tail_steps[i:i+2]
                tangent=(self.path[b]-self.path[a]).normalized()
                desired=tangent.rotation_difference(V((.09,1,-.12)).normalized())
                world=Q().slerp(desired,reach*(.32 if i==0 else .86))
                pose[key]=prior.inverted()@world@rot(z=1.5*sin(p-.26*i))
                prior=world
        if self.k==4:
            pose['tail_0']=rot(x=.23*sin(p))
            pose['tail_1']=rot(x=.31*sin(p-.36))
            for i,name in enumerate(('plume','plume_mid','plume_tip')):
                pose[name]=rot(x=(3+7*parade)*sin(2*p-.54*i),y=(3+6*parade)*cos(2*p-.59*i))
            pose['silk']=rot(x=-(17 if jog else 12 if gait or turn else 4)+1.7*sin(p-.31))
            pose['silk_rear']=rot(x=(9 if gait or turn else 4)+1.7*sin(p-.49))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Interim(plate)
        rig.animate()
        rig.save()
