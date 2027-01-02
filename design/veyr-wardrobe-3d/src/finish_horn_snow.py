"""Snow and evening action clips for the adult Hornfolk skeleton."""
from math import sin,cos,tau,pi,degrees
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from horn_snow import CUT
import finish_horn_women as base
from finish_horn_women import Horn,SIDES,rot,ease,mix,chain,pulse
from finish_bear import Bear

base.CUT.update(CUT)


class Snow(Horn):
    def accessories(self,bone):
        self.k=int(self.plate[1])-1
        for s,d in SIDES:
            if self.k<3:
                bone('curl'+d,'head',(s*42,-15,833),(s*45,-15,756))
            if self.k==0:
                for j,(z,length) in enumerate(((680,233),(620,326),(532,343))):
                    bone('point'+str(j)+d,'chest' if j==0 else 'spine' if j==1 else 'hips',
                         (s*(76+10*j),36,z),(s*152,66,z-length))
            if self.k==1:
                bone('skirt'+d,'hips',(s*64,-2,523),(s*132,-8,351))
            if self.k==3:
                bone('train'+d,'hips',(s*61,48,543),(s*149,119,293))
                bone('ruffle'+d,'train'+d,(s*149,119,293),(s*179,123,54))
        if self.k in (0,2):
            bone('front','hips',(0,-61,530),(0,-129,191))
            bone('back','hips',(0,61,530),(0,129,191))
        if self.k==2:
            bone('slit','hips',(0,0,466),(50,-61,428))
            bone('opening','hips',(0,0,510),(3,-141,92))
            bone('gusset','hips',(0,0,510),(124,-44,93))
        if self.k==3:bone('bob','head',(0,39,847),(0,55,767))

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or not name.startswith('Right ') and x>0 else '.R'
        if name.endswith(' temple curl'):return mix('head','curl'+d,ease((824-z)/40))
        if name=='Blonde bob':return mix('head','bob',ease((843-z)/70))
        if name in ('Ice cap','Rolled fleece','Cap vine','Braided knot','Combed hair',
                    'Cheeks and nose bridge','Brows and mouth') or name.endswith(
                    (' horn',' temple wave',' tapered ear')):return {'head':1}
        if name=='Nape':return chain(['chest','neck','head'],(z-704)/36)
        if name.endswith(' hand'):return mix('hand'+d,'forearm'+d,ease((z-445)/34))
        if name.endswith((' sleeve',' poppy',' cuff stem',' cuff lining')):
            return Bear.weights(self,name+' sleeve',p)
        if self.k==1 and name.endswith(' boot thistle') and z>500:
            # One embroidered back stem shares a colour section with a boot.
            # Bind the upper island to its jacket without changing the saved cut.
            return chain(['hips','spine','chest'],(z-551)/65)
        if name.endswith((' shoe',' boot buttons',' zip buckle',' heel',' toe flower',
                          ' boot thistle',' buckle')):
            return mix('foot'+d,'shin'+d,ease((z-49)/49))
        if name.endswith((' leg',' racing cord',' zip seam')):
            if z>=371:return mix('thigh'+d,'hips',ease((z-384)/107))
            return mix('shin'+d,'thigh'+d,ease((z-232)/79))
        if ' point ' in name:
            j=int(name[-1])
            f=ease(((680,620,532)[j]-z)/64)
            return mix(('chest','spine','hips')[j],'point'+str(j)+d,f)
        if name.endswith(' jacket tail'):return mix('hips','skirt'+d,ease((553-z)/91)*ease(abs(x)/65))
        if name.endswith((' copper flounces',' copper tiers',' silk loop')):
            return chain(['hips','train'+d,'ruffle'+d],(558-z)/97 if z>=461 else 1+(461-z)/208)
        if name in ('Woven sash','Brass rose','Waist wrap'):return {'hips':1}
        if name in ('Storm collar','Cream collar'):return {'chest':1}
        if self.k in (0,2) and z<550 and name in ('Closed cape','Diagonal facing',
                'Zip and pull','Square field pocket','Back quilt','Left split skirt',
                'Ivory apron','Right apron wing','Buttonhole stitch'):
            f=ease((550-z)/119)
            front=ease((45-y)/90)
            if self.k==2:
                # The two edges of the slit separate at knee height on opposite sides.
                open_weight=ease((523-z)/93)*ease((x+148)/164)
                under=x>0 and y>-.94*x and name not in ('Ivory apron','Right apron wing')
                edge='gusset' if under else 'opening'
                open_weight*=ease((79-y)/89)
                crown=(ease((z-391)/33) if under else ease((z-330)/66))*max(0,min(1,(540-z)/113))*ease((x+15)/72)*ease((23-y)/62)
            else:
                edge='hips'
                open_weight=0
            result={'hips':1-f,'front':f*(1-open_weight)*front,'back':f*(1-open_weight)*(1-front)}
            if open_weight:result[edge]=f*open_weight
            if self.k==2 and crown:
                result={key:w*(1-crown) for key,w in result.items()}
                result['slit']=crown
                if len(result)>4:del result[min(result,key=result.get)]
                total=sum(result.values())
                result={key:w/total for key,w in result.items()}
            return {key:w for key,w in result.items() if w>0}
        return chain(['hips','spine','chest'],(z-551)/65)

    def animate(self):
        super().animate()
        if self.k!=2:return
        # Gather the fabric over the knee while the waist remains at the belt.
        # A local translation preserves the curved seam above the slit.
        for action in bpy.data.actions:
            self.rig.animation_data.action=action
            self.rig.animation_data.action_slot=action.slots[0]
            duration=round(action.frame_range[1])
            joint=self.rig.pose.bones['slit']
            for frame in range(duration+1):
                f=pulse(frame/duration,.04,.32,.72,.96) if action.name.endswith('_bench') else 0
                offset=V((12,-15,79))*f
                joint.location=self.rest['slit'].inverted()@(offset*self.unit)
                joint.keyframe_insert('location',frame=frame,group='slit')
            self.rig.animation_data.action=None
            for joint in self.rig.pose.bones:joint.matrix_basis.identity()

    def motion(self,clip,t):
        work=clip.startswith('action_')
        gust=work and self.k==0
        race=work and self.k==1
        bench=work and self.k==2
        theatre=work and self.k==3
        run=clip=='run-loop' or race
        walk=clip=='walk-loop'
        gait=run or walk
        turn=clip=='turn'
        p=tau*t
        step=(t*2+.21)%1 if race else t
        foot_cycle=tau*step
        wave=sin(p)
        bob=sin(pi*t)**2
        yaw=90*ease(t) if turn else 0
        reach=pulse(t,.08,.42,.59,.94) if bench else 0
        lift=pulse(t,.04,.32,.72,.96) if bench else 0
        sit=pulse(t,.19,.47,.59,.87) if theatre else 0
        fan=pulse(t,.025,.245,.82,.99) if theatre else 0
        wind=pulse(t,.04,.39,.61,.94) if gust else 0
        lean=(17 if race else 8 if run else 3.8 if walk else 1.4)+9*lift+7*wind+17*sit
        delta=V((0,0,-6+1.4*wave))
        if gait:
            delta.x=7*cos(foot_cycle)
            delta.z=(-34 if race else -21 if run else -12)-(8 if run else 3)*cos(2*foot_cycle)
        if turn:delta+=V((9*wave,0,-17*bob))
        if theatre:delta=V((0,186*sit,-6-173*sit))
        if bench:delta+=V((-16,-21,-13))*lift
        twist=1.5*wave
        gaze=11*wave if turn else 2*wave-18*wind+14*reach
        m={'hips':rot(z=yaw),'spine':rot(.57*lean+.51*wave,0,twist),
           'chest':rot(.43*lean+.52*sin(p-.32),0,twist),
           'neck':rot(-.34*lean+cos(p)+5*lift,0,.42*gaze),
           'head':rot(-.32*lean+sin(p-.5)+9*lift-6*sit,0,.58*gaze)}
        angles=[]
        for s,d in SIDES:
            progress=(step+(.5 if s<0 else 0))%1
            q=tau*progress
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                span=(148 if race else 104 if run else 70)*(.74 if self.k in (0,2) else 1)
                contact=.39 if race else .42 if run else .59
                if progress<contact:
                    end.y+=span*(2*progress/contact-1)
                else:
                    flight=(progress-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(137 if race else 45 if run else 31)*sin(pi*flight)**2
            if turn:
                local=4*t-(0 if s==1 else 1)
                beat=max(0,min(1,local))+max(0,min(1,local-2))
                angle=45*(ease(beat)+ease(beat-1))
                sole=rot(z=angle-yaw)
                end=sole@end
                end.z+=32*sin(pi*beat)**2
            if bench and s>0:
                end+=V((153*reach,-255*reach,146*lift))
            pole=.08+.51*lift if s>0 else .08
            a,b,c=self.leg(d,delta,end,V((s*pole,-1,0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angles.append(degrees(a.to_euler().x))
            swing=(33 if race else 19 if run else 11)*cos(q) if gait else 1.6*sin(q)
            elbow=(47 if race else 25 if run else 8)+(5 if gait else 1)*sin(q)
            spread=(6,7,9,10)[self.k]
            if self.k==0:
                swing*=.64
                swing-=13*wind
            if bench:
                spread+=13*lift
                swing-=23*lift
            if theatre:
                swing-=41*fan
                elbow+=21*fan
                spread-=7*sit
            m['upper_arm'+d]=rot(swing,-s*spread)
            m['forearm'+d]=rot(-elbow)
            m['hand'+d]=rot(3*sin(q),-s*2*sin(q-.31))
            for i,factor in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.75*sin(q-.4)*factor)
                m['forearm_twist'+str(i)+d]=rot(z=-s*1.8*sin(q-.2)*factor)
            if self.k<3:m['curl'+d]=rot(3*sin(q-.31),3*cos(q-.2)+15*wind)
            if self.k==0:
                for j in range(3):
                    # Lift first on the windward shoulder, then down that side.
                    delay=.07*j+(.174 if s>0 else 0)
                    spike=pulse(t,.03+delay,.34+delay,.355+delay,.68+delay) if gust else 0
                    m['point'+str(j)+d]=rot(3+27*spike+1.7*sin(q-.5*j),-s*(2+9*spike))
            if self.k==1:
                m['skirt'+d]=rot(angles[-1]*.79,-s*(4+(14 if race else 0)))
            if self.k==3:
                m['train'+d]=rot((-13+11*sit if theatre else 2*sin(q-.33)),-s*(2+72*fan-23.55*sit))
                m['ruffle'+d]=rot((1-sit)*1.7*sin(q-.68),s*((1-sit)*1.9*sin(q-.41)+7*fan-43.5*sit))
        if self.k in (0,2):
            front=min(0,min(angles)+7)*.74-2+1.3*sin(p-.46)
            rear=max(0,max(angles)-3)*.51+(7 if self.k==2 else 2)+sin(p-.72)
            if bench:front=-5-12*lift
            m['front']=rot(front)
            m['back']=rot(rear)
        if self.k==2:
            m['slit']=rot()
            m['opening']=rot(front-3*lift,2*lift,-19*lift)
            m['gusset']=rot(4+10*lift,-3-12*lift,22*lift)
        if self.k==3:m['bob']=rot(1+2.8*sin(p-.58),2.1*cos(p-.63))
        return delta,m


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        rig=Snow(code)
        rig.animate()
        rig.save()
