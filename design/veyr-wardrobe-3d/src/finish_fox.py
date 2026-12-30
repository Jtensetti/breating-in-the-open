"""Rig the four adult Foxfolk men on copies of the edited, continuous base meshes.
Run from the wardrobe studio via Blender in background mode. Pass plate IDs after --.
"""
from pathlib import Path
import math
from math import sin, cos, pi, tau, radians, sqrt
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT = Path(__file__).resolve().parents[1]
# Drawing units per 910 high figure. Boot, wrist, upper sleeve, tail tip and sweep.
FIT = {'712': (71,149,0,82,193,'ledge'), '722': (67,160,7,79,180,'mount'),
       '732': (69,154,2,105,187,'wheel'), '742': (55,167,-5,101,193,'reap')}
SIDES = ((1,'.L'),(-1,'.R'))


def ease(x):
    t = min(1., max(0.,x))
    return t*t*(3-2*t)


def mix(a, b, t):
    if t <= 0: return {a:1.}
    if t >= 1: return {b:1.}
    return {a:1-t, b:t}


def chain(names, p):
    i = max(0,min(int(p),len(names)-2))
    return mix(names[i],names[i+1],p-i)


def rot(x=0,y=0,z=0):
    return Q((0,0,1),radians(z)) @ Q((0,1,0),radians(y)) @ Q((1,0,0),radians(x))


class Fox:
    fits = FIT

    def __init__(self, plate):
        self.plate = plate
        self.stance,self.reach,self.girth,self.tip,self.back,self.verb = self.fits[plate]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        root = bpy.data.objects[plate]
        self.parts = list(root.children)
        self.unit = max((ob.matrix_world@v.co).z for ob in self.parts for v in ob.data.vertices)/910
        self.root = root
        arm = bpy.data.armatures.new('Foxfolk')
        self.rig = bpy.data.objects.new('Climber' if plate=='712' else 'Foxfolk',arm)
        root.users_collection[0].objects.link(self.rig)
        self.rig.parent = root
        self.rig['motion_owner'] = 'baked'
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points = {}
        def bone(name, parent, a, b):
            joint = arm.edit_bones.new(name)
            joint.head, joint.tail = V(a)*self.unit,V(b)*self.unit
            if parent:
                joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,2,469),(0,0,545))
        bone('spine','hips',(0,0,545),(0,-3,620))
        bone('chest','spine',(0,-3,620),(0,0,721))
        bone('neck','chest',(0,0,721),(0,-4,783))
        bone('head','neck',(0,-4,783),(0,0,867))
        bone('Seat','hips',(0,45,421),(0,45,441))
        for s,d in SIDES:
            g=self.girth
            wrist=(s*self.reach,-19,461)
            shoulder=(s*(87+g),0,702)
            elbow=(s*(121+g),4,596)
            bone('shoulder'+d,'chest',(s*24,0,710),shoulder)
            bone('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            bone('forearm'+d,'upper_arm'+d,elbow,wrist)
            bone('hand'+d,'forearm'+d,wrist,(s*self.reach,-25,392))
            bone('Grip'+d[1:],'hand'+d,(s*(self.reach-9),-30,413),(s*(self.reach-9),-54,413))
            knee=(s*59,-6,273)
            ankle=(s*self.stance,0,57)
            bone('thigh'+d,'hips',(s*49,2,465),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+10),-66,16))
            bone('toe'+d,'foot'+d,(s*(self.stance+10),-66,16),(s*(self.stance+16),-104,13))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*33,0,837),(s*41,4,874))
            bone('ear_tip'+d,'ear'+d,(s*41,4,874),(s*54,7,910))
            bone('panel'+d,'hips',(s*50,0,523),(s*64,-42,415))
            bone('hem'+d,'panel'+d,(s*64,-42,415),(s*78,-61,300))
            bone('vent'+d,'hips',(s*56,53,520),(s*80,88,356))
        if self.plate=='712':
            bone('belt_slide','hips',(0,0,531),(0,0,551))
            bone('coil','belt_slide',(84,-64,531),(91,-64,466))
        else:
            bone('sash','hips',(85,-10,539),(98,-14,407))
        self.accessories(bone)
        path=[(0,58,503),(0,105,479),(0,144,430),(0,167,383),
              (0,self.back-10,318),(0,self.back,239),(0,self.back-6,165),(0,self.back-25,self.tip)]
        self.tail=['brush_%02d'%i for i in range(7)]
        for i,name in enumerate(self.tail):
            bone(name,self.tail[i-1] if i else 'hips',path[i],path[i+1])
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def accessories(self,bone):
        pass

    def weights(self,name,p):
        x,y,z=p
        u=abs(x)
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if 'cupped ear' in name:
            return chain(['head','ear'+d,'ear_tip'+d],(z-836)/33+.45)
        if name=='Guard hair and throat':
            return chain(['chest','neck','head'],(z-722)/32)
        if 'muzzle' in name or 'gaze' in name: return {'head':1}
        if 'brush' in name:
            levels=[505,475,429,378,314,238,156]
            i=next((k for k in range(6) if z>=levels[k+1]),5)
            return chain(self.tail,i+(levels[i]-z)/(levels[i]-levels[i+1]))
        if 'coil' in name: return {'coil':1}
        if 'rolled shirt cuff' in name: return {'forearm'+d:1}
        if 'paw' in name: return {'hand'+d:1}
        # The second lapel shares a section with the left cuff studs in 722.
        if 'boot and cuff' in name and z>620: return {'chest':1}
        if 'boot and cuff' in name and z>400: return {'forearm'+d:1}
        if 'boot' in name or 'gaiter' in name:
            return mix('foot'+d,'shin'+d,ease((z-48)/53))
        if 'trousers' in name or 'knee shield' in name:
            if z>=350:
                return mix('hips','thigh'+d,ease((480-z)/88)*ease(u/32))
            return mix('shin'+d,'thigh'+d,ease((z-236)/78))
        if 'shoulder mantle' in name:
            return mix('chest','upper_arm.R',ease((u-55)/77)*ease((754-z)/79))
        if 'continuous sleeves' in name:
            # Arm rings leave the torso through the oblique armhole at row 641.
            if self.sleeve:
                if z<548: return mix('hand'+d,'forearm'+d,ease((z-451)/32))
                if z<636: return mix('forearm'+d,'upper_arm'+d,ease((z-564)/64))
                return mix('chest','upper_arm'+d,ease((u-58-self.girth)/41))
        if any(k in name for k in ('jacket point','skirt','apron','lower tunic','shingle',
                                     'feather grass','vented jacket')):
            if 'vented jacket' in name:
                if y>=30: return mix('hips','vent'+d,ease((535-z)/103))
                return mix('hips','panel'+d,ease((536-z)/55))
            if 'riding skirt' in name or 'feather grass' in name:
                follow=ease((535-z)/103)
                rear=ease((y-10)/90)
                return {k:v for k,v in [('hips',1-follow),('panel'+d,follow*(1-rear)),('vent'+d,follow*rear)] if v>0}
            if 'back apron' in name or y>35:
                return mix('hips','vent'+d,ease((535-z)/103))
            if z>423:
                return mix('hips','panel'+d,ease((534-z)/93))
            return mix('panel'+d,'hem'+d,ease((423-z)/78))
        if 'silk ends' in name: return mix('hips','sash',ease((538-z)/60))
        if 'belt' in name.lower() or 'waist' in name or 'sash' in name: return {'hips':1}
        return chain(['hips','spine','chest'],(z-536)/64)

    def bind(self):
        for ob in self.parts:
            mesh=ob.data
            transform=ob.matrix_world.copy()
            if 'vented jacket' in ob.name or 'rain shingle' in ob.name:
                # Reserve ease over the apron and under-tunic. Keep the waistband fixed.
                for v in mesh.vertices:
                    pt=transform@v.co/self.unit
                    margin=1+(.11*ease((541-pt.z)/54) if self.plate=='732' else .035*ease((572-pt.z)/92))
                    v.co=transform.inverted()@(V((pt.x*margin,pt.y*margin,pt.z))*self.unit)
            weights=[]
            for v in mesh.vertices:
                # The tunic starts with 13 torso rings less 18 unused armhole vertices.
                self.sleeve=v.index>=13*24-18
                weights.append(self.weights(ob.name,transform@v.co/self.unit))
            # Do not let the hardware shear. Bind each individual connected metal island.
            hardware=set()
            for face in mesh.polygons:
                if mesh.materials[face.material_index].name=='Hardware':
                    hardware.update(face.vertices)
            if hardware:
                edges={i:[] for i in hardware}
                for edge in mesh.edges:
                    i,j=edge.vertices
                    if i in edges and j in edges:
                        edges[i].append(j)
                        edges[j].append(i)
                while hardware:
                    island=[hardware.pop()]
                    for i in island:
                        for j in edges[i]:
                            if j in hardware:
                                hardware.remove(j)
                                island.append(j)
                    total={}
                    for i in island:
                        for k,w in weights[i].items():total[k]=total.get(k,0)+w
                    for i in island:weights[i]={max(total,key=total.get):1}
            groups={}
            for i,ws in enumerate(weights):
                for joint,w in ws.items():
                    if joint not in groups: groups[joint]=ob.vertex_groups.new(name=joint)
                    groups[joint].add([i],w,'REPLACE')
            ob.parent=self.rig
            ob.matrix_world=transform
            ob.modifiers.new('Skin','ARMATURE').object=self.rig

    def leg(self,d,delta,ankle,pole):
        # Solve the two link chain in hip space. Aim the knee at its pole,
        # keep both heel and toe level, and avoid sideways scaling at full reach.
        a,b,c=[self.points[k+d] for k in ('thigh','shin','foot')]
        target=ankle-a-delta
        l,h=(b-a).length,(c-b).length
        r=min(target.length,l+h-.01)
        line=target.normalized()
        along=(r*r+l*l-h*h)/(2*r)
        bend=(pole-line*pole.dot(line)).normalized()
        knee=line*along+bend*sqrt(max(0,l*l-along*along))
        thigh=(b-a).rotation_difference(knee)
        shin=(c-b).rotation_difference(line*r-knee)
        return thigh,thigh.inverted()@shin,shin.inverted()

    def motion(self,clip,t):
        cut=getattr(self,'cut',self.plate)
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        action=clip.startswith('action_')
        p=t*tau
        push=sin(pi*t)**2 if action else 0
        lean=0
        yaw=0
        delta=V((0,0,-5))
        if gait:
            lean=(12 if run else 5)+1.4*sin(2*p)
            delta.x=9*cos(p)
            delta.z=(-24 if run else -16)-(9 if run else 6)*cos(p*2)
        elif turn:
            yaw=90*ease(t)
            delta.z-=16*sin(pi*t)**2
            delta.x=15*sin(p)
        elif action:
            lean={'712':14,'722':22,'732':17,'742':61}[cut]*push
            delta.z-=push*{'712':23,'722':55,'732':140,'742':45}[cut]
            delta.x=push*{'712':-16,'722':32,'732':0,'742':6}[cut]
        else:
            delta.z+=2.5*sin(p)
        beat=(1.8 if gait else .55)
        motion={'hips':rot(z=yaw),'spine':rot(x=.54*lean+beat*sin(p),z=3.1*sin(p)),
                'chest':rot(x=.46*lean+beat*sin(p-.35),z=2.2*sin(p)),
                'neck':rot(x=-.34*lean+1.6*cos(p),z=4*sin(p)),
                'head':rot(x=-.32*lean+1.7*sin(p-.6),z=(11 if turn else 3)*sin(p))}
        for s,d in SIDES:
            moving=(t+(.5 if s==-1 else 0))%1
            q=moving*tau
            end=self.points['foot'+d].copy()
            outward=.11
            if gait:
                span=136 if run else 94
                contact=.36 if run else .54
                if moving<contact:
                    end.y+=span*(2*moving/contact-1)
                else:
                    flight=(moving-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(96 if run else 52)*sin(pi*flight)**2
                end.x-=s*10
            if turn:
                # The leading boot lifts first. The trailing boot then closes the turn.
                phase=min(1.,max(0.,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(phase)-yaw)@end
                end.z+=39*sin(pi*phase)**2
            if action:
                if cut=='712' and s==1:
                    end+=V((86,-149,203))*push
                    outward+=.51*push
                if cut=='722':
                    end+=V((s*(93 if s<0 else 41),-82 if s>0 else 28,136 if s<0 else 0))*push
                    outward+=.42*push
                if cut=='732':
                    end+=V((s*102,-105,0))*push
                    outward+=.83*push
                if cut=='742':
                    end.x+=s*26*push
            a,b,c=self.leg(d,delta,end,V((s*outward,-1,0)))
            if turn:
                c=c@rot(z=90*ease(phase)-yaw)
            motion.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            stride=(31 if run else 20)*cos(q) if gait else 3*sin(q)
            arm=stride-push*{'712':27 if s<0 else -8,'722':43,'732':50,'742':9}[cut]
            elbow=(32 if run else 10)+(9 if gait else 2)*sin(q)
            elbow+=push*{'712':22,'722':16,'732':24,'742':12}[cut]
            open_arm=(13 if cut in ('722','742') else 9)+4*push
            motion['upper_arm'+d]=rot(arm,-s*open_arm,0)
            motion['forearm'+d]=rot(-elbow,0,-s*push*(31 if cut=='732' else 10))
            motion['hand'+d]=rot(2*sin(q),0,-s*8*push)
            motion['ear'+d]=rot(4*sin(q-.65),s*3*sin(p-.4),0)
            motion['ear_tip'+d]=rot(5*sin(q-1.1))
            # Split the front leaves over each thigh. Leave clearance behind the tail root.
            blend={'712':.38,'722':.89,'732':.98,'742':.85}[cut]
            motion['panel'+d]=Q().slerp(a,blend)@rot(1.7*sin(q-.44),-s*2,0)
            if cut=='722':
                motion['panel'+d]=a@rot(-4,-s*4)
            if cut=='742':
                motion['panel'+d]=Q().slerp(a,.57)@rot(-1,-s*2,0)
            motion['hem'+d]=rot(2.4*sin(q-1.05),s*1.6*cos(q))
            motion['vent'+d]=rot(-4+2*sin(q-.63),-s*1.2)
            if cut=='722':
                motion['vent'+d]=rot(7+7*push,-s*(3+19*push))
            if cut=='732':
                motion['vent'+d]=rot(1+sin(q-.63),-s*1.2)
                if run:
                    motion['hem'+d]=rot(-8+2*sin(q-1.05),s*cos(q))
                    motion['panel'+d]=a@rot(-4,-s*3)
        if cut=='712':
            motion['belt_slide']=rot(z=51*ease(push*1.25)+(16 if run else 0))
            motion['coil']=rot(3*sin(p-.3),-7,0)
        else:
            motion['sash']=rot(5*sin(p-.73),-5*cos(p-.24),2*sin(p))
        for i,k in enumerate(self.tail):
            lift={'712':20,'722':38,'732':21,'742':40}[cut]*push
            side=6*sin(p-.42*i) if cut=='732' else 3*sin(p-.39*i)
            motion[k]=rot((lift+(16 if run else 5)+4*cos(2*p-.4*i))/7,side,0)
        return delta,motion

    def animate(self):
        for clip,duration in [('idle-loop',72),('walk-loop',30),('run-loop',20),
                              ('turn',36),('action_'+self.plate+'_'+self.verb,64)]:
            action=bpy.data.actions.new(clip)
            action.use_fake_user=True
            self.rig.animation_data.action=action
            last={}
            for frame in range(0,duration+1):
                delta,pose=self.motion(clip,frame/duration)
                hips=self.rig.pose.bones['hips']
                hips.location=self.rest['hips'].inverted()@(delta*self.unit)
                hips.keyframe_insert('location',frame=frame,group='hips')
                for name,r in pose.items():
                    joint=self.rig.pose.bones[name]
                    joint.rotation_mode='QUATERNION'
                    q=self.rest[name].inverted()@r@self.rest[name]
                    if name in last and last[name].dot(q)<0: q.negate()
                    last[name]=q
                    joint.rotation_quaternion=q
                    joint.keyframe_insert('rotation_quaternion',frame=frame,group=name)
            self.rig.animation_data.action=None
            for joint in self.rig.pose.bones:joint.matrix_basis.identity()
        bpy.context.scene.frame_set(0)
        bpy.context.view_layer.update()

    def save(self):
        out=ROOT/'rigged'
        out.mkdir(exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in self.parts+[self.rig,self.root]:ob.select_set(True)
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.export_scene.gltf(filepath=str(out/(self.plate+'.glb')),export_format='GLB',
            use_selection=True,export_yup=True,export_extras=True,export_cameras=False,
            export_lights=False,export_skins=True,export_animations=True,
            export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
            export_optimize_animation_size=True,export_reset_pose_bones=True)


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        fox=Fox(plate)
        fox.animate()
        fox.save()
