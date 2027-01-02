"""Rig S106 on a copy of the interim rescue study. Shared adult Birdfolk rig for the first collection."""
from math import *
from pathlib import Path
from types import SimpleNamespace
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from bird_first import IDS,UNIT,WAIST,STANCE,HIP,KNEE,ANKLE,EYE,TOES,STEP,UPPER,LOWER,NECK,GAZE,BILL
from finish_fox import Fox,rot,mix,ease,chain,SIDES
from s106 import BEACON,CASE,ARMOUR,POS


class Bird(Fox):
    verbs=('braking_stroke',)

    def geometry(self,code):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        root=bpy.data.objects[code]
        return root,list(root.children)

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
        hip,knee,ankle,foot,z,eye=HIP[k],KNEE[k],ANKLE[k],STANCE[k],WAIST[k],EYE[k]
        joint('root',None,(0,0,0),(0,0,55))
        joint('hips','root',(0,4,hip),(0,1,z))
        joint('spine','hips',(0,1,z),(0,-5,z+74))
        joint('chest','spine',(0,-5,z+74),(0,1,z+165))
        joint('neck','chest',(0,1,z+165),(0,5,eye-44))
        joint('head','neck',(0,5,eye-44),(0,-3,eye+26))
        joint('crest','head',(0,8,eye+27),(0,62,eye+68))
        for s,d in SIDES:
            joint('shoulder'+d,'chest',(s*35,1,z+148),(s*88,1,z+116))
            joint('upper_arm'+d,'shoulder'+d,(s*88,1,z+116),(s*128,6,z+20))
            joint('forearm'+d,'upper_arm'+d,(s*128,6,z+20),(s*154,11,z-60))
            joint('hand'+d,'forearm'+d,(s*154,11,z-60),(s*166,16,z-122))
            for j in range(5):
                joint('fan'+str(j)+d,'hand'+d,(s*(134+j*3),j*9-19,z-35),
                      (s*(157+13*j),-37+j*18,z-204-j*15))
            joint('thigh'+d,'hips',(s*40,5,hip),(s*foot,-7,knee))
            joint('shin'+d,'thigh'+d,(s*foot,-7,knee),(s*foot,13,ankle))
            joint('tarsus'+d,'shin'+d,(s*foot,13,ankle),(s*foot,4,23))
            joint('foot'+d,'tarsus'+d,(s*foot,4,23),(s*foot,-15,14))
            for j,(x,y) in enumerate(STEP):
                joint(TOES[j]+d,'foot'+d,(s*foot,4,21),(s*(foot+x),4+y,8))
        for j in (-1,0,1):
            joint('tail'+str(j),'hips',(j*18,64,z-10),(j*52,115,z-251))
        self.accessories(joint)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in data.bones}
        ends=dict(self.points)
        for _,d in SIDES:ends['foot'+d]=self.points['tarsus'+d]
        self.step_chain=SimpleNamespace(points=ends)
        self.bind()
        rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def accessories(self,joint):
        for s,d in SIDES:
            p=V((s*POS.x,POS.y,POS.z))
            joint('case'+d,'hips',p,p+V((0,0,46)))

    def weights(self,name,p):
        k=self.k
        x,y,z=p
        d='.L' if name.startswith('Left') or (not name.startswith('Right') and x>=0) else '.R'
        h=z-WAIST[k]
        if name==LOWER:
            if z>=KNEE[k]+51:return mix('hips','thigh'+d,ease((HIP[k]+21-z)/89)*ease(abs(x)/32))
            if z>KNEE[k]-62:return mix('shin'+d,'thigh'+d,ease((z-KNEE[k]+35)/70))
            if z>53:return mix('tarsus'+d,'shin'+d,ease((z-ANKLE[k]+18)/36))
            return mix('foot'+d,'tarsus'+d,ease((z-10)/26))
        if name.split()[-1] in TOES:return {name.split()[-1]+d:1}
        if name in (GAZE,BILL):return {'head':1}
        if name in (NECK,'Nape feathers'):
            return chain(['chest','neck','head'],(z-WAIST[k]-162)*2/(EYE[k]-WAIST[k]-191))
        if name=='Crown feathers':return mix('head','crest',ease((y-1)/69))
        if name.startswith('Tail fan'):return {'tail'+name.split()[-1]:1}
        if ' fan ' in name:return {'fan'+name[-1]+d:1}
        if (name==UPPER and self.sleeve) or name.endswith('coverts'):
            if h>68:return chain(['chest','shoulder'+d,'upper_arm'+d],(abs(x)-60)/22)
            return chain(['upper_arm'+d,'forearm'+d,'hand'+d],(59-h)/78+.42)
        return self.costume(name,d,x,y,z,h)

    def costume(self,name,d,x,y,z,h):
        if name.endswith(CASE):return {'case'+d:1}
        if name=='Case harness':return {'hips':1}
        if name.endswith('shin shell'):return {'shin'+d:1}
        if name.endswith(ARMOUR) or (name.endswith(BEACON) and name!=BEACON):
            return {'shoulder'+d:1}
        return chain(['hips','spine','chest'],(h+14)/55)

    def motion(self,clip,t):
        k=self.k
        action=clip.startswith('action_')
        brake=action and k in (0,1)
        turn=clip=='turn'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        p=t*tau
        pulse=sin(pi*t)**2
        sweep=ease((t-.155)/.845) if turn else 0
        yaw=90*sweep
        flare=ease(t/.45)*(1-ease((t-.49)/.5)) if brake else 0
        air=1-ease(t/.67) if brake else 0
        settle=sin(pi*max(0,min(1,(t-.52)/.48)))**2 if brake else 0
        lean=(8 if run else 4 if gait else 1.5)-18*flare+8*settle
        delta=V((4*cos(p) if gait else 0,0,-5+1.6*sin(p)))
        if gait:delta.z-=10+3*cos(p*2)
        if turn:delta.z-=10*sin(pi*sweep)**2
        if brake:delta.z+=151*air-62*flare-26*settle
        look=5*sin(p)
        pose={'hips':rot(z=yaw),'spine':rot(x=lean*.45+.75*cos(p),z=1.6*sin(p)),
              'chest':rot(x=lean*.55+.6*sin(p),z=2*sin(p)),
              'neck':rot(x=-lean*.5,z=look*.4),
              'head':rot(x=-lean*.5+2*cos(p)+5*flare,z=look*.6-3.6*sin(p)),
              'crest':rot(x=2.3*sin(p-.5)+7*flare,y=-2.2*sin(2*p-.6),z=1.5*cos(p))}
        for s,d in SIDES:
            u=(t+(0 if s==1 else .5))%1
            q=u*tau
            end=self.points['tarsus'+d].copy()
            contact=.43 if run else .58
            tuck=0
            phase=0
            if gait:
                span=(64 if run else 39)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    tuck=sin(pi*flight)**2
                    end.y+=span*cos(pi*flight)
                    end.z+=(50 if run else 34)*tuck
            if turn:
                phase=min(1.,max(0.,2*sweep-(0 if s>0 else 1)))
                foot=self.points['foot'+d]
                end+=rot(z=(90*ease(phase)-yaw)*.43)@foot-foot
                tuck=sin(pi*phase)**2
                end.z+=32*tuck
            if brake:
                end.y+=39*air-142*flare
                end.z+=144*air
                end.x+=s*14*flare
                tuck=air
            tilt=rot()
            if gait or turn:
                amount=min(29*tuck,49-(end.y-delta.y-13))
                tilt=rot(x=-degrees(asin(max(0,amount)/89)))
                span=self.points['foot'+d]-self.points['tarsus'+d]
                end+=span-tilt@span
            a,c,f=Fox.leg(self.step_chain,d,delta,end,V((s*.045,-1,0)))
            if turn:f=f@rot(z=(90*ease(phase)-yaw)*.63)
            pose['thigh'+d]=a
            pose['shin'+d]=c
            pose['tarsus'+d]=f@tilt
            pose['foot'+d]=tilt.inverted()@rot(x=6*tuck)
            for toe in TOES:
                pose[toe+d]=rot(x=(10 if toe!='hallux' else -16)*tuck)
            fold=sin(pi*min(t/.31,1.))**2 if turn else 0
            opening=14+3*sin(q-.65)+9*gait
            if brake:opening+=49*flare-7*air
            pose['shoulder'+d]=rot(y=-s*(2+.28*opening))
            pose['upper_arm'+d]=rot(x=6+3*sin(q),y=-s*(4+.72*opening))
            pose['forearm'+d]=rot(x=5+14*fold-13*flare,y=s*1.5)
            pose['hand'+d]=rot(x=3+12*fold+2*sin(q-.4)-6*flare,y=s*3)
            for j in range(5):
                pose['fan'+str(j)+d]=rot(x=(j-2)*(1+opening*.15)+2*sin(q-.3*j),
                                           y=-s*(.12*opening+(j-2)*3*flare))
        for j in (-1,0,1):
            pose['tail'+str(j)]=rot(x=7+5*gait+3*sin(p-.5)+32*flare,
                                      y=-j*(3+17*flare+2*sin(p-.54)))
        return delta,pose


if __name__=='__main__':
    rig=Bird('S106')
    rig.animate()
    rig.save()
