"""Motion rigs for the line runner, festival dyer and pearl merchant."""
from pathlib import Path
from math import sin, cos, pi, tau, radians, degrees, atan2
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from finish_elf_town import Elf, pulse
from elf_summer import FIT, LENGTH

CUT={plate:(i,verb,LENGTH[i]) for i,(plate,verb) in enumerate([
    ('S101','line_change'),('S301','bell_swing'),('S401','pearl_turn')])}


class Summer(Elf):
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
            if not self.k:
                # The two virtual pad centres survive the engine import as
                # independent children of the foot with a common floor plane.
                for name,offset in (('Inner',-14),('Outer',19)):
                    x=s*(self.stance+offset)
                    bone(name+d,'foot'+d,(x,-66,0),(x,-85,0))
                bone('cuff'+d,'forearm'+d,b,(s*142,-12,555))
            else:
                bone('panel'+d,'hips',(s*48,-53,551),(s*97,-90,299))
                bone('hem'+d,'panel'+d,(s*97,-90,299),(s*114,-115,75))
            if self.k==1:
                bone('bell'+d,'forearm'+d,b,(s*184,-36,431))
        if not self.k:
            bone('shell','chest',(86,-1,692),(114,0,705))
            bone('chain','ear.R',(-44,-9,811),(-48,-14,766))
            bone('thread','head',(0,47,795),(0,62,714))
        else:
            bone('rear','hips',(0,68,551),(0,110,282))
            bone('train','rear',(0,110,282),(0,140,80))
        if self.k==1:
            bone('braid','head',(0,62,824),(0,88,702))
            bone('tassel','braid',(0,88,702),(0,102,623))
            bone('tails','hips',(59,-103,506),(71,-121,357))
            bone('fringe','tails',(71,-121,357),(105,-133,221))
        if self.k==2:
            bone('shawl','hips',(-72,0,544),(-120,0,269))
            bone('drop','upper_arm.L',(112,0,714),(156,0,563))
            last='hips'
            self.pearls=[]
            for j in range(7):
                name='pearl_'+str(j+1)
                self.pearls.append(name)
                a=(84+6*j,-94,529-66*j)
                b=(90+6*j,-94,463-66*j)
                bone(name,last,a,b)
                last=name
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
                if not self.k and name=='Nape drop':
                    y+=22*ease((790-z)/61)
                elif self.k and name in ('Slit skirt','Slit piping','Skirt sprigs'):
                    q=ease((490-z)/138)
                    x*=1+.18*q
                    y*=1+.32*q
                    if self.k==2:z+=18*ease((151-z)/94)
                elif self.k==1 and name=='Sash tails':
                    y-=40*ease((492-z)/94)
                elif self.k==1 and name in ('Braided hair','Plait knot','Silk brush'):
                    y+=22*ease((820-z)/78)
                elif self.k==2 and name in ('Long pearls','String'):
                    x+=41*ease((530-z)/138)
                    y-=94*ease((521-z)/156)
                elif self.k==2 and name in ('Jewel mantle','Mantle pearls','Mantle vines'):
                    y*=1+.61*ease((532-z)/127)
                    x*=1+.22*ease((541-z)/117)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name=='Nape':return chain(['chest','neck','head'],(z-702)/36)
        if 'long ear' in name:
            reach=LENGTH[self.k]
            return chain(['head','ear'+d,'ear_tip'+d],.47+2.35*(abs(x)-36)/(reach-36))
        if name in ('Brows and mouth','Cheeks and nose bridge','Cheek paint','Parted waves',
                    'Combed hair','Hair cushion','White curls','Nape knot','Bun pins'):
            return {'head':1.}
        if name=='Nape drop':return {'thread':1.}
        if name=='Ear drops':return {'chain':1.}
        if name=='Braided hair':return mix('head','braid',ease((822-z)/55))
        if name=='Plait knot':return {'braid':1.}
        if name=='Silk brush':return {'tassel':1.}
        if 'hand' in name:return Bear.weights(self,'paw',p)
        if 'sleeve' in name:return Bear.weights(self,'sleeve',p)
        if name in ('Shoulder cup','Mechanical root'):return {'shell':1.}
        if name in ('Hinge','Upper casing'):return {'upper_arm.L':1.}
        if name=='Forearm casing':return {'forearm.L':1.}
        if 'gathered cuff' in name or 'yellow tabs' in name:
            return mix('upper_arm'+d,'cuff'+d,ease((622-z)/73))
        if 'hip return' in name:return mix('spine','upper_arm'+d,ease((abs(x)-44)/83))
        if 'bell' in name or 'flowers' in name:
            if z>=632:return mix('chest','upper_arm'+d,ease((725-z)/66))
            return mix('upper_arm'+d,'bell'+d,ease((622-z)/69))
        if 'inner pad' in name:return {'Inner'+d:1.}
        if 'outer pad' in name:return {'Outer'+d:1.}
        if any(c in name for c in ('shoe','ankle strap','laces')):return {'foot'+d:1.}
        if 'leg' in name or 'runner patch' in name:
            if z>=376:return mix('hips','thigh'+d,ease((484-z)/87))
            if z<101:return mix('foot'+d,'shin'+d,ease((z-54)/45))
            return mix('shin'+d,'thigh'+d,ease((z-240)/64))
        if name in ('Gathered belt','Striped sash'):return chain(['hips','spine','chest'],(z-519)/68)
        if name in ('Waist yoke','Rosette','Pocket straps'):
            return {'hips':1.}
        if name=='Sash tails':return chain(['hips','tails','fringe'],(542-z)/151)
        if name in ('Slit skirt','Skirt sprigs','Slit piping'):
            front=ease((42-y)/84)
            drop=ease((548-z)/100)
            hem=ease((345-z)/143)
            if drop<1:return {'hips':1-drop,'panel'+d:front*drop,'rear':(1-front)*drop}
            return {'panel'+d:front*(1-hem),'hem'+d:front*hem,'rear':(1-front)*(1-hem),'train':(1-front)*hem}
        if name=='Shoulder fall':return mix('chest','drop',ease((727-z)/73))
        if name in ('Jewel mantle','Mantle vines','Mantle pearls'):
            if z<523:return mix('hips','shawl',ease((523-z)/100))
            return chain(['hips','spine','chest'],(z-523)/66)
        if name in ('String','Long pearls'):return chain(['hips']+self.pearls,(536-z)/66+.34)
        if name in ('Necklace','Moon clasp','Gold braid'):return {'chest':1.}
        return chain(['hips','spine','chest'],(z-485)/68)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        jump=work and self.k==0
        swing_test=work and self.k==1
        pearls=work and self.k==2
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn' or pearls
        p=t*tau
        progress=ease(t/.67 if pearls else t) if turn else 0
        pivot=102 if pearls else 90
        reach=pivot*progress
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=9*sin(pi*progress)**2
        if jump:
            # Weight starts over the right cord. The left foot finds its
            # second cord before the trailing foot leaves the first one.
            delta.x=-85+184*ease((t-.24)/.54)
            delta.z=-42-14*sin(pi*t)**2
        lean=9 if jump else 11 if run else 3.5 if gait else 1.4
        torso=(9 if run else 4)*sin(p)
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),y=4*sin(p)*jump,z=.42*torso),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torso),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55),z=(21 if jump else 12 if turn else 4)*sin(p))}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                contact=.42 if run else .60
                span=(94 if run else 72) if not self.k else (76 if run else 57)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=((52 if not self.k else 41) if run else 28)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=pivot*ease(phase)-reach
                if self.k:end.x+=s*22*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=16*sin(pi*phase)**2
                sole=rot(z=foot_angle)
            if jump:
                f=ease(t/.39) if s==1 else ease((t-.61)/.39)
                end.x=28+84*f if s==1 else -92+101*f
                end.y=1-25*sin(f*pi)
                end.z+=46*(1-f if s==1 else f)+31*sin(pi*f)
            a,b,c=self.leg(d,delta,end,V((s*.09,-1,0)))
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(24 if run else 14)*cos(q) if gait else 2*sin(q)
            bend=(24 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=[12,13,16][self.k]
            roll=3*sin(q-.15)
            if jump:
                swing=-21-29*max(0,s)*sin(pi*t)**2+15*sin(q)
                spread=23+16*sin(pi*t)**2
                bend=13+6*sin(2*p)
            if swing_test:
                swing=-40*sin(q)
                spread=17+4*cos(q)
                bend=12+8*cos(q)
            if pearls:
                swing-=13*sin(pi*progress)
                bend+=11*sin(pi*progress)
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            pose['ear'+d]=rot(x=sin(q-.61),y=s*2*sin(p-.43),z=s*1.6*cos(q))
            pose['ear_tip'+d]=rot(y=s*2.5*sin(p-.96),z=s*2.7*cos(q-.66))
            if not self.k:
                pose['cuff'+d]=rot(x=2*sin(q-.46),y=1.3*sin(p-.77))
                if s==1:pose['shell']=rot(.57*swing,-.67*spread,0)
            else:
                pose['panel'+d]=rot(x=-(8 if run else 5 if gait else 3)+1.4*sin(q-.4))
                pose['hem'+d]=rot(x=1.5*cos(q-.79))
                if self.k==1:pose['bell'+d]=rot(x=3*sin(q-.5),y=-s*1.4*cos(q-.86))
        if not self.k:
            pose['chain']=rot(x=-4+4*sin(p-.78),y=-3+3*cos(p-.65))
            pose['thread']=rot(x=1+2*sin(p-.75),y=3*sin(p-.66))
        else:
            pose['rear']=rot(x=(6 if gait else 2)+2*sin(p-.51))
            pose['train']=rot(x=3*cos(p-.86))
        if self.k==1:
            pose['braid']=rot(x=3+2*sin(p-.6),y=4*sin(p-.32))
            pose['tassel']=rot(x=3+2*sin(p-.86),y=6*sin(p-.96))
            pose['tails']=rot(x=-9 if gait else -5,y=2*sin(p-.48))
            pose['fringe']=rot(x=2*sin(p-.64),y=4*sin(p-.93))
        if self.k==2:
            # The mantle responds at the waist. The seven links along the
            # string reverse direction later as each bead follows its neighbour.
            def response(u):
                f=min(1,max(0,u))
                return sin(tau*f)*sin(pi*f)
            pose['drop']=rot(x=3*sin(q-.27))
            pose['shawl']=rot(x=4.1*response(t/.76) if pearls else 2*sin(p-.94))
            for j,name in enumerate(self.pearls):
                lag=(.055+.018*j)
                f=response((t-lag)/.816) if pearls else sin(p-lag*7)
                pose[name]=rot(x=(2.7 if pearls else .69)*f,y=1.3*f)
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Summer(plate)
        wearer.animate()
        wearer.save()
