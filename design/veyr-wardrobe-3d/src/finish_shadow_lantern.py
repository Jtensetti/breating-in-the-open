"""Animated copies of the three Shadowfolk traveller studies."""
from pathlib import Path
from math import sin, cos, pi, tau
import sys
import bpy
from mathutils import Vector as V, Matrix
from importlib import import_module

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_shadow_interim import Night
from finish_fox import SIDES, rot, ease, mix, chain
from shadow_lantern import FIT

STEP=148
RISE=67
VERB={'V104':'signal','V204':'stride','V404':'stair'}


def tailored_model(code):
    """Build the private motion cut without writing or reading a standing study."""
    import form
    from surface import prepare
    from shadow_lantern import sheer
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    prefix='lantern_' if code in FIT else 'paths_'
    import_module(prefix+code.lower()).build()
    group=bpy.data.collections.new(code+' work clothes')
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    prepare(parts)
    if code in ('V104','V112'):
        sheer(parts,code)
    root=bpy.data.objects.new(code,None)
    root['plate']=code
    group.objects.link(root)
    low=min(p.co.z for obj in parts for p in obj.data.vertices)
    for obj in parts:
        centre=sum((V(corner) for corner in obj.bound_box),V())/8
        obj.data.transform(Matrix.Translation(-centre))
        obj.parent=root
        obj.location=centre-V((0,0,low))
    bpy.context.view_layer.update()
    return root,parts


class Guardian(Night):
    fits=FIT
    verbs=VERB

    def __init__(self,plate):
        self.plate=plate
        self.verb=self.verbs[plate]
        self.stance,shoulder,elbow,wrist,self.waist,top,height=self.fits[plate]
        self.unit=height/top
        self.shoulder,self.elbow,self.wrist=695,590,454
        root,self.parts=tailored_model(plate)
        self.root=root
        arm=bpy.data.armatures.new('Shadowfolk')
        self.rig=bpy.data.objects.new('Shadowfolk',arm)
        self.rig['motion_owner']='baked'
        root.users_collection[0].objects.link(self.rig)
        self.rig.parent=root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        self.offsets=[]
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,70))
        bone('hips','root',(0,0,452),(0,0,522))
        bone('spine','hips',(0,0,522),(0,0,610))
        bone('chest','spine',(0,0,610),(0,0,710))
        bone('neck','chest',(0,0,710),(0,-2,770))
        bone('head','neck',(0,-2,770),(0,0,856))
        bone('Seat','hips',(0,18,408),(0,18,438))
        for s,d in SIDES:
            a=V((s*shoulder,-1,695))
            b=V((s*elbow,0,590))
            c=V((s*wrist,-36,454))
            bone('shoulder'+d,'chest',(s*29,0,704),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*self.stance,-5,270)
            ankle=(s*self.stance,0,53)
            bone('thigh'+d,'hips',(s*42,0,452),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-56,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-56,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
        self.controls(bone)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.fit()
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def controls(self,bone):
        if self.plate in ('V104','V204'):
            for s,d in SIDES:
                bone('panel'+d,'hips',(s*48,-53,512),(s*97,-90,299))
                bone('hem'+d,'panel'+d,(s*97,-90,299),(s*114,-115,75))
                bone('rear'+d,'hips',(s*48,56,509),(s*88,102,320))
                bone('edge'+d,'rear'+d,(s*88,102,320),(s*116,117,131))
                if self.plate=='V204':
                    bone('pearls'+d,'head',(s*43,-25,862),(s*51,-25,772))
            if self.plate=='V104':
                bone('collar','chest',(0,-74,686),(0,-79,742))
            else:
                bone('bow','chest',(0,-83,704),(0,-90,600))
        else:
            for i in range(3):
                bone('layer'+str(i),'hips',(12+i*14,71+i*42,546-i*95),(21,123+i*43,385-i*120))

    def fit(self):
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                if name.endswith(('velvet','border','velvet blooms','translucent shell','seam')) or name=='Setting sun':
                    x*=1+.105*ease((489-z)/134)
                    y*=1+.28*ease((506-z)/163)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name in ('Signal blaze','Head band','Ruby crown','Brim','Brim flowers','Third eye') or name.endswith('earpiece'):
            return {'head':1}
        if name in ('Gold waves','Left boot','Right boot') or name.endswith(('greaves','buckle')):
            if name=='Gold waves':d='.R'
            if z<108:return mix('foot'+d,'shin'+d,ease((z-58)/44))
            return mix('shin'+d,'thigh'+d,ease((z-240)/64))
        if name.endswith('boot lilies'):return {'foot'+d:1}
        if name.endswith('cuff'):return {'forearm'+d:1}
        if name.endswith('shoulder'):return mix('chest','upper_arm'+d,ease((abs(x)-58)/57))
        if name=='Folding collar':return mix('chest','collar',ease((-y-5)/48)*ease((z-674)/63))
        if name in ('Storm hood','Wine collar','Black cowl'):return {'chest':1}
        if name=='Bow':return mix('chest','bow',ease((707-z)/62))
        if name.endswith('pearl drops'):return mix('head','pearls'+d,ease((855-z)/41))
        if name.startswith(('Tier ','Pin ','Piping ')):
            i=int(name[-1])-1
            return mix('hips','layer'+str(i),ease((556-i*87-z)/61))
        if name=='Cerise skirt' or name=='Wrap seam':return {'hips':1}
        if name.endswith(('velvet','border','velvet blooms','translucent shell',' seam')) or name=='Setting sun':
            if z>=546:return chain(['hips','spine','chest'],(z-546)/70)
            front=ease((34-y)/68)
            drop=ease((546-z)/83)
            hem=ease((342-z)/124)
            if drop<1:return {'hips':1-drop,'panel'+d:front*drop,'rear'+d:(1-front)*drop}
            return {'panel'+d:front*(1-hem),'hem'+d:front*hem,'rear'+d:(1-front)*(1-hem),'edge'+d:(1-front)*hem}
        return Night.weights(self,name,p)

    def animate(self):
        super().animate()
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

    def motion(self,clip,t):
        work=clip.startswith('action_')
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau
        push=sin(pi*t)**2 if work else 0
        raise_collar=push if self.plate=='V104' else 0
        stride=push if self.plate=='V204' else 0
        climb=work and self.plate=='V404'
        progress=ease(t) if turn else 0
        yaw=90*progress
        delta=V((0,0,-6+1.6*sin(p)))
        if gait:
            delta.x=6*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-7*sin(tau*progress)
            delta.z-=10*sin(pi*progress)**2
        if stride:
            delta.z-=42*stride
        # A step is split into lift, clearance and landing. The opposite foot
        # stays planted until load transfer. Move both feet onto the last landing.
        j=min(3,int(t*4))
        phase=t*4-j
        lift=[0,0,1,2][j]
        land=[1,2,3,3][j]
        support=[0,1,2,3][j]
        if climb:
            v=[0,0,1,2][j]+ease(phase)*[0,1,1,1][j]
            delta=V(((-1)**j*6*sin(pi*phase),-STEP*(v+.39*sin(pi*phase)),
                     RISE*v-23-8*sin(pi*phase)))
        lean=10 if run else 3.5 if gait else 5.2 if climb else 1+4*push
        torso=(7 if gait else 2)*sin(p)
        pose={'hips':rot(z=yaw),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torso),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torso),
              'neck':rot(x=-.31*lean+cos(p)+6*raise_collar,z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+13*raise_collar,z=(11 if turn else 3)*sin(p))}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                contact=.42 if run else .60
                span=91 if run else 62
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(54 if run else 27)*sin(pi*flight)**2
            if turn:
                a=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(a)-yaw
                end.x+=s*25*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=27*sin(pi*a)**2
                sole=rot(z=foot_angle)
            if stride:
                end.y-=s*159*stride
                end.x+=s*5*stride
                end.z+=(51 if s==1 else 4)*sin(pi*stride)**2
            if climb:
                if s==(-1)**j:
                    forward=ease((phase-.235)/.58)
                    upward=ease(phase/.37)
                    end.y-=STEP*(lift+(land-lift)*forward)
                    end.z+=RISE*(lift+(land-lift)*upward)+29*sin(pi*phase)
                else:
                    end.y-=STEP*support
                    end.z+=RISE*support
            a,b,c=self.leg(d,delta,end,V((s*.115,-1,0)))
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(17 if run else 12)*cos(q) if gait else 2*sin(q)
            bend=(20 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=13 if self.plate!='V104' else 14
            roll=3*sin(q-.15)
            swing+=s*14*stride
            if climb:swing=12*s*sin(2*p)
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            if self.plate in ('V104','V204'):
                flutter=sin(q-.61)
                flare=16 if run else 11 if gait else 12 if turn else 4
                knee_room=12*sin(pi*stride)**2 if s>0 else 0
                pose['panel'+d]=rot(x=-flare+1.5*flutter-27*stride-knee_room,y=-s*(2+5*stride))
                pose['hem'+d]=rot(x=1.6*flutter+5*stride,y=s*1.6*sin(q-.88))
                pose['rear'+d]=rot(x=flare+2.6*flutter+21*stride)
                pose['edge'+d]=rot(x=2.2*sin(q-.87)-5*stride)
                if self.plate=='V204':
                    pose['pearls'+d]=rot(x=-3+2*flutter,y=-s*4)
        if self.plate=='V104' and work:
            self.offsets.append((t,'collar',(0,-7*raise_collar,47*raise_collar)))
        if self.plate=='V204':pose['bow']=rot(x=-3+2*sin(p-.42),y=3*cos(p-.63))
        if self.plate=='V404':
            for i in range(3):
                ripple=sin((2 if climb else 1)*p-.4-.4*i)
                pose['layer'+str(i)]=rot((6 if gait else 2)+1.4*ripple+climb*(12+5*ripple+3*i),
                                         1.6*sin(p-.37*i))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Guardian(plate)
        rig.animate()
        rig.save()
