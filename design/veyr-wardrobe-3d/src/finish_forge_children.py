"""Assemble the four young Hornfolk rigs from private copies of their original patterns."""
from pathlib import Path
from math import sin, cos, pi, tau
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_elf import Child
from finish_fox import Fox, SIDES, ease, rot, chain, mix
import form, build, surface, crag_child

FIT={'513':(65,162,140,'release'),'523':(55,172,140,'paddock'),
     '533':(57,153,128,'loaf'),'543':(50,153,128,'wave')}
DISCS=('First','Second','Third','Fourth')
FASTENERS=[(-20,-65,668),(-18,-71,604),(-18,-72,538),(-18,-88,472)]


def cut(plate):
    # Intercept the in-memory pass before UV packing. Keep the masters, the
    # joined limb rings, hand topology and toggle threads unchanged.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pack=surface.prepare
    stripe=crag_child.stripe
    ball=crag_child.ball
    finish=form.finish
    def curls(*args):
        if form._current!='Curled crown':
            return stripe(*args)
    def bead(p,r,c,n=16,m=10,rot=None):
        if form._current=='Curled crown':
            n,m=6,4
        return ball(p,r,c,n,m,rot)
    def trim(parts):
        for part in parts:
            n=part.name
            if n.startswith(('Joined','Toggle','Round','Neck')) or n.endswith('fingers'):
                continue
            ratio={'513':.49,'523':.315,'533':.26,'543':.255}[plate]
            if n.startswith('Cheeks'):ratio=.91
            if n=='Smile and eyes':ratio=.68
            if n=='Curled crown':ratio=.78
            if n.endswith('horn'):ratio=.385
            if n.endswith('ear'):ratio=.21
            if n in ('Copper ticking','First winter return','Open bread pouch'):ratio=.455
            if n=='Lift cape':ratio=.38
            if n.endswith('knee patch'):ratio=1
            if n in ('Twisted sash','Knotted jacket'):ratio=.15
            if n.endswith('crossed laces'):ratio=.15
            bpy.context.view_layer.objects.active=part
            mod=part.modifiers.new('Sampling','DECIMATE')
            mod.ratio=ratio
            bpy.ops.object.modifier_apply(modifier=mod.name)
        return pack(parts)
    def loaf(group):
        if plate=='533':
            k=1.23/910
            form.section('Round loaf')
            ball((0,-130*k,447*k),25*k,'bd6422',14,8)
            for x in (-9,0,9):
                pts=[V((x,y-130,447+(25**2-x*x-y*y)**.5))*k for y in range(-15,16,5)]
                stripe(pts,1.3*k,'f7bb60',4)
        return finish(group)
    try:
        crag_child.stripe=curls
        crag_child.ball=bead
        surface.prepare=trim
        form.finish=loaf
        return build.model(plate)[:2]
    finally:
        surface.prepare=pack
        crag_child.stripe=stripe
        crag_child.ball=ball
        form.finish=finish


class Guardian(Child):
    def __init__(self,plate):
        self.plate=plate
        self.stance,self.reach,elbow_x,self.verb=FIT[plate]
        self.unit=(1.235 if plate=='543' else 1.23)/910
        self.root,self.parts=cut(plate)
        self.offsets=[]
        self.arm_rows={}
        if plate!='513':
            body=bpy.data.objects['Joined shoulders sleeves wrists and palms']
            assert len(body.data.vertices)==294+2*384
            for i,v in enumerate(body.data.vertices):
                if i>=294:
                    p=body.matrix_world@v.co/self.unit
                    self.arm_rows[tuple(p)]=((i-294)%384)//16
        arm=bpy.data.armatures.new('Orrek')
        self.rig=bpy.data.objects.new('Orrek',arm)
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,start,end):
            b=arm.edit_bones.new(name)
            b.head,b.tail=V(start)*self.unit,V(end)*self.unit
            if parent:
                b.parent=arm.edit_bones[parent]
            self.points[name]=V(start)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,0,455),(0,0,535))
        bone('spine','hips',(0,0,535),(0,-2,616))
        bone('chest','spine',(0,-2,616),(0,0,710))
        bone('neck','chest',(0,0,710),(0,-2,768))
        bone('head','neck',(0,-2,768),(0,0,868))
        bone('Seat','hips',(0,38,406),(0,38,425))
        for s,d in SIDES:
            shoulder=(s*89,0,671)
            elbow=(s*elbow_x,0,562)
            wrist=(s*self.reach,-19,424)
            bone('shoulder'+d,'chest',(s*29,0,689),shoulder)
            bone('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            bone('forearm'+d,'upper_arm'+d,elbow,wrist)
            bone('hand'+d,'forearm'+d,wrist,(s*self.reach,-24,365))
            bone('Grip'+d[1:],'hand'+d,(s*(self.reach-9),-30,387),(s*(self.reach-9),-54,387))
            knee=(s*57,-3,255)
            ankle=(s*self.stance,0,61)
            toe=(s*(self.stance+8),-61,18)
            bone('thigh'+d,'hips',(s*48,1,451),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,toe)
            bone('toe'+d,'foot'+d,toe,(s*(self.stance+12),-102,14))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            if plate=='513':
                bone('flap'+d,'chest',(s*98,0,667),(s*98,0,449))
            if plate=='533':
                bone('bell'+d,'upper_arm'+d,elbow,wrist)
                bone('plait'+d,'head',(s*60,17,764),(s*57,-63,690))
                bone('tie'+d,'plait'+d,(s*57,-63,690),(s*52,-83,614))
            if plate=='543':
                bone('wing'+d,'chest',shoulder,elbow)
            if plate in ('523','543'):
                bone('vent'+d,'hips',(s*55,54,520),(s*83,99,335))
        if plate=='513':
            bone('hood','chest',(0,70,710),(0,88,605))
            bone('webbing','hips',(0,0,390),(0,0,310))
            for i,z in enumerate([422,479,537,593,648],1):
                y=[-96,-86,-79,-75,-72][i-1]
                bone('loop'+str(i),'flap.R',(-35,y,z),(-4,y-15,z))
        if plate=='523':
            for key,loc in zip(DISCS,FASTENERS):
                bone(key,'chest' if key=='First' else 'spine' if key=='Second' else 'hips',loc,V(loc)+V((0,-25,0)))
        if plate in ('523','533','543'):
            bone('front','hips',(0,-68,533),(0,-110,322))
        if plate=='533':
            bone('loaf','front',(0,-130,447),(0,-130,472))
            bone('bow','hips',(0,81,530),(0,82,350))
        if plate=='543':
            bone('sash','front',(52,-86,530),(80,-104,315))
            bone('cape','chest',(0,84,695),(0,122,479))
            bone('cape_tip','cape',(-184,82,541),(-223,0,308))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in arm.bones}
        if plate=='533':
            self.tips={}
            for side,d in [('Left','.L'),('Right','.R')]:
                ob=bpy.data.objects[side+' fingers']
                self.tips[d]=[ob.matrix_world@v.co/self.unit for v in ob.data.vertices]
        self.fit()
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit(self):
        for ob in self.parts:
            m=ob.matrix_world.copy()
            for v in ob.data.vertices:
                p=m@v.co/self.unit
                if ob.name.endswith('plait'):
                    p.y-=18*ease((765-p.z)/52)
                elif ob.name.endswith('knee patch'):
                    p.y-=3*ease((-p.y-7)/40)
                elif ob.name=='Saddle webbing':
                    p.z-=16*ease((p.z-300)/106)
                    p.y*=1-.28*ease((-p.y-10)/40)
                elif ob.name.endswith('short bell sleeve'):
                    pad=ease((651-p.z)/92)
                    center=(129+(552-p.z)*.233)*(-1 if p.x<0 else 1)
                    p.x+=(p.x-center)*.055*pad
                    p.y+=p.y*.067*pad
                    p.z+=24*pad
                elif ob.name.endswith('gathered undersleeve'):
                    k=ease((p.z-469)/65)
                    center=(129+(552-p.z)*.233)*(-1 if p.x<0 else 1)
                    p.x-=(p.x-center)*.37*k
                    p.y*=1-.37*k
                elif ob.name=='Standing cross collar':
                    p.z-=17*ease((p.y+5)/42)*ease((p.z-700)/31)
                elif ob.name in ('Lift cape','Leaf binding'):
                    p.x*=1+.153*ease((716-p.z)/86)
                    p.y*=1+.214*ease((716-p.z)/91)
                else:
                    continue
                v.co=m.inverted()@(p*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name.startswith(('Cheeks','Smile','Curled')) or name.endswith(('horn','ear')):
            return {'head':1}
        if name.endswith(('lace boot','crossed laces','knit ribs and leather keeper','boot welt')):
            return super().weights('boot and bindings',p)
        if name.endswith('knee patch'):
            return super().weights('Joined seat and gathered legs',p)
        if name=='Saddle webbing':
            return mix('hips','webbing',ease((393-z)/63))
        if name.endswith('mitten'):
            return mix('hand'+d,'forearm'+d,ease((z-403)/43))
        if name.endswith('short bell sleeve'):
            if z>=632:return mix('upper_arm'+d,'chest',ease((z-632)/63))
            return mix('upper_arm'+d,'bell'+d,ease((628-z)/64))
        if name.endswith((' sleeve','undersleeve')):
            if z>=625:
                return mix('upper_arm'+d,'chest',ease((z-635)/60))
            return mix('upper_arm'+d,'forearm'+d,ease((594-z)/64))
        if name.endswith(('split forepart',' pocket')):
            return mix('chest','flap'+d,ease(-y/55))
        if name.startswith('Toggle loop'):
            return {'loop'+name[-1]:1}
        if name.startswith('Toggle peg'):
            return {'flap.L':1}
        if name=='Folded hood':
            return mix('chest','hood',ease((709-z)/70))
        if name=='Coat back':
            return {'chest':1}
        if name.endswith(('vent panel','embroidered pony','jacket skirt')):
            lift=ease((555-z)/75)
            rear=ease((y+43)/94)
            return {'hips':1-lift,'front':lift*(1-rear),'vent'+d:lift*rear}
        if name.endswith('felt disc'):
            key=name.split()[0]
            loc=FASTENERS[DISCS.index(key)]
            parent='chest' if key=='First' else 'spine' if key=='Second' else 'hips'
            return mix(parent,key,min(1,(loc[1]+11-y)/30))
        if name in ('Copper ticking','First winter return','Open bread pouch'):
            return mix('hips','front',ease((538-z)/47))
        if name=='Round loaf':
            return {'loaf':1}
        if name=='Double bow and tails':
            return mix('hips','bow',ease((538-z)/46))
        if name.endswith('plait'):
            return chain(['head','plait'+d,'tie'+d],(780-z)/82)
        if name=='Fringed tails':
            return mix('hips','sash',ease((556-z)/53))
        if name in ('Lift cape','Leaf binding'):
            flare=ease((710-z)/166)
            tip=ease((-x+18)/198)*ease((581-z)/181)
            sleeve=ease((96-y)/118)*ease((698-z)/102)
            return {'chest':(1-flare)*(1-sleeve),'cape':flare*(1-tip)*(1-sleeve),
                    'cape_tip':flare*tip*(1-sleeve),'wing'+d:sleeve}
        return super().weights(name,p)

    def animate(self):
        Fox.animate(self)
        if not self.offsets:return
        action=bpy.data.actions['action_'+self.plate+'_'+self.verb]
        self.rig.animation_data.action=action
        for t,name,offset in self.offsets:
            joint=self.rig.pose.bones[name]
            joint.location=self.rest[name].inverted()@(V(offset)*self.unit)
            joint.keyframe_insert('location',frame=round(t*64),group=name)
        self.rig.animation_data.action=None
        for joint in self.rig.pose.bones:joint.matrix_basis.identity()
        bpy.context.view_layer.update()

    def carry(self,pose,s,d,t):
        """Bring both hands to opposite sides of the bun above the opening."""
        reach=ease(min(t,1-t)/.255)
        root=self.points['spine']
        neck=self.points['chest']
        frame=pose['spine']@pose['chest']
        a,b,c=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
        shoulder=root+pose['spine']@(neck-root)+frame@(a-neck)
        palm=rot(x=-2,y=s*34)
        tips=[palm@(v-c) for v in self.tips[d]]
        edge=min(tips,key=lambda v:v.x*s)
        centre=V((0,-68,533))+pose['front']@V((0,-62,32))
        wrist=centre+V((s*26.7,0,0))-edge
        offset=wrist-shoulder
        axis=offset.normalized()
        l,m=(b-a).length,(c-b).length
        distance=min(offset.length,l+m-.01)
        along=(l*l+distance*distance-m*m)/(2*distance)
        pole=V((s*.69,.28,-1))
        elbow=axis*along+(pole-axis*pole.dot(axis)).normalized()*max(0,l*l-along*along)**.5
        upper=(b-a).rotation_difference(elbow)
        fore=(c-b).rotation_difference(axis*distance-elbow)
        for key,q in [('upper_arm',frame.inverted()@upper),('forearm',upper.inverted()@fore),
                      ('hand',fore.inverted()@palm)]:
            pose[key+d]=pose[key+d].slerp(q,reach)

    def motion(self,clip,t):
        phase=t*tau
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        action=clip.startswith('action_')
        p=sin(pi*t)**2 if action else 0
        swing=ease((min(t,1-t)-.24)/.2) if action and self.plate=='513' else 0
        press=ease(min(t,1-t)/.475) if action and self.plate=='523' else 0
        loaf=p if self.plate=='533' else 0
        wave=p if self.plate=='543' else 0
        force=0
        if action:
            force=ease((t-.285)/.18)*(1-ease((t-.50)/.25))-.095*ease((t-.75)/.08)*(1-ease((t-.83)/.17))
        step=sin(phase)*(1-press)
        yaw=90*ease(t) if turn else 0
        lean=(7 if run else 3) if gait else 22*press+6*loaf+4*wave
        delta=V((4*step,-2-7*press,-7+1.6*step))
        if gait:
            delta.z=(-24 if run else -15)-6*cos(2*phase)
        elif turn:
            delta.z-=12*sin(pi*t)**2
        else:
            delta.z-=7*press+4*wave
        head_yaw=14*swing+19*wave+(8 if turn else 2)*step
        pose={'hips':rot(z=yaw),'spine':rot(x=lean*.55+step,z=1.5*step),
              'chest':rot(x=lean*.45+.75*step,z=step),
              'neck':rot(x=-.35*lean+cos(phase)+8*wave+4*loaf,z=.32*head_yaw),
              'head':rot(x=-.32*lean+1.4*step+18*wave+6*loaf,z=.68*head_yaw)}
        for s,d in SIDES:
            u=(t+(0 if s==1 else .5))%1
            q=tau*u
            end=self.points['foot'+d].copy()
            if gait:
                span=100 if run else 71
                support=.37 if run else .55
                if u<support:
                    end.y+=span*(2*u/support-1)
                else:
                    flight=(u-support)/(1-support)
                    end.y+=span*cos(pi*flight)
                    end.z+=(72 if run else 35)*sin(pi*flight)**2
            if turn:
                a=max(0,min(1,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(a)-yaw)@end
                end.z+=36*sin(pi*a)**2
                if self.plate=='543':end.x+=s*14*sin(pi*t)**2
            thigh,shin,foot=self.leg(d,delta,end,V((s*.115,-1,0)))
            if turn: foot=foot@rot(z=90*ease(a)-yaw)
            pose.update({'thigh'+d:thigh,'shin'+d:shin,'foot'+d:foot})
            stride=(18 if run else 12)*cos(q) if gait else 2*sin(q)
            spread=1 if self.plate=='543' else 8
            pose['upper_arm'+d]=rot(stride+15*swing-7*press-16*loaf,-s*(spread+24*swing+11*press+5*loaf))
            pose['forearm'+d]=rot(-((24 if run else 8)+3*sin(q))-9*swing-36*press-21*loaf)
            pose['hand'+d]=rot(3*sin(q-.5),s*3*sin(q))
            if self.plate=='543':
                # The leading edge follows the sleeve while the free corner lifts.
                pose['wing'+d]=rot(stride-((17 if run else 8) if gait else 4)+1.4*sin(q-.46),-s*(1.6+force*(17 if s<0 else 8)))
            if self.plate in ('523','543'):
                pose['vent'+d]=rot(7+(8 if gait else 0)+1.4*sin(q-.9),-s*2)
            if self.plate=='533':
                pose['plait'+d]=rot(-2+1.5*sin(q-.41)-3*loaf,s*1.7*sin(q-.37))
                pose['tie'+d]=rot(-2*sin(q-.73)-3*loaf,s*1.9*sin(q-.65))
            if self.plate=='513':
                pose['flap'+d]=rot(-((18 if run else 13) if gait else 1)+1.6*sin(phase-.4),
                                   0,s*78*swing)
        if self.plate=='513':
            pose['webbing']=rot(3*sin(phase-.68),1.6*sin(phase-.8))
            pose['hood']=rot(2*sin(phase-.64)+7*swing)
            for i in range(1,6):
                lift=ease((min(t,1-t)-.03*i)/.085) if action else 0
                pose['loop'+str(i)]=rot(0,27*lift,-59*lift)
        else:
            pose['front']=rot(-((27 if run else 20) if gait else 19 if turn else 0)+1.2*sin(phase-.6))
        if self.plate=='523' and action:
            for i,key in enumerate(DISCS):
                start=.30-.045*i
                self.offsets.append((t,key,(0,(7 if i==1 else 3)*ease((min(t,1-t)-start)/.17),0)))
        if self.plate=='533':
            pose['bow']=rot((12 if gait else 3)+1.9*sin(phase-.65))
            if action:
                high=ease(min(t,1-t)/.245)
                for s,d in SIDES:self.carry(pose,s,d,t)
                self.offsets.append((t,'loaf',(0,0,high*110)))
                self.offsets.append((t,'front',(0,0,high*8)))
            for _,d in SIDES:
                pose['bell'+d]=Q().slerp(pose['forearm'+d],.47)
        if self.plate=='543':
            pose['sash']=rot(-2.8+1.7*sin(phase-.72),2.1*sin(phase-1.05)+2*wave)
            pose['cape']=rot((10 if gait else 2)+1.8*sin(phase-.57)+9*force)
            pose['cape_tip']=rot(3*sin(phase-1.03)+26*force,16*force)
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Guardian(plate)
        rig.animate()
        rig.save()
