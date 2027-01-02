"""Shift-work posing. The spring, rope and scrap placements all play in the GLB."""
from math import sin,cos,tau,pi,degrees,sqrt
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from horn_shift import CUT
from v205 import GRIP
from v305 import FOLDS
import finish_horn_women as base
from finish_horn_women import Horn,SIDES,rot,ease,mix,chain,pulse
from finish_bear import Bear

base.CUT.update(CUT)


class Guardian(Horn):
    def accessories(self,bone):
        self.k=int(self.plate[1])-1
        self.rig['lineage']='Hornfolk'
        if self.k==0:
            bone('crest','head',(0,-32,864),(0,12,900))
            for s,d in SIDES:
                bone('coil'+d,'foot'+d,(s*84,29,15),(s*84,29,49))
            obj=bpy.data.objects['Left hand']
            self.tip=min((obj.matrix_world@v.co/self.unit for v in obj.data.vertices),key=lambda p:p.z)
        if self.k==1:
            bone('loop','hand.R',GRIP,(-186,-194,418))
            bone('shaft','head',(62,37,834),(94,90,858))
            bone('barbs','shaft',(94,90,858),(133,149,841))
            bone('hair','head',(0,50,830),(0,92,709))
            bone('ends','hair',(0,92,709),(0,99,592))
        if self.k==2:
            bone('apron','hips',(0,-76,546),(0,-116,242))
            bone('back','hips',(0,75,546),(0,136,208))
            for s,d in SIDES:
                bone('outer'+d,'hips',(s*95,-47,546),(s*162,-101,182))
            bone('offcut','outer.R',(-145,-128,425),(-145,-128,461))
            for i in range(3):
                z=501-78*i
                y=-140-25*i
                bone('channel'+str(i),'apron',(0,y+19,z-72),(0,y,z))
                bone('scrap'+str(i),'channel'+str(i),(0,y,z),(0,y,z+37))

    def bind(self):
        super().bind()
        if self.k!=0:return
        # The metal-island rule is for rigid parts. Spring windings deform.
        for s,d in SIDES:
            obj=bpy.data.objects[('Right' if s<0 else 'Left')+' heel coil']
            obj.vertex_groups.clear()
            groups={n:obj.vertex_groups.new(name=n) for n in ('foot'+d,'coil'+d)}
            for v in obj.data.vertices:
                z=(obj.matrix_world@v.co).z/self.unit
                for n,w in mix('foot'+d,'coil'+d,(z-15)/34).items():
                    groups[n].add([v.index],w,'REPLACE')

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or not name.startswith('Right ') and x>0 else '.R'
        if name in ('Nape','Cheeks and nose bridge'):
            return chain(['chest','neck','head'],(z-705)/37)
        if name=='Short crest':return mix('head','crest',ease((z-873)/23))
        if name in ('Combed hair','Brows and mouth','Braided knot',
                    'High plait','Left feather ferrule') or name.endswith((
                    ' temple wave',' horn',' temple curl',' tapered ear')):return {'head':1}
        if name=='Left feather fan':
            return chain(['head','shaft','barbs'],(y-36)/55)
        if name=='Copper fall':return chain(['head','hair','ends'],(832-z)/130)
        if name=='Lariat':return {'loop':1}
        if name=='Left hand' and self.k==0:return {'hand.L':1}
        if name.endswith(' hand'):return mix('hand'+d,'forearm'+d,ease((z-449)/30))
        if name.endswith((' sleeve',' sleeve roses',' cuff flowers',' elbow cap')):
            return Bear.weights(self,name+' sleeve',p)
        if name.endswith((' upper',' shoe laces')):
            return mix('foot'+d,'coil'+d,ease((y+66)/76))
        if name.endswith((' shoe',' heel',' boot wheat',' boot bindings',' heel coil')):
            if self.k==0:return {'foot'+d:1}
            return mix('foot'+d,'shin'+d,ease((z-54)/44))
        if name.endswith((' leg',' seat seams',' trouser darts')):
            if z>=379:return mix('thigh'+d,'hips',ease((z-379)/99))
            return mix('shin'+d,'thigh'+d,ease((z-225)/93))
        if name.endswith(' tool case'):return {'thigh'+d:1}
        if name.endswith(' webbing'):return mix('hips','thigh'+d,ease((525-z)/92))
        if name in FOLDS:return {'channel'+str(FOLDS.index(name)):1}
        if name.startswith('Strip '):return {'scrap'+str(int(name[-1])-1):1}
        if name=='Thick offcut':return {'offcut':1}
        if name.endswith((' scrap pocket',' pocket stitch')):return {'outer'+d:1}
        if name in ('Floral point','Channel stays'):
            return mix('hips','apron',ease((552-z)/42))
        if name in ('Rear checked loops','Rear lining'):
            return mix('hips','back',ease((552-z)/68))
        if name.endswith((' grey coat',' hem flowers')):
            f=ease((552-z)/82)
            front=ease((63-y)/81)
            return {k:w for k,w in (('hips',1-f),('outer'+d,f*front),('back',f*(1-front))) if w>0}
        if name in ('Jacquard belt','Riding belt','Broad belt','Seat yoke'):return {'hips':1}
        if z>709:return mix('chest','neck',ease((z-711)/65))
        return chain(['hips','spine','chest'],(z-551)/65)

    @staticmethod
    def lift(t,j):
        # The large offcut first, then three short insertions down the apron.
        start=.035+.21*j
        return pulse(t,start,start+.086,start+.105,start+.197)

    def animate(self):
        super().animate()
        if self.k==1:return
        for action in bpy.data.actions:
            self.rig.animation_data.action=action
            self.rig.animation_data.action_slot=action.slots[0]
            duration=round(action.frame_range[1])
            work=action.name.startswith('action_')
            for frame in range(duration+1):
                t=frame/duration
                if self.k==0:
                    load=pulse(t,.05,.38,.59,.95) if work else 0
                    travel={'coil'+d:-11*load for _,d in SIDES}
                else:
                    travel={key:(66 if j==0 else 49)*self.lift(t,j) if work else 0
                            for j,key in enumerate(('offcut','scrap0','scrap1','scrap2'))}
                for key,dz in travel.items():
                    joint=self.rig.pose.bones[key]
                    joint.location=self.rest[key].inverted()@V((0,0,dz*self.unit))
                    joint.keyframe_insert('location',frame=frame,group=key)
            self.rig.animation_data.action=None
            for joint in self.rig.pose.bones:joint.matrix_basis.identity()

    def reach(self,m,d,target,hand,blend,pole):
        # Solve the shoulder and elbow in hip space. Clamp to the true span.
        sp,ch=self.points['spine'],self.points['chest']
        a,b,c=[self.points[key+d] for key in ('upper_arm','forearm','hand')]
        q=m['spine']@m['chest']
        start=sp+m['spine']@(ch-sp)+q@(a-ch)
        v=target-start
        l,h=(b-a).length,(c-b).length
        r=min(v.length,l+h-.1)
        direction=v.normalized()
        along=(r*r+l*l-h*h)/(2*r)
        u=(pole-direction*pole.dot(direction)).normalized()
        elbow=direction*along+u*sqrt(max(0,l*l-along*along))
        upper=(b-a).rotation_difference(elbow)
        forearm=(c-b).rotation_difference(direction*r-elbow)
        for key,value in [('upper_arm',q.inverted()@upper),
                          ('forearm',upper.inverted()@forearm),('hand',forearm.inverted()@hand)]:
            m[key+d]=m[key+d].slerp(value,blend)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        squat=pulse(t,.05,.38,.59,.95) if work and self.k==0 else 0
        reach=pulse(t,.14,.41,.58,.86) if work and self.k==0 else 0
        cast=pulse(t,.015,.25,.75,.985) if work and self.k==1 else 0
        sort=work and self.k==2
        watch=pulse(t,.01,.23,.85,.98) if sort else 0
        wave=sin(p)
        bob=sin(pi*t)**2
        yaw=90*ease(t) if turn else 0
        lean=(7 if run else 3.8 if gait else 1.4)+14*squat+watch*(10+60*t)
        delta=V((0,0,-6+1.4*wave))
        if gait:
            delta.x=7*cos(p)
            delta.z=(-21 if run else -12)-(7 if run else 3)*cos(2*p)
        if turn:delta+=V((9*wave,0,-17*bob))
        delta+=V((0,64,-113))*squat
        twist=1.5*wave+4*cast
        gaze=11*wave if turn else 2*wave-11*cast
        m={'hips':rot(z=yaw),'spine':rot(.57*lean+.5*wave,0,twist),
           'chest':rot(.43*lean+.52*sin(p-.32),0,twist),
           'neck':rot(-.34*lean+cos(p)+8*reach-5*cast+6*watch,0,.42*gaze),
           'head':rot(-.32*lean+sin(p-.5)+9*reach-6*cast+9*watch,0,.58*gaze)}
        if self.k==0:
            m['crest']=rot(x=-(5 if run else 2)*sin(p-.9),y=2*cos(p-.64)+3*reach)
        angles=[]
        for s,d in SIDES:
            progress=(t+(.5 if s<0 else 0))%1
            q=tau*progress
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                span=(94 if run else 66)*(.76 if self.k==2 else 1)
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
                angle=45*(ease(beat)+ease(beat-1))
                sole=rot(z=angle-yaw)
                end=sole@end
                end.z+=32*sin(pi*beat)**2
            a,b,c=self.leg(d,delta,end,V((s*(.17+.09*squat),-1,0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angles.append(degrees(a.to_euler().x))
            swing=(19 if run else 11)*cos(q) if gait else 1.6*sin(q)
            elbow=(25 if run else 8)+(5 if gait else 1)*sin(q)
            spread=11+10*squat+7*watch
            if s==1:swing-=26*cast
            if sort and s==1:swing-=43*pulse(t,.78,.85,.92,.995)
            if s<0:
                swing-=26*squat
                elbow+=21*squat
                swing-=158*cast
                spread-=18*cast
            m['upper_arm'+d]=rot(swing,-s*spread)
            m['forearm'+d]=rot(-elbow)
            m['hand'+d]=rot(3*sin(q),-s*2*sin(q-.31))
            for i,factor in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.75*sin(q-.4)*factor)
                m['forearm_twist'+str(i)+d]=rot(z=-s*1.8*sin(q-.2)*factor)
        if self.k==0 and reach:
            q=m['thigh.L']
            origin=self.points['thigh.L']
            # The lowest actual vertex of the metal index touches a socket on the lid.
            target=V((154,-10,415.45+95*(1-reach)))-(self.tip-self.points['hand.L'])
            self.reach(m,'.L',origin+q@(target-origin),q,reach,V((.74,1,0)))
        if self.k==1:
            m['hair']=rot(3+sin(p-.63),-1.6*cos(p-.63))
            m['ends']=rot(2+2*sin(p-.71),2*cos(p-.94))
            m['shaft']=rot(2*cos(p-.49),1.2*sin(p-.19))
            m['barbs']=rot(4*cos(p-.73),2*sin(p-.51))
            if work:
                u=ease((t-.25)/.50)
                hand=m['spine']@m['chest']@m['upper_arm.R']@m['forearm.R']@m['hand.R']
                m['loop']=hand.inverted()@rot(y=-82*cast,z=360*u)
            else:m['loop']=rot(4*sin(p-.31),3*cos(p-.51))
        if self.k==2:
            front=min(0,min(angles)+7)*.69-1.5 if not work else -1.5+.72*sin(p)
            rear=max(0,max(angles)-3)*.51+2+sin(p-.72)
            m['apron']=rot(front)
            m['back']=rot(rear)
            for s,d in SIDES:
                m['outer'+d]=rot(.68*front+1.1*sin(p-.4*s),-s*1.9)
            for j in range(3):
                m['channel'+str(j)]=rot(1.7*sin(p-.52*j))
            if sort:
                off=pulse(t,.006,.078,.193,.31)
                hand=rot(16,-12)
                if off:
                    pos=V((-145,-133,438+66*self.lift(t,0)+153*(1-off)))
                    anchor=self.points['outer.R']
                    pos=anchor+m['outer.R']@(pos-anchor)
                    self.reach(m,'.R',pos-hand@V((-4,-9,-81)),hand,off,V((-.8,.9,0)))
                grab=pulse(t,.15,.265,.805,.986)
                if grab:
                    # Follow the advancing row without swinging back through the pockets.
                    row=ease((t-.358)/.123)+ease((t-.568)/.123)
                    hand=rot(34+1*row,13)
                    j0=min(int(row),1)
                    goals=[]
                    for j in range(3):
                        key='channel'+str(j)
                        pos=V((4,-144-25*j,513-78*j+49*self.lift(t,j+1)))
                        anchor=self.points[key]
                        pos=anchor+m[key]@(pos-anchor)
                        anchor=self.points['apron']
                        goals.append(anchor+m['apron']@(pos-anchor))
                    pos=goals[j0].lerp(goals[j0+1],row-j0)
                    pos.y-=26*sin(pi*row)**2+8*row
                    pos.z+=225*(1-grab)
                    pos.y-=75*(1-grab)
                    self.reach(m,'.L',pos-hand@V((4,-9,-81)),hand,grab,V((.77,.16,0)))
        return delta,m


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        rig=Guardian(code)
        rig.animate()
        rig.save()
