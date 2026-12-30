"""First-collection adult Birdfolk men. Build only the moving copies."""
from math import *
from pathlib import Path
from types import SimpleNamespace
import sys
import bpy
from mathutils import Vector as V,Matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from bird_original_men import (UNIT,IDS,WAIST,STANCE,HIP,KNEE,ANKLE,EYE,TOES,STEP,UPPER,LOWER,
                               NECK,GAZE,BILL,VINE,LINING,UP,DOWN,RING,LACE,APRON,LAPEL,JAW,
                               ENDS,WRAP,ANCHOR,latch)
from finish_fox import Fox,rot,mix,ease,chain,SIDES
from finish_bird_alarm import Bird as Adult


class Bird(Adult):
    verbs=('release_fleece','fold_headwind','bend_mould','sustain_note')

    def geometry(self,code):
        import form
        import surface
        import bird_original_men as cuts
        bpy.ops.wm.read_factory_settings(use_empty=True)
        form.reset()
        cuts.build(self.k)
        group=bpy.data.collections.new(code+' · First collection')
        bpy.context.scene.collection.children.link(group)
        parts=form.finish(group)
        surface.prepare(parts)
        root=bpy.data.objects.new(code,None)
        root['plate']=code
        group.objects.link(root)
        ground=min(v.co.z for obj in parts for v in obj.data.vertices)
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
            if k!=0:joint('hem'+d,'panel'+d,(s*111,0,z-159),(s*130,0,z-332))
            if k!=2:joint('opening'+d,'hips',(s*52,-52,z-7),(s*76,-87,z-178))
            if k==0:
                joint('fleece'+d,'chest',(s*78,2,713),(s*77,2,596))
                for j,prefix in enumerate(('lower','upper')):
                    p=latch(s,j)
                    joint(prefix+d,'hips',p,p+V((0,24,0)))
            if k==3:
                joint('breath'+d,'neck',(0,1,809),(s*23,-15,759))
        for j in (-1,0,1):
            joint('tail'+str(j),'hips',(j*21,78,z-6),(j*52,115,z-251))
        if k!=0:
            x=(-37,-42,38)[k-1]
            joint('ribbon','hips',(x,-74,530),(x*1.6,-135,425))
            joint('ends','ribbon',(x*1.6,-135,425),(x*1.8,-153,322))
        if k==1:joint('ring','hips',ANCHOR,ANCHOR+V((0,0,-23)))
        if k==2:
            joint('bib','hips',(0,-73,526),(0,-141,392))
            joint('fringe','bib',(0,-141,392),(0,-141,269))
        if k==3:
            joint('jaw','head',(0,-29,842),(0,-127,827))
            for s,tag in ((-1,'fall'),(1,'back')):
                joint(tag,'chest',(-77,s*70,680),(-100,s*110,510))
                joint(tag+'2',tag,(-100,s*110,510),(-129,s*134,310))
                joint(tag+'3',tag+'2',(-129,s*134,310),(-144,s*147,121))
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
            if z>=KNEE[k]+51:
                shared=ease((z-HIP[k]+106)/62)*(1-ease(abs(x)/32))
                return mix('hips','thigh'+d,(1-shared)*ease((HIP[k]+21-z)/89))
            if z>KNEE[k]-62:return mix('shin'+d,'thigh'+d,ease((z-KNEE[k]+35)/70))
            if z>53:return mix('tarsus'+d,'shin'+d,ease((z-ANKLE[k]+18)/36))
            return mix('foot'+d,'tarsus'+d,ease((z-10)/26))
        if name.endswith(('leg wraps','ankle down')):
            return mix('tarsus'+d,'shin'+d,ease((z-ANKLE[k]+20)/40))
        if name.endswith('calf buckle'):return {('shin' if z>115 else 'tarsus')+d:1}
        if name.endswith(LINING):
            return mix('chest','fleece'+d,ease((709-z)/74))
        if name.endswith((UP,DOWN)):
            return {('upper' if name.endswith(UP) else 'lower')+d:1}
        if name.endswith('hinges') or name=='Bound waist':return {'hips':1}
        if name==RING:return {'ring':1}
        if name==JAW:return {'jaw':1}
        if name==NECK and k==3 and 712<z<808:
            pressure=ease((z-712)/31)*ease((808-z)/33)
            left=ease((x+22)/44)
            return {key:v for key,v in {'neck':1-pressure,'breath.L':pressure*left,
                                         'breath.R':pressure*(1-left)}.items() if v>0}
        if name==LAPEL:return {'chest':1}
        if name==VINE:
            tag='fall' if y<0 else 'back'
            return chain(['chest',tag,tag+'2',tag+'3'],(701-z)/166)
        if name==ENDS:return chain(['hips','ribbon','ends'],(528-z)/92)
        if name==APRON:return chain(['hips','bib','fringe'],(528-z)/114)
        if name.endswith('apron tie'):return mix('hips','panel'+d,ease((532-z)/55))
        if name.endswith(WRAP):
            weight=ease((-h-8)/55)
            front=ease((15-y)/57)*weight if k!=2 else 0
            hem=ease((-h-111)/111) if k!=0 else 0
            parts={'hips':1-weight,'panel'+d:(weight-front)*(1-hem),'hem'+d:(weight-front)*hem,
                   'opening'+d:front}
            return {key:v for key,v in parts.items() if v>0}
        if name.split()[-1] in TOES:return {name.split()[-1]+d:1}
        if name in (GAZE,BILL):return {'head':1}
        if name in (NECK,'Nape feathers'):
            return chain(['chest','neck','head'],(z-WAIST[k]-162)*2/(EYE[k]-WAIST[k]-191))
        if name=='Swept crest':return mix('head','crest',ease((y-1)/69))
        if name.startswith('Tail fan'):return {'tail'+name.split()[-1]:1}
        if ' fan ' in name:return {'fan'+name[-1]+d:1}
        if (name==UPPER and self.sleeve) or name.endswith('coverts'):
            if h>68:return chain(['chest','shoulder'+d,'upper_arm'+d],(abs(x)-69)/22)
            return chain(['upper_arm'+d,'forearm'+d,'hand'+d],(59-h)/78+.42)
        return chain(['hips','spine','chest'],(h+14)/55)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        delta,pose=super().motion('idle-loop' if work else clip,t)
        k=self.k
        p=t*tau
        gait=clip.startswith(('walk','run'))
        press=ease(t/.45)*(1-ease((t-.69)/.31)) if work else 0
        if k==0 and work:press=ease(t/.21)*(1-ease((t-.82)/.18))
        if work:
            lean=(8,21,49,-6)[k]*press
            pose['spine']=rot(x=.5*lean)
            pose['chest']=rot(x=.5*lean,z=(-8,6,2,0)[k]*press)
            pose['neck']=rot(x=(-2,-11,-8,-7)[k]*press)
            pose['head']=rot(x=(9,-7,-13,4)[k]*press,z=(-23,4,0,4)[k]*press)
            pose['crest']=rot(x=3*sin(p)+(0,12,7,10)[k]*press)
            delta.z-=(12,58,21,0)[k]*press
            delta.y+=(0,18,6,0)[k]*press
        lead=0
        for s,d in SIDES:
            q=p+(0 if s==1 else pi)
            if work:
                end=self.points['tarsus'+d]+V((s*(6,28,12,0)[k]*press,-16*press*(k==1),0))
                a,c,f=Fox.leg(self.step_chain,d,delta,end,V((s*.19,-1,0)))
                pose['thigh'+d],pose['shin'+d],pose['tarsus'+d]=a,c,f
                # Fold into the costume, letting the lowest vane respond last.
                opening=16-(16,19,14,16)[k]*press
                pose['shoulder'+d]=rot(y=-s*(2+.28*opening))
                pose['upper_arm'+d]=rot(x=4+(8,5,-12,1)[k]*press,y=-s*(4+.72*opening))
                pose['forearm'+d]=rot(x=(13,12,-2,3)[k]*press,y=s*1.6)
                pose['hand'+d]=rot(x=6*press,y=s*4*press)
                for j in range(5):
                    pose['fan'+str(j)+d]=rot(x=(j-2)*1.5+1.6*sin(q-.3*j),
                                               y=-s*((j-2)*(1+press)+1))
            thigh=min(0,degrees(pose['thigh'+d].to_euler().x))
            lead=min(lead,thigh)
            if k!=2:
                pose['opening'+d]=rot(x=thigh-5+1.2*sin(q-.42),y=-s*(4+gait*3))
            pose['panel'+d]=rot(x=1.6*sin(q-.48),y=-s*(5+4*gait))
            if k!=0:pose['hem'+d]=rot(x=-2+1.2*sin(q-.8),y=-s*2)
            if k==0:
                for j,name in enumerate(('lower','upper')):
                    pull=ease((t-.12*j-.21)/.17)*(1-ease((t-.67+.04*j)/.15)) if work else 0
                    pose[name+d]=rot(z=-s*61*pull)
                pose['fleece'+d]=rot(x=-4*pull+sin(q-.6),y=-s*11*pull)
        if work:
            for j in (-1,0,1):
                pose['tail'+str(j)]=rot(x=9+2*sin(p-.5)+(9,22,17,5)[k]*press,
                                         y=-j*(3+5*press+sin(p-.54)))
        if k!=0:
            pose['ribbon']=rot(x=(.46 if k==2 else .98)*lead-3+1.6*sin(p-.4),y=(8 if k==1 else 2)*press)
            pose['ends']=rot(x=1.9*sin(p-.8),y=(19 if k==1 else 2)*press+1.7*sin(p-.7))
        if k==1:pose['ring']=rot(x=.6*lead-7+5*sin(2*p-.4)-5*press)
        if k==2:
            pose['bib']=rot(x=.49*lead-1+sin(p-.6))
            pose['fringe']=rot(x=2*sin(p-.94))
        if k==3:
            note=ease(t/.16)*(1-ease((t-.56)/.17)) if work else 0
            inhale=sin(pi*max(0,min(1,(t-.67)/.33)))**2 if work else 0
            pose['jaw']=rot(x=10*note+5*inhale)
            for s,d in SIDES:
                pose['breath'+d]=rot(x=-8*note-13*inhale+sin(p),y=-s*(5*note+8*inhale))
            for s,tag in ((-1,'fall'),(1,'back')):
                fold=min(0,degrees(pose['thigh.R'].to_euler().x))
                pose[tag]=rot(x=(.91*fold-6 if s<0 else 3)+.6*sin(p),y=1.3*sin(p-.4))
                pose[tag+'2']=rot(x=s*2+1.4*sin(p-.7),y=2*cos(p))
                pose[tag+'3']=rot(x=1.3*sin(p-1.1),y=2*cos(p-.48))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Bird(plate)
        rig.animate()
        rig.save()
