"""Rig the seed bank, the watch, the basket maker and the queen using the adult Hornfolk core and saved cuts."""
from pathlib import Path
from math import sin,cos,tau,pi,degrees,atan2
import sys
import bpy
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from horn_seeds import CUT
from v322 import RODS
import finish_horn_women as base
from finish_horn_women import Horn,SIDES,rot,ease,mix,chain,pulse
from finish_bear import Bear

base.CUT.update(CUT)


class Guardian(Horn):
    def accessories(self,bone):
        self.rig['lineage']='Forest guardians'
        self.k=int(self.plate[1])-1
        self.leaves={}
        for s,d in SIDES:
            # One blade has seven vertices in the original editable mesh.
            # Derive the pivot from its petiole instead of swinging an entire spray.
            for group in (' inner leaves',' outer leaves'):
                name=('Left' if s>0 else 'Right')+group
                if name not in bpy.data.objects:continue
                obj=bpy.data.objects[name]
                verts=obj.data.vertices
                n=3 if 'inner' in group else 4
                assert len(verts)>=7*n
                self.leaves[name]=[]
                for j in range(0,7*n,7):
                    key='leaf_'+group.split()[0]+str(j//7)+d
                    a,b=[obj.matrix_world@verts[i].co/self.unit for i in (j,j+3)]
                    bone(key,'head',a,b)
                    self.leaves[name].append(key)

            if self.k==0:
                bone('vial'+d,'hips',(s*96,-27,510),(s*132,-28,312))
            if self.k==1:
                bone('knee_fold'+d,'hips',(s*50,-46,533),(s*69,-109,254))
                bone('knee_tip'+d,'knee_fold'+d,(s*69,-109,254),(s*67,-113,127))
                bone('back_fold'+d,'hips',(s*50,51,533),(s*69,105,141))
                bone('beads'+d,'head',(s*55,-25,822),(s*58,-25,744))
        if self.k==0:
            bone('panel','hips',(0,-52,557),(0,-94,332))
            bone('back','hips',(0,52,557),(0,91,291))
        if self.k!=2:
            bone('locks','head',(0,54,831),(0,82,705))
            bone('lock_ends','locks',(0,82,705),(0,94,550))
        if self.k==2:
            # One spring for each of the 24 rods. The binding is shared.
            for j in range(RODS):
                a=tau*j/RODS
                bone('rib%02d'%j,'hips',(72*sin(a),-58*cos(a),545),(133*sin(a),-103*cos(a),390))
        if self.k==3:
            bone('front','hips',(0,-51,533),(0,-114,144))
            bone('train','hips',(0,51,533),(0,128,100))

    def bind(self):
        super().bind()
        for name,keys in self.leaves.items():
            obj=bpy.data.objects[name]
            obj.vertex_groups.clear()
            for j,key in enumerate(keys):
                group=obj.vertex_groups.new(name=key)
                group.add(list(range(j*7,j*7+7)),1,'REPLACE')
            # Only the 7-vertex blades receive breeze keys.
            if len(obj.data.vertices)>7*len(keys):
                group=obj.vertex_groups.new(name='head')
                group.add(list(range(7*len(keys),len(obj.data.vertices))),1,'REPLACE')

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or not name.startswith('Right ') and x>0 else '.R'
        if name in ('Nape','Cheeks and nose bridge'):
            return chain(['chest','neck','head'],(z-705)/37)
        if name in ('Mycelium markings','Combed hair','Brows and mouth','Nape locks',
                    'Seed goggles','Russet crescent') or name.endswith((
                    ' swept locks',' antler',' forks',' leaves',' tapered ear',
                    ' fur seal',' earrings',' seed drops')):return {'head':1}
        if name in ('Copper curls','Braided mantle','Hair ties','Three plaits'):
            return chain(['head','locks','lock_ends'],(832-z)/130)
        if name.endswith(' beads'):return {'beads'+d:1}
        if name.endswith(' hand'):return mix('hand'+d,'forearm'+d,ease((z-449)/30))
        if name.endswith((' sleeve',' summer wheat',' arm threads',' shoulder',' wrist gold')):
            return Bear.weights(self,name+' sleeve',p)
        if name.endswith((' shoe',' footwear')):
            return mix('foot'+d,'shin'+d,ease((z-54)/44))
        if name.endswith((' leg',' leg threads')):
            if z>=379:return mix('thigh'+d,'hips',ease((z-379)/99))
            return mix('shin'+d,'thigh'+d,ease((z-225)/93))
        if name.endswith(' suspension'):return mix('hips','vial'+d,ease((541-z)/35))
        if name.endswith(' amber vial'):return {'vial'+d:1}
        if name=='Front tails':return mix('hips','panel',ease((557-z)/44))
        if name.endswith(' rear tail'):return mix('hips','back',ease((557-z)/44))
        if name.endswith((' knee panel',' panel shoots')):
            f=ease((553-z)/91)
            front=ease((51-y)/112)
            low=ease((301-z)/89)
            return {k:w for k,w in (('hips',1-f),('knee_fold'+d,f*front*(1-low)),
                    ('knee_tip'+d,f*front*low),('back_fold'+d,f*(1-front))) if w>0}
        if name in ('Woven rim','Upper bindings','Upright rods','Between ribs',
                    'Cross lashings','Petal apron','Petal piping','Silk streamers'):
            a=(atan2(x,-y*1.25)*RODS/tau)%RODS
            f=ease((546-z)/56)
            j=int(a)
            return {k:w for k,w in (('hips',1-f),('rib%02d'%j,f*(1-a+j)),
                                       ('rib%02d'%((j+1)%RODS),f*(a-j))) if w>0}
        if name in ('Garden train','Green swags','Cream scallops','Dew on raised edges'):
            f=ease((548-z)/77)
            front=ease((53-y)/106)
            return {k:w for k,w in (('hips',1-f),('front',f*front),('train',f*(1-front))) if w>0}
        if name=='Belt':return {'hips':1}
        if z>709:return mix('chest','neck',ease((z-711)/65))
        return chain(['hips','spine','chest'],(z-551)/65)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        dusk=self.k==3 and work
        turn=clip=='turn' or dusk
        step=pulse(t,.08,.42,.55,.91) if work and self.k==0 else 0
        watch=pulse(t,.02,.28,.76,.98) if work and self.k==1 else 0
        squat=pulse(t,.03,.35,.53,.86) if work and self.k==2 else 0
        flash=pulse(t,.08,.33,.71,.98) if dusk else 0
        wave=sin(p)
        bob=sin(pi*t)**2
        yaw=(118 if dusk else 90)*ease(t) if turn else 0
        lean=(7 if run else 3.8 if gait else 1.4)+7*step+11*watch+18*squat
        delta=V((0,0,-6+1.4*wave))
        if gait:
            delta.x=7*cos(p)
            delta.z=(-21 if run else -12)-(7 if run else 3)*cos(2*p)
        if turn:delta+=V((9*wave,0,-17*bob))
        delta+=V((-38*step,42*watch+62*squat,-9*step-78*watch-109*squat))
        twist=1.5*wave+5*flash-3*step
        gaze=11*wave if turn else 2*wave+31*watch*sin(1.42*p-2.37)
        m={'hips':rot(z=yaw),'spine':rot(.57*lean+.5*wave,0,twist),
           'chest':rot(.43*lean+.52*sin(p-.32),0,twist),
           'neck':rot(-.34*lean+cos(p)+4*step,0,.42*gaze),
           'head':rot(-.32*lean+sin(p-.5)+6*step-5*flash,0,.58*gaze)}
        angles=[]
        for s,d in SIDES:
            progress=(t+(.5 if s<0 else 0))%1
            q=tau*progress
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                span=(94 if run else 66)*(.76 if self.k in (1,3) else 1)
                contact=.42 if run else .59
                if progress<contact:
                    end.y+=span*(2*progress/contact-1)
                else:
                    flight=(progress-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 31)*sin(pi*flight)**2
            if turn:
                local=4*t-(0 if s==1 else 1)
                beat=max(0,min(1,local))+max(0,min(1,local-2))
                angle=(59 if dusk else 45)*(ease(beat)+ease(beat-1))
                sole=rot(z=angle-yaw)
                end=sole@end
                end.z+=32*sin(pi*beat)**2
            if s==1:end+=V((0,-124,147))*step
            a,b,c=self.leg(d,delta,end,V((s*(.17+.16*squat),-1,0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angles.append(degrees(a.to_euler().x))
            swing=(19 if run else 11)*cos(q) if gait else 1.6*sin(q)
            elbow=(25 if run else 8)+(5 if gait else 1)*sin(q)
            spread=9+9*squat+9*step+6*watch+16*flash
            swing+=s*(21*step+18*flash)-21*watch-18*squat
            elbow+=18*squat+19*watch+9*step
            m['upper_arm'+d]=rot(swing,-s*spread)
            m['forearm'+d]=rot(-elbow)
            m['hand'+d]=rot(3*sin(q),-s*2*sin(q-.31))
            for i,factor in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.75*sin(q-.4)*factor)
                m['forearm_twist'+str(i)+d]=rot(z=-s*1.8*sin(q-.2)*factor)
            if self.k==0:
                swing=(7.1 if gait else 2.1)*sin(q-.61)
                if work:swing+=11*sin(1.5*p-.42)*bob-6*s*step
                m['vial'+d]=rot(swing,-s*(4+7*step+sin(q-.76)))
            if self.k==1:
                front=min(0,angles[-1]+4)*.64-2
                m['knee_fold'+d]=rot(front,-s*5.7*ease(-front/17))
                m['knee_tip'+d]=rot(-.64*front+1.6*sin(q-.6))
                m['back_fold'+d]=rot(max(0,angles[-1])*.61+4+1.85*sin(q-.41))
                m['beads'+d]=rot(2*sin(q-.33),s*2.8*sin(q-.5))
        for keys in self.leaves.values():
            for j,key in enumerate(keys):
                lag=.41*j+(.38 if key.endswith('.R') else 0)
                m[key]=rot(2*sin(p-lag)+flash*6*cos(2*p-lag),
                           1.8*cos(p-lag)+(15+5*sin(3*p-lag))*flash,3*sin(p-lag))
        if self.k!=2:
            m['locks']=rot(2+1.1*sin(p-.51)+6*watch+6*flash,1.2*cos(p-.63),
                           -.78*gaze*watch+(-2-.58*gaze)*flash)
            m['lock_ends']=rot(2+1.6*sin(p-.8),1.7*cos(p-.92),-7*watch-8*flash)
        if self.k==0:
            m['panel']=rot(min(angles)*.72-3)
            m['back']=rot(max(0,max(angles))*.72+3)
        if self.k==2:
            bounce=0
            if work:
                u=max(0,(t-.73)/.27)
                bounce=5.1*sin(tau*1.6*u-.1)*(1-u)**1.5 if u else 0
            for j in range(RODS):
                a=tau*j/RODS
                flex=1.3+.64*sin(p-.37)+(.06*max(0,-min(angles)))
                if gait or turn: flex+=.46*max(0,-min(angles))*max(0,cos(a))**.81
                flex+=(18+16*max(0,cos(a)))*squat+bounce
                m['rib%02d'%j]=rot(-flex*cos(a),-flex*sin(a))
        if self.k==3:
            front=min(0,min(angles)+7)*.74-2+1.3*sin(p-.46)
            rear=max(0,max(angles)-3)*.51+2+sin(p-.72)
            m['front']=rot(front,0,-1.7*flash)
            m['train']=rot(rear+3*flash,0,-7.3*flash)
        return delta,m

if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        rig=Guardian(code)
        rig.animate()
        rig.save()
