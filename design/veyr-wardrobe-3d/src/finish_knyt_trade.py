"""Knytling trades. Follow the art plates' four motion tests on imported pattern copies."""
from pathlib import Path
from math import sin, cos, pi, tau, sqrt
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from finish_knyt_men import Knyt, pulse
from knyt_trade import U, tail_path, FIT


class Knytw(Knyt):
    """Reuse the spiral skinning, arm twist weights, leg solver and GLB exporter."""
    def __init__(self,plate):
        self.plate=plate
        self.k=int(plate[1])
        self.verb={1:'seal',2:'procession',3:'ice_turn',4:'platform_pivot'}[self.k]
        self.unit=U
        self.hip,shoulder,elbow,wrist,self.neck,lift,self.stance,self.ankle=FIT[self.k]
        self.shoulder,self.elbow,self.wrist=shoulder[2],elbow[2],wrist[2]
        self.knee={1:210,2:186,3:243,4:267}[self.k]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Knytling')
        self.rig=bpy.data.objects.new('Knytling',arm)
        self.rig['motion_owner']='baked'
        root.users_collection[0].objects.link(self.rig)
        self.rig.parent=root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,70))
        hip=self.hip
        bone('hips','root',(0,0,hip),(0,0,hip+64))
        bone('spine','hips',(0,0,hip+64),(0,0,hip+133))
        bone('chest','spine',(0,0,hip+133),(0,0,self.neck+17))
        bone('neck','chest',(0,0,self.neck+17),(0,0,670+lift))
        bone('head','neck',(0,0,670+lift),(0,0,805+lift))
        bone('Seat','hips',(0,18,hip-51),(0,18,hip-21))
        self.path=tail_path(self.k)[0]
        self.tail_names=[]
        self.tail_steps=[0,1,2,3]+list(range(5,40,2))
        for j,(a,b) in enumerate(zip(self.tail_steps,self.tail_steps[1:])):
            key='tail_'+str(j)
            bone(key,self.tail_names[-1] if j else 'hips',self.path[a],self.path[b])
            self.tail_names.append(key)
        for s,d in SIDES:
            a,b,c=(V((s*x,y,z)) for x,y,z in (shoulder,elbow,wrist))
            bone('shoulder'+d,'chest',(s*29,0,self.shoulder+15),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*self.stance,-4,self.knee)
            ankle=(s*self.stance,0,self.ankle)
            bone('thigh'+d,'hips',(s*(self.stance-7),0,hip),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            toe=(s*(self.stance+6),-55,self.ankle-41)
            bone('foot'+d,'shin'+d,ankle,toe)
            bone('toe'+d,'foot'+d,toe,(toe[0],-79,toe[2]))
            bone('Sole'+d,'foot'+d,(s*self.stance,-24,0),(s*self.stance,-55,0))
            if self.k==2:
                bone('fan'+d,'head',(s*75,54,727),(s*154,80,765))
                bone('strand'+d,'head',(s*104,-53,718),(s*104,-69,665))
                bone('beads'+d,'strand'+d,(s*104,-69,665),(s*104,-81,604))
            if self.k==4:
                bone('drop'+d,'chest',(s*114,-13,704),(s*114,-26,664))
        if self.k==1:
            bone('tank','chest',(0,74,510),(0,128,602))
            bone('hose','chest',(0,45,614),(0,-104,598))
            bone('pouch','thigh.R',(-91,-65,393),(-91,-65,283))
        if self.k in (2,3):
            bone('front','hips',(0,-76,424),(0,-137,250))
            bone('rear','hips',(0,76,424),(0,137,250))
        if self.k==2:
            bone('tassels','front',(47,-67,439),(47,-117,304))
        if self.k==3:
            bone('bib','front',(0,-101,442),(0,-155,311))
            for j in (-1,0,1):
                bone('tuft'+str(j),'bib',(j*79,-130,304),(j*79,-142,272))
        if self.k==4:
            bone('hoop','hips',(0,0,447),(0,145,447))
            bone('sash','hoop',(-24,-110,515),(-90,-169,340))
            bone('train','sash',(-90,-169,340),(-102,-159,245))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        for o in self.parts:
            if o.name not in ('Visor strap','Circlet','Belt and loops') and not (
                    self.k==4 and o.name.endswith('sleeve')):continue
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            for v in o.data.vertices:
                p=tr@v.co/U
                if self.k==4 and p.z<486:
                    side=1 if p.x>0 else -1
                    f=.37*ease((486-p.z)/24)
                    p.x+=f*(side*(190-(p.z-444)*.6)-p.x)
                    p.y+=f*(-14-p.y)
                if o.name=='Visor strap' and p.y>66:
                    p.y+=6*ease((p.y-66)/27)
                if o.name=='Belt and loops' and p.z>466:
                    p.y+=10*(1-ease((p.z-474)/48))
                if o.name=='Circlet' and p.y>66:
                    p.y+=4*ease((p.y-66)/27)
                v.co=inv@(p*U)
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R'
        if name in ('Grasping tail','Tail scutes'):return super().weights(name,p)
        if name.startswith('Tail ring'):
            i=next(j for j,k in enumerate(self.tail_steps) if k>=int(name.split()[-1]))
            return {self.tail_names[i-1]:1.}
        if name=='Throat':return chain(['chest','neck','head'],(z-self.neck-10)/39)
        if name in ('Skull','Cheek scales','Smile','Goggles','Visor strap','Circlet','Crest','Crown spray',
                    'Skater scales') or 'eye' in name:return {'head':1.}
        if 'fan' in name:return {'fan'+d:1.}
        if 'beads' in name:return mix('strand'+d,'beads'+d,ease((700-z)/66))
        if 'ear drop' in name:return {'drop'+d:1.}
        if 'hand' in name:return Bear.weights(self,'paw',p)
        if 'guard' in name or 'cuff' in name:return {'forearm'+d:1.}
        if 'sleeve' in name:return Bear.weights(self,'sleeve',p)
        if 'shoe' in name or 'platform' in name or 'blade' in name:return {'foot'+d:1.}
        if 'buckle' in name:return {('foot' if z<98 else 'shin')+d:1.}
        if name.endswith('flowers') and name!='Cape flowers' or 'laces' in name:return {'foot'+d:1.}
        if 'leg' in name:
            if z>=self.hip-63:return mix('hips','thigh'+d,ease((self.hip+30-z)/84))
            if z<self.ankle+43:return mix('foot'+d,'shin'+d,ease((z-self.ankle+8)/44))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+29)/81))
        if name in ('Air tank','Pressure dial'):return {'tank':1.}
        if name in ('Tube ribs','Breathing tube'):return {'hose':1.}
        if name=='Tool pouch':return {'pouch':1.}
        if name=='Thigh plate':return {'thigh.L':1.}
        if name=='Shoulder wool':
            # Let the lower rim follow the lifted sleeve during the turn.
            return mix('chest','upper_arm'+('.L' if x>0 else '.R'),.72*ease((648-z)/63))
        if name in ('Tank harness','Collar','Shoulder cape','Cape flowers',
                    'Split collar','Choker','Shoulder wrap'):return {'chest':1.}
        if name=='Belt and loops' and z>466:return {'chest':1.}
        if name in ('Trouser yoke','Belt and loops','Belt','Round trim'):return {'hips':1.}
        if name=='Belt fringe':return {'tassels':1.}
        if name in ('Gold edges','Coat skirts','Twin fish','Sprays','Pleats'):
            drop=ease((445-z)/113)
            rear=ease((y+47)/94)
            return {'hips':1-drop,'front':drop*(1-rear),'rear':drop*rear}
        if name in ('Apron','Lovebirds'):return {'bib':1.}
        if 'Apron tassel' in name:return {'tuft'+name.split()[-1]:1.}
        if name in ('Folded silk','Lavender bell','Rigid rim','Rear lining'):return {'hoop':1.}
        if name in ('Front sash','Sash motif'):return mix('sash','train',ease((366-z)/82))
        if self.k==3:return chain(['hips','spine','chest'],(z-514)/57)
        return chain(['hips','spine','chest'],(z-self.hip-32)/67)

    def reach(self,pose,blend):
        # Bring the blue gloves together in front of the chest.
        for s,d in SIDES:
            a,b,c=(self.points[key+d] for key in ('upper_arm','forearm','hand'))
            wrist=V((s*35.4,-174,517))
            aim=V((-s*.24,-.94,.18)).normalized()
            orient=V((0,0,-1)).rotation_difference(aim)
            u,w=(b-a).length,(c-b).length
            line=(wrist-a).normalized()
            pole=V((s,.07,-.76))
            out=(pole-line*pole.dot(line)).normalized()
            distance=(wrist-a).length
            along=(distance*distance+u*u-w*w)/(2*distance)
            elbow=a+line*along+out*sqrt(max(0,u*u-along*along))
            upper=(b-a).rotation_difference(elbow-a)
            lower=(c-b).rotation_difference(wrist-elbow)
            for key,dest in [('upper_arm',upper),('forearm',upper.inverted()@lower),
                             ('hand',lower.inverted()@orient)]:
                pose[key+d]=pose[key+d].slerp(dest,blend)
            pose['upper_arm'+d]=rot(y=-s*13*sin(pi*blend))@pose['upper_arm'+d]

    def uncoil(self,pose,opening,seal,yaw,t):
        # Unwrap the angle in the sagittal plane before interpolating each joint.
        # This avoids taking shortcuts across the centre of the curl.
        from math import atan2, degrees
        last=dist=0.
        parent=rot(z=yaw if seal else 0)
        for i,key in enumerate(self.tail_names):
            v=self.path[self.tail_steps[i+1]]-self.path[self.tail_steps[i]]
            a=degrees(atan2(v.z,v.y))
            while a>last+180:a-=360
            while a<last-180:a+=360
            last=a
            skew=degrees(atan2(-v.x,sqrt(v.y**2+v.z**2)))
            centre=dist+v.length*.5
            dist+=v.length
            if seal:
                # The fixed horizontal pipe lies behind the sealer. Unwind
                # below it, approach the underside and then close the tip.
                phase=min(t,1-t)
                lower=ease((phase-.02)/.13)
                line=ease((phase-.15)/.12)
                wrap=ease((phase-.27)/.17)
                base=-12.8
                end=base+min(degrees(max(0,centre-235)/27),363*wrap)
                delay=.059*min(1,centre/240)
                unwind=ease((phase-.02-delay)/(.13-delay))
                pitch=a*(1-unwind)+unwind*(-51*(1-line)+end*line)-9*sin(pi*lower)
                target=-7.6 if centre<235 else -9
                bearing=skew*(1-lower)+lower*target
            else:
                # Keep the first two rings centred in the circular access
                # and ease the extended section up over the skirt or hoop.
                f=opening*ease((centre-39)/83)
                pitch=a*(1-f)+(4+6*sin(centre*.013+t*tau))*f
                bearing=skew*(1-f)-f*8
            orientation=rot(x=pitch)@rot(z=bearing-skew)@rot(x=-a)
            pose[key]=parent.inverted()@orientation
            parent=orientation

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        seal=work and self.k==1
        walk=work and self.k==2
        ice=work and self.k==3
        jewel=work and self.k==4
        contact=pulse(t,.05,.35,.72,.95) if seal else 0
        run=clip=='run-loop'
        gait=run or clip=='walk-loop' or walk
        turn=clip=='turn'
        progress=ease(t) if turn else 0
        yaw=90*progress
        delta=V((0,0,-4+1.4*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=17*sin(pi*progress)**2
        if seal:
            yaw=-12*sin(p)
            delta.z=-4
        if ice:
            yaw=360*ease(t)
            delta.z-=26*sin(t*pi)**2
        if jewel:
            yaw=104*ease(t)
            pivot=V((self.stance,-24,0))
            delta+=pivot-rot(z=yaw)@pivot
        lean=(8 if run else 4 if gait else 1.6)+7*ice
        torsion=sin(p)*(7 if run else 3)+7*sin(p)*walk
        pose={'hips':rot(z=yaw),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torsion),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torsion),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+9*contact,
                         z=(8 if turn else 3)*sin(p)+14*ice)}
        if seal:
            pose['spine']=rot(z=-yaw)
            pose['chest']=rot()
        if self.k==4:
            pose['neck']=rot(x=.7*sin(p))
            pose['head']=rot(x=.8*sin(p-.6))
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                planted=.43 if run else .60
                span=(69 if run else 45) if self.k==4 else (84 if run else 56)
                if u<planted:end.y+=span*(2*u/planted-1)
                else:
                    flight=(u-planted)/(1-planted)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 23)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-yaw
                end=rot(z=foot_angle)@end
                end.z+=26*sin(pi*phase)**2
            if seal:end=rot(z=-yaw)@end
            if ice and s<0:
                end.y+=115*sin(t*pi)**2
                end.z+=63*sin(t*pi)**2
            if jewel and s<0:end.z+=36*sin(t*pi)**2
            offset=V((0,0,delta.z)) if jewel else delta
            a,b,c=self.leg(d,offset,end,V((s*.12,-1,0)))
            if turn:c=c@rot(z=foot_angle)
            if seal:c=c@rot(z=-yaw)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if run else 11)*cos(q) if gait else 1.3*sin(q)
            bend=(19 if run else 6)+(5 if gait else 1.1)*sin(q)
            spread=8+ice*41*sin(t*pi)**2+4*(self.k==4)
            roll=3*sin(q-.15)
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            if self.k==2:
                pose['fan'+d]=rot(x=2*sin(p-.37),y=-s*1.6*cos(q))
                pose['strand'+d]=rot(x=-3+3.1*sin(p-.4),y=-s*3+4*sin(q-.73))
                pose['beads'+d]=rot(x=-4+5*sin(p-1.1),y=8*sin(q-1.2))
            if self.k==4:pose['drop'+d]=rot(x=5*sin(q-.69),y=-s*5+6*cos(q-.45))
        for i,key in enumerate(self.tail_names):
            stroke=sin(p-.39*i)
            flare=1 if turn or gait else .67
            if self.k==2:
                pose[key]=rot(x=stroke*.8,z=stroke*.37+walk*(30*sin(p-.75) if i==3 else 0))
            else:
                pose[key]=rot(x=flare*.76*stroke,z=flare*(1.9 if i<2 else 1.4)*stroke)
        if seal or ice or jewel:self.uncoil(pose,pulse(t,.05,.41,.62,.97),seal,yaw,t)
        if self.k==1:
            self.reach(pose,contact)
            pose['hose']=rot(x=1.2*sin(p-.51))
            pose['pouch']=rot(x=2*sin(p-.75))
        if self.k in (2,3):
            lift=20 if run else 15 if gait or turn or ice else 4
            pose['front']=rot(x=-lift+2.6*sin(p-.31))
            pose['rear']=rot(x=.6*lift+2.6*sin(p-.7))
        if self.k==2:
            pose['tassels']=rot(x=-2+3.5*sin(p-.86),y=6*cos(p))
        if self.k==3:
            pose['bib']=rot(x=-3+2.2*sin(p-.6))
            for j in (-1,0,1):
                pose['tuft'+str(j)]=rot(x=6*sin(p-.8+j*.32),y=8*cos(p-.9))
        if self.k==4:
            pose['sash']=rot(x=-6+2*sin(p-.5))
            pose['train']=rot(x=-5+5*sin(p-1.2),y=5*sin(p-.9))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Knytw(plate)
        wearer.animate()
        wearer.save()
