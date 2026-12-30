"""Motion rigs for the four Hornfolk women's patterns, in Blender.

Build copies only. A flexible two-leaf spring, a three-section plume, twelve
removable cloths and damped fur are driven by separate baked channels.
"""
from pathlib import Path
from math import sin, cos, exp, pi, tau, radians, sqrt
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain

# Pattern unit, ankle offset, shoulder, elbow, wrist, catalogue action.
CUT={
    'V125':(1.764/900,66,89,118,146,'launch'),
    'V225':(1.74/900,61,87,114,142,'gallop'),
    'V325':(1.688/900,51,88,120,157,'taste'),
    'V425':(1.69/900,48,85,126,150,'greet')
}
CLOTHS=['Spoon cloth %02d'%(i+1) for i in range(12)]
PHI=[(i+.5)*tau/12 for i in range(12)]


def pulse(t,start,stop,end,finish):
    return ease((t-start)/(stop-start))-ease((t-end)/(finish-end))


class Horn(Bear):
    """Use the shared rigid hardware rule, clip sampler and GLB exporter."""
    def __init__(self,plate,root=None):
        self.plate=plate
        self.unit,self.stance,shoulder,elbow,wrist,self.verb=CUT[plate]
        self.shoulder,self.elbow,self.wrist,self.waist=695,589,467,522
        if root is None:
            bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
            root=bpy.data.objects[plate]
        self.root=root
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Hornfolk')
        self.rig=bpy.data.objects.new('Hornfolk',arm)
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
        bone('hips','root',(0,0,461),(0,0,522))
        bone('spine','hips',(0,0,522),(0,0,610))
        bone('chest','spine',(0,0,610),(0,0,710))
        bone('neck','chest',(0,0,710),(0,-2,770))
        bone('head','neck',(0,-2,770),(0,0,856))
        bone('Seat','hips',(0,18,408),(0,18,438))
        for s,d in SIDES:
            a=V((s*shoulder,2,695))
            b=V((s*elbow,2,589))
            c=V((s*wrist,-22,467))
            bone('shoulder'+d,'chest',(s*29,0,704),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-7),-5,272)
            ankle=(s*self.stance,0,54)
            bone('thigh'+d,'hips',(s*41,2,458),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-56,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-56,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*47,-4,808),(s*63,-5,837))
            if plate=='V125':
                bone('panel'+d,'hips',(s*60,-27,494),(s*102,-53,310))
                bone('flap'+d,'hips',(s*61,28,494),(s*92,70,315))
            if plate=='V325':
                bone('bow'+d,'hips',(s*12,60,555),(s*35,105,373))
                bone('curl'+d,'head',(s*42,-15,833),(s*43,-13,763))
            if plate=='V425':
                bone('fur'+d,'forearm'+d,(s*137,0,547),(s*180,-8,391))
                bone('tip'+d,'fur'+d,(s*171,-8,434),(s*195,-15,346))
        if plate=='V125':
            bone('spring_bow','shin.L',(64,17,158),(64,22,132))
            bone('spring_base','shin.L',(66,1,71),(66,-16,67))
            bone('veil','forearm.L',(124,0,565),(139,-4,509))
        if plate=='V225':
            bone('plume','head',(21,6,939),(57,49,981))
            bone('plume_mid','plume',(57,49,981),(92,91,992))
            bone('plume_tip','plume_mid',(92,91,992),(122,127,977))
        if plate=='V325':
            bone('row','hips',(0,0,558),(0,0,490))
            for i,angle in enumerate(PHI):
                bone(CLOTHS[i],'row',(70*sin(angle),-60*cos(angle),558),
                     (130*sin(angle),-100*cos(angle),352))
        if plate=='V425':
            bone('skirt_front','hips',(0,-61,486),(0,-90,105))
            bone('skirt_back','hips',(0,61,486),(0,90,105))
            bone('train','skirt_back',(0,92,400),(0,122,102))
        self.accessories(bone)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.fit()
        self.bind()
        # The metal blade is a designed flexure. Its mounting plates, bolts
        # and socket still use the ordinary rigid hardware island binding.
        if plate=='V125':
            spring=bpy.data.objects['Left spring leaves']
            spring.vertex_groups.clear()
            names=['shin.L','spring_bow','spring_base']
            groups={n:spring.vertex_groups.new(name=n) for n in names}
            for v in spring.data.vertices:
                z=(spring.matrix_world@v.co).z/self.unit
                for n,w in chain(names,(235-z)/82).items():
                    groups[n].add([v.index],w,'REPLACE')
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def accessories(self,bone):
        pass

    def fit(self):
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                s=1 if x>=0 else -1
                if self.plate=='V125' and name=='Left inner arm':
                    # Keep the seam caps inside the translucent outer shell.
                    f=ease((z-665)/40)
                    if z<475:z+=5
                    if z>710:z-=3
                    x+=((146-.24*(z-464))-x)*.11
                    y+=(-22+24*ease((z-464)/107)-y)*(.08+.17*f)
                elif self.plate=='V125' and 'leg' in name:
                    f=ease((z-326)/86)
                    y*=1-.09*f
                elif self.plate=='V125' and 'racing panel' in name:
                    f=ease((525-z)/140)
                    x*=1+.09*f
                    y*=1+.16*f+.08*ease((512-z)/69)
                elif self.plate=='V225' and 'leg' in name:
                    f=ease((240-z)/48)
                    x+=(s*60-x)*.2*f
                    y*=1-.15*f
                elif self.plate=='V325' and ('leg' in name or 'culotte vine' in name):
                    f=ease((441-z)/65)*ease((z-87)/65)
                    x+=(s*57-x)*.19*f
                    y*=1-.26*f
                elif self.plate=='V425' and 'ermine' in name:
                    # Cut the inside of the fur away above the gloved thumb.
                    t=min(1.,max(0.,(639-z)/218))
                    front=max(ease((32-y)/73),ease((189-abs(x))/55))
                    z+=118*t*front*ease((220-abs(x))/48)
                    y-=11*t*front
                elif self.plate=='V425' and 'leg' in name:
                    f=ease((z-338)/80)
                    x*=1-.11*f
                    y*=1-.29*ease((z-168)/98)
                elif self.plate=='V425' and name in ('Winter column','Diagonal back drape','Pearl closures'):
                    f=ease((524-z)/250)
                    x*=1+.04*f
                    y*=1+.09*f
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

        if self.plate=='V225':
            # Project isolated flower heads onto the intended fabric. Retain the
            # raised surface of the raised cord and the side seams.
            for side in ('Left','Right'):
                self.attach(side+' mounted scrolls',side+' sleeve')
            self.attach('Short jacket','Fitted torso')
        if self.plate=='V325':
            for side in ('Left','Right'):
                self.attach(side+' culotte vine',side+' leg')

    @staticmethod
    def attach(name,target):
        from mathutils.bvhtree import BVHTree
        obj=bpy.data.objects[name]
        tr=obj.matrix_world.copy()
        inv=tr.inverted()
        fabric=bpy.data.objects[target]
        points=[fabric.matrix_world@v.co for v in fabric.data.vertices]
        tree=BVHTree.FromPolygons(points,[tuple(f.vertices) for f in fabric.data.polygons])
        for v in obj.data.vertices:
            p=tr@v.co
            base,normal,_,gap=tree.find_nearest(p)
            if gap>.003:
                v.co=inv@(base+(p-base).normalized()*(.003+.10*gap))

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if 'tapered ear' in name: return {'ear'+d:1.}
        if name=='Nape':return chain(['chest','neck','head'],(z-702)/36)
        if 'temple curl' in name:
            return mix('head','curl'+d,ease((824-z)/40))
        if any(a in name for a in ('horn','Cheeks','Brows','hair','temple wave','curl','Coiled knot','brim')):
            return {'head':1.}
        if name=='Blue race plume':
            return chain(['plume','plume_mid','plume_tip'],(y-20)/44)
        if name in ('Raised collar','Tall black collar'): return {'chest':1.}
        if 'hand' in name:return super().weights('paw',p)
        if 'ermine' in name:
            if z>=569:return super().weights('sleeve',p)
            return chain(['forearm'+d,'fur'+d,'tip'+d],(557-z)/99)
        if name=='Left sleeve' and self.plate=='V125' and 482<z<558:
            return mix('forearm.L','veil',ease((z-482)/30)*ease((558-z)/30))
        if 'mounted scrolls' in name or 'inner arm' in name or 'lace cuff' in name:
            return super().weights('sleeve',p)
        if 'shoe' in name or 'running laces' in name or 'boot buckle' in name:
            if z<39:return mix('foot'+d,'toe'+d,ease((-y-52)/30))
            return mix('foot'+d,'shin'+d,ease((z-39)/42))
        if name in ('Left carbon socket','Left spring leaves'):return {'shin.L':1.}
        if name=='Left ankle joint':return {'foot.L':1.}
        if any(a in name for a in ('leg','saddle seam','culotte vine')):
            if z>=376:return mix('hips','thigh'+d,ease((484-z)/87))
            if z<82:return mix('foot'+d,'shin'+d,ease((z-39)/42))
            return mix('shin'+d,'thigh'+d,ease((z-241)/65))
        if 'racing panel' in name and z<502:
            f=ease((502-z)/115)
            front=ease((26-y)/52)
            return {k:v for k,v in {'hips':1-f,'panel'+d:f*front,'flap'+d:f*(1-front)}.items() if v>0}
        if name in CLOTHS:return {name:1.}
        if name=='Wash tie':return {'hips':1.}
        if 'tie loop' in name:return mix('hips','bow'+d,ease((558-z)/58))
        if name in ('Winter column','Diagonal back drape','Pearl closures') and z<522:
            f=ease((519-z)/110)
            front=ease((62-y)/124)
            trail=ease((398-z)/177) if name=='Diagonal back drape' else 0
            return {k:v for k,v in {'hips':1-f,'skirt_front':f*front,'skirt_back':f*(1-front)*(1-trail),
                                    'train':f*(1-front)*trail}.items() if v>0}
        return super().weights(name,p)

    def leg_compressed(self,d,delta,ankle,pole,shorten):
        if shorten<=0: return self.leg(d,delta,ankle,pole)
        # Keep the foot target planted while the socket moves toward the axle.
        a,b,c=[self.points[k+d] for k in ('thigh','shin','foot')]
        target=ankle-a-delta
        l,h=(b-a).length,(c-b).length-shorten
        r=min(target.length,l+h-.01)
        line=target.normalized()
        along=(r*r+l*l-h*h)/(2*r)
        bend=(pole-line*pole.dot(line)).normalized()
        knee=line*along+bend*sqrt(max(0,l*l-along*along))
        thigh=(b-a).rotation_difference(knee)
        shin=(c-b).rotation_difference(line*r-knee)
        return thigh,thigh.inverted()@shin,shin.inverted()

    def spoon(self,pose,amount):
        # Point the hand socket at an embroidered flower on the raised cloth.
        angle=PHI[0]
        length=321-121*angle/pi
        t=.70
        point=V(((70+71*sin(t*pi/2)**.78)*sin(angle),
                -(60+51*sin(t*pi/2)**.72)*cos(angle),558-length*t+6*cos(6*t+angle)))
        hinge=self.points[CLOTHS[0]]
        target=hinge+pose[CLOTHS[0]]@(point-hinge)
        parent=Q()
        pivot=V((0,0,0))
        shift=V((0,0,0))
        for joint in ('spine','chest','shoulder.R','upper_arm.R','forearm.R','hand.R'):
            pt=self.points[joint]
            shift+=parent@(pt-pivot)
            pivot=pt
            parent=parent@pose[joint]
        grip=shift+parent@(self.points['GripR']-pivot)
        direction=parent.inverted()@(target-grip)
        pose['GripR']=Q().slerp(V((0,-1,0)).rotation_difference(direction),amount)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        launch=work and self.plate=='V125'
        race=work and self.plate=='V225'
        taste=work and self.plate=='V325'
        greet=work and self.plate=='V425'
        walk=clip=='walk-loop'
        run=clip=='run-loop'
        turn=clip=='turn'
        gait=run or walk or launch
        step=max(0,(t-.18)/.82)*2 if launch else t
        p=step*tau
        if taste or greet:p,step=0,0
        pace=ease((t-.05)/.21) if launch else float(gait)
        crouch=pulse(t,.0,.13,.18,.38) if launch else 0
        seat=pulse(t,.0,.33,.79,.99) if race else 0
        speed=pulse(t,.15,.78,.81,1) if race else 0
        lift=pulse(t,.055,.36,.53,.70) if taste else 0
        release=ease((t-.73)/.245) if taste else 0
        wave=pulse(t,.055,.36,.745,.94) if greet else 0
        def settle(age):
            if age<0:return 0
            return exp(-8*age)*sin(31*age)
        lag=settle(t-.36)-.75*settle(t-.94) if greet else 0
        reach=90*ease(t) if turn else 0
        narrow=self.plate in ('V325','V425')
        lean=(12 if run else 5 if walk else 1.5)+24*crouch+17*pace*launch+20*seat
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=(9 if narrow else 14)*cos(p)*pace
            delta.z-=((18 if run or launch else 10)+(5 if run or launch else 4)*cos(2*p))*pace
        if turn:
            delta.x=12*sin(p)
            delta.z-=16*sin(pi*t)**2
        delta.z-=53*crouch+103*seat
        delta.y+=43*crouch+65*seat
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),z=(3 if run else 1.7)*sin(p)),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=(5 if run else 2)*sin(p)),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+13*lift-4*wave,z=(10 if turn else 3)*sin(p)-8*wave)}
        shift={}
        legs={}
        for s,d in SIDES:
            u=(step+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            contact=.425 if run or launch else .59
            compression=0
            toe=0
            if gait:
                span=((123 if run or launch else 82) if not narrow else (82 if run else 52))*pace
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(37 if narrow else 75 if run or launch else 39)*sin(pi*flight)**2*pace
                if self.plate=='V125':
                    if s>0:
                        compression=(.4 if walk else 1)*pace*pulse(u,.0,.165,.22,.415)+.82*crouch
                    else:
                        toe=(24 if run or launch else 12)*pulse(u,.18,.41,.475,.65)*pace
                if toe:
                    off=V((-s*7,89,54))
                    end+=rot(x=toe)@off-off
            if turn:
                phase=min(1.,max(0.,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(phase)-reach)@end
                end.z+=29*sin(pi*phase)**2
            end.x+=s*72*seat
            end.y+=13*seat
            end.z+=39*seat
            shorten=13*compression
            a,b,c=self.leg_compressed(d,delta,end,V((s*(.07+.65*seat),-1,0)),shorten)
            if turn:c=c@rot(z=90*ease(phase)-reach)
            c=c@rot(x=toe)
            legs[d]=a.to_euler().x*180/pi
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            if self.plate=='V125' and s>0:
                offset=(self.points['shin.L']-self.points['foot.L']).normalized()*shorten
                shift['foot.L']=offset
                shift['spring_base']=offset
                shift['spring_bow']=offset*.48+V((0,19*compression,0))
            swing=(24 if run or launch else 13)*cos(q)*pace if gait else 2*sin(q)
            bend=(24 if run or launch else 7)+(5 if gait else 1.2)*sin(q)
            spread=14 if self.plate=='V325' and gait else 8
            roll=3*sin(q-.15)
            shoulder=0
            if self.plate=='V125':
                swing+=s*24*cos(q)*crouch
                bend+=21*pace*launch+19*crouch
                spread=14
            if race:
                swing-=56*seat
                bend+=19*seat
                spread-=11*seat
                shoulder=12*seat
            if taste:
                swing-=lift*(38 if s<0 else 32.3)
                bend+=lift*(25 if s<0 else 16)
                spread-=lift*(15 if s<0 else 14)
                shoulder=(12 if s<0 else 15.75)*lift
            if self.plate=='V425':
                spread=9
                swing*=.52
                if s<0:
                    swing-=41*wave
                    bend+=63*wave
                    spread+=9*wave
                    roll+=24*wave
                f=lag if s<0 else 0
                pose['fur'+d]=rot(x=4*sin(q-.6)+14*f+(.16*bend),y=-s*1.1)
                pose['tip'+d]=rot(x=6*sin(q-.95)+21*f+(.12*bend),y=2*cos(q-.32)-6*f)
            pose['shoulder'+d]=rot(z=-s*shoulder)
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-(21*wave if s<0 else 0),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            pose['ear'+d]=rot(1.2*sin(q-.6),s*1.6*sin(p-.4),0)
        if self.plate=='V125':
            for s,d in SIDES:
                pose['panel'+d]=rot(x=.91*min(0,legs[d])-3+1.4*sin(p-.53),y=-s*4)
                pose['flap'+d]=rot(x=.81*max(0,legs[d])+4+1.9*sin(p-.88),y=-s*5)
            pose['veil']=rot(x=1.5*sin(p-.49),y=1.1*cos(p-.63))
        if self.plate=='V225':
            ripple=0 if race else 1
            pose['plume']=rot(x=-6*speed+.6*sin(p)*ripple,z=13*speed)
            pose['plume_mid']=rot(x=-9*speed+1.2*sin(p-.45)*ripple,z=8*speed)
            pose['plume_tip']=rot(x=-11*speed+2*sin(p-.91)*ripple,z=4*speed)
        if self.plate=='V325':
            for s,d in SIDES:
                pose['bow'+d]=rot(x=2+3*sin(p-.55),y=-s*(2+16*release))
                pose['curl'+d]=rot(x=1.5*sin(p-.7),y=2*sin(p-.95))
            shift['row']=V((0,0,-113*release))
            for i,(name,angle) in enumerate(zip(CLOTHS,PHI)):
                shift[name]=V((25*sin(angle)*release,-24*cos(angle)*release,0))
                front=max(0,cos(angle))
                rear=max(0,-cos(angle))
                follow=0 if taste else (20 if run else 14 if walk else 5 if turn else 1)
                pose[name]=rot(x=follow*(-front+.8*rear)-(66*lift if i==0 else 0),
                               y=-sin(angle)*follow*.71)
            self.spoon(pose,lift)
        if self.plate=='V425':
            front=18 if run else 14 if walk else 8 if turn else 3
            rear=7 if run else 5 if walk or turn else 2
            pose['skirt_front']=rot(x=-front+1.5*sin(p-.47))
            pose['skirt_back']=rot(x=rear+1.3*sin(p-1.11))
            pose['train']=rot(x=3+2.6*sin(p-1.49),y=1.5*cos(p-.45))
        self.shift=shift
        return delta,pose

    def animate(self):
        super().animate()
        if self.plate not in ('V125','V325'):return
        for action in bpy.data.actions:
            duration=round(action.frame_range[1])
            self.rig.animation_data.action=action
            self.rig.animation_data.action_slot=action.slots[0]
            for frame in range(duration+1):
                self.motion(action.name,frame/duration)
                for name,offset in self.shift.items():
                    joint=self.rig.pose.bones[name]
                    joint.location=self.rest[name].inverted()@(offset*self.unit)
                    joint.keyframe_insert('location',frame=frame,group=name)
            self.rig.animation_data.action=None
            for joint in self.rig.pose.bones:joint.matrix_basis.identity()


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Horn(plate)
        wearer.animate()
        wearer.save()
