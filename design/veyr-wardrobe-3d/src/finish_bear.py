"""Skinned copies of four Rimewake workers. Run in Blender, passing plate IDs after --.

The base files stay intact. The arm and leg landmarks use the same local units
as bear_men.py. Each worker has a different neutral elbow, waist and grip.
"""
from pathlib import Path
import math
from math import sin, cos, pi, tau
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, ease, mix, chain, rot, SIDES

# Scale in metres, ankle spacing, shoulder, elbow, wrist, waist, tail root, action.
FIT = {
    '812':(2.168/900,88,(134,0,700),(166,0,570),(206,-24,462),521,413,'runoff'),
    '822':(2.139/913,99,(140,0,666),(183,0,544),(200,-23,410),482,403,'watch'),
    '832':(2.121/900,97,(140,0,700),(184,0,582),(201,-26,451),526,461,'strike'),
    '842':(2.206/900,96,(136,1,710),(177,0,581),(194,-31,465),543,386,'lever'),
}


class Bear(Fox):
    """Reuse GLB export, key insertion, two-link leg IK and connected hardware binding."""
    def __init__(self, plate):
        self.plate=plate
        self.unit,self.stance,shoulder,elbow,wrist,self.waist,tail,self.verb=FIT[plate]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Bearfolk')
        self.rig=bpy.data.objects.new('Bearfolk',arm)
        root.users_collection[0].objects.link(self.rig)
        self.rig.parent=root
        self.rig['motion_owner']='baked'
        self.rig['tool_slot']={'832':'GripR','842':'GripL'}.get(plate,'')
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:
                joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        off=44 if plate=='822' else 0
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,1,434),(0,0,525))
        bone('spine','hips',(0,0,525),(0,-2,616))
        bone('chest','spine',(0,-2,616),(0,0,730-off))
        bone('neck','chest',(0,0,730-off),(0,-3,791-off))
        bone('head','neck',(0,-3,791-off),(0,0,876-off))
        bone('Seat','hips',(0,51,394),(0,51,427))
        bone('tail','hips',(0,89,tail),(0,143,tail-18))
        self.wrist=wrist[2]
        self.elbow=elbow[2]
        self.shoulder=shoulder[2]
        for s,d in SIDES:
            def mirror(p):
                return V((s*p[0],p[1],p[2]))
            a,b,c=map(mirror,(shoulder,elbow,wrist))
            bone('shoulder'+d,'chest',(s*35,0,716-off),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((0,-8,-72)))
            grip=c+V((-18*s,-21,-46))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-48,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-13),-8,267)
            ankle=(s*self.stance,0,64)
            bone('thigh'+d,'hips',(s*66,2,438),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+11),-72,22))
            bone('toe'+d,'foot'+d,(s*(self.stance+11),-72,22),(s*(self.stance+17),-123,15))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*46,-10,858-off),(s*58,-11,897-off))
            bone('panel'+d,'hips',(s*68,-84,self.waist),(s*83,-94,self.waist-122))
            bone('vent'+d,'hips',(s*65,77,self.waist),(s*77,107,self.waist-122))
            if plate=='822':
                bone('fleece'+d,'chest',(s*55,0,727),(s*55,-105,691))
        if plate=='812':
            bone('coil','chest',(73,-112,685),(36,-131,619))
        else:
            bone('sash','hips',(65,-119,self.waist),(70,-131,self.waist-120))
            bone('fringe','sash',(70,-131,self.waist-120),(88,-136,self.waist-209))
        if plate=='822':
            bone('tassel','head',(0,79,866),(0,95,797))
        if plate=='842':
            bone('mantle','upper_arm.R',(-141,0,729),(-204,0,590))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.fit_underlayers()
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit_underlayers(self):
        # The static pattern includes the full volume of the gathered
        # trousers under each coat. Leave ease for a stride in the skinned copy.
        for obj in self.parts:
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            name=obj.name
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                if 'trousers' in name and self.plate!='812':
                    if self.plate=='822':
                        tucked=ease((z-135)/95)
                        x*=1-.15*tucked
                        y*=1-.19*tucked
                    else:
                        tucked=ease((z-206)/92) if self.plate=='832' else ease((z-226)/112)
                        x*=1-.29*tucked
                        y*=1-.28*tucked
                elif self.plate=='822' and any(a in name for a in ('skirt','moons','Split undercoat')):
                    flare=ease((300-z)/144)
                    x*=1+.09*flare
                    y*=1+.19*flare
                elif self.plate=='822' and 'watch sleeve' in name:
                    cuff=ease((z-420)/20)*ease((500-z)/18)
                    x+=(math.copysign(198,x)-x)*.15*cuff
                    y+=(-12-y)*.15*cuff
                elif self.plate=='812' and 'map case' in name:
                    z-=44
                elif self.plate=='812' and name in ('Waxed cape and rain points','Cross stitches and belt loops'):
                    # The outside of each map flap rises in a stride.
                    if y<0:
                        z+=26*ease((485-z)/50)*ease((abs(x)-19)/68)
                elif self.plate=='832' and ('Hammer apron' in name or 'apron closure' in name):
                    flare=ease((410-z)/94)
                    x*=1+.17*flare
                    y*=1+.11*flare
                elif self.plate=='832' and 'forge sleeve' in name and z<485:
                    x*=1+.02*ease((485-z)/19)
                else:
                    continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        u=abs(x)
        d='.L' if x>=0 else '.R'
        if name.startswith('Right ') and not (name=='Right apron closure' and x>0): d='.R'
        if name.startswith('Left '): d='.L'
        if 'round ear' in name: return {'ear'+d:1.}
        if name in ('Eyes and brows','Muzzle and lips','Nose','Night cap'): return {'head':1.}
        if name=='Nape and cheek ruff':
            return chain(['chest','neck','head'],(z-self.shoulder+1)/50)
        if name=='Cap cord and tassel': return mix('head','tassel',ease((874-z)/20))
        if name=='Rolled fleece collar':
            return mix('chest','fleece'+d,ease((-y+30)/110)*ease(u/40))
        if 'tail' in name or 'brush' in name: return {'tail':1.}
        if name=='Hemp rope coil': return {'coil':1.}
        if name in ('Short sash fall','Long sash fall'):
            return chain(['hips','sash','fringe'],(self.waist-z)/90)
        if name in ('Seat','Wound belt','Belt knot'): return {'hips':1.}
        if 'paw' in name: return mix('forearm'+d,'hand'+d,ease((self.wrist+11-z)/31))
        if 'map case' in name: return {'thigh'+d:1.}
        if 'boot' in name:
            if z<54: return mix('foot'+d,'toe'+d,ease((-y-64)/34))
            return mix('foot'+d,'shin'+d,ease((z-54)/49))
        if 'trousers' in name:
            if z>359: return mix('hips','thigh'+d,ease((460-z)/75))
            return mix('shin'+d,'thigh'+d,ease((z-225)/82))
        if name=='Right shoulder mantle':
            q=ease((u-92)/49)*ease((779-z)/81)*ease((-x-70)/26)
            return mix('chest','mantle',q)
        if any(key in name for key in ('sleeve','gusset and buttons','forearm','lacing','cuff straps')):
            if z>=self.shoulder-25:
                return mix('chest','upper_arm'+d,ease((self.shoulder+45-z)/53))
            if z<self.wrist+18:
                return mix('hand'+d,'forearm'+d,ease((z-self.wrist+17)/35))
            if z<self.elbow-21:
                f=(self.elbow-z)/(self.elbow-self.wrist)
                return chain(['forearm'+d,'forearm_twist1'+d,'forearm_twist2'+d,'forearm'+d],f*3)
            if z<self.elbow+24:
                return mix('forearm'+d,'upper_arm'+d,ease((z-self.elbow+21)/45))
            f=(self.shoulder-z)/(self.shoulder-self.elbow)
            return chain(['upper_arm'+d,'upper_arm_twist1'+d,'upper_arm_twist2'+d,'upper_arm'+d],f*3)
        if z<self.waist and any(key in name for key in ('skirt','apron','cape','stitches','undercoat','moons','open gusset')):
            f=ease((self.waist-z)/121)
            front=ease((30-y)/60)
            weights={'hips':1-f,'panel'+d:f*front,'vent'+d:f*(1-front)}
            return {k:v for k,v in weights.items() if v>0}
        if name in ('Mantle toggles','Double storm hood'): return {'chest':1.}
        return chain(['hips','spine','chest'],(z-self.waist-5)/71)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        runoff=work and self.plate=='812'
        watch=work and self.plate=='822'
        strike=work and self.plate=='832'
        lever=work and self.plate=='842'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop' or runoff
        turn=clip=='turn'
        p=t*tau*(2 if runoff else 1)
        w=sin(pi*t)**2 if work else 0
        yaw=90*ease(t) if turn else 0
        sway=sin(p)
        lean=(11 if run else 8 if runoff else 4 if gait else 1.4)*1.
        delta=V((0,0,-4+1.5*sin(p)))
        rise=blow=pull=0.
        if gait:
            delta.x=14*cos(p)
            delta.z=(-24 if run else -15)-(8 if run else 5)*cos(2*p)
        if turn:
            delta.z-=21*sin(pi*t)**2
            delta.x=18*sin(p)
        if strike:
            rise=ease(t/.27)-ease((t-.27)/.23)
            blow=ease((t-.27)/.23)-ease((t-.55)/.45)
            lean+=21*blow-5*rise
            delta.x-=11*rise-4*blow
            delta.z-=27*blow
        if lever:
            rise=ease(t/.21)-ease((t-.25)/.47)
            pull=ease((t-.25)/.47)-ease((t-.78)/.22)
            lean+=13*pull-4*rise
            delta.z-=18*pull
            delta.x+=18*rise
        scan=-57*sin(3*pi*t)*sin(pi*t)**.65 if watch else 0.
        motion={'hips':rot(z=yaw),
                'spine':rot(x=.54*lean+.8*sin(p),z=2.2*sin(p)+5*blow),
                'chest':rot(x=.46*lean+.9*sin(p-.32),z=2.5*sin(p)+4*pull),
                'neck':rot(x=-.35*lean+cos(p),z=2*sin(p)+.36*scan),
                'head':rot(x=-.34*lean+sin(p-.55)+7*blow-11*rise,z=(10 if turn else 2)*sin(p)+.64*scan),
                'tail':rot(x=3*sin(p-.57),z=4*sin(p-.8))}
        legs={}
        for s,d in SIDES:
            moving=(p/tau+(.5 if s==-1 else 0))%1
            q=moving*tau
            end=self.points['foot'+d].copy()
            if gait:
                span=127 if run else 72 if runoff else 84
                if self.plate=='822': span*=.83
                if self.plate=='812': span*=.82
                contact=.42 if run else .59
                if moving<contact:
                    end.y+=span*(2*moving/contact-1)
                else:
                    flight=(moving-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=((56 if self.plate in ('812','822') else 79) if run else 44)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(phase)-yaw)@end
                end.z+=40*sin(pi*phase)**2
            a,b,c=self.leg(d,delta,end,V((s*.19,-1,0)))
            if turn:
                c=c@rot(z=90*ease(phase)-yaw)
            motion.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            legs[d]=a
            swing=((24 if run else 12)*cos(q) if gait else 2*sin(q))
            bend=(24 if run else 8)+(5 if gait else 1)*sin(q)
            spread=9 if self.plate!='842' else (8 if s>0 else 5)
            roll=(4 if gait else 2)*sin(q-.2)
            if strike and s<0:
                swing=-114*rise-46*blow
                bend+=42*rise+13*blow
                spread=9+7*rise
                roll+=13*blow
            elif strike:
                swing=-34*w
                bend+=23*w
                spread+=5*w
            if lever and s>0:
                swing=-132*rise-18*pull
                bend+=13*rise+14*pull
                spread+=7*rise
                roll+=13*pull
            # Arms point down at rest. In this basis a negative X angle reaches forward.
            if self.plate=='842' and s<0:
                swing*=.52
            motion['upper_arm'+d]=rot(swing,-s*spread,0)
            motion['forearm'+d]=rot(-bend,0,-s*.42*roll)
            # Flex the wrist at impact so the shaft falls through horizontal.
            impact=(30*blow-12*rise) if strike and s<0 else 0
            motion['hand'+d]=rot(1.5*sin(q)+impact,0,-s*.58*roll)
            for k,amount in enumerate((.26,.68),1):
                motion['upper_arm_twist'+str(k)+d]=rot(z=-s*.18*roll*amount)
                motion['forearm_twist'+str(k)+d]=rot(z=-s*.5*roll*amount)
            motion['ear'+d]=rot(2*sin(q-.65),s*2*sin(p-.4),0)
            if self.plate=='822':
                motion['fleece'+d]=rot(x=4*max(0,s*scan/57))
        # A long skirt rides outside the moving knee. Its far half stays free
        # of the boot on the return stroke. A single apron bridges both knees.
        fwd={d:min(0,math.degrees(a.to_euler().x)) for d,a in legs.items()}
        for s,d in SIDES:
            thigh=math.degrees(legs[d].to_euler().x)
            reach=min(fwd.values()) if self.plate in ('812','832') else fwd[d]
            follow={'812':.92,'822':.82,'832':.88,'842':.83}[self.plate]
            motion['panel'+d]=rot(x=follow*reach+1.9*sin(p-.53),y=-s*1.6)
            motion['vent'+d]=rot(x=max(0,thigh)*.47+(9 if self.plate=='822' and run else 2)+1.5*sin(p-.97),y=-s*.76)
        if self.plate=='812':
            motion['coil']=rot(-3+2*sin(p-.8),-5*w,1.3*sin(p-.36))
        else:
            motion['sash']=rot(x=min(fwd.values())*.8-2+2*sin(p-.52),y=2*cos(p))
            motion['fringe']=rot(x=-4+3*sin(p-1.08),y=2*cos(p-.63))
        if self.plate=='822':
            motion['tassel']=rot(x=4+3*sin(p-.4),y=5*sin(p-.7)-.16*scan)
        if self.plate=='842':
            motion['mantle']=rot(x=.55*sin(p-.61),y=.7*cos(p-.52))
        return delta,motion


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        worker=Bear(plate)
        worker.animate()
        worker.save()
