"""Motion copies of the Cloud Orchard men's four original fittings."""
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix
from types import SimpleNamespace
import importlib
import sys
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import form
from finish_fox import Fox,rot,ease,mix,chain,SIDES
from finish_v303 import membranes
from finish_glade_young import WINGS,LABELS,HEM,resample,reduce
from finish_horn_women import pulse

IDS=('312','322','332','342')
UNIT=tuple(importlib.import_module('m'+code).U for code in IDS)
SHOES=('tall boot and crossed straps','tall boot and turned cuff','orchard shoe','wrapped dock shoe')
APERTURES=('reinforced wing apertures','wing hinges','wing roots','reinforced wing apertures')
LEGS=('ochre flight trousers','ochre flight trousers','gathered breeches','striped voluminous trousers')
ARMS=('padded sleeve',' arm','loose sleeve','brocade sleeve')


class OrchardMen(Fox):
    verbs=('pouch_access','well_reach','press_pedal','dock_launch')

    def body(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        form.reset()
        code=self.plate
        importlib.import_module('m'+code).build()
        group=bpy.data.collections.new(code+' · Cloud Orchard')
        bpy.context.scene.collection.children.link(group)
        parts=self.parts=form.finish(group)
        self.paths={o.name:[p/self.unit for p in resample(o,m=38 if self.k==2 else 36)] for o in parts if o.name in WINGS}
        opaque=[o for o in parts if o.name not in self.paths]
        reduce(opaque,())
        membranes(parts,WINGS)
        self.root=bpy.data.objects.new(code,None)
        self.root['plate']=code
        group.objects.link(self.root)
        for obj in parts:
            obj.parent=self.root
            name=obj.name
            if name.endswith(SHOES):
                lift=min(v.co.z for v in obj.data.vertices)
                obj.data.transform(Matrix.Translation((0,0,-lift)))
            for v in obj.data.vertices:
                x,y,z=v.co/self.unit
                if name in self.paths:
                    # Camber the vanes aft of the rear closures. The edge
                    # at each hinge stays fixed to the centre of its pin.
                    h=(self.paths[name][0].z-z)
                    y+=ease(h/115)*(48 if self.k!=1 else 68)
                    if self.k==0 and name.endswith('long wing'):
                        # Let the leading vane turn ahead of the other pin.
                        y-=11*ease(h/19)*(1-ease((h-24)/36))
                    if name.endswith('lesser wing'):y+=ease(h/(76 if self.k==1 else 42))*(26 if self.k==1 else 63)
                if name=='Dark saddle seat':
                    # The separate inner-thigh panels already carry the brown
                    # reinforcement. Keep the centre insert inside their side seams.
                    x*=.70
                    y*=.82
                if name.endswith(LEGS):
                    axis=copysign((63,65,66,50)[self.k],x)
                    if name.startswith('Left '):axis=abs(axis)
                    else:axis=-abs(axis)
                    t=ease((545-z)/76)*ease((z-175)/89)
                    x+=(axis-x)*(.18 if self.k<2 else .26)*t
                    if self.k>=2:x=copysign(max(4,x*copysign(1,axis)),axis)
                    y*=1-(.24 if self.k==2 else .09)*t
                if name=='Pointed hide apron':
                    y*=1+.17*ease((521-z)/86)
                    x*=1+.08*ease((521-z)/86)
                    tuck=1-.12*ease((z-481)/38)
                    x*=tuck
                    y*=tuck
                if name=='Press cloth ties':
                    z+=38
                    y-=7+26*ease((553-z)/47)
                    x-=5*ease((515-z)/58)
                if name=='Left hip knot':
                    z+=32
                    y-=7+21*ease((558-z)/53)
                    x+=6*ease((515-z)/58)
                if name.endswith('front lilies'):
                    # Bring the top flower beneath the lowest wing hinge.
                    z-=44*ease((z-616)/106)
                v.co=V((x,y,z))*self.unit
        if self.k==1:
            # Sew lowered lilies to the local front curvature. Preserve the
            # relief of the petals relative to the old facing.
            from mathutils.bvhtree import BVHTree
            for side in ('Left ','Right '):
                cloth=bpy.data.objects[side+'split vest'].data
                bvh=BVHTree.FromPolygons([v.co for v in cloth.vertices],[f.vertices[:] for f in cloth.polygons])
                flowers=bpy.data.objects[side+'front lilies'].data
                for v in flowers.vertices:
                    x,y,z=v.co
                    hit=bvh.ray_cast(V((x,-.35,z)),V((0,1,0)))[0]
                    if hit and hit.y<0:
                        v.co.y=hit.y-.003+max(-.00175,min(.00175,.13*(y-hit.y)))
        bpy.context.view_layer.update()
        print('MOTION COPY',code,sum(len(o.data.loop_triangles) for o in parts),flush=True)

    def __init__(self,code):
        k=self.k=IDS.index(code)
        self.plate=code
        self.unit=UNIT[k]
        self.verb=self.verbs[k]
        self.body()
        data=bpy.data.armatures.new('Wingfolk')
        rig=self.rig=bpy.data.objects.new('Wingfolk',data)
        self.root.users_collection[0].objects.link(rig)
        rig.parent=self.root
        rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(key,parent,a,b):
            ob=data.edit_bones.new(key)
            ob.head,ob.tail=V(a)*self.unit,V(b)*self.unit
            self.points[key]=V(a)
            if parent:ob.parent=data.edit_bones[parent]
        bone('root',None,(0,0,0),(0,0,60))
        bone('hips','root',(0,0,472),(0,0,536))
        bone('spine','hips',(0,0,536),(0,0,622))
        bone('chest','spine',(0,0,622),(0,0,734))
        bone('neck','chest',(0,0,734),(0,0,791))
        bone('head','neck',(0,0,791),(0,0,875))
        self.wings={}
        for s,d in SIDES:
            side='Left ' if s>0 else 'Right '
            bone('feel'+d,'head',(s*24,-32,822),(s*67,-36,872))
            bone('sensor'+d,'feel'+d,(s*67,-36,872),(s*93,-44,868))
            for j,label in enumerate(LABELS):
                name=side+label
                path=self.paths[name]
                keys=[part+d for part in (('fore_root','fore_mid','fore_tip') if not j else
                                          ('hind_root','hind_mid','hind_tip'))]
                self.wings[name]=keys
                for i,key in enumerate(keys):bone(key,keys[i-1] if i else 'chest',path[i],path[i+1])
            wrist=(145,151,154,133)[k]
            foot=(61,66,66,51)[k]
            a=(s*(95,94,105,87)[k],0,(717,692,716,718)[k])
            b=(s*(127,129,140,116)[k],-2,(605,586,603,608)[k])
            c=(s*wrist,(-26,-34,-29,-24)[k],(487,461,476,478)[k])
            bone('shoulder'+d,'chest',(s*32,0,718),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,V(c)+V((s*4,-5,-69)))
            bone('thigh'+d,'hips',(s*48,2,470),(s*(foot-2),-12,263))
            bone('shin'+d,'thigh'+d,(s*(foot-2),-12,263),(s*foot,1,55))
            bone('foot'+d,'shin'+d,(s*foot,1,55),(s*(foot+5),-58,18))
            bone('toe'+d,'foot'+d,(s*(foot+5),-58,18),(s*(foot+8),-92,12))
        if k in (1,2):
            for i,key in enumerate(HEM):
                u=i*tau/8
                bone(key,'hips',(87*sin(u),-73*cos(u),537),(124*sin(u),-102*cos(u),398))
                bone('edge_'+key,key,(124*sin(u),-102*cos(u),398),(142*sin(u),-118*cos(u),304))
        bone('hair','head',(0,38,853),(0,95,826))
        if k==0:
            bone('scarf','chest',(55,-71,772),(53,-87,641))
            bone('flap','chest',(0,-73,650),(0,-101,594))
        elif k==2:
            bone('knot_tail','hips',(78,-77,558),(101,-109,332))
            bone('ties','hips',(-74,-79,554),(-86,-114,300))
        elif k==3:
            bone('sash','hips',(-66,-65,535),(-63,-101,397))
            bone('fringe','sash',(-63,-101,397),(-42,-114,213))
            bone('cape','chest',(42,0,757),(118,0,704))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in data.bones}
        self.bind()
        rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R' if name.startswith('Right ') or x<0 else '.L'
        if name in self.paths:
            pts=self.paths[name]
            return chain(self.wings[name],(pts[0].z-z)*3/(pts[0].z-pts[3].z)-.5)
        if name.endswith(APERTURES) or name in ('Central ladder buckle','Centre back webbing','Chest pouch anchors',
                         'Gold flight harness','Front pouch','Right bound shoulder'):return {'chest':1}
        if name=='Pouch lid and fastening':return {'flap':1}
        if name=='Fringed scarf end':return mix('chest','scarf',ease((769-z)/54))
        if name=='Left hip knot':return mix('hips','knot_tail',ease((549-z)/47))
        if name=='Press cloth ties':return mix('hips','ties',ease((550-z)/44))
        if name=='Right sash knot and fringed ends':return chain(['hips','sash','fringe'],(534-z)/109)
        if name=='Left leaf cape':return mix('chest','cape',ease((abs(x)-52)/46))
        if name.endswith(('feelers','antennae')):return chain(['head','feel'+d,'sensor'+d],(abs(x)-19)/36)
        if name in ('Windswept copper hair','Silver hair and topknot','Tied bun','Cropped curls'):
            return mix('head','hair',ease((y-22)/42))
        if name=='Neck and face':return chain(['chest','neck','head'],(z-727)/34)
        if name in ('Eyes and pollen dots','Smile','Ginger beard and hoops','Mouth','Peppered chin',
                    'Wind-curled brim','Pinched felt crown','Madder hat cord','Salt and pepper hair',
                    'Forked beard and moustache'):return {'head':1}
        if name.endswith(('seat','Seat','Red waist wrap')):return {'hips':1}
        if name.endswith((*LEGS,*SHOES,'leg and foot','calf bindings','Right thigh cargo pocket')):
            if z>=310:return mix('hips','thigh'+d,ease((483-z)/97))
            if z<143:
                ankle=ease((z-46)/61)
                toe=(1-ankle)*ease((-y-57)/28)
                return {k:v for k,v in (('foot'+d,1-ankle-toe),('toe'+d,toe),
                                       ('shin'+d,ankle)) if v>0}
            return mix('shin'+d,'thigh'+d,ease((z-218)/93))
        if name.endswith(' hand'):return {'hand'+d:1}
        if name.endswith((*ARMS,' forearm',' cuff')):
            if z>646:return mix('chest','upper_arm'+d,ease((749-z)/67))
            if z<522:return mix('forearm'+d,'hand'+d,ease((self.points['hand'+d].z+12-z)/24))
            return mix('forearm'+d,'upper_arm'+d,ease((z-self.points['forearm'+d].z+39)/78))
        if name.endswith(('split vest','bound edges','saddle lilies','side fastenings','Pointed hide apron')) and z<537:
            t=atan2(x,-y)*8/tau%8
            j=floor(t)
            q=t-j
            low=ease((445-z)/72)
            reach=ease((537-z)/69)
            out={'hips':1-reach}
            for h,w in ((HEM[j%8],1-q),(HEM[(j+1)%8],q)):
                out[h]=reach*w*(1-low)
                out['edge_'+h]=reach*w*low
            return {key:v for key,v in out.items() if v>0}
        return chain(['hips','spine','chest'],(z-527)/93)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        k=self.k
        gait=clip in ('run-loop','walk-loop')
        run=clip=='run-loop'
        turn=clip=='turn'
        pivot=ease(t) if turn else 0
        reach=pulse(t,.11,.44,.67,.91) if k==0 and work else 0
        opening=pulse(t,.03,.29,.80,.97) if k==0 and work else 0
        raise_arm=pulse(t,.03,.38,.63,.94) if k==1 and work else 0
        pedal=work and k==2
        push=sin(pi*t)**2 if pedal else 0
        launch=work and k==3
        jump=ease((t-.05)/.49) if launch else 0
        down=sin(pi*min(1,max(0,(t-.13)/.37)))**2 if launch else 0
        lean=(7 if run else 3 if gait else 1.25)+11*push+15*jump+3*reach
        yaw=90*pivot
        twist=sin(p)*(2.2 if run else 1.3)*(1-opening)
        delta=V((0,0,-6+1.6*sin(p)))
        if gait:
            delta.x=6*cos(p)
            delta.z-=(21 if run else 14)+4*cos(2*p)
        if turn:delta.z-=14*sin(pi*pivot)**2
        delta.z+=-21*push+107*jump
        delta.y=-92*jump
        pose={'hips':rot(z=yaw),'spine':rot(x=.5*lean,z=.42*twist),
              'chest':rot(x=.5*lean,z=.58*twist),'neck':rot(x=-.35*lean,z=sin(p)),
              'head':rot(x=-.47*lean+2*cos(p)+15*reach-5*raise_arm-12*jump,z=4*sin(p)+9*sin(pi*pivot)),
              'hair':rot(x=2*sin(p-.64)+5*jump,y=3*cos(p-.24))}
        for s,d in SIDES:
            u=(t+(.5 if s<0 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            angle=0
            if gait:
                span=65 if run else 47
                stop=.45 if run else .58
                if u<stop:end.y+=span*(2*u/stop-1)
                else:
                    flight=(u-stop)/(1-stop)
                    end.y+=span*cos(pi*flight)
                    end.z+=(52 if run else 31)*sin(pi*flight)**2
            if turn:
                step=min(1.,max(0.,2*pivot-(0 if s==1 else 1)))
                angle=90*ease(step)-yaw
                end.x+=s*30*sin(pi*pivot)**2
                end=rot(z=.66*angle)@end
                end.z+=37*sin(pi*step)**2
            if pedal and s<0:
                end.y-=76*sin(p)
                end.z+=76*(1-cos(p))
            end+=V((s*12*jump,-57*jump,(135+21*s)*jump))
            a,b,c=self.leg(d,delta,end,V((s*(.12+.2*push),-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=a,b,c@rot(z=.6*angle)
            swing=(17 if run else 11)*cos(q) if gait else 1.5*sin(q)
            arm=rot(x=swing-39*jump-24*push-57*raise_arm,y=-s*(13+74*raise_arm+25*jump))
            fore=rot(x=-9-(11 if run else 0)+3*sin(q)-22*push-17*raise_arm)
            hand=rot(x=2*sin(q-.38))
            if s<0 and reach:
                # The pouch swings from the same chest space as the arm.
                chain_points={'thigh'+d:self.points['upper_arm'+d],
                              'shin'+d:self.points['forearm'+d],'foot'+d:self.points['hand'+d]}
                target=V((-94,-132.8,630))
                a,b,c=Fox.leg(SimpleNamespace(points=chain_points),d,V((0,0,0)),target,V((-1,-.38,-.55)))
                r=V((-1,0,-94)).rotation_difference(V((-12,-111.8,646))-target)
                arm=arm.slerp(a,reach)
                fore=fore.slerp(b,reach)
                hand=hand.slerp(c@r,reach)
            pose['upper_arm'+d],pose['forearm'+d],pose['hand'+d]=arm,fore,hand
            pose['feel'+d]=rot(x=3*sin(q-.27)+8*jump,z=s*1.6*sin(q))
            pose['sensor'+d]=rot(x=5*sin(q-.71)+6*jump,y=3*sin(q-.51))
            for j,prefix in enumerate(('fore','hind')):
                h=t-.037*j
                flick=pulse(h,.31,.36,.38,.48) if clip=='idle-loop' else 0
                flutter=sin((h-.06)*tau*2) if gait else 0
                fan=ease(h/.18) if launch else 0
                stroke=sin((h-.12)*tau*1.5)*fan if launch else opening*sin(h*tau*2)
                spread=(4+2*flutter+5*flick+63*opening+67*fan)*(1-.3*j)*(1-raise_arm)
                pose[prefix+'_root'+d]=rot(x=9+2*flutter+13*stroke-5*raise_arm,y=-s*(spread+8*stroke))
                pose[prefix+'_mid'+d]=rot(x=1.5*sin(p-.4)+3*flick+3*stroke,y=-s*(1+.8*flutter)*(1-raise_arm))
                pose[prefix+'_tip'+d]=rot(x=1.7*sin(p-.87)+5*fan,y=-s*1.3*sin(p-.56))
        if k in (1,2):
            for i,key in enumerate(HEM):
                u=i*tau/8
                f=cos(u)
                side=sin(u)
                spread=(19 if run else 12 if gait or turn else 4)+(62*push if f>0 else 0)
                pose[key]=rot(x=-spread*f+1.6*sin(p-.4-u),y=-side*(6+4*gait+19*push))
                pose['edge_'+key]=rot(x=-f*(2+1.7*sin(p-.67)+4*push),y=-side*(1.6+1.2*sin(p-.92)))
        if k==0:
            pose['scarf']=rot(x=-6+2*sin(p-.31),y=-4-12*reach)
            pose['flap']=rot(x=-97*opening)
        if k==2:
            pose['knot_tail']=rot(x=-12-10*gait+2*sin(p-.2)-58*push,y=-8-4*push)
            pose['ties']=rot(x=-12-10*gait+2*sin(p-.4)-61*push,y=8+4*push)
        if k==3:
            pose['sash']=rot(x=-13-10*gait+2*sin(p-.2)-11*jump,y=7)
            pose['fringe']=rot(x=-3+2*sin(p-.54)-12*jump,y=7+4*jump)
            pose['cape']=rot(y=-3-2*sin(p-.49)-14*down-6*jump)
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=OrchardMen(plate)
        rig.animate()
        rig.save()
