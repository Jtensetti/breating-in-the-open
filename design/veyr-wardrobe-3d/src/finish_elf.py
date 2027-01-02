"""Rig the four Willowmere children. Run as a Blender script with plate IDs after --.

Reuse the shared GLB exporter, rigid island binding and two-link leg solver
from the Foxfolk pass. This body, its motions and its cloth controls are child-specific.
"""
from pathlib import Path
import sys
from math import sin, cos, pi, tau, sqrt
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, SIDES, rot, ease, mix, chain

# Raw plate heights before scaling, ankle and wrist offsets, verb.
FIT = {'113':(1.26,50,153,'gust'), '123':(1.31,55,146,'lean'),
       '133':(1.215,57,150,'scoop'), '143':(1.29,54,143,'climb')}


class Child:
    bind = Fox.bind
    leg = Fox.leg
    save = Fox.save

    def __init__(self, plate):
        self.plate=plate
        h,self.stance,self.reach,self.verb = FIT[plate]
        self.unit=h/910
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=bpy.data.objects[plate]
        self.parts=list(self.root.children)
        # The panel builder emits the trunk first, followed by two sets of
        # 24 contiguous sleeve, wrist and palm rings of 16 vertices each.
        self.arm_rows={}
        body=bpy.data.objects['Joined shoulders sleeves wrists and palms']
        assert len(body.data.vertices)==294+2*384
        for i,v in enumerate(body.data.vertices):
            if i>=294:
                p=body.matrix_world@v.co/self.unit
                self.arm_rows[tuple(p)]=((i-294)%384)//16
        arm=bpy.data.armatures.new('Willowmere')
        self.rig=bpy.data.objects.new('Willowmere',arm)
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
        if plate=='113':
            bone('cape_front','hips',(0,-102,628),(0,-130,339))
        if plate in ('113','143'):
            bone('cape_back','hips',(0,102,628),(0,130,339))
        for s,d in SIDES:
            shoulder=(s*89,0,671)
            elbow=(s*128,0,562)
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
            bone('ear'+d,'head',(s*48,4,807),(s*88,9,814))
            bone('ear_tip'+d,'ear'+d,(s*88,9,814),(s*122,51,819))
            if plate!='133':
                prev='head'
                for i in range(5):
                    name='braid%d'%i+d
                    bone(name,prev,(s*53,-23-i*20,776-i*45),(s*55,-43-i*20,731-i*45))
                    prev=name
                bone('panel'+d,'hips',(s*51,-53,533),(s*62,-76,412))
                bone('hem'+d,'panel'+d,(s*62,-76,412),(s*76,-87,306))
                bone('vent'+d,'hips',(s*48,58,514),(s*67,88,361))
                if plate!='143':
                    bone('shirt'+d,'hips',(s*41,-49,489),(s*48,-64,374))
            if plate in ('113','143'):
                bone('cape'+d,'chest',(s*76,0,707),(s*132,2,570))
                bone('cape_end'+d,'cape'+d,(s*132,2,570),(s*99,28,400))
                if plate=='113':
                    bone('mitten'+d,'cape_front',(s*12,-115,503),(s*73,-140,424))
        if plate=='133':
            for i in range(4):
                bone('apron%d'%i,'hips' if i==0 else 'apron%d'%(i-1),
                     (0,-81-6*i,534-i*56),(0,-87-6*i,478-i*56))
            for s,d in SIDES:
                bone('corner'+d,'apron3',(s*95,-72,327),(s*100,-73,315))
            self.corners=[]
            bone('apron_back','hips',(0,81,534),(0,99,364))
        elif plate!='113':
            bone('sash','hips',(0,-70,546),(0,-109,353))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in arm.bones}
        # Reserve ease for the moving sleeves under both cape wings.
        for ob in self.parts:
            if self.plate in ('113','143') and 'plait and tie' in ob.name:
                # Leave room for the strap under each braid at head turn.
                transform=ob.matrix_world.copy()
                for v in ob.data.vertices:
                    p=transform@v.co/self.unit
                    if self.plate=='113':
                        p.y-=45*ease((775-p.z)/50)-23*ease((694-p.z)/109)
                    else:
                        p.y-=13*ease((698-p.z)/55)
                    v.co=transform.inverted()@(p*self.unit)
            if ob.name not in ('Pointed school cape','Diagonal rain cape','Reed embroidery'):
                continue
            transform=ob.matrix_world.copy()
            for v in ob.data.vertices:
                p=transform@v.co/self.unit
                margin=ease((abs(p.x)-58)/84)*ease((724-p.z)/92)
                p.x*=1+.04*margin
                p.y*=1+.20*margin
                v.co=transform.inverted()@(p*self.unit)
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name.startswith('Joined shoulders'):
            i=self.arm_rows.get(tuple(p))
            if i is not None:
                if i<3: return mix('chest','upper_arm'+d,(i+1)/3)
                if i<10: return mix('upper_arm'+d,'forearm'+d,ease((i-3)/4))
                return mix('forearm'+d,'hand'+d,ease((i-18)/4))
        if name.endswith('fingers'): return {'hand'+d:1}
        if 'boot and bindings' in name or 'clog and stocking' in name:
            if z<47: return mix('foot'+d,'toe'+d,ease((-y-58)/35))
            return mix('foot'+d,'shin'+d,ease((z-48)/48))
        if name.startswith('Joined seat'):
            if z>345: return mix('hips','thigh'+d,ease((469-z)/88)*ease(abs(x)/32))
            return mix('shin'+d,'thigh'+d,ease((z-220)/68))
        if name=='Neck': return chain(['chest','neck','head'],(z-708)/32)
        if 'tapered ear' in name:
            return chain(['head','ear'+d,'ear_tip'+d],(abs(x)-58)/36)
        if name.startswith(('Cheeks','Smile','Crown','Riding hat','Braided brim','Hood')):
            return {'head':1}
        if 'plait and tie' in name:
            if self.plate=='113' and z>739:
                return mix('head','chest',ease((783-z)/44))
            if self.plate!='113' and z>742:
                return mix('head','braid0'+d,ease((786-z)/44))
            w=chain(['braid%d'%i+d for i in range(5)],(742-z)/47)
            if self.plate=='113':
                # The hanging ends ride the cape while the roots turn with the hood.
                loose=.19*ease((739-z)/65)
                w={k:v*loose for k,v in w.items()}
                w['chest']=(1-loose)*(1-ease((711-z)/120))
                w['cape_front']=(1-loose)*ease((711-z)/120)
            return w
        if name in ('Pointed school cape','Diagonal rain cape','Reed embroidery','Y harness with paired falls'):
            # The long points must lift in opposite directions. Confine the
            # lateral shoulder lift to the wings so the centre strap stays narrow.
            point='cape_front' if y<0 else 'cape_back'
            center=ease((141-abs(x))/106) if y>0 or self.plate=='113' else 0
            if self.plate=='143' and y>0:
                center=max(center,ease((556-z)/160))
            lift=ease((719-z)/122)
            outer=lift*(1-center)
            end=ease((580-z)/140)
            return {k:v for k,v in [('chest',1-lift),(point,lift*center),
                   ('cape'+d,outer*(1-end)),('cape_end'+d,outer*end)] if v>0}
        if name=='Mittens and safety cords':
            return mix('cape_front','mitten'+d,ease((502-z)/45))
        if name=='Front striped picking apron':
            w=chain(['hips']+['apron%d'%i for i in range(4)],(534-z)/56+.35)
            grip=ease((abs(x)-35)/62)*ease((416-z)/97)
            if grip>0:
                w={k:v*(1-grip) for k,v in w.items()}
                w['corner'+d]=grip
            return w
        if name=='Rear striped picking apron':
            return mix('hips','apron_back',ease((534-z)/70))
        if name=='Tied sash':
            return mix('hips','sash',ease((536-z)/54))
        if 'poppy at vent' in name:
            return {'vent'+d:1}
        if 'split coat hem' in name or 'soft linen' in name:
            if y>12: return mix('hips','vent'+d,ease((535-z)/95))
            if 'soft linen' in name: return mix('hips','shirt'+d,ease((510-z)/77))
            return chain(['hips','panel'+d,'hem'+d],(538-z)/123+.12)
        return chain(['hips','spine','chest'],(z-536)/64)

    def scoop(self,s,d,pose,t):
        """Fold the apron into a sling. Solve both wrists up to its moving edge."""
        catch=ease(min(t,1-t)/.26)
        fold=ease((min(t,1-t)-.23)/.25)
        hem=V((s*100,-70.735,315))
        orientation=Q()
        for i,angle in reversed(list(enumerate([-16,-38,-47,-48]))):
            name='apron%d'%i
            pose[name]=rot(x=angle*fold)
            at=self.points[name]
            hem=at+pose[name]@(hem-at)
            orientation=pose[name]@orientation
        a,b,c=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
        root=self.points['spine']
        neck=self.points['chest']
        frame=pose['spine']@pose['chest']
        shoulder=root+pose['spine']@(neck-root)+frame@(a-neck)
        palm=rot(x=-8*fold,y=s*6)
        wrist=hem-palm@V((-s*20.55,-22,-48))
        target=wrist-shoulder
        axis=target.normalized()
        l,m=(b-a).length,(c-b).length
        distance=min(target.length,l+m-.04)
        # Gather the two cloth corners to the fingers where a straight arm
        # would fall short. Keep the centre hanging to form the pocket.
        offset=(axis*distance-target)*catch
        corner='corner'+d
        local=self.rest[corner].inverted()@orientation.inverted()@offset
        self.corners.append((t,corner,local*self.unit))
        along=(l*l+distance*distance-m*m)/(2*distance)
        pole=V((s,.35,-.3))
        elbow=axis*along+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,l*l-along*along))
        upper=(b-a).rotation_difference(elbow)
        fore=(c-b).rotation_difference(axis*distance-elbow)
        for key,q in [('upper_arm',frame.inverted()@upper),('forearm',upper.inverted()@fore),
                      ('hand',fore.inverted()@palm)]:
            pose[key+d]=pose[key+d].slerp(q,catch)

    def animate(self):
        Fox.animate(self)
        if self.plate=='133':
            action=bpy.data.actions['action_133_scoop']
            self.rig.animation_data.action=action
            end=action.frame_range[1]
            for t,corner,location in self.corners:
                joint=self.rig.pose.bones[corner]
                joint.location=location
                joint.keyframe_insert('location',frame=round(t*end),group=corner)
            self.rig.animation_data.action=None
            self.rig.pose.bones['corner.L'].location=(0,0,0)
            self.rig.pose.bones['corner.R'].location=(0,0,0)
            bpy.context.view_layer.update()

    def motion(self,clip,t):
        phase=t*tau
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        action=clip.startswith('action_')
        p=sin(pi*t)**2 if action else 0
        gust=p if self.plate=='113' else 0
        riding=p if self.plate=='123' else 0
        climb=p if self.plate=='143' else 0
        scoop=p if self.plate=='133' else 0
        step=sin(phase)
        yaw=90*ease(t) if turn else 0
        lean=(8 if run else 3.5) if gait else 7*gust+34*riding+18*scoop+7*climb
        delta=V((5*step,-2,-7+1.9*sin(phase)))
        if gait:
            delta.z=(-24 if run else -15)-6*cos(2*phase)
        elif turn:
            delta.z-=12*sin(pi*t)**2
        else:
            delta.z-=9*gust+64*riding+28*scoop+12*climb
            delta.x-=9*climb
        head_yaw=29*gust-22*climb+(10 if turn else 3)*step
        pose={'hips':rot(z=yaw),'spine':rot(x=lean*.55+step,z=2*step),
              'chest':rot(x=lean*.45+.75*step,z=1.5*step),
              'neck':rot(x=-.35*lean+cos(phase),z=.32*head_yaw),
              'head':rot(x=-.32*lean+1.4*step,z=.68*head_yaw)}
        for s,d in SIDES:
            u=(t+(0 if s==1 else .5))%1
            q=tau*u
            end=self.points['foot'+d].copy()
            if gait:
                span=114 if run else 79
                support=.37 if run else .55
                if u<support:
                    end.y+=span*(2*u/support-1)
                else:
                    flight=(u-support)/(1-support)
                    end.y+=span*cos(pi*flight)
                    end.z+=(79 if run else 38)*sin(pi*flight)**2
            if turn:
                a=max(0,min(1,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(a)-yaw)@end
                end.z+=36*sin(pi*a)**2
            end+=V((s*83,-66,32))*riding
            if s==1: end+=V((8,-141,146))*climb
            thigh,shin,foot=self.leg(d,delta,end,V((s*(.12+.66*riding),-1,0)))
            if turn: foot=foot@rot(z=90*ease(a)-yaw)
            pose.update({'thigh'+d:thigh,'shin'+d:shin,'foot'+d:foot})
            stride=(24 if run else 16)*cos(q) if gait else 2*sin(q)
            pose['upper_arm'+d]=rot(stride-27*riding+s*14*climb,-s*(8+5*gust+7*riding))
            pose['forearm'+d]=rot(-((31 if run else 9)+4*sin(q))-17*riding-5*climb)
            pose['hand'+d]=rot(3*sin(q-.5),s*3*sin(q))
            pose['ear'+d]=rot(0,s*.65*sin(q-.5),.75*sin(q-.8))
            pose['ear_tip'+d]=rot(-3*sin(q-.74),s*(2*sin(q-.82)+4*gust),s*3*gust)
            if self.plate=='133':
                pose['apron_back']=rot(2*sin(phase-.9)-3*scoop)
                if action: self.scoop(s,d,pose,t)
                else:
                    for i in range(4):
                        pose['apron%d'%i]=rot(-((8 if run else 4) if gait else 0)+1.4*sin(2*phase-.6*i))
                continue
            for i in range(5):
                lag=phase-.4*i
                pose['braid%d'%i+d]=rot(-2.1*sin(lag)-3*riding,1.3*sin(lag-.4)+gust*2,
                                          -head_yaw*(.14 if i<3 else .05))
            pose['panel'+d]=Q().slerp(thigh,.75)@rot(-1.5*sin(q-.5),-s*2)
            pose['hem'+d]=rot(2.5*sin(q-.87),-s*1.4*cos(q))
            pose['vent'+d]=rot(4+3*sin(q-.9),-s*3)
            if self.plate!='143':
                pose['shirt'+d]=Q().slerp(thigh,.88)@rot(-11*riding+2*sin(q-.9),s*2)
            if self.plate!='123':
                stroke=.85*stride
                pose['cape'+d]=rot(stroke+1.7*sin(phase-.3)+gust*4,-s*(6+10*gust),-2*gust)
                pose['cape_end'+d]=rot((4 if run else 2)*sin(phase-.85)+4*gust,-s*3*gust)
                trail=(9 if run else 6) if gait else 6 if turn else 0
                base=11 if self.plate=='143' else 4
                pose['cape_back']=rot(base+trail+1.3*sin(phase-.8)+19*gust+8*climb)
                if self.plate=='113':
                    pose['cape_front']=rot(-5-1.6*trail+1.3*sin(phase-.2)-6*gust)
                    pose['mitten'+d]=rot(-4+3*sin(q-.9),-s*(2+2*gust))
        if self.plate=='143':
            # Sash falls over the left split panel. Keep its narrow fringes
            # out in front of the lifted knee throughout the high step.
            pose['sash']=pose['panel.L']@rot(-9+2*sin(phase-1.1),2*sin(phase-.3))
        elif self.plate=='123':
            pose['sash']=rot(-6+3*sin(phase-1.1),4*sin(phase-.3))
        return delta,pose


def check_contact(plate):
    """Check cape layers, the pommel proxy or finger reach after re-import."""
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(plate+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    for track in rig.animation_data.nla_tracks:
        track.mute=True
    if plate in ('113','143'):
        cape='Pointed school cape' if plate=='113' else 'Diagonal rain cape'
        targets=['Joined shoulders sleeves wrists and palms','Joined seat and gathered legs']
        for side in ('Left ','Right '):
            targets.extend([side+'split coat hem',side+'plait and tie'])
            if plate=='113':
                targets.append(side+'soft linen shirttail')
        for action in bpy.data.actions:
            rig.animation_data.action=action
            rig.animation_data.action_slot=action.slots[0]
            for frame in range(round(action.frame_range[1])+1):
                scene.frame_set(frame)
                graph=bpy.context.evaluated_depsgraph_get()
                # These skinned parts use the same local space.
                def local(name):
                    part=bpy.data.objects[name].evaluated_get(graph)
                    assert part.matrix_world==bpy.data.objects[cape].matrix_world
                    return BVHTree.FromObject(part,graph)
                cloak=local(cape)
                for target in targets:
                    assert not cloak.overlap(local(target)), (plate,action.name,frame,target)
            print(plate,action.name,'cape layers clear')
        return
    action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    gaps=[]
    for frame in range(round(action.frame_range[1])+1):
        scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get()
        def surface(name):
            part=bpy.data.objects[name].evaluated_get(graph)
            points=[part.matrix_world@v.co for v in part.data.vertices]
            faces=[tuple(t.vertices) for t in part.data.loop_triangles]
            return BVHTree.FromPolygons(points,faces,all_triangles=True),points
        if plate=='123':
            # Fitting gauge only. This is not a measured saddle from the game.
            center=rig.matrix_world@rig.pose.bones['Seat'].head+V((0,-.220,.170))
            loops,_=surface('Loop fastenings')
            gaps.append(loops.find_nearest(center)[-1]-.035)
        elif plate=='133':
            apron,_=surface('Front striped picking apron')
            for side in ('Left','Right'):
                hand,points=surface(side+' fingers')
                assert not hand.overlap(apron), (plate,frame,side)
                if 17<=frame<=47:
                    gaps.append(min(apron.find_nearest(v)[-1] for v in points))
        else:
            raise ValueError('Contact gauges cover 123 and 133')
    print(f'{plate} gap range {min(gaps)*1000:.2f} to {max(gaps)*1000:.2f} mm')
    assert min(gaps)>0 and (plate!='133' or max(gaps)<.003)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args and args[0]=='--check-contacts':
        for plate in args[1:] or FIT:
            check_contact(plate)
    else:
        for plate in args:
            elf=Child(plate)
            elf.animate()
            elf.save()
