"""Rig the four Birdfolk women on copies of their neutral studies.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/finish_bird_women.py -- V106 V206 V306 V406
"""
from math import *
from pathlib import Path
from types import SimpleNamespace
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from bird_women import IDS,UNIT,WAIST,STANCE,HIP,KNEE,ANKLE,EYE,TOES,STEP,UPPER,LOWER,NECK,GAZE,BILL
from finish_fox import Fox,rot,mix,ease,chain,SIDES
from v406 import PIN
from v106 import LENS,BORE

VERBS=('thermal_scan','rider_turn','gate_steps','final_note')
TREAD=150
RISE=82


class Bird(Fox):
    def __init__(self,code):
        k=self.k=IDS.index(code)
        self.plate=code
        self.verb=VERBS[k]
        self.unit=UNIT[k]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        root=self.root=bpy.data.objects[code]
        self.parts=list(root.children)
        if k==3:
            # Unfold more of the copper silk on the outer edge, leaving its
            # first stitches stationary under the shoulder stone.
            silk=next(obj for obj in self.parts if obj.name=='Right copper silk')
            world=silk.matrix_world
            for vertex in silk.data.vertices:
                p=world@vertex.co/self.unit
                sweep=ease((670-p.z)/190)
                p.x-=sweep*(46*ease((-p.x-95)/31)+7)
                p.y-=sweep*8
                vertex.co=world.inverted()@(p*self.unit)
            # Let out both sides of the narrow train below the corset. Keep
            # the colour borders on precisely the same bias as the gown.
            for obj in self.parts:
                if obj.name not in ('Sea blue train','Spiral train trim'):continue
                world=obj.matrix_world
                for vertex in obj.data.vertices:
                    pt=world@vertex.co
                    z=pt.z/self.unit
                    width=ease((542-z)/105)*ease((z-151)/104)
                    pt.x*=1+.19*width
                    pt.y*=1+.115*width
                    vertex.co=world.inverted()@pt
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
            if k!=0:
                x,y,h=[None,(44,-8,758),(17,38,829),(39,10,838)][k]
                joint('drop'+d,'head',(s*x,y,h),(s*x,y+8,h-56))
                if k==2:joint('ribbon'+d,'drop'+d,(s*x,y+8,h-56),(s*24,73,664))
            if k==1:
                joint('panel'+d,'hips',(s*58,-12,446),(s*83,-16,315))
                joint('split'+d,'hips',(s*51,-35,448),(s*72,-98,218))
                joint('hem'+d,'panel'+d,(s*83,-16,315),(s*128,-15,105))
        for j in (-1,0,1):
            joint('tail'+str(j),'hips',(j*21,57,z-4),(j*52,115,z-251))
        if k==0:
            joint('camera','head',LENS,LENS+BORE*34)
        if k==2:
            joint('bell','hips',(0,0,551),(0,0,239))
            for j in range(3):
                joint('tassel'+str(j),'bell',((j-1)*65,-109,374),((j-1)*65,-112,333))
        if k==3:
            joint('gown','hips',(0,1,548),(0,1,327))
            joint('pleat','hips',(0,-34,513),(0,-66,254))
            joint('train','gown',(0,1,327),(0,24,90))
            joint('pin','chest',PIN,PIN+V((0,-15,0)))
            joint('silk','pin',PIN,(-99,-81,472))
            joint('fringe','silk',(-99,-81,472),(-121,-90,250))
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
        if name.endswith('cargo pocket'):
            # The small upper pouch hangs from the belt, the lower one from a thigh band.
            if d=='.R' and z>397:return {'hips':1}
            return {'thigh'+d:1}
        if name.endswith('ankle armour'):return {'shin'+d:1}
        if name.endswith('anklet'):return {'tarsus'+d:1}
        if name.split()[-1] in TOES:return {name.split()[-1]+d:1}
        if name in (GAZE,BILL,'Beak rim','Cheek rosettes'):return {'head':1}
        if name=='Thermal camera':return {'camera':1}
        if name in (NECK,'Nape feathers','Downy throat'):
            return chain(['chest','neck','head'],(z-WAIST[k]-162)*2/(EYE[k]-WAIST[k]-191))
        if name=='Golden crest':return mix('head','crest',ease((y-69)/13))
        if 'crest' in name or name=='Turquoise crown':return mix('head','crest',ease((z-EYE[k]-6)/54))
        if name=='Crescent':return {'crest':1}
        if name.endswith(('ruby drop','long drops')):return {'drop'+d:1}
        if name.endswith('hair ribbon'):return chain(['head','drop'+d,'ribbon'+d],(783-z)/56)
        if name.startswith('Tail fan'):return {'tail'+name.split()[-1]:1}
        if ' fan ' in name:return {'fan'+name[-1]+d:1}
        if name.endswith('raised shoulder'):return {'chest':1}
        if (name==UPPER and self.sleeve) or name.endswith('coverts'):
            if h>68:return chain(['chest','shoulder'+d,'upper_arm'+d],(abs(x)-60)/22)
            return chain(['upper_arm'+d,'forearm'+d,'hand'+d],(59-h)/78+.42)
        if name=='Hip harness':return {'hips':1}
        if name.endswith(('jacket vent','riding skirt')):
            front=ease((13-y)/64)*ease((448-z)/49)
            split=chain(['hips','panel'+d,'hem'+d],(451-z)/119)
            return {bone:q for bone,q in {**{key:(1-front)*val for key,val in split.items()},'split'+d:front}.items() if q>0}
        if name in ('Cream embroidered apron','Flowered bell skirt','Flower border'):
            return mix('hips','bell',ease((555-z)/47))
        if name.startswith('Gold tassel '):return {'tassel'+name[-1]:1}
        if name in ('Sea blue train','Spiral train trim'):
            front=ease((10-y)/61)*ease((525-z)/92)*ease((z-126)/111)
            split=chain(['hips','gown','train'],(552-z)/151)
            return {bone:q for bone,q in {**{key:(1-front)*val for key,val in split.items()},'pleat':front}.items() if q>0}
        if name=='Right sunburst pin':return {'pin':1}
        if name=='Right copper silk':return chain(['pin','silk','fringe'],(675-z)/153)
        return chain(['hips','spine','chest'],(h+14)/55)

    def motion(self,clip,t):
        k=self.k
        action=clip.startswith('action_')
        scan,rider,climb,sing=[action and k==i for i in range(4)]
        turn=clip=='turn'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        p=t*tau
        pulse=sin(pi*t)**2
        sweep=ease((t-.155)/.845) if turn else 0
        yaw=90*sweep+180*ease((t-.11)/.78)*rider
        lean=9 if run else 5 if gait or climb else 1.5
        delta=V((5*cos(p) if gait else 0,0,-6+1.6*sin(p)))
        if gait:delta.z-=(6 if k==3 else 15)+4*cos(p*2)
        if turn:delta.z-=(8 if k==3 else 16)*sin(pi*sweep)**2
        if rider:delta.z-=33*pulse
        if climb:
            # Ascend two treads. The left foot takes the first and joins the
            # right on the landing. The body rises after the support changes.
            advance=ease((t-.04)/.48)+ease((t-.49)/.46)
            delta.y=-TREAD*advance
            delta.z+=RISE*(ease((t-.25)/.29)+ease((t-.67)/.28))-34*sin(pi*t)**.65
        look=46*sin(p)**3 if scan else 17*sin(pi*t)**2 if rider else -21*pulse if sing else 5*sin(p)
        pose={'hips':rot(z=yaw),'spine':rot(x=lean*.45+.75*cos(p),z=1.6*sin(p)),
              'chest':rot(x=lean*.55+.6*sin(p)-6*pulse*sing,z=2*sin(p)-9*pulse*sing),
              'neck':rot(x=-lean*.5+4*pulse*scan,z=look*.4),
              'head':rot(x=-lean*.5+2*cos(p)+8*pulse*scan-13*pulse*sing,z=look*.6-3.6*sin(p)),
              'crest':rot(x=2.3*sin(p-.5),y=-2.2*sin(2*p-.6)-5*rider*pulse,z=1.5*cos(p))}
        for s,d in SIDES:
            u=(t+(0 if s==1 else .5))%1
            q=u*tau
            end=self.points['tarsus'+d].copy()
            contact=.43 if run else .58
            tuck=0
            phase=0
            if gait:
                span=(76 if run else 46) if k!=3 else (37 if run else 22)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    tuck=sin(pi*flight)**2
                    end.y+=span*cos(pi*flight)
                    end.z+=((64 if run else 38) if k!=3 else (32 if run else 23))*tuck
            if turn:
                phase=min(1.,max(0.,2*sweep-(0 if s>0 else 1)))
                foot=self.points['foot'+d]
                end+=rot(z=(90*ease(phase)-yaw)*.43)@foot-foot
                tuck=sin(pi*phase)**2
                end.z+=(21 if k==3 else 34)*tuck
            if rider:
                end.y+=11*pulse
                end.x+=s*13*pulse
            if climb:
                for start,stop,n in ([(0,.31,1),(.72,1,1)] if s==1 else [(.31,.72,2)]):
                    v=max(0,min(1,(t-start)/(stop-start)))
                    rise=ease(v/.28)
                    release=sin(pi*v)**2
                    end.z+=RISE*n*rise+32*release
                    end.y-=n*TREAD*ease((v-.23)/.72)
                    tuck+=release
            tilt=rot()
            if climb:
                # The high ankle folds backwards on ascent and forward on
                # release. Counter-rotate the foot to preserve toe contacts.
                rise_rel=max(0,end.z-delta.z-self.points['tarsus'+d].z)
                lag=10+43*ease((rise_rel-15)/96)
                dy=end.y-delta.y-13-lag
                tilt=rot(x=degrees(asin(max(-.83,min(.69,dy/187)))))
                span=self.points['foot'+d]-self.points['tarsus'+d]
                end+=span-tilt@span
            if k==3 and (gait or turn):
                # Fold the upper ankle during swing to keep the knee inside
                # the pleat, independently of the talons landing in front.
                amount=min((24 if turn else 36)*tuck,(30 if turn else 44)-(end.y-delta.y-13))
                tilt=rot(x=-degrees(asin(max(0,amount)/154)))
                span=self.points['foot'+d]-self.points['tarsus'+d]
                end+=span-tilt@span
            a,c,f=Fox.leg(self.step_chain,d,delta,end,V((s*(-.22 if k==3 and turn else -.055 if k==3 else .09),-1,0)))
            if turn:f=f@rot(z=(90*ease(phase)-yaw)*(.43 if k==3 else 1))
            pose['thigh'+d]=a
            pose['shin'+d]=c
            pose['tarsus'+d]=f@tilt
            pose['foot'+d]=tilt.inverted()@rot(x=(3 if k==3 and turn else 6)*tuck)
            for toe in TOES:
                angle=10 if toe!='hallux' else -24 if climb else -16
                pose[toe+d]=rot(x=angle*tuck*(.54 if k==3 and turn else 1))
            fold=sin(pi*min(t/.31,1.))**2 if turn or rider else 0
            wing=(10 if run else 4 if gait else 0)+3*sin(q-.65)+9*pulse*action
            opening=1 if (s==1 and sing) else 0
            if k==3 and s<0:wing*=.26
            pose['shoulder'+d]=rot(y=-s*(5+.24*wing+14*pulse*opening))
            pose['upper_arm'+d]=rot(x=6+3*sin(q),y=-s*(6+.55*wing+38*pulse*opening))
            pose['forearm'+d]=rot(x=5+14*fold,y=s*(1.5-10*pulse*opening))
            pose['hand'+d]=rot(x=3+12*fold+2*sin(q-.4),y=s*3)
            for j in range(5):
                pose['fan'+str(j)+d]=rot(x=(j-2)*(1+wing*.17)+2*sin(q-.3*j),
                                           y=-s*(.12*wing+(j-2)*6*pulse*opening))
            if k:
                pose['drop'+d]=rot(x=2*sin(q-.64),y=-s*(2+3*sin(p-.4)))
                if k==2:pose['ribbon'+d]=rot(x=4*sin(q-.9),y=4*cos(p-.86))
            if k==1:
                pose['split'+d]=rot(x=min(-4,.85*degrees(a.to_euler().x)-3),y=-s*(8+5*gait))
                pose['panel'+d]=rot(x=-2+3*sin(q-.4),y=-s*(6+4*gait+9*pulse*rider))
                pose['hem'+d]=rot(x=-3+2*sin(q-.86),y=-s*(3+3*pulse*rider))
        for j in (-1,0,1):
            pose['tail'+str(j)]=rot(x=8+6*gait+3*sin(p-.5),y=-j*(3+6*pulse))
        if k==2:
            lead=min(0,min(degrees(pose['thigh'+d].to_euler().x) for _,d in SIDES))
            pose['bell']=rot(x=max(-4.3,.09*lead)-.52+.63*sin(p-.6),y=.78*sin(p-.5),z=1.3*cos(p-.8))
            for j in range(3):pose['tassel'+str(j)]=rot(x=-5+4*sin(2*p-.51*j),y=5*sin(p-.57*j))
        if k==3:
            lead=min(0,min(degrees(pose['thigh'+d].to_euler().x) for _,d in SIDES))
            pose['pleat']=rot(x=.52*lead-1.6+1.1*sin(2*p-.45),y=.7*sin(p-.8))
            pose['gown']=rot(x=-2+1.4*sin(2*p-.2),y=1.4*sin(p-.6))
            pose['train']=rot(x=1.2*sin(2*p-.56),z=4*sin(p-.8))
            pose['silk']=rot(x=-3+1.3*sin(2*p-.6),y=4*pulse*sing+.9*sin(p))
            pose['fringe']=rot(x=-2+1.4*sin(p-.82),y=5*pulse*sing+1.7*sin(p-.8))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Bird(plate)
        rig.animate()
        rig.save()
