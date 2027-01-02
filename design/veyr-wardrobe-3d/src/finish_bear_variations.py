"""Rig the Rimewake variations using the adult Bearfolk skeleton and leg solver."""
from math import sin, cos, pi, tau, degrees, atan2, radians
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

sys.path.insert(0,str(Path(__file__).resolve().parent))
import finish_bear
from finish_fox import SIDES, ease, rot, chain, mix

# Drawing scale, ankle offset, shoulder, elbow, wrist, waist, tail, action.
FIT={
    'V116':(2.215/912,93,(140,0,709),(194,-6,570),(219,-27,463),515,437,'kneel'),
    'V216':(2.19/900,89,(147,0,710),(202,-4,552),(213,-17,436),494,448,'dismount'),
    'V316':(2.16/900,82,(137,2,713),(193,-6,562),(201,-22,466),505,493,'unfold'),
    'V416':(2.22/900,84,(143,1,710),(197,-8,547),(211,-35,436),485,381,'procession')
}


class Variation(finish_bear.Bear):
    def __init__(self,plate):
        finish_bear.FIT[plate]=FIT[plate]
        super().__init__(plate)

    def fit_underlayers(self):
        # The parent constructor calls this after building the whole skeleton
        # and before binding any geometry. Work exclusively on its loaded copy.
        bpy.ops.object.mode_set(mode='EDIT')
        arm=self.rig.data
        def add(name,parent,origin,tip):
            item=arm.edit_bones.new(name)
            item.parent=arm.edit_bones[parent]
            item.head=V(origin)*self.unit
            item.tail=V(tip)*self.unit
        for s,d in SIDES:
            if self.plate=='V116':
                for i in range(1,4):
                    add('lamella'+str(i)+d,'hips',(s*66,2,438),(s*77,0,414-62*i))
                    if s>0:
                        add('front'+str(i)+d,'lamella'+str(i)+d,(s*66,2,438),(s*78,-134,421-59*i))
                    if i>=2:
                        z=575-73*i
                        add('rear'+str(i)+d,'lamella'+str(i)+d,(s*(137+12*i),34,z),(s*(145+12*i),48,z-80))
            elif self.plate=='V216':
                add('moon'+d,'chest',(s*93,87,616),(s*6,130,616))
                add('drops'+d,'head',(s*35,16,959),(s*35,16,921))
        if self.plate=='V416':
            add('mantle','chest',(-92,0,756),(-193,79,543))
            add('train','hips',(-177,121,453),(-203,144,238))
            add('hem','root',(0,0,0),(-184,148,48))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        for obj in self.parts:
            name=obj.name
            if self.plate=='V416' and ('slashed breeches' in name or name=='Right trailing mantle'):
                # The long gold lines are woven braid. Leave actual metal
                # fasteners rigid but skin these cords with the cloth.
                soft=next(i for i,slot in enumerate(obj.data.materials) if slot.name=='Dyed surfaces')
                for poly in obj.data.polygons:poly.material_index=soft
            space=obj.matrix_world
            inv=space.inverted()
            for v in obj.data.vertices:
                x,y,z=space@v.co/self.unit
                if 'trousers' in name:
                    # Reserve fabric ease under the panels. Keep the exposed
                    # gathers at the top of each boot in their drawn position.
                    lo={'V116':188,'V216':213,'V316':118}[self.plate]
                    f=ease((z-lo)/56)
                    x*=1-.16*f
                    y*=1-.23*f
                elif self.plate in ('V116','V216') and name=='Nape and cheek ruff':
                    tuck=ease((823-z)/40)*ease((y+5)/44)
                    y*=1-.28*tuck
                    x*=1-.13*tuck
                elif self.plate=='V116' and 'lamellar row' in name:
                    x*=1.04
                    y*=1.06
                elif self.plate=='V216' and 'round ear' in name:
                    z-=9
                elif self.plate=='V216' and name=='Panel of the two stallions':
                    y-=11*ease((624-z)/105)
                    z+=6*ease((548-z)/47)
                elif self.plate=='V216' and 'projecting yoke' in name:
                    z+=15*ease((abs(x)-98)/63)
                    y*=1+.12*ease((abs(x)-90)/74)
                elif self.plate=='V216' and 'full sleeve' in name:
                    x*=1-.04*ease((z-630)/85)
                    y*=1-.12*ease((z-630)/85)
                elif self.plate=='V216' and 'vented coat skirt' in name:
                    y*=1+.08*ease((485-z)/183)
                elif self.plate=='V316' and name in ('Left green fan','Dark pleated skirt'):
                    x*=1+.09*ease((503-z)/218)
                    y*=1+.18*ease((503-z)/196)
                elif self.plate=='V316' and name in ('Apron fringe','Embroidered birds','Diagonal bird apron'):
                    y-=40*ease((501-z)/139)
                elif self.plate=='V416' and 'slashed breeches' in name:
                    x*=1-.04*ease((z-290)/72)
                    y*=1-.12*ease((z-303)/72)
                elif self.plate=='V416' and name=='Right trailing mantle':
                    y+=32*ease((516-z)/321)
                    x-=15*ease((665-z)/124)
                else:
                    continue
                v.co=inv@(V((x,y,z))*self.unit)

    def bind(self):
        super().bind()
        if self.plate!='V116':return
        for obj in self.parts:
            if 'welted boot' in obj.name:
                self.sole=[obj.matrix_world@v.co/self.unit for v in obj.data.vertices]
            if 'lamellar row' not in obj.name:continue
            # The pattern lays out three equal sectors in drawing order.
            # Swing the last one clear of the calf on its own side hinge.
            d='.L' if obj.name.startswith('Left') else '.R'
            n=len(obj.data.vertices)
            assert n%3==0
            if d=='.L':
                ids=list(range(n//3))
                obj.vertex_groups['lamella'+obj.name[-1]+d].remove(ids)
                obj.vertex_groups.new(name='front'+obj.name[-1]+d).add(ids,1,'REPLACE')
            if obj.name.endswith('1'):continue
            ids=list(range(2*n//3,n))
            obj.vertex_groups['lamella'+obj.name[-1]+d].remove(ids)
            obj.vertex_groups.new(name='rear'+obj.name[-1]+d).add(ids,1,'REPLACE')

    def weights(self,name,p):
        x,y,z=p
        d='.R' if name.startswith('Right ') or x<0 and not name.startswith('Left ') else '.L'
        if name in ('Amber visor','Scar','Tall felt hat','Horse finial'):return {'head':1}
        if 'jade hoop' in name:return {'ear'+d:1}
        if 'lamellar row' in name:return {'lamella'+name[-1]+d:1}
        if 'belt pouch' in name or name in ('Studded waist belt','Breeches seat'):return {'hips':1}
        if 'vambrace' in name or 'turned cuff' in name:return {'forearm'+d:1}
        if 'guarded gauntlet' in name:return {'hand'+d:1}
        if any(k in name for k in ('pauldron','shoulder case')):return {'upper_arm'+d:1}
        if any(k in name for k in ('breastplate','back defence','shoulder strap')) or name in (
            'Breast clasps','Quilted throat guard','Standing collar','Piped collar',
            'Open collar','Panel of the two stallions','Yoke embroidery'):return {'chest':1}
        if name=='Riding coat':return {'chest':1}
        if 'moon half' in name:return {'moon'+d:1}
        if name=='Sapphire fringe':return mix('head','drops'+d,ease((951-z)/25))
        if 'projecting yoke' in name:return mix('chest','upper_arm'+d,.88*ease((abs(x)-63)/86))
        if 'vented coat skirt' in name:
            f=ease((504-z)/132)
            front=ease((53-y)/106)
            return {k:v for k,v in [('chest',1-f),('panel'+d,f*front),('vent'+d,f*(1-front))] if v>0}
        if name in ('Left green fan','Dark pleated skirt'):
            # Both selvedges are evaluated from the same spatial coordinates.
            # The opening crosses the green sector, not the centre of the body.
            left=ease((atan2(x*.8,-y)-.01)/1.2) if y<0 else ease((x+74)/148)
            front=ease((65-y)/130)
            f=ease((505-z)/113)
            parts=[('hips',1-f),('panel.L',f*front*left),('panel.R',f*front*(1-left)),('vent.R',f*(1-front))]
            return {k:v for k,v in parts if v>0}
        if name in ('Diagonal bird apron','Embroidered birds','Apron fringe'):
            return chain(['hips','sash','fringe'],(515-z)/113)
        if 'braided cuffs' in name:return super().weights(name+' sleeve',p)
        if 'stocking' in name:return mix('foot'+d,'shin'+d,ease((z-42)/45))
        if 'court shoe' in name:return {'foot'+d:1}
        if 'slashed breeches' in name:
            if z>=310:return mix('thigh'+d,'hips',ease((z-310)/77))
            return mix('shin'+d,'thigh'+d,ease((z-215)/92))
        if name=='Mantle clasp':return {'chest':1}
        if name=='Right trailing mantle':
            if z>=580:return mix('chest','mantle',ease((757-z)/138))
            if z>=340:return mix('mantle','train',ease((580-z)/239))
            return mix('train','hem',ease((340-z)/217))
        return super().weights(name,p)

    def animate(self):
        super().animate()
        if self.plate!='V116':return
        # The grounded knee carries the weight. Telescope the two lower
        # rows toward the belt with the last part of the descent.
        clip='action_V116_'+self.verb
        action=bpy.data.actions[clip]
        self.rig.animation_data.action=action
        self.rig.animation_data.action_slot=action.slots[0]
        for frame in range(65):
            t=frame/64
            lower=sin(pi*t)**2
            _,pose=self.motion(clip,t)
            travel=ease((lower-.24)/.76)
            for i,slide in ((2,16),(3,39)):
                name='lamella'+str(i)+'.R'
                bone=self.rig.pose.bones[name]
                lift=pose[name]@V((0,0,slide*travel*self.unit))
                bone.location=self.rest[name].inverted()@lift
                bone.keyframe_insert('location',frame=frame,group=name)
        self.rig.animation_data.action=None
        for bone in self.rig.pose.bones:bone.matrix_basis.identity()
        bpy.context.scene.frame_set(0)
        bpy.context.view_layer.update()

    def motion(self,clip,t):
        work=clip.startswith('action_')
        lower=sin(pi*t)**2 if work and self.plate=='V116' else 0
        rider=1-ease((t-.18)/.69) if work and self.plate=='V216' else 0
        slide=sin(pi*t)**2 if work and self.plate=='V216' else 0
        display=work and self.plate=='V316'
        parade=work and self.plate=='V416'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop' or display or parade
        turn=clip=='turn'
        p=t*tau*(2 if display or parade else 1)
        yaw=90*ease(t) if turn else -19*slide
        sway=sin(p)
        beats=sin(pi*t)**2
        lean=(9 if run else 4 if gait else 1)+12*lower+11*slide+5*rider
        delta=V((0,0,-4+1.6*sway))
        if gait:
            delta.x=14*cos(p)
            delta.z=(-24 if run else -15)-(8 if run else 5)*cos(2*p)
        if turn:
            delta.x=15*sin(p)
            delta.z-=21*beats
        if lower:
            delta+=V((-10,-20,-227.5))*lower
        if rider or slide:
            delta+=V((67*rider+52*slide,18*rider,92*rider-9*slide))
        glance=(23*sin(pi*t)**2 if parade else 16*slide)
        m={'hips':rot(z=yaw),
           'spine':rot(.54*lean+.8*sway,0,2.2*sway+3*slide),
           'chest':rot(.46*lean+.9*sin(p-.32),0,2.5*sway+7*slide),
           'neck':rot(-.35*lean+cos(p),0,2*sway+.35*glance),
           'head':rot(-.34*lean+sin(p-.55)+8*lower,0,(10 if turn else 2)*sway+.65*glance),
           'tail':rot(4*sin(p-.57),0,6*sin(p-.8))}
        if self.plate=='V216':
            # Move the stiff backing behind the gilded panel with the panel.
            # Fold through the low waist seam instead of the sternum.
            m['spine']=m['spine']@m['chest']
            m['chest']=rot()
        angles={}
        for s,d in SIDES:
            end=self.points['foot'+d].copy()
            phase=(p/tau+(.5 if s<0 else 0))%1
            q=tau*phase
            pole=.19
            sole=rot()
            if gait:
                span=(124 if run else 83)*{'V116':.85,'V216':.88,'V316':.77,'V416':.85}[self.plate]
                contact=.42 if run else .59
                if phase<contact:
                    end.y+=span*(2*phase/contact-1)
                else:
                    flight=(phase-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(61 if run else 42)*sin(pi*flight)**2
            if turn:
                step=max(0,min(1,2*t-(0 if s==1 else 1)))
                sole=rot(z=90*ease(step)-yaw)
                end=sole@end
                end.z+=40*sin(pi*step)**2
            if lower:
                if s<0:
                    heel=65*lower
                    end+=V((-18,196,0))*lower
                    end.z=max((64-v.z)*cos(radians(heel))-v.y*sin(radians(heel)) for v in self.sole)
                    sole=rot(x=heel)
                    pole=.19-.14*lower
                else:
                    end+=V((60,-157,0))*lower
                    pole+=.31*lower
            lift=0
            if rider or slide:
                lift=rider if s>0 else 1-ease((t-.42)/.51)
                end+=V((delta.x+s*(38*lift+10*slide),-76*lift+89*slide*(s<0),178*lift+41*slide))
                pole+=.12*lift
            a,b,c=self.leg(d,delta,end,V((s*pole,-1,-1.7*lower if s<0 else 0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angles[d]=degrees(a.to_euler().x)
            swing=(24 if run else 13)*cos(q) if gait else 2*sin(q)
            spread=10
            elbow=(24 if run else 8)+(5 if gait else 1)*sin(q)
            if lower:
                swing-=(34 if s>0 else 17)*lower
                spread+=10*lower
                elbow+=24*lower
            if rider or slide:
                swing-=29*rider+19*slide
                spread+=11*slide
                elbow+=32*rider
            if display:
                spread+=13*beats
                elbow+=13*beats
            if self.plate=='V416' and s<0:
                swing=.22*swing-3
                spread=2
                elbow*=.59
            roll=(4 if gait else 2)*sin(q-.2)
            m['upper_arm'+d]=rot(swing,-s*spread)
            m['forearm'+d]=rot(-elbow,0,-s*.42*roll)
            m['hand'+d]=rot(1.5*sin(q),0,-s*.58*roll)
            for k,amount in enumerate((.26,.68),1):
                m['upper_arm_twist'+str(k)+d]=rot(z=-s*.18*roll*amount)
                m['forearm_twist'+str(k)+d]=rot(z=-s*.5*roll*amount)
            m['ear'+d]=rot(1.5*sin(q-.65),s*2*sin(p-.4),0)
            if self.plate=='V116':
                for i,follow in enumerate((.70,.90,.98),1):
                    m['lamella'+str(i)+d]=Q().slerp(a,follow)@rot(.78*sin(q-.32*i),-s*1.6)
                    if s>0:
                        m['lamella'+str(i)+d] @= rot(z=18*lower)
                        m['front'+str(i)+d]=rot(z=25*lower)
                    if i>=2:
                        flex=ease((degrees(b.angle)-23)/43)
                        m['rear'+str(i)+d]=rot((17 if i==2 else 24)*flex,0,-s*(33 if i==2 else 42)*flex)
            if self.plate=='V216':
                m['moon'+d]=rot(0,0,-s*(4*rider+11*slide))
                m['drops'+d]=rot(5*sin(p-.37),s*2*cos(p-.64))
                m['panel'+d]=rot(min(0,angles[d])*.88-2+sin(q-.7),-s*(2+9*lift+4*slide))
                m['vent'+d]=rot(max(0,angles[d])*.55+4+1.5*sin(q-.96),-s*(2+8*lift+6*slide))
        if self.plate=='V316':
            front=min(0,min(angles.values()))
            opening=(8+7*cos(p-.32)) if display else (3+2*cos(p-.32) if gait else 1)
            for s,d in SIDES:
                m['panel'+d]=rot(front*.67-2+sin(p-.71),-s*opening)
            m['vent.R']=rot((12 if run else 7 if gait else 2)+1.2*sin(p-.97))
            m['sash']=rot(front*.86-4+sin(p-.52),3+cos(p-.4))
            m['fringe']=rot(-3+2*sin(p-.84),3*cos(p-.8))
        if self.plate=='V416':
            m['mantle']=rot(-.72*lean+2*sin(p-.36),3.7+.8*cos(p))
            m['train']=rot((14 if run else 10 if gait else 7)+3*sin(p-.84),4+1.4*cos(p-.7))
            m['hem']=rot(z=yaw-8-4*sin(p-1.1)-(7*beats if parade else 0))
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Variation(plate)
        rig.animate()
        rig.save()
