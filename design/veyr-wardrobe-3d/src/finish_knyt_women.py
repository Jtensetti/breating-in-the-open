"""Knytling women. Follow the art plates' four motion tests on imported pattern copies."""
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
from knyt_women import U, tail_path, FIT
from v102 import CONTROL


class Knytw(Knyt):
    """Reuse the spiral skinning, arm twist weights, leg solver and GLB exporter."""
    def __init__(self,plate,*,accessories=None,spiral=None):
        self.plate=plate
        self.k=int(plate[1])
        self.verb={1:'regulate',2:'wedding_curl',3:'make_lace',4:'three_steps'}[self.k]
        self.unit=U
        self.stance={1:70,2:58,3:81,4:55}[self.k]
        self.hip,shoulder,elbow,wrist,self.neck,lift,_,_=FIT[self.k]
        self.shoulder,self.elbow,self.wrist=shoulder[2],elbow[2],wrist[2]
        self.knee={1:245,2:216,3:216,4:289}[self.k]
        self.ankle=119 if self.k==4 else 52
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
        self.path=tail_path(self.k)[0] if spiral is None else spiral
        self.tail_names=[]
        self.tail_steps=[0,2,4,7,10,14,18,22,27,32,36,39]
        if spiral is not None:self.tail_steps=[0,2,4,7,10,14,18,23,29,35,39]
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
            if accessories:continue
            if self.k==1:
                bone('case'+d,'thigh'+d,(s*113,-57,380),(s*113,-57,284))
            if self.k==2:
                bone('strand'+d,'head',(s*99,-75,770),(s*102,-87,703))
                bone('beads'+d,'strand'+d,(s*102,-87,703),(s*105,-98,634))
                bone('skirt'+d,'hips',(s*62,0,454),(s*117,-96,290))
            if self.k==4:
                bone('drape'+d,'chest',(s*111,-6,661),(s*171,6,412))
                bone('train'+d,'drape'+d,(s*171,6,412),(s*184,50,154))
        if accessories:
            accessories(bone)
        elif self.k==1:
            bone('valve','chest',CONTROL,V(CONTROL)+V((0,-26,0)))
        if not accessories and self.k==2:bone('rear','hips',(0,94,452),(0,139,292))
        if self.k==3:
            bone('lap','hips',(0,-101,467),(0,-143,323))
            bone('lace','lap',(0,-143,323),(0,-166,211))
            bone('flounce','hips',(0,0,481),(0,-101,439))
        if not accessories and self.k==4:
            bone('tassel','hips',(66,112,535),(82,157,466))
            bone('fringe','tassel',(82,157,466),(89,172,349))
            bone('silk','hips',(0,-81,557),(0,-137,335))
            bone('silk_rear','hips',(0,91,557),(0,139,279))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        for o in (() if accessories else self.parts):
            name=o.name
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            for v in o.data.vertices:
                x,y,z=tr@v.co/U
                if self.k==1 and ('coolant' in name or ' leg' in name):
                    if ' leg' in name:y*=1-.32*ease((z-151)/64)
                    else:y*=1-.21*ease((z-173)/41)-.16*ease((z-394)/36)
                elif self.k==1 and 'sleeve' in name and z<420:
                    # Narrow the end of the forearm inside the palm through full flexion.
                    x=.63*x+.37*(176 if x>0 else -176)
                    y=.63*y-.37*16
                elif self.k==1 and ('guard' in name or name=='Wrist gauge'):
                    lift=(525-z)*.315
                    z+=lift
                    x-=.26*lift*(1 if x>0 else -1)
                    y+=.11*lift
                elif self.k==1 and 'cooling shell' in name:
                    y*=1+.18*ease((z-203)/44)*ease((360-z)/47)
                elif self.k==2 and name in ('Wedding skirts','Scalloped edge','Side medallions'):
                    z+=(455-z)*ease((y-58)/35)*ease((113-abs(x))/76)*.96
                elif self.k==3 and 'sleeve' in name and z<502:
                    # Ease the navy sleeve into the flared ivory cuff.
                    s=1 if x>0 else -1
                    f=.22*ease((502-z)/26)
                    x+=(s*(184-.42*(z-433))-x)*f
                    y+=(-15+.32*(z-433)-y)*f
                elif self.k==4 and ('organza' in name or 'sheer piping' in name):
                    x*=1-.045*ease((z-626)/47)
                    y*=1+.31*ease((z-495)/72)
                    z+=13*ease((z-610)/63)
                elif self.k==4 and 'sleeve' in name:
                    x*=1-.08*ease((z-492)/84)
                    y*=1-.18*ease((z-492)/84)
                else:continue
                v.co=inv@(V((x,y,z))*U)
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R'
        if name in ('Grasping tail','Tail scutes'):return super().weights(name,p)
        if name=='Throat':return chain(['chest','neck','head'],(z-self.neck-10)/39)
        if name in ('Skull','Cheek scales','Smile','Bridal cap','Cap embroidery','Pointed lace',
                    'Lace pearls','Brow stars') or 'eye' in name or 'cap spiral' in name:
            return {'head':1.}
        if 'pearls' in name:return mix('strand'+d,'beads'+d,ease((742-z)/85))
        if 'hand' in name:return Bear.weights(self,'paw',p)
        if name=='Wrist gauge':return {'forearm.L':1.}
        if 'guard' in name:return {'forearm'+d:1.}
        if 'cuff' in name:return {'forearm'+d:1.}
        if 'sleeve' in name or 'wrist' in name:return Bear.weights(self,'sleeve',p)
        if 'shoe' in name or 'platform' in name:return {'foot'+d:1.}
        if 'boot' in name:return mix('foot'+d,'shin'+d,ease((z-42)/35))
        if 'thigh case' in name:return {'case'+d:1.}
        if 'case strap' in name:return mix('hips','case'+d,ease((450-z)/54))
        if 'leg' in name or 'cooling shell' in name or 'coolant' in name:
            if z>=self.hip-63:return mix('hips','thigh'+d,ease((self.hip+30-z)/84))
            if z<self.ankle+43:return mix('foot'+d,'shin'+d,ease((z-self.ankle+8)/44))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+29)/81))
        if name=='Flow wheel':return {'valve':1.}
        if name in ('Fixed grille','Return wheel','Brass riser','Storm collar','Vest piping','Standing collar',
                    'Pleated ruff','Wire funnel','Funnel trim'):return {'chest':1.}
        if name in ('Seat','Hip harness','Tassel setting'):return {'hips':1.}
        if self.k==2 and name in ('Wedding skirts','Scalloped edge','Side medallions'):
            side='.L' if x>=0 else '.R'
            drop=ease((458-z)/114)
            rear=ease((y-39)/91)
            return {'hips':1-drop,'skirt'+side:drop*(1-rear),'rear':drop*rear}
        if self.k==3:
            if name in ('Rainbow apron','Scallops','Apron loops'):
                return mix('lap','lace',ease((348-z)/89))
            if name in ('Notched waist','Notch braid'):
                return mix('hips','flounce',ease((487-z)/59)*ease((48-y)/81))
        if self.k==4:
            if name in ('Under robe','Overlapping skirts','Lotus'):
                drop=ease((538-z)/136)
                rear=ease((y+32)/66)
                return {'hips':1-drop,'silk':drop*(1-rear),'silk_rear':drop*rear}
            if name=='Ivory tassel':return mix('tassel','fringe',ease((478-z)/29))
            if 'organza' in name or 'sheer piping' in name:
                if z>541:
                    return mix('drape'+d,'upper_arm'+d,ease((z-541)/77)*.95)
                return mix('drape'+d,'train'+d,ease((526-z)/212))
        return chain(['hips','spine','chest'],(z-self.hip-32)/67)

    def reach(self,pose,blend,turn):
        # Work in the chest frame. Roll the left index pad around the
        # large wheel with the return wheel and the grille held still.
        a,b,c=(self.points[key+'.L'] for key in ('upper_arm','forearm','hand'))
        finger=V((-4,21,-74))
        angle=turn*pi/180
        target=V(CONTROL)+V((20*cos(angle),-13.25,20*sin(angle)))
        aim=V((-.94,.18,.32)).normalized()
        orient=V((-4,0,-80)).rotation_difference(aim)
        wrist=target-orient@finger
        u,w=(b-a).length,(c-b).length
        line=(wrist-a).normalized()
        pole=V((1,.13,-.65))
        out=(pole-line*pole.dot(line)).normalized()
        distance=(wrist-a).length
        along=(distance*distance+u*u-w*w)/(2*distance)
        elbow=a+line*along+out*sqrt(max(0,u*u-along*along))
        upper=(b-a).rotation_difference(elbow-a)
        lower=(c-b).rotation_difference(wrist-elbow)
        for key,dest in [('upper_arm.L',upper),('forearm.L',upper.inverted()@lower),
                         ('hand.L',lower.inverted()@orient)]:
            pose[key]=pose[key].slerp(dest,blend)
        pose['upper_arm.L']=rot(y=-9*sin(pi*blend))@pose['upper_arm.L']
        for key in ('upper_arm','forearm'):
            for j in ('1','2'):
                name=key+'_twist'+j+'.L'
                pose[name]=pose[name].slerp(rot(),blend)
        pose['valve']=rot(y=-turn)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        valve=work and self.k==1
        bridal=work and self.k==2
        lace=pulse(t,.04,.33,.72,.98) if work and self.k==3 else 0
        tea=work and self.k==4
        contact=pulse(t,.03,.31,.76,.98) if valve else 0
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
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
        if tea:
            step=3*t
            foot_l=45*ease(step)+45*ease(step-2)
            foot_r=90*ease(step-1)
            yaw=(foot_l+foot_r)/2
            delta.x=-9*sin(pi*step)
            delta.z-=15*sin(pi*step)**2
        delta.y+=128*lace
        delta.z-=112*lace+4*contact
        lean=(9 if run else 3.2 if gait else 1.6)+8*lace+2.7*contact
        torsion=sin(p)*(7 if run else 3)+14*sin(p)*bridal
        pose={'hips':rot(z=yaw),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torsion),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torsion),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+5*contact+3*lace,
                         z=(8 if turn else 3)*sin(p)+12*contact)}
        if self.k==4:
            pose['neck']=rot(x=.7*sin(p))
            pose['head']=rot(x=.8*sin(p-.6))
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                planted=.43 if run else .60
                span=(69 if run else 45) if self.k==4 else (88 if run else 61)
                if u<planted:end.y+=span*(2*u/planted-1)
                else:
                    flight=(u-planted)/(1-planted)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 23)*sin(pi*flight)**2
            if turn or tea:
                if tea:
                    foot_angle=(foot_l if s>0 else foot_r)-yaw
                    phase=step if ((int(step)%2==0)==(s>0)) else 0
                else:
                    phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                    foot_angle=90*ease(phase)-yaw
                end=rot(z=foot_angle)@end
                end.z+=26*sin(pi*phase)**2
            if lace:
                end.x+=s*13*lace
                end.y-=32*lace
            a,b,c=self.leg(d,delta,end,V((s*.12,-1,0)))
            if turn or tea:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if run else 11)*cos(q) if gait else 1.3*sin(q)
            bend=(19 if run else 6)+(5 if gait else 1.1)*sin(q)
            spread=8
            roll=3*sin(q-.15)
            swing-=17*lace
            bend+=38*lace
            spread-=12*lace
            roll+=s*17*lace+13*sin(3*q)*lace
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-8*lace,0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            if self.k==1:pose['case'+d]=rot(x=2*sin(q-.49),y=-2*s)
            if self.k==2:
                pose['strand'+d]=rot(x=-4+4.4*sin(p-.4),y=-s*4+5*sin(q-.73))
                pose['beads'+d]=rot(x=-4+6*sin(p-1.1),y=8*sin(q-1.2))
                pose['skirt'+d]=rot(x=-(21 if run else 14 if gait or turn else 5)+3*sin(q-.75),y=-2*s)
            if self.k==4:
                pose['drape'+d]=rot(x=.34*swing+3*sin(p-.34),y=-s*4)
                pose['train'+d]=rot(x=5*sin(q-.72),y=3*cos(p-.81))
        for i,key in enumerate(self.tail_names):
            stroke=sin(p-.39*i)
            flare=1 if turn or gait else .67
            if bridal and i==0:
                pose[key]=rot(y=360*ease((t-.05)/.90))
            else:
                pose[key]=rot(x=flare*1.6*stroke,z=flare*(4 if i<2 else 1.4)*stroke)
        if self.k==1:self.reach(pose,contact,58*ease((t-.32)/.39) if valve else 0)
        if self.k==2:pose['rear']=rot(x=(12 if gait or turn else 3)+1.2*sin(p-.72))
        if self.k==3:
            lift=32 if run else 20 if gait or turn else 7
            pose['lap']=rot(x=-lift-71*lace+1.7*sin(p-.31))
            pose['lace']=rot(x=-5+21*lace+2.4*sin(p-.93))
            pose['flounce']=rot(x=-5-17*lace+1.7*sin(p-.83))
        if self.k==4:
            pose['silk']=rot(x=-(17 if run else 11 if gait or turn or tea else 4)+1.7*sin(p-.31))
            pose['silk_rear']=rot(x=(9 if gait or turn or tea else 4)+2.4*sin(p-.93))
            pose['tassel']=rot(x=20+3*sin(3*p-.39),y=-4+6*sin(p-.91))
            pose['fringe']=rot(x=-3+5*sin(3*p-.75),y=9*sin(p-1.4))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Knytw(plate)
        wearer.animate()
        wearer.save()
