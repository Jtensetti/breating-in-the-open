"""Motion rigs for the watch listener and the customs court judge."""
from pathlib import Path
from math import sin, cos, pi, tau, exp
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from finish_elf_town import Elf
from shadow_interim import FIT

CUT={plate:(i,verb) for i,(plate,verb) in enumerate([
    ('S304','listen'),('S404','approach_bench')])}


class Night(Elf):
    """Reuse the two-link leg solver, twist weights and sampled GLB exporter."""
    def __init__(self,plate):
        self.plate=plate
        self.k,self.verb=CUT[plate]
        self.stance,shoulder,elbow,wrist,self.waist,top,height=FIT[self.k]
        self.unit=height/top
        self.shoulder,self.elbow,self.wrist=695,590,454
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Shadowfolk')
        self.rig=bpy.data.objects.new('Shadowfolk',arm)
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
            b=V((s*elbow-(25 if s<0 and self.k else 0),0,590))
            c=V((s*wrist-(29 if s<0 and self.k else 0),-36,454))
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
            bone('panel'+d,'hips',(s*48,-53,512),(s*97,-90,299))
            bone('hem'+d,'panel'+d,(s*97,-90,299),(s*114,-115,75))
            if not self.k:
                bone('cap'+d,'chest',(s*78,0,699),(s*133,0,636))
            else:
                bone('tail'+d,'hips',(s*51,66,509),(s*88,102,320))
                bone('edge'+d,'tail'+d,(s*88,102,320),(s*116,117,131))
        if not self.k:
            bone('rear','hips',(0,68,551),(0,110,282))
            bone('train','rear',(0,110,282),(0,140,80))
            bone('tails','hips',(59,-103,506),(71,-121,357))
            bone('fringe','tails',(71,-121,357),(105,-133,221))
            bone('chain','chest',(0,-80,722),(0,-87,652))
            bone('coin','chain',(0,-87,652),(0,-87,634))
            bone('tip','head',(6,13,878),(54,60,924))
        else:
            bone('silk','hips',(-71,0,568),(-95,0,440))
            bone('pearls','silk',(-95,0,440),(-134,0,266))
            bone('bridge','upper_arm.L',(112,0,714),(156,0,563))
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
                if name in ('Bell skirt','Skirt piping','Hem flowers','Overlapping front') or 'square tail' in name or 'boughs' in name:
                    if name=='Skirt piping':x,y=x*1.025,y*1.025
                    q=ease((495-z)/144)
                    x*=1+.19*q
                    y*=1+.36*q
                    if not self.k:z+=14*ease((151-z)/94)
                elif name=='Sash tails':
                    y-=69*ease((496-z)/154)
                elif name in ('Shoulder cape','Cape flowers'):
                    x*=1+.14*ease((726-z)/74)
                    y*=1+.35*ease((724-z)/83)
                elif name in ('Iris sash','Inner pearls','Outside pearls','Silk weave'):
                    y*=1+.63*ease((581-z)/181)
                    x*=1+.17*ease((549-z)/141)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name=='Nape':return chain(['chest','neck','head'],(z-702)/36)
        if name in ('Night crown','Porcelain','Freckles','Face lining','Brow ridges') or 'ear' in name and 'pearl' not in name or 'lens' in name:
            return {'head':1.}
        if name=='Tilted cap':return mix('head','tip',ease((z-874)/36))
        if 'hand' in name or 'crescent' in name:return Bear.weights(self,'paw',p)
        if 'sleeve' in name or ('chevrons' in name and abs(x)>98):return Bear.weights(self,'sleeve',p)
        if name in ('Shoulder cape','Cape flowers'):
            return mix('chest','cap'+d,ease((abs(x)-58)/54)*ease((730-z)/34))
        if any(c in name for c in ('shoe','heel')):return {'foot'+d:1.}
        if 'leg' in name:
            if z>=376:return mix('hips','thigh'+d,ease((484-z)/87))
            if z<101:return mix('foot'+d,'shin'+d,ease((z-54)/45))
            return mix('shin'+d,'thigh'+d,ease((z-240)/64))
        if name in ('Waist yoke','Rosette'):return {'hips':1.}
        if name=='Sash tails':return chain(['hips','tails','fringe'],(542-z)/151)
        if name in ('Bell skirt','Skirt piping','Hem flowers','Overlapping front') or 'square tail' in name or 'boughs' in name:
            front=ease((42-y)/84)
            drop=ease((514-z)/93)
            hem=ease((345-z)/143)
            back='tail'+d if self.k else 'rear'
            train='edge'+d if self.k else 'train'
            if drop<1:return {'hips':1-drop,'panel'+d:front*drop,back:(1-front)*drop}
            return {'panel'+d:front*(1-hem),'hem'+d:front*hem,back:(1-front)*(1-hem),train:(1-front)*hem}
        if name=='Sash bridge':return mix('chest','bridge',ease((727-z)/73))
        if name in ('Iris sash','Inner pearls','Outside pearls','Silk weave'):
            if z<575:return chain(['hips','silk','pearls'],(575-z)/119)
            return chain(['hips','spine','chest'],(z-575)/55)
        if name=='Bell pendant':return {'coin':1.}
        if name=='Chains':return mix('chest','chain',ease((733-z)/57))
        if name in ('Standing cowl','Stand','Throat star','Violet clasp'):return {'chest':1.}
        if name=='Fluted frame':return mix('chest','head',ease((z-731)/68))
        return chain(['hips','spine','chest'],(z-503)/67)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        watch=work and not self.k
        judge=work and self.k
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau
        progress=ease(t) if turn else 0
        reach=90*progress
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=10*sin(pi*progress)**2
        stop=24 if watch else 29
        step=min(1.,t*64/stop) if work else 0
        after=max(0.,t*64-stop)
        stride=94 if watch else 122
        listen=ease((t-.31)/.36) if watch else 0
        if work:
            delta=V((-13*sin(tau*step),-stride*ease(step),-6-12*sin(pi*step)**2))
        lean=11 if run else 3.5 if gait else 1.4
        torso=(9 if run else 4)*sin(p)
        if work:
            lean=4.5-3*step
            torso=5*sin(tau*step)
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torso),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torso),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)-3*listen,y=8*listen,
                         z=(11 if turn else 3)*sin(p)-23*listen)}
        def settle(frames,cycles):
            # Continue the step through the stop. Ease the final return
            # over a garment-specific number of frames.
            if not work:return 0
            if step<1:return sin(tau*step)*.52+ease(step)
            f=min(1.,after/frames)
            return cos(tau*f*cycles)*(1-ease(f))
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                contact=.42 if run else .60
                span=76 if run else 57
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(41 if run else 28)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-reach
                end.x+=s*25*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=16*sin(pi*phase)**2
                sole=rot(z=foot_angle)
            if work:
                phase=ease(2*step-(0 if s==1 else 1))
                end.y-=stride*phase
                end.z+=18*sin(pi*phase)
            a,b,c=self.leg(d,delta,end,V((s*.09,-1,0)))
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(19 if run else 13)*cos(q) if gait else 2*sin(q)
            bend=(20 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=13 if self.k else 11
            roll=3*sin(q-.15)
            if work:
                swing=13*s*sin(pi*step)
                bend=6+4*sin(pi*step)
                if watch and s==-1:
                    swing-=18*listen
                    bend+=19*listen
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            wave=settle(32,1.3) if judge else sin(q-.44)
            flare=9 if run else 6 if gait else 4+5*sin(pi*step)*judge
            pose['panel'+d]=rot(x=-flare+1.5*wave)
            pose['hem'+d]=rot(x=1.6*wave)
            if not self.k:
                pose['cap'+d]=rot(x=.64*swing,y=-.73*s*spread)
            else:
                pose['tail'+d]=rot(x=flare+2.6*wave)
                pose['edge'+d]=rot(x=2.2*wave)
        if not self.k:
            pose['rear']=rot(x=(6 if gait else 2)+2*sin(p-.51))
            pose['train']=rot(x=3*cos(p-.86))
            pose['tails']=rot(x=-7 if gait else -3,y=2*sin(p-.48))
            pose['fringe']=rot(x=2*sin(p-.64),y=4*sin(p-.93))
            # The terminal oscillation starts on the last planted step.
            if watch:
                sway=14*sin(pi*step*.5) if step<1 else 14*cos(after*.45)*exp(-after*.116)
            else:sway=(9 if gait else 4)*sin(p-.38)
            pose['chain']=rot(x=-1.9,y=sway)
            pose['coin']=rot(y=-.71*sway,z=.24*sway)
            pose['tip']=rot(x=3*sin(p-.3),y=3*cos(p-.8))
        else:
            flutter=settle(17,.83) if judge else sin(p-.37)
            pose['silk']=rot(x=4.2*flutter,y=1.4*flutter,z=5*flutter)
            pose['pearls']=rot(x=1.9*flutter,y=.7*flutter)
            pose['bridge']=rot(x=2*sin(p-.27))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Night(plate)
        wearer.animate()
        wearer.save()
