"""Child Bearfolk motion. Use Blender in background mode with plate IDs after --.

All dimensions are in the individual child pattern units. The skinned copy
leaves each source study unchanged. Arm reaches solve against the shoulder
after the spine and clavicle move. No adult rest pose is rescaled.
"""
import math
from math import sin,cos,tau,pi,sqrt
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, rot, ease, mix, chain, SIDES
from check_bear_cubs import UNIT

# Boot spacing, shoulder, elbow, wrist, waist, tail base, action.
LANDMARKS={
    '813':(97,(138,0,655),(180,-2,540),(196,-18,428),494,449,'sled'),
    '823':(89,(137,0,654),(181,-1,548),(208,-17,426),503,355,'lean'),
    '833':(88,(133,0,661),(172,1,555),(206,-21,434),495,450,'pockets'),
    '843':(87,(136,0,650),(172,0,553),(211,-21,402),487,334,'skim')
}


def pulse(t,start,stop,end,finish):
    return ease((t-start)/(stop-start))-ease((t-end)/(finish-end))


class Cub(Fox):
    """Use the wardrobe exporter, rigid hardware islands and two-link leg solver."""
    def __init__(self, plate):
        self.plate=plate
        self.unit=UNIT[plate]
        self.stance,shoulder,elbow,wrist,self.waist,tail,self.verb=LANDMARKS[plate]
        self.shoulder,self.elbow,self.wrist=shoulder[2],elbow[2],wrist[2]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Bear cub')
        self.rig=bpy.data.objects.new('Bear cub',arm)
        self.rig['motion_owner']='baked'
        root.users_collection[0].objects.link(self.rig)
        self.rig.parent=root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent: joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,70))
        bone('hips','root',(0,0,414),(0,0,493))
        bone('spine','hips',(0,0,493),(0,0,584))
        bone('chest','spine',(0,0,584),(0,0,688))
        bone('neck','chest',(0,0,688),(0,0,739))
        bone('head','neck',(0,0,739),(0,0,860))
        bone('Seat','hips',(0,60,352),(0,60,397))
        bone('tail','hips',(0,97,tail),(0,146,tail-9))
        for s,d in SIDES:
            def mirror(p):
                return V((s*p[0],p[1],p[2]))
            a,b,c=map(mirror,(shoulder,elbow,wrist))
            bone('shoulder'+d,'chest',(s*29,0,670),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((0,-7,-75)))
            g=c+V((-14*s,-19,-41))
            bone('Grip'+d[1:],'hand'+d,g,g+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-5),-7,248)
            ankle=(s*self.stance,0,66)
            bone('thigh'+d,'hips',(s*69,2,411),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+10),-74,23))
            bone('toe'+d,'foot'+d,(s*(self.stance+10),-74,23),(s*(self.stance+19),-127,16))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*65,0,845),(s*77,0,892))
            if plate=='813':
                bone('scarf'+d,'chest',(s*69,-122,692),(s*88,-131,583))
            else:
                bone('panel'+d,'hips',(s*65,-95,473),(s*82,-128,308))
                bone('vent'+d,'hips',(s*65,94,473),(s*82,121,308))
        if plate=='813':
            bone('SeatPadding','hips',(0,95,420),(0,95,301))
        else:
            x=-65 if plate=='843' else 82
            bone('tie','hips',(x,-120,self.waist),(x,-138,self.waist-73))
            bone('fringe','tie',(x,-138,self.waist-73),(x,-142,self.waist-149))
        if plate=='823':
            bone('WaistFold','hips',(0,-102,503),(0,-102,541))
        if plate=='843':
            bone('mantle','upper_arm.R',(-137,0,688),(-211,0,535))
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
                if self.plate=='813' and name=='Seat reinforcement':
                    # The centre needs extra loft as the pad shortens during sitting.
                    y+=28*ease((414-z)/78)*ease((126-abs(x))/78)
                elif self.plate=='813' and name=='Quilted suit' and y>0:
                    y*=1-.09*ease((440-z)/56)
                elif self.plate=='813' and 'trousers' in name and y<0:
                    # Tuck the quilted knee under the leather patch.
                    y*=1-.16*ease((z-169)/35)*ease((346-z)/46)
                elif 'trousers' in name and self.plate!='813':
                    f=ease((z-171)/132)
                    x*=1-(.24 if self.plate=='833' else .3)*f
                    y*=1-.25*f
                elif self.plate in ('823','843') and any(part in name for part in ('skirt','red horse','side insert')):
                    x*=1+.105*ease((470-z)/117)
                elif self.plate=='823' and name=='Dark coat underlap':
                    y*=.91
                elif self.plate=='823' and 'sleeve' in name:
                    f=ease((z-417)/19)*ease((488-z)/27)
                    x+=(math.copysign(208,x)-x)*.13*f
                    y+=(-14-y)*.13*f
                elif self.plate=='833' and name in ('Short tie','Long tie','Side knot'):
                    x+=34
                    y+=32
                elif self.plate=='833' and 'apron' in name:
                    f=ease((z-450)/35)
                    x*=1-.07*f
                    y*=1-.08*f
                elif self.plate=='833' and 'coin pocket' in name:
                    # Widen and deepen the opening to take the opposite thumb.
                    x+=(x-math.copysign(83,x))*.12
                    if y<-132: y=-132+(y+132)*1.55
                elif self.plate=='843' and name=='Right leaf mantle':
                    flare=ease((705-z)/113)*ease((-x-81)/54)
                    x-=9*flare
                    y*=1+.15*flare
                elif self.plate=='843' and 'short forearm' in name:
                    f=ease((419-z)/24)
                    x+=(math.copysign(211,x)-x)*.09*f
                    y+=(-21-y)*.10*f
                else: continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if 'cup ear' in name: return {'ear'+d:1.}
        if name in ('Gaze and brows','Muzzle and smile','Nose','Short peak','Cloth riding cap'):
            return {'head':1.}
        if name=='Cheeks and crown': return chain(['chest','neck','head'],(z-663)/39)
        if 'tail' in name or 'brush' in name: return {'tail':1.}
        if name=='Seat reinforcement': return {'SeatPadding':1.}
        if name=='Cloth girdle' and self.plate=='823':
            return mix('hips','WaistFold',ease((-y-36)/65)*ease((119-abs(x))/85))
        if name=='Three wooden toggles' and z<555: return {'hips':1.}
        if name in ('Side knot','Cloth girdle','Rear opening'): return {'hips':1.}
        if name in ('Short tie','Long tie'):
            return chain(['hips','tie','fringe'],(self.waist-z)/67)
        if 'scarf end' in name: return mix('chest','scarf'+d,ease((690-z)/60))
        if name=='Right leaf mantle':
            f=ease((-x-88)/54)*ease((733-z)/81)
            return mix('chest','mantle',f)
        if any(k in name for k in ('sleeve','cuff','short forearm','paw','elbow gusset')) and 'trouser' not in name:
            if z>=self.shoulder-22:
                return mix('chest','upper_arm'+d,ease((self.shoulder+44-z)/57))
            if z<self.wrist+14:
                return mix('hand'+d,'forearm'+d,ease((z-self.wrist+15)/29))
            if z<self.elbow-32:
                f=(self.elbow-z)/(self.elbow-self.wrist)
                return chain(['forearm'+d,'forearm_twist1'+d,'forearm_twist2'+d,'forearm'+d],f*3)
            if z<self.elbow+35:
                return mix('forearm'+d,'upper_arm'+d,ease((z-self.elbow+32)/67))
            f=(self.shoulder-z)/(self.shoulder-self.elbow)
            return chain(['upper_arm'+d,'upper_arm_twist1'+d,'upper_arm_twist2'+d,'upper_arm'+d],f*3)
        if 'boot' in name:
            if z<54: return mix('foot'+d,'toe'+d,ease((-y-68)/36))
            return mix('foot'+d,'shin'+d,ease((z-54)/45))
        if 'trouser' in name or 'knee reinforcement' in name:
            if z>339: return mix('hips','thigh'+d,ease((446-z)/92))
            return mix('shin'+d,'thigh'+d,ease((z-209)/79))
        if any(k in name for k in ('skirt','apron','underlap','red horse','side insert','pocket')):
            if 'coin pocket' in name: return {'panel'+d:1.}
            f=ease((474-z)/88)
            front=ease((78-y)/102)
            w={'hips':1-f,'panel'+d:f*front,'vent'+d:f*(1-front)}
            return {k:v for k,v in w.items() if v>0}
        if name in ('Knitted scarf','Standing collar','Mantle clasp','Folded lapels','Linen collar'):
            return {'chest':1.}
        if name.startswith(('Wood toggle','Oak toggle')):
            h=int(name.split()[-1])
            return {('hips' if h<510 else 'spine' if h<586 else 'chest'):1.}
        return chain(['hips','spine','chest'],(z-485)/79)

    def reach(self,s,d,pose,target,pole):
        # Apply the same hierarchy used by the exported skeleton before solving.
        parent=Q()
        pivot=V((0,0,0))
        shift=V((0,0,0))
        for joint in ('spine','chest','shoulder'+d):
            pt=self.points[joint]
            shift+=parent@(pt-pivot)
            pivot=pt
            parent=parent@pose[joint]
        a,b,c=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
        start=shift+parent@(a-pivot)
        aim=target-start
        line=aim.normalized()
        l,h=(b-a).length,(c-b).length
        r=min(aim.length,l+h-.01)
        along=(r*r+l*l-h*h)/(2*r)
        bend=(pole-line*pole.dot(line)).normalized()
        elbow=line*along+bend*sqrt(max(0,l*l-along*along))
        upper=(b-a).rotation_difference(elbow)
        lower=(c-b).rotation_difference(line*r-elbow)
        return parent.inverted()@upper,upper.inverted()@lower,lower.inverted()

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        walk=clip=='walk-loop'
        run=clip=='run-loop'
        turn=clip=='turn'
        w=pulse(t,.05,.38,.63,.96) if work else 0
        sled=w if self.plate=='813' else 0
        lean=w if self.plate=='823' else 0
        skim=w if self.plate=='843' else 0
        left=right=0.
        if work and self.plate=='833':
            left=pulse(t,.02,.37,.51,.63)
            right=pulse(t,.63,.79,.85,.99)
        grab=left+right
        hand=left-right
        flick=pulse(t,.27,.54,.66,.92) if skim else 0
        yaw=90*ease(t) if turn else 0
        delta=V((0,0,-4+1.6*sin(p)))
        if walk or run:
            delta.x=12*cos(p)
            delta.z=(-24 if run else -13)-(6 if run else 4)*cos(2*p)
        if turn:
            delta.z-=17*sin(pi*t)**2
            delta.x+=15*sin(p)
        delta.y+=137*sled+99*lean+103*skim
        delta.z-=139*sled+114*lean+129*skim+10*grab
        wind=sin(p)
        pitch=(9 if run else 4 if walk else 1.6)+7*sled+24*lean+31*skim+22*grab
        twist=-35*hand-11*sled+24*skim-39*flick
        pose={'hips':rot(z=yaw),'spine':rot(x=.54*pitch+.7*wind,z=.52*twist+1.8*wind),
              'chest':rot(x=.46*pitch+.9*sin(p-.32),z=.48*twist+2.3*wind),
              'neck':rot(x=-.28*pitch+.9*cos(p),z=.14*twist+2*wind),
              'head':rot(x=-.27*pitch+sin(p-.5)+12*grab,z=(12 if turn else 3)*wind-.27*twist),
              'tail':rot(x=2*sin(p-.38)+7*sled,z=2.2*sin(p-.73))}
        legs={}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if walk or run:
                span=95 if run else 66
                contact=.42 if run else .58
                if u<contact:
                    end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(52 if run else 32)*sin(pi*flight)**2
            if turn:
                step=max(0,min(1,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(step)-yaw)@end
                end.z+=38*sin(pi*step)**2
            end.x+=s*(19*lean+9*skim)
            a,b,c=self.leg(d,delta,end,V((s*(.12-.13*lean-.12*skim),-1,0)))
            if turn: c=c@rot(z=90*ease(step)-yaw)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            legs[d]=math.degrees(a.to_euler().x)
            swing=(19 if run else 11)*cos(q) if walk or run else 2*sin(q)
            bend=(20 if run else 8)+(4 if run or walk else 1.2)*sin(q)
            spread=7 if self.plate!='843' or s>0 else 3
            if s<0 and self.plate=='843':
                swing*=.21
                spread+=10*skim
            if sled and s<0:
                swing-=25*sled
                spread+=5*sled
            if lean:
                swing-=51*lean
                bend+=13*lean
            if skim and s>0:
                swing+=31*skim-91*flick
                spread+=15*skim
                bend+=23*skim-18*flick
            f=(left if s>0 else right) if self.plate=='833' else sled if s>0 else 0
            pose['shoulder'+d]=rot(z=-s*((18 if sled else 38)*f))
            arm=[rot(swing,-s*spread),rot(-bend),rot(x=1.6*sin(q))]
            if f:
                if self.plate=='833':
                    pts=[(0,206,-55,441),(.3,184,-227,492),(.55,67,-296,501),
                         (.77,-64,-232,509),(.89,-83,-182,501),(1,-83,-182,424)]
                else:
                    pts=[(0,196,-54,436),(.4,176,-216,516),(.76,72,-237,555),(1,10,-172.5,556)]
                for (u0,x0,y0,z0),(u1,x1,y1,z1) in zip(pts,pts[1:]):
                    if f<=u1:
                        target=V((s*x0,y0,z0)).lerp(V((s*x1,y1,z1)),ease((f-u0)/(u1-u0)))
                        break
                reach=self.reach(s,d,pose,target,V((s*.82,-1,.1)))
                arm=[a.slerp(b,ease(f/.24)) for a,b in zip(arm,reach)]
            for name,r in zip(('upper_arm','forearm','hand'),arm):
                pose[name+d]=r
            for i,angle in [(1,.31),(2,.69)]:
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*angle*1.6*sin(q))
                pose['forearm_twist'+str(i)+d]=rot(z=-s*angle*2.7*sin(q))
            pose['ear'+d]=rot(1.7*sin(q-.65),s*2*sin(p-.4),0)
        if self.plate=='813':
            for s,d in SIDES:
                pose['scarf'+d]=rot(x=-3.4+1.4*sin(p-.7),y=-s*1.1)
            pose['SeatPadding']=rot(x=-15*sled)
        else:
            front=min(0,min(legs.values()))
            if self.plate=='833' and work: front=-2
            for s,d in SIDES:
                a=front if self.plate=='833' else min(0,legs[d])
                pose['panel'+d]=rot(x=.77*a+1.2*sin(p-.56)*(1-grab))@rot(y=-s*(lean+skim)*11)
                pose['vent'+d]=rot(x=.57*max(0,legs[d])+2+1.5*sin(p-.97))
            pose['tie']=rot(x=front*.74-4+2*sin(p-.52),y=2*cos(p))
            pose['fringe']=rot(x=-6+4*sin(p-1.08),y=2*cos(p-.63))
            if self.plate=='843':
                pose['mantle']=rot(x=.55*sin(p-.6),y=.68*cos(p-.52))
        return delta,pose

    def animate(self):
        super().animate()
        if self.plate not in ('813','823'):return
        name,amount=('SeatPadding',.27) if self.plate=='813' else ('WaistFold',.39)
        action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
        self.rig.animation_data.action=action
        joint=self.rig.pose.bones[name]
        for frame in range(65):
            joint.scale=(1,1-amount*pulse(frame/64,.05,.38,.63,.96),1)
            joint.keyframe_insert('scale',frame=frame,group=name)
        self.rig.animation_data.action=None
        joint.matrix_basis.identity()


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        animal=Cub(plate)
        animal.animate()
        animal.save()
