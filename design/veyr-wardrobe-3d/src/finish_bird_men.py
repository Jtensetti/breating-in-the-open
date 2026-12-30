"""Rig the three Birdfolk men on copies of their neutral studies.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/finish_bird_men.py -- V114 V314 V414
"""
from math import *
from pathlib import Path
from types import SimpleNamespace
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from bird_men import IDS,UNIT,WAIST,STANCE,HIP,KNEE,ANKLE,EYE,TOES,STEP,UPPER,LOWER,NECK,GAZE,BILL
from finish_fox import Fox,rot,mix,ease,chain,SIDES
from v414 import ANCHORS,PENDANTS

VERBS=('lower_wings','hitch_lining','rail_lean')


class Bird(Fox):
    def __init__(self,code):
        k=self.k=IDS.index(code)
        self.plate=code
        self.verb=VERBS[k]
        self.unit=UNIT[k]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        root=self.root=bpy.data.objects[code]
        self.parts=list(root.children)
        # On the animated copy give the rear tuck and fringe clearance over
        # the outer tail fans. Keep the centre of each attachment at the belt.
        for obj in self.parts:
            if obj.name not in ('Back tuck','Battery vent','Fringe') and not obj.name.endswith('back fringe'):continue
            world=obj.matrix_world
            for v in obj.data.vertices:
                p=world@v.co/self.unit
                h=WAIST[k]-p.z
                if k==0:p.y+=17*ease((h+22)/67)
                if k==1:p.y+=6*(1-ease(h/39))
                if obj.name=='Fringe':
                    p.y-=(8+14*ease((abs(p.x)-38)/54))*ease((h+12)/72)
                elif k==2:
                    p.y+=ease((119-abs(p.x))/43)*(18+max(0,h)*.54)
                    p.x+=copysign(19,p.x)*ease((abs(p.x)-46)/29)*ease((h-24)/80)
                v.co=world.inverted()@(p*self.unit)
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
            joint('shoulder'+d,'chest',(s*35,1,z+148),(s*97,1,z+116))
            joint('upper_arm'+d,'shoulder'+d,(s*97,1,z+116),(s*137,6,z+20))
            joint('forearm'+d,'upper_arm'+d,(s*137,6,z+20),(s*163,11,z-60))
            joint('hand'+d,'forearm'+d,(s*163,11,z-60),(s*175,16,z-122))
            for j in range(5):
                joint('fan'+str(j)+d,'hand'+d,(s*(143+j*3),j*9-19,z-35),
                      (s*(175+10*j),-37+j*18,z-204-j*15))
            joint('thigh'+d,'hips',(s*40,5,hip),(s*foot,-7,knee))
            joint('shin'+d,'thigh'+d,(s*foot,-7,knee),(s*foot,13,ankle))
            joint('tarsus'+d,'shin'+d,(s*foot,13,ankle),(s*foot,4,23))
            joint('foot'+d,'tarsus'+d,(s*foot,4,23),(s*foot,-15,14))
            for j,(x,y) in enumerate(STEP):
                joint(TOES[j]+d,'foot'+d,(s*foot,4,21),(s*(foot+x),4+y,8))
            joint('panel'+d,'hips',(s*73,1,z-8),(s*111,0,z-159))
            joint('hem'+d,'panel'+d,(s*(165 if k==1 else 111),0,z-(187 if k==1 else 159)),(s*130,0,z-332))
            joint('opening'+d,'hips',(s*52,-52,z-7),(s*76,-87,z-178))
        for j in (-1,0,1):
            joint('tail'+str(j),'hips',(j*21,66,z-6),(j*52,115,z-251))
        joint('front','hips',(0,-59,z-6),(0,-110,z-179))
        if k==1:
            for j in range(3):
                x=(j-1)*63
                height=290 if j==1 else 356
                joint('tassel'+str(j),'front',(x,-127,height),(x,-131,height-30))
        if k==2:
            for j,(pin,end) in enumerate(zip(ANCHORS,PENDANTS)):
                joint('medal'+str(j),'chest',pin,end)
        if k==0:
            joint('battery','chest',(0,60,689),(0,60,586))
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
        h=z-WAIST[k]
        if name==LOWER:
            if z>=KNEE[k]+51:return mix('hips','thigh'+d,ease((HIP[k]+21-z)/89)*ease(abs(x)/32))
            if z>KNEE[k]-62:return mix('shin'+d,'thigh'+d,ease((z-KNEE[k]+35)/70))
            if z>53:return mix('tarsus'+d,'shin'+d,ease((z-ANKLE[k]+18)/36))
            return mix('foot'+d,'tarsus'+d,ease((z-10)/26))
        # V114's second belt buckle shares a section with the right gaiter.
        if name.endswith('gaiter') and z>490:return {'hips':1}
        if name.endswith('gaiter'):return mix('tarsus'+d,'shin'+d,ease((z-ANKLE[k]+16)/32))
        if name.endswith('anklet'):return {'tarsus'+d:1}
        if name.split()[-1] in TOES:return {name.split()[-1]+d:1}
        if name in (GAZE,BILL,'Brass sight'):return {'head':1}
        if name in (NECK,'Nape feathers','Throat pouch'):
            return chain(['chest','neck','head'],(z-WAIST[k]-162)*2/(EYE[k]-WAIST[k]-191))
        if name=='Swept crest':return mix('head','crest',ease((y-1)/69))
        if name.startswith('Tail fan'):return {'tail'+name.split()[-1]:1}
        if ' fan ' in name:return {'fan'+name[-1]+d:1}
        if (name==UPPER and self.sleeve) or name.endswith('coverts'):
            if h>68:return chain(['chest','shoulder'+d,'upper_arm'+d],(abs(x)-69)/22)
            return chain(['upper_arm'+d,'forearm'+d,'hand'+d],(59-h)/78+.42)
        if name.endswith(('coat corner','checked lining')):
            if k==2:
                front=ease((9-y)/40)*ease((-h-6)/58)
                split=chain(['hips','panel'+d,'hem'+d],(-h-6)/151)
                return {bone:q for bone,q in {**{key:(1-front)*val for key,val in split.items()},'front':front}.items() if q>0}
            if k==1:
                return chain(['hips','panel'+d,'hem'+d],
                             min(1,max(0,(-h-5)/50))+ease((-h-147)/80))
            front=ease((12-y)/87)*ease((-h-7)/56)
            split=chain(['hips','panel'+d,'hem'+d],(-h-6)/151)
            return {bone:q for bone,q in {**{key:(1-front)*val for key,val in split.items()},'opening'+d:front}.items() if q>0}
        if name in ('Fringe','Pointed front','Floral apron'):return mix('hips','front',ease((-h-5)/60))
        if name.startswith('Apron tassel'):return {'tassel'+name[-1]:1}
        if name.startswith('Insignia '):return {'medal'+name[-1]:1}
        if name.endswith('belt pouch'):return {'opening'+d:1}
        if name=='Back battery':return {'battery':1}
        if name in ('Coat belt','Woven sash'):return {'hips':1}
        if name in ('Back tuck','Battery vent'):return mix('hips','tail0',ease((-h+3)/28))
        if name.endswith('back fringe'):
            if abs(x)>125:return mix('panel'+d,'hem'+d,ease((-h-160)/154))
            return mix('hips','tail0',ease((-h+3)/28))
        return chain(['hips','spine','chest'],(h+14)/55)

    def motion(self,clip,t):
        k=self.k
        action=clip.startswith('action_')
        lower,hitch,rail=[action and k==i for i in range(3)]
        turn=clip=='turn'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        p=t*tau
        pulse=sin(pi*t)**2
        sweep=ease((t-.155)/.845) if turn else 0
        yaw=90*sweep
        lean=(8 if run else 4 if gait else 1.5)+27*pulse*rail
        delta=V((4*cos(p) if gait else 0,-12*rail*pulse,-5+1.6*sin(p)))
        if gait:delta.z-=10+3*cos(p*2)
        if turn:delta.z-=10*sin(pi*sweep)**2
        if rail:delta.z-=11*pulse
        look=13*sin(p)**3 if lower else 5*sin(p)
        pose={'hips':rot(z=yaw),'spine':rot(x=lean*.45+.75*cos(p),z=1.6*sin(p)),
              'chest':rot(x=lean*.55+.6*sin(p),z=2*sin(p)),
              'neck':rot(x=-lean*.5,z=look*.4),
              'head':rot(x=-lean*.5+2*cos(p)+12*pulse*rail,z=look*.6-3.6*sin(p)),
              'crest':rot(x=2.3*sin(p-.5),y=-2.2*sin(2*p-.6),z=1.5*cos(p))}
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
            if lower:opening+=24-33*pulse
            if hitch:opening+=46*ease(pulse/.66)
            pose['shoulder'+d]=rot(y=-s*(2+.28*opening))
            pose['upper_arm'+d]=rot(x=6+3*sin(q),y=-s*(4+.72*opening))
            pose['forearm'+d]=rot(x=5+14*fold,y=s*1.5)
            pose['hand'+d]=rot(x=3+12*fold+2*sin(q-.4),y=s*3)
            for j in range(5):
                pose['fan'+str(j)+d]=rot(x=(j-2)*(1+opening*.15)+2*sin(q-.3*j),
                                           y=-s*(.12*opening+(j-2)*3*pulse*hitch))
            lead=min(0,degrees(a.to_euler().x))
            pose['opening'+d]=rot(x=lead-3+1.2*sin(q-.54),y=-s*(4+2*gait))
            pose['panel'+d]=rot(x=(.61*lead if k==1 else 0)+1.4*sin(q-.4),
                                y=-s*(4+6*gait+4*hitch*pulse))
            pose['hem'+d]=rot(x=-1+2*sin(q-.84),y=-s*(2+196*hitch*ease((pulse-.14)/.86)))
        for j in (-1,0,1):
            pose['tail'+str(j)]=rot(x=7+5*gait+3*sin(p-.5)+12*pulse*lower,
                                      y=-j*(3+19*pulse*lower+2*sin(p-.54)))
        lead=min(0,min(degrees(pose['thigh'+d].to_euler().x) for _,d in SIDES))
        pose['front']=rot(x=(.22 if k==2 else .66)*lead-3+1.12*sin(2*p-.62),y=.73*sin(p-.86))
        if k==1:
            for j in range(3):
                pose['tassel'+str(j)]=rot(x=-3+3*sin(2*p-.51*j),y=4*sin(p-.57*j))
        if k==2:
            for j in range(4):
                pose['medal'+str(j)]=rot(x=-lean-(5+8*rail*pulse if j==2 else 7 if j==3 else 0)+1.4*sin(p-.55*j),y=1.6*sin(2*p-.32*j))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Bird(plate)
        rig.animate()
        rig.save()
