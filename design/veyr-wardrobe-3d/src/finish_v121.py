"""Signal Light Operator: fit a serviceable pocket and articulated prosthesis to V121.

Blender in background: -P src/finish_v121.py -- V121. Static study is not saved.
"""
from pathlib import Path
from math import sin,cos,pi,tau
from functools import lru_cache
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, SIDES, rot, ease, mix, chain
from finish_quay import tailor

@lru_cache(None)
def spring(frames):
    x=v=0.; result=[]
    n=4*frames
    for i in range(13*n+1):
        p=i*tau/n
        if i>=12*n and i%4==0: result.append(x)
        v+=(20*sin(p-.5)-9*v-60*x)/120
        x+=v/120
    return result

class Operator(Fox):
    plate='V121'
    verb='switch_lead'
    def __init__(self):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend/V121.blend'),load_ui=False,use_scripts=False)
        self.root=bpy.data.objects[self.plate]
        self.parts=list(self.root.children)
        self.unit=max((o.matrix_world@v.co).z for o in self.parts for v in o.data.vertices)/901
        self.build_pocket()
        self.fit()
        tailor(self.parts,self.plate)
        arm=bpy.data.armatures.new('Signal operator')
        self.rig=bpy.data.objects.new('Signal operator',arm)
        self.rig.parent=self.root
        self.root.users_collection[0].objects.link(self.rig)
        self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(n,parent,a,b):
            j=arm.edit_bones.new(n)
            j.head,j.tail=V(a)*self.unit,V(b)*self.unit
            if parent:j.parent=arm.edit_bones[parent]
            self.points[n]=V(a)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,0,460),(0,0,542))
        bone('spine','hips',(0,0,542),(0,0,620))
        bone('chest','spine',(0,0,620),(0,0,722))
        bone('neck','chest',(0,0,722),(0,0,795))
        bone('head','neck',(0,0,795),(0,0,875))
        bone('Gaze','head',(0,-57,840),(0,-110,840))
        bone('Seat','hips',(0,20,415),(0,45,415))
        for s,d in SIDES:
            a,b,c=V((s*87,0,718)),V((s*121,-1,576)),V((s*158,-35,453))
            bone('shoulder'+d,'chest',(s*30,0,710),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,(s*162,-45,386))
            bone('Grip'+d[1:],'hand'+d,(s*163,-48,411),(s*163,-75,411))
            bone('thigh'+d,'hips',(s*52,0,462),(s*64,0,259))
            bone('shin'+d,'thigh'+d,(s*64,0,259),(s*69,0,68))
            bone('foot'+d,'shin'+d,(s*69,0,68),(s*79,-65,15))
            bone('toe'+d,'foot'+d,(s*79,-65,15),(s*82,-93,9))
            bone('Sole'+d,'foot'+d,(s*69,-30,0),(s*69,-60,0))
            bone('hem'+d,'thigh'+d,(s*64,0,314),(s*68,0,232))
        bone('cowl','chest',(0,12,727),(0,45,818))
        bone('lead','hips',(-20,-76,535),(-23,-78,468))
        bone('flap.L','thigh.L',self.at(0,-69,465),self.at(0,0,468))
        bone('PocketMouth','thigh.L',self.at(0,-30,463),self.at(0,-30,400))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={j.name:j.matrix_local.to_quaternion() for j in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def at(self,x,y,z):
        # Local flap axis lies along the angled mouth; original form is retained on other pockets.
        return V((110+x*cos(.24)-y*sin(.24),-53+x*sin(.24)+y*cos(.24),z))

    def build_pocket(self):
        old=bpy.data.objects['Left upper pocket']
        cloth=old.data.materials['Dyed surfaces']
        metal=old.data.materials['Hardware']
        self.parts.remove(old)
        bpy.data.objects.remove(old,do_unlink=True)
        def panel(name,verts,faces,colors,mats):
            mesh=bpy.data.meshes.new(name)
            mesh.from_pydata([self.at(*v)*self.unit for v in verts],[],faces);mesh.update()
            for mat in mats:mesh.materials.append(mat)
            uv=mesh.uv_layers.new()
            dye=mesh.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='CORNER')
            for poly in mesh.polygons:
                tone,idx=colors[poly.index]
                poly.material_index=idx
                for j in poly.loop_indices:dye.data[j].color=(*tone,1.)
            ob=bpy.data.objects.new(name,mesh)
            self.root.users_collection[0].objects.link(ob);ob.parent=self.root
            self.parts.append(ob)
        # 6-sided leather gusset, open at the mouth, with visible dark lining.
        outer=[(-43,0,467),(43,0,467),(43,-64,467),(-43,-64,467),
               (-39,0,380),(39,0,380),(39,-57,380),(-39,-57,380)]
        inner=[(-40,-3,467),(40,-3,467),(40,-61,467),(-40,-61,467),
               (-36,-3,383),(36,-3,383),(36,-54,383),(-36,-54,383)]
        faces=[(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0),(4,7,6,5)]
        back=[tuple(i+8 for i in f[::-1]) for f in faces]
        rims=[(j,(j+1)%4,(j+1)%4+8,j+8) for j in range(4)]
        panel('Left open upper pocket',outer+inner,faces+back+rims,
              [((.100,.067,.053),0)]*5+[((.043,.031,.027),0)]*5+[((.24,.15,.105),0)]*4,[cloth])
        # Hinged leather strip curved over the opening. The contact stud stays on the outer face.
        lid=[(-46,0,468),(46,0,468),(46,-69,465),(-46,-69,465),(-44,-69,434),(44,-69,434),
             (-42,-66,432),(42,-66,432),(-43,-64,463),(43,-64,463)]
        face=[(0,1,2,3),(3,2,5,4),(4,5,7,6),(6,7,9,8),(3,4,6,8),(2,9,7,5)]
        panel('Left pocket lid',lid,face,[((.151,.105,.086),0),((.18,.123,.093),0),((.24,.16,.11),0)]+[((.105,.075,.062),0)]*3,[cloth])
        # Small brass button as the reference's fastening.
        centre=V((0,-70,444))
        pts=[tuple(centre+V((5*cos(tau*j/10),-1.6,5*sin(tau*j/10)))) for j in range(10)]
        pts+=[(0,-73,444)]
        panel('Pocket lid stud',pts,[(i,(i+1)%10,10) for i in range(10)],[((.55,.32,.12),0)]*10,[metal])

    def fit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            for v in o.data.vertices:
                p=tr@v.co/self.unit
                s=1 if p.x>=0 else -1
                if name.endswith('culotte'):
                    # Increase inner seam clearance and ease around the lower thigh.
                    s=1 if name.startswith('Left') else -1
                    p.x=s*(64+(s*p.x-64)*.76)
                    p.y*=.89
                if name=='Cowl':
                    # Preserve lower crossing and flare the collar around the mask swing.
                    q=ease((p.z-758)/65)
                    p.x*=1+.17*q
                    p.y+=10*q*ease((p.y+20)/80)
                v.co=inv@(p*self.unit)

    def weights(self,name,p):
        d='.L' if name.startswith('Left ') else '.R'
        z=p.z
        if name in ('Ivory shell','Sight strip','Visor gasket') or name.endswith('lens'):return {'head':1}
        if name=='Nape and speckled head':return chain(['chest','neck','head'],(z-745)/35)
        if name=='Cowl':return mix('chest','cowl',ease((z-728)/94))
        if name in ('Rib knit','Reinforced crossing'):return chain(['hips','spine','chest'],(z-532)/75)
        if name=='Lead coil':return mix('hips','lead',ease((510-z)/52))
        if name=='Elbow pivot':return {'upper_arm.L':1}
        if name.endswith(' shoulder'):return mix('chest','upper_arm'+d,ease((abs(p.x)-66)/28))
        if name.endswith(' forearm'):
            return {'forearm'+d:1} if d=='.L' else mix('forearm'+d,'upper_arm'+d,ease((z-549)/30))
        if name.endswith((' palm',' digits')):return {'hand'+d:1}
        if name in ('Left pocket lid','Pocket lid stud'):return {'flap.L':1}
        if 'pocket' in name.lower():return {'thigh'+d:1}
        if name.endswith('culotte'):
            if z>=310:return mix('thigh'+d,'hips',ease((z-400)/100))
            return mix('hem'+d,'thigh'+d,ease((z-226)/84))
        if name.endswith('stocking'):return mix('foot'+d,'shin'+d,ease((z-74)/40))
        if name.endswith('boot'):return {'foot'+d:1}
        return {'hips':1}

    def arm_ik(self,d,target,pole):
        a,b,c=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
        l,h=(b-a).length,(c-b).length
        direction=(target-a).normalized()
        r=min((target-a).length,l+h-.1)
        along=(r*r+l*l-h*h)/(2*r)
        w=(pole-direction*pole.dot(direction)).normalized()
        elbow=direction*along+w*((max(0,l*l-along*along))**.5)
        upper=(b-a).rotation_difference(elbow)
        fore=(c-b).rotation_difference(direction*r-elbow)
        return upper,upper.inverted()@fore,fore

    def motion(self,clip,t):
        work=clip.startswith('action_'); run=clip=='run-loop'; gait=run or clip=='walk-loop'
        p=t*tau; dur={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36}.get(clip,64)
        spring_angle=spring(dur)[round(t*dur)]
        yaw=90*ease(t) if clip=='turn' else 0
        delta=V((0,0,-12 if work else -16+2*cos(p)))
        if gait:delta=V((4*cos(p),0,-(28 if run else 21)-4*cos(2*p)))
        # Watch the train from left to right with eye-level horizontal orientation.
        gaze=-15+30*ease(t) if work else 4*sin(p)
        pose={'hips':rot(z=yaw),'spine':rot(x=0 if work else 1.1*sin(p)),
              'chest':rot(),'neck':rot(),'head':rot(z=gaze),
              'cowl':rot(x=.6*spring_angle,y=.6*sin(p-.5)),
              'lead':rot(x=3*spring_angle)}
        # Pocket flap clears the opening before hand descent and closes afterward.
        opening=ease((t-.13)/.13)*ease((.87-t)/.13) if work else 0
        axis=V((cos(.24),sin(.24),0))
        pose['flap.L']=Q(axis,-1.74*opening)
        for s,d in SIDES:
            u=(t+(.5 if s<0 else 0))%1
            q=u*tau;foot=self.points['foot'+d].copy()
            if gait:
                span=58 if run else 41;contact=.42 if run else .56
                if u<contact:foot.y+=span*(2*u/contact-1)
                else:
                    f=(u-contact)/(1-contact);foot.y+=span*cos(pi*f)
                    foot.z+=(35 if run else 22)*sin(pi*f)**2
            a,b,c=self.leg(d,delta,foot,V((s*.12,-1,0)))
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            pose['hem'+d]=Q().slerp(b,.31)@rot(x=3*spring_angle)
            pose['upper_arm'+d]=rot(x=(11 if run else 7 if gait else 1.2)*cos(q),y=-s*13)
            pose['forearm'+d]=rot(x=-(5 if gait else 2))
            pose['hand'+d]=rot()
            if work and s>0:
                # Match the thigh-space aperture including its small IK-driven drift.
                mouth=self.at(0,-30,467)
                worldmouth=self.points['thigh.L']+a@(mouth-self.points['thigh.L'])
                final=worldmouth+V((-3,10,57))
                # Approach from forward and outboard, hover above hinge, then descend.
                start=self.points['hand.L']+V((30,-7,8))
                outside=start+V((30,0,0))
                high=V((208,-78,570))
                above=worldmouth+V((-3,10,101))
                r=min(t,1-t)
                if r<.08:dest=start.lerp(outside,ease(r/.08))
                elif r<.20:dest=outside.lerp(high,ease((r-.08)/.12))
                elif r<.33:dest=high.lerp(above,ease((r-.20)/.13))
                else:dest=above.lerp(final,ease((r-.33)/.15))
                aa,bb,cc=self.arm_ik(d,dest,V((1,.1,.2)))
                pose.update({'upper_arm'+d:aa,'forearm'+d:bb,'hand'+d:cc.inverted()})
        return delta,pose

if __name__=='__main__':
    rig=Operator()
    rig.animate()
    rig.save()
