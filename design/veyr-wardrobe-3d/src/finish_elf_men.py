"""Motion rigs for the two wire walkers, card player and pageant master."""
from pathlib import Path
from math import sin, cos, pi, tau, radians
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from finish_elf_town import Elf, pulse
from elf_men import FIT, LENGTH

CUT={plate:(i,verb,LENGTH[i]) for i,(plate,verb) in enumerate([
    ('V109','cable_step'),('V209','leave_table'),('V309','recovery'),('V409','procession')])}


class Artiste(Elf):
    """Reuse the two-link leg solver, twist weights and sampled GLB exporter."""
    def __init__(self,plate):
        self.plate=plate
        self.k,self.verb,reach=CUT[plate]
        self.stance,shoulder,elbow,wrist,self.waist,top,height=FIT[self.k]
        self.unit=height/top
        self.shoulder,self.elbow,self.wrist=695,590,454
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Elf')
        self.rig=bpy.data.objects.new('Elf',arm)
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
        bone('hips','root',(0,0,452),(0,0,522))
        bone('spine','hips',(0,0,522),(0,0,610))
        bone('chest','spine',(0,0,610),(0,0,710))
        bone('neck','chest',(0,0,710),(0,-2,770))
        bone('head','neck',(0,-2,770),(0,0,856))
        bone('Seat','hips',(0,18,408),(0,18,438))
        for s,d in SIDES:
            a=V((s*shoulder,-1,695))
            b=V((s*elbow,0,590))
            c=V((s*wrist,-36,454))
            bone('shoulder'+d,'chest',(s*29,0,704),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-8),-5,270)
            ankle=(s*self.stance,0,53)
            bone('thigh'+d,'hips',(s*51,0,452),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-56,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-56,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            middle=(s*(40+(reach-40)*.5),5,833)
            bone('ear'+d,'head',(s*40,-2,816),middle)
            bone('ear_tip'+d,'ear'+d,middle,(s*reach,12,836))
            if self.k==0:
                bone('claw'+d,'foot'+d,(s*self.stance,-95,18),(s*self.stance,-123,4))
                bone('tie'+d,'shin'+d,(s*96,-9,174),(s*97,-17,126))
            if self.k==1:
                for j in range(11):
                    a=s*pi*(j+.5)/11
                    x,y,z=163*sin(a),-.93*163*cos(a),853+28*cos(a)-22*sin(a)
                    bone('coin_'+str(j)+d,'head',(x,y,z),(x,y,z-23))
        if self.k==0:
            bone('harness','chest',(0,0,700),(0,0,590))
            bone('waist_leather','spine',(0,0,700),(0,0,589))
            bone('shoulder_shell','chest',(91,-1,691),(140,-1,697))
        if self.k in (0,1,3):
            bone('locks','head',(0,57,843),(0,63,789))
            bone('ends','locks',(0,63,789),(0,69,723))
        if self.k==1:
            bone('feather','head',(21,-53,889),(108,-29,927))
            bone('quill','feather',(108,-29,927),(180,-12,852))
        if self.k==2:
            bone('scarf','head',(-11,56,876),(-44,77,794))
            bone('ends','scarf',(-44,77,794),(-82,78,726))
            for s,d in SIDES:
                bone('skirt'+d,'hips',(s*50,-72,545),(s*66,-92,410))
                bone('border'+d,'skirt'+d,(s*66,-92,410),(s*72,-113,355))
            bone('rear','hips',(0,55,545),(0,98,377))
            bone('fringe','skirt.R',(-61,-95,408),(-66,-103,371))
        if self.k==3:
            bone('cape','chest',(-71,74,714),(-115,112,563))
            bone('folds','cape',(-115,112,563),(-136,110,402))
            bone('hem','folds',(-136,110,402),(-172,110,257))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.fit()
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit(self):
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                s=-1 if name.startswith('Right ') else 1
                if self.k==0 and 'claws' in name:
                    # Seat the hook bearing in the toe and lengthen the
                    # outer curve to pass underneath the test cable.
                    section=(v.index%48)//8
                    y-=[6,0,1,3,5,6][section]
                    z-=[5,3,0,0,0,0][section]
                elif self.k==0 and 'shoe straps' in name:
                    # Form the two straps around the crown of the shoe.
                    if v.index<40:
                        instep=v.index>=20
                        x=s*self.stance+(x-s*self.stance)*(1.23 if instep else 1.16)
                        z+=(7 if instep else 5)*ease((z-12)/17)
                    else:z+=5
                elif self.k==0 and name=='Thigh straps':
                    # Both cinches, including the metal buckles, now sit
                    # on the rigid thigh region below the hip bend.
                    x=-55+(x+51)*.93
                    z-=44
                    y*=.96
                elif self.k==0 and name in ('Harness','Riser'):
                    y*=1+.04*ease((723-z)/61)
                elif self.k==2 and name in ('Cream hip cloth','Apron bouquet','Hip fringe'):
                    y*=1+.23*ease((537-z)/87)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        from math import atan2
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name=='Nape':return chain(['chest','neck','head'],(z-702)/36)
        if 'long ear' in name or 'ear rim' in name or 'plug' in name:
            reach=LENGTH[self.k]
            return chain(['head','ear'+d,'ear_tip'+d],.47+2.35*(abs(x)-36)/(reach-36))
        if any(a in name for a in ('Brow cheek','expression','lip','moustache',
                                   'crest','cap','crown','Topknot','Red wrap','Hat','Auburn curls')):
            return {'head':1.}
        if name in ('Red locks','Curls','Ringlets'):return chain(['head','locks','ends'],(846-z)/54)
        if name=='Head tails':return chain(['head','scarf','ends'],(882-z)/71)
        if 'coins' in name:
            angle=atan2(abs(x),-y/.93)
            index=max(0,min(10,int(angle*11/pi)))
            return {'coin_'+str(index)+d:1.}
        if name=='Blue plume':return chain(['head','feather','quill'],(x-18)/64)
        if 'hand' in name:return Bear.weights(self,'paw',p)
        if 'sleeve' in name:return Bear.weights(self,'sleeve',p)
        if 'wrist cuff' in name:return {'forearm'+d:1.}
        if 'shoe' in name or 'ankle bands' in name:return {'foot'+d:1.}
        if 'claws' in name:return {'claw'+d:1.}
        if 'leg' in name:
            if z>=376:return mix('hips','thigh'+d,ease((484-z)/87))
            if z<82:return mix('foot'+d,'shin'+d,ease((z-39)/42))
            return mix('shin'+d,'thigh'+d,ease((z-241)/65))
        if name in ('Trouser yoke','Waistband','Waist wrap','Pleated belt'):return {'hips':1.}
        if name=='Thigh straps':return {'thigh.R':1.}
        if name=='Cargo case':return {'thigh.L':1.}
        if name=='Gather ties':return {'tie'+d:1.}
        if name=='Shoulder shell':return {'shoulder_shell':1.}
        if name in ('Harness','Riser'):
            return mix('waist_leather','harness',ease((z-548)/73))
        if name in ('Cream hip cloth','Apron bouquet','Hip fringe'):
            front=ease((38-y)/79)
            drop=ease((548-z)/75)
            hem=ease((445-z)/72)
            if name=='Hip fringe':
                return mix('skirt.R','fringe',ease((436-z)/47))
            return {'hips':1-drop,'skirt'+d:drop*front*(1-hem),'border'+d:drop*front*hem,
                    'rear':drop*(1-front)}
        if name in ('Mantle','Mantle braid','Mantle lining'):
            return chain(['chest','cape','folds','hem'],(775-z)/161)
        if name in ('Mantle mount','Crescent collar','Watching eyes','Neck band','Necklace'):
            return {'chest':1.}
        return chain(['hips','spine','chest'],(z-485)/68)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        cable=work and self.k==0
        cards=work and self.k==1
        roof=work and self.k==2
        parade=work and self.k==3
        run=clip=='run-loop'
        gait=run or clip=='walk-loop' or parade
        turn=clip=='turn'
        p=t*tau
        progress=ease(t) if turn else 0
        reach=90*progress
        sit=pulse(t,.01,.3,.53,.9) if cards else 0
        look=pulse(t,.24,.53,.63,.94) if cards else 0
        cross=ease((t-.05)/.90)
        wobble=sin(p)*cable+.72*sin(2*p)*roof
        delta=V((0,0,-4+1.5*sin(p)))
        if gait:
            delta.x=10*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=17*sin(pi*progress)**2
        if cable:
            delta.x=78*cross-12*wobble
            delta.z-=16+21*sin(p)**2
        if roof:
            delta.x=23*sin(p)
            delta.y=-160*cross
            delta.z-=35+11*sin(t*pi)**2
        if cards:
            delta.y+=136*sit
            delta.z-=163*sit
        lean=(11 if run else 3.5 if gait else 1.4)+(6*sit+8*sin(pi*sit))
        torsion=sin(p)*(8 if run else 4)+47*look
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),y=4*wobble,z=.42*torsion),
              'chest':rot(x=.46*lean+.72*sin(p-.32),y=6*wobble,z=.58*torsion),
              'neck':rot(x=-.31*lean+cos(p),y=-3*wobble,z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+9*(cable or roof),y=-3*wobble,
                         z=(9 if turn else 3)*sin(p)+20*look)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                contact=.42 if run else .54 if parade else .60
                span=104 if run else 76
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(137 if parade else 56 if run else 28)*sin(pi*flight)**2
                    if parade:end.y-=65*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-reach
                if self.k in (2,3):end.x+=s*14*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=30*sin(pi*phase)**2
                sole=rot(z=foot_angle)
            if cable:
                phase=max(0.,min(1.,(t-(.18 if s>0 else .57))/.25))
                end.x+=78*ease(phase)
                end.z+=41*sin(pi*phase)**2
                release=pulse(phase,.0,.20,.80,1.)
                pose['claw'+d]=rot(x=69.6*(1-release))
            elif self.k==0:pose['claw'+d]=rot()
            if roof:
                # The ankle rolls about the cable, not about the root.
                roll=radians(11*sin(p-.35))
                end.x=60*sin(roll)
                end.z=60*cos(roll)-7
                end.y=-80
                sole=rot(y=11*sin(p-.35))
                if s<0:
                    end.y=80-320*ease((t-.18)/.64)
                    across=88*pulse(t,.05,.245,.755,.95)
                    end.x-=across*cos(roll)
                    end.z+=78*sin(pi*t)**2+across*sin(roll)
            if cards:
                end.y-=49*sit
                end.x+=s*14*sit
            a,b,c=self.leg(d,delta,end,V((s*.083,-1,0)))
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(24 if run else 14)*cos(q) if gait else 2*sin(q)
            bend=(24 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=[8,7,9,10][self.k]
            roll=3*sin(q-.15)
            if s<0 and self.k==3:
                swing=min(0,swing)-5
                spread=6
            if cable or roof:
                swing+=11*sin(q)
                bend+=9+6*cos(q)
                spread+=42+12*s*wobble
            if cards:
                swing-=37*sit
                bend+=54*sit
                spread+=6*sit
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-8*sit,0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            pose['ear'+d]=rot(x=sin(q-.61),y=s*(2*sin(p-.43)-2*look),z=s*1.6*cos(q))
            pose['ear_tip'+d]=rot(y=s*2.5*sin(p-.96),z=s*2.7*cos(q-.66))
            if self.k==0:
                pose['tie'+d]=rot(x=8*sin(q-.69),y=4*sin(p-.26))
                if s>0:pose['shoulder_shell']=rot(.32*swing,-.59*spread,0)
            if self.k==1:
                for j in range(11):
                    pose['coin_'+str(j)+d]=rot(x=9*sin(q-.17*j-.49),y=7*sin(q-.18*j)+8*look)
            if self.k==2:
                pose['skirt'+d]=rot(x=-(23 if run else 16 if gait or roof else 7)+3*sin(q-.68))
                pose['border'+d]=rot(x=-2+5*cos(q-.93))
        if self.k in (0,1,3):
            pose['locks']=rot(x=.45*lean+2.7*sin(p-.51),y=3*cos(p-.47))
            pose['ends']=rot(x=.43*lean+3*sin(p-1.11),y=4*cos(p-1.07)-7*look)
        if self.k==0:
            pose['harness']=rot(y=1.3*sin(p-.47)+2.4*wobble)
            pose['waist_leather']=pose['harness']
        if self.k==1:
            pose['feather']=rot(x=2*sin(p-.57),y=3*sin(p-.64))
            pose['quill']=rot(x=2*sin(p-1.3),y=5*sin(p-1.01))
        if self.k==2:
            pose['scarf']=rot(x=11+4*sin(p-.36),y=5*sin(p-.53))
            pose['ends']=rot(x=8+4*sin(p-1.13),y=6*sin(p-1.22))
            pose['rear']=rot(x=(14 if gait or roof else 5)+3*cos(p-.48))
            pose['fringe']=rot(x=-3+6*cos(p-.87),y=4*sin(p-.73))
        if self.k==3:
            pose['cape']=rot(x=10+4*sin(p-.55),y=-2+2*sin(p-.43))
            pose['folds']=rot(x=8+5*sin(p-.98),y=6*sin(p-.91))
            pose['hem']=rot(x=5+7*sin(p-1.25),y=7*cos(p-1.12))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Artiste(plate)
        wearer.animate()
        wearer.save()
