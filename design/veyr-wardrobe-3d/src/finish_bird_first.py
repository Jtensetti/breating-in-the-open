"""Rig the first collection's four Birdfolk women. No static assets are saved by this pass."""
from pathlib import Path
import bpy
import sys
from math import *
from mathutils import Vector as V,Matrix
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bird_alarm import Bird as Adult
from finish_fox import Fox,rot,mix,ease,chain,SIDES
from bird_first import IDS,UNIT,HIP,KNEE,LOWER
from bird_first_cuts import SNOW,QUILT,POCKET,POPPY,APRON,ARCH,BUTTON,WRAP,MANTLE,SASH,CLASP,ROPE,PIN


class Bird(Adult):
    verbs=(None,'landing_flare','saddle_fan','pear_pocket','point_channel')

    def geometry(self,code):
        import form
        import surface
        import bird_first_cuts as cuts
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

    def accessories(self,joint):
        k=self.k
        if k==1:
            joint('rope','chest',ROPE,ROPE+V((0,0,-69)))
        for s,d in SIDES:
            joint('panel'+d,'hips',(s*65,2,536),(s*109,3,424))
            if k!=1:
                joint('hem'+d,'panel'+d,(s*109,3,424),(s*113,0,292))
            if k in (1,2,4):joint('flap'+d,'hips',(s*53,-51,533),(s*69,-94,412))
            if k==3:joint('button'+d,'hips',(s*155,-67,382),(s*158,-69,363))
        if k==3:
            joint('gather','hips',(0,-66,526),(0,-144,274))
            joint('lip','gather',(0,-144,274),(0,-149,343))
            for j in range(2):joint('tie'+str(j),'hips',(43+10*j,-68,534),(88+10*j,-142,391))
        if k==4:
            joint('sash','hips',(44,-62,524),(64,-144,401))
            joint('ends','sash',(64,-144,401),(73,-139,322))
            joint('compass','chest',PIN,PIN+V((0,-15,0)))
            joint('cape','compass',PIN,(-117,-55,627))
            joint('edge','cape',(-117,-55,627),(-151,-61,571))

    def weights(self,name,p):
        x,y,z=p
        k=self.k
        if name==LOWER and k==1 and KNEE[k]+51<=z<HIP[k]-44:
            # At the seat the shared gusset stays with the hips. Below the
            # junction the inside of each trouser leg follows its own thigh.
            d='.L' if x>=0 else '.R'
            shared=ease((z-HIP[k]+106)/62)*(1-ease(abs(x)/32))
            return mix('hips','thigh'+d,(1-shared)*ease((HIP[k]+21-z)/89))
        return super().weights(name,p)

    def costume(self,name,d,x,y,z,h):
        k=self.k
        if name==SNOW:return {'rope':1}
        if name=='Spotted throat':return chain(['chest','neck','head'],(z-710)/40)
        if name.endswith('wool gaiter'):return mix('tarsus'+d,'shin'+d,ease((z-65)/36))
        if name.endswith(('scout buttons','knee plate')):return {'shin'+d:1}
        if name.endswith(POCKET):return {'flap'+d:1}
        if name in ('Waist binding','Gilt rosette','Apron knot','Sea green cinch'):return {'hips':1}
        if name.endswith((QUILT,POPPY,WRAP,ARCH)):
            follow=ease((-h-8)/55)
            front=ease((13-y)/64)*follow if k!=3 else 0
            hem=ease((-h-108)/64) if k!=1 else 0
            parts={'hips':1-follow,'panel'+d:(follow-front)*(1-hem),'hem'+d:(follow-front)*hem,
                   'flap'+d:front}
            return {key:v for key,v in parts.items() if v>0}
        if name.startswith('Hip tie'):return {'tie'+name[-1]:1}
        if name.endswith(BUTTON):return {'button'+d:1}
        if name==APRON:
            # First fourteen rings have 21 columns. The returned lip shares the
            # fifteenth ring. Fade out at the sides so both buttons stay fixed.
            u=min(1.,asin(min(1.,abs(x)/175))/1.07)
            reach=ease((-h-17)/96)*(1-ease((u-.47)/.48))
            lip=ease((z-274-101*u**3)/48) if self.sleeve else 0
            return {j:v for j,v in {'hips':1-reach,'gather':reach*(1-lip),'lip':reach*lip}.items() if v>0}
        if name==SASH:return chain(['hips','sash','ends'],(-h-16)/114)
        if name==CLASP:return {'compass':1}
        if name==MANTLE:return chain(['compass','cape','edge'],(abs(x)-58)/55)
        return chain(['hips','spine','chest'],(h+14)/55)

    def motion(self,clip,t):
        delta,pose=super().motion(clip,t)
        k=self.k
        work=clip.startswith('action_')
        p=t*tau
        riding=work and k==2
        picking=work and k==3
        signal=work and k==4
        gait=clip.startswith(('walk','run'))
        arch=ease(t/.48)*(1-ease((t-.72)/.28)) if riding else 0
        fan=ease((t-.28)/.31)*(1-ease((t-.69)/.29)) if riding else 0
        reach=ease((t-.17)/.36)*(1-ease((t-.67)/.33)) if picking or signal else 0
        mouth=ease(t/.24)*(1-ease((t-.76)/.24)) if picking else 0
        if work and k==1:
            # Lift the slate primaries further than the interim rescue stroke.
            # The snow line remains on the yoke as the head checks the landing.
            flare=ease(t/.45)*(1-ease((t-.49)/.5))
            pose['head']=pose['head']@rot(x=9*flare,z=-9*sin(p))
            for s,d in SIDES:
                pose['upper_arm'+d]=pose['upper_arm'+d]@rot(y=-s*6*flare)
                pose['hand'+d]=pose['hand'+d]@rot(x=-8*flare)
                for j in range(5):
                    bone='fan'+str(j)+d
                    pose[bone]=pose[bone]@rot(y=-s*(j-2)*1.5*flare)
        if riding:
            delta.z-=142*arch
            delta.y+=35*arch
            pose['spine']=rot(x=9*arch)
            pose['head']=rot(x=-5*arch,z=-13*sin(p))
        if picking or signal:
            lean=(28 if picking else 18)*reach
            pose['spine']=rot(x=.5*lean)
            pose['chest']=rot(x=.5*lean,z=(-5 if signal else 3)*reach)
            pose['neck']=rot(x=-.34*lean,z=6*reach)
            pose['head']=rot(x=-.47*lean,z=13*reach if signal else -4*reach)
        for s,d in SIDES:
            q=p+(0 if s==1 else pi)
            if riding:
                end=self.points['tarsus'+d]+V((s*36*arch,-58*arch,0))
                a,c,f=Fox.leg(self.step_chain,d,delta,end,V((s*.37,-1,0)))
                pose['thigh'+d],pose['shin'+d],pose['tarsus'+d]=a,c,f
            if picking or (signal and s>0):
                # Fan the outer vanes after opening the shoulder.
                spread=((56 if picking else 64)-13*ease((t-.72)/.28))*reach
                pose['shoulder'+d]=rot(y=-s*(5+.30*spread))
                pose['upper_arm'+d]=rot(x=6-17*reach,y=-s*(8+.70*spread))
                pose['forearm'+d]=rot(x=-10*reach,y=s*1.5)
                pose['hand'+d]=rot(x=-10*reach,y=s*2.7)
                for j in range(5):
                    pose['fan'+str(j)+d]=rot(x=(j-2)*(1+7*reach)+1.2*sin(q-.3*j),
                                               y=-s*((j-2)*3*reach-.5))
            if k==4 and s<0:
                pose['shoulder'+d]=rot(y=4+1.6*sin(q))
                pose['upper_arm'+d]=rot(x=4*sin(q),y=8+3*sin(q-.6))
            lead=min(0,degrees(pose['thigh'+d].to_euler().x))
            if k!=3:
                pose['flap'+d]=rot(x=lead-3+1.1*sin(q-.42),y=-s*(4+gait*3+9*arch))
            pose['panel'+d]=rot(x=1.6*sin(q-.48)-10*arch,y=-s*(5+4*gait+19*arch))
            if k!=1:pose['hem'+d]=rot(x=-2+1.2*sin(q-.8),y=-s*(2+5*arch))
        if riding or picking or signal:
            for j in (-1,0,1):
                pose['tail'+str(j)]=rot(x=9+2*sin(p-.5)+32*arch+11*reach,
                                         y=-j*(3+21*fan+5*reach+sin(p-.54)))
        lead=min(0,min(degrees(pose['thigh'+d].to_euler().x) for _,d in SIDES))
        if k==3:
            pose['gather']=rot(x=.59*lead-3+sin(p-.6))
            pose['lip']=rot(x=51*mouth+1.4*sin(p-.74))
            for j in range(2):
                pose['tie'+str(j)]=rot(x=.68*lead-3+1.6*sin(p-.5*j),y=-4+2*sin(2*p-.4*j))
        if k==4:
            pose['sash']=rot(x=.81*lead-2+2*sin(p-.6),y=-2+1.8*sin(2*p-.45))
            pose['ends']=rot(x=-2+2*sin(p-.9),y=-2+1.8*sin(2*p-.7))
            pose['cape']=rot(x=1.3*sin(p-.45),y=7+4*sin(p-.8))
            pose['edge']=rot(x=2*sin(p-.8),y=9+4*sin(p-1.1))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Bird(plate)
        rig.animate()
        rig.save()
