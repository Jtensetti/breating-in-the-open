"""Animate Willowmere women on temporary copies of the saved neutral garments.

    blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/finish_elf_women.py -- V101 V201 V301 V401
"""
from pathlib import Path
import sys
import bpy
from math import *
from mathutils import Vector as V, Quaternion as Q

sys.path.insert(0,str(Path(__file__).resolve().parent))
from elf_women import WRIST, STANCE, STATURE
from finish_fox import Fox, SIDES, ROOT, rot, ease, mix, chain
from check_elf_women import LOWER, UPPER, MAP, TOOL, APRON, FAN

VERBS=['measure','start','pluck','disembark']
FINGERS=['index','middle','ring','little','thumb']
FRAME={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36}


class Elf(Fox):
    cut='722'
    tail=()
    girth=-11

    def __init__(self,code):
        self.plate=code
        k=self.k=int(code[1])-1
        self.unit=STATURE[k]/900
        self.reach,self.stance,self.verb=WRIST[k],STANCE[k],VERBS[k]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        self.root=bpy.data.objects[code]
        self.parts=list(self.root.children)
        data=bpy.data.armatures.new('Willowmere')
        self.rig=bpy.data.objects.new('Willowmere',data)
        self.rig['motion_owner']='baked'
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(key,parent,a,b):
            j=data.edit_bones.new(key)
            j.head,j.tail=V(a)*self.unit,V(b)*self.unit
            if parent:j.parent=data.edit_bones[parent]
            self.points[key]=V(a)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,2,469),(0,0,545))
        bone('spine','hips',(0,0,545),(0,-3,620))
        bone('chest','spine',(0,-3,620),(0,0,721))
        bone('neck','chest',(0,0,721),(0,-4,783))
        bone('head','neck',(0,-4,783),(0,0,863))
        bone('Seat','hips',(0,41,437),(0,41,457))
        for s,d in SIDES:
            shoulder=(s*76,0,702)
            elbow=(s*110,4,596)
            wrist=(s*self.reach,-19,461)
            knee=(s*self.stance,-6,273)
            ankle=(s*self.stance,0,81 if k==3 else 57)
            toe=(s*(self.stance+10),-66,16)
            bone('shoulder'+d,'chest',(s*24,0,710),shoulder)
            bone('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            bone('forearm'+d,'upper_arm'+d,elbow,wrist)
            bone('hand'+d,'forearm'+d,wrist,(s*self.reach,-25,395))
            bone('Grip'+d[1:],'hand'+d,(s*(self.reach-9),-30,413),(s*(self.reach-9),-54,413))
            bone('thigh'+d,'hips',(s*49,2,465),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,toe)
            bone('toe'+d,'foot'+d,toe,(s*(self.stance+16),-94,13))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*40,1,812),(s*67,11,819))
            bone('ear_tip'+d,'ear'+d,(s*67,11,819),(s*(91,94,105,106)[k],49,825))
            if k==1:
                bone('ribbon'+d,'head',(s*9,99,864),(s*20,129,750))
                bone('fringe'+d,'ribbon'+d,(s*20,129,750),(s*43,168,625))
            if k==2:
                bone('point'+d,'hips',(s*64,0,546),(s*88,0,481))
        if k==0:
            bone('map','hips',(-16,-73,540),(-6,-85,456))
            bone('crease','map',(-6,-85,456),(4,-88,382))
            bone('cross','hips',(53,-61,551),(-11,-95,439))
            bone('temple','head',(-43,-47,804),(-63,-88,620))
            for j,name in enumerate(FINGERS):
                a=(147,-38,427) if j==4 else (164,-36+9*j,408)
                bone(name,'hand.L',a,(a[0]-5,a[1]-3,a[2]-22))
        if k==1:
            bone('racing_point','hips',(0,55,578),(0,62,555))
        if k==2:
            bone('plait','chest',(53,-53,734),(47,-85,664))
            bone('plait_tip','plait',(47,-85,664),(33,-88,593))
            for j in range(6):
                a=.31+tau*j/6
                x,y,z=62*sin(a),2-66*cos(a),853+18*cos(a)
                bone('fruit%02d'%(j+1),'head',(x,y,z),(x,y,z-15))
            bone('apron','hips',(0,-76,535),(0,-95,312))
        if k>=2:
            bone('panel','hips',(0,-77,526),(0,-92,385))
            bone('hem','panel',(0,-92,385),(0,-119,224))
            bone('back','hips',(0,68,523),(0,109,263))
        if k==3:
            bone('train','back',(0,109,263),(0,215,22))
            bone('sleeve','forearm.R',(-184,-8,531),(-194,37,341))
            bone('lining','sleeve',(-194,37,341),(-218,102,77))
            bone('fan','chest',(0,48,682),(0,75,778))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={j.name:j.matrix_local.to_quaternion() for j in data.bones}
        self.fit()
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit(self):
        for obj in self.parts:
            name=obj.name
            if name==UPPER or (name==LOWER and self.k!=3):continue
            local=obj.matrix_world.copy()
            for v in obj.data.vertices:
                p=local@v.co/self.unit
                x,y,z=p
                if (name=='Bodice lace' or name.endswith('shoe clasp')) and z>708:
                    p.z+=9*ease((z-708)/20)
                if name.endswith('boot stitching') and z<199:
                    p.y+=4+4*ease((154-z)/36)
                if name==LOWER and self.k==3:
                    # Pull the top of the concealed waistband inside the side opening.
                    f=ease((z-459)/45)
                    p.y*=1-.33*f
                    p.x*=1-.19*f
                if name.endswith('side pocket'):
                    p.z+=8
                    p.x*=1.025
                if name=='Jacket point':
                    p.y+=10.55*ease((y-10)/35)
                if name==TOOL:
                    # Move the vernier onto the outer part of its two straps.
                    p.x,p.y=(110+.64*(x-84)-.76*(y+76),-48+.76*(x-84)+.64*(y+76))
                if name=='Right belt pouch':p.x-=5
                if name==MAP:
                    p.y-=11*ease((539-z)/52)
                if name=='Left shoulder plait':
                    p.y-=11*ease((766-z)/52)
                if name=='Gathered skirt' or name==APRON or name.endswith('embroidered point'):
                    p.x*=1+.105*ease((541-z)/87)
                    p.y*=1+.13*ease((541-z)/78)
                if name.endswith('embroidered point'):
                    p.y*=1+.04*ease((548-z)/22)
                if name=='Right trailing sleeve':
                    p.y+=10*ease((z-480)/90)
                    p.x+=10*ease((z-480)/90)
                if name in ('Plum train','Gathered hip','Branches in the train'):
                    p.x*=1+.11*ease((531-z)/76)
                    p.y*=1+.16*ease((531-z)/76)
                v.co=local.inverted()@(p*self.unit)

    def bind(self):
        super().bind()
        if self.k!=3:return
        # The silver at the slit and sleeve is sewn thread. The two edges
        # must take the same bend as the cloth under them.
        for obj in self.parts:
            if obj.name not in ('Plum train','Right trailing sleeve'):continue
            groups=obj.vertex_groups
            seam={i for face in obj.data.polygons if
                  obj.data.materials[face.material_index].name=='Hardware' for i in face.vertices}
            if not seam:continue
            for group in groups:group.remove(list(seam))
            for i in sorted(seam):
                point=obj.matrix_world@obj.data.vertices[i].co/self.unit
                for key,value in self.weights(obj.name,point).items():
                    group=groups.get(key) or groups.new(name=key)
                    group.add([i],value,'REPLACE')

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '):d='.R'
        if name.startswith('Left '):d='.L'
        if name in ('Cheeks and nose bridge','Brows and mouth','Combed hair','Cheek paint',
                    'Crown','Berry wreath','Ochre brim','Creased crown') or name.endswith('brim leaves'):
            return {'head':1}
        if name=='Nape':return chain(['chest','neck','head'],(z-720)/35)
        if name.endswith('long ear'):
            return chain(['head','ear'+d,'ear_tip'+d],(abs(x)-36)/20+.17)
        if name.endswith(('gold hoop','long earring')):return {'ear'+d:1}
        if name.endswith('hand'):return {'hand'+d:1}
        if name.startswith('Left ') and name[5:] in FINGERS:
            return mix('hand.L',name[5:],ease((self.points[name[5:]].z+6-z)/11))
        if name.endswith('wrist bands') or name=='Left wrist joint':return {'forearm'+d:1}
        if name.endswith('arm band'):return {'upper_arm'+d:1}
        if name.endswith('folded shoulder'):return mix('chest','upper_arm'+d,.27)
        # The second shoulder strap shares the first clasp's section in the study.
        if name.endswith('shoe clasp') and z>480:name='Bodice lace'
        if name.endswith('shoe') or name.endswith('shoe clasp'):
            return mix('foot'+d,'shin'+d,ease((z-(83 if self.k==3 else 50))/46))
        if name.endswith('ankle binding') and z<60:return {'foot'+d:1}
        if name.endswith(('ankle binding','boot stitching')):return {'shin'+d:1}
        if name==TOOL or name.endswith('instrument straps'):return {'thigh.L':1}
        if name=='Right belt pouch':return {'shin.R':1}
        # The second lapel follows the first pocket in the cartographer's study.
        if name.endswith('pocket crease') and z>700:return {'chest':1}
        if name.endswith('waistcoat fold'):return chain(['hips','spine','chest'],(z-536)/64)
        if name in ('Right folded ochre',) or name.endswith(('pocket crease','breech seam')):
            return mix('shin'+d,'thigh'+d,ease((z-231)/83))
        if name==MAP:return mix('map','crease',ease((473-z)/33))
        if name=='Ivory crossing fold':return {'cross':1}
        if name=='Right temple strings':return mix('head','temple',ease((806-z)/32))
        if name in ('Back map fold','Scalloped yoke') or name.endswith(('belt wing','waist hinge','side pocket')):
            return {'hips':1}
        if name=='Jacket point':return mix('hips','racing_point',ease((y-12)/32))
        if name.endswith('streaming ribbon'):
            return chain(['head','ribbon'+d,'fringe'+d],(880-z)/100+.41)
        if name==UPPER and self.k==2 and self.sleeve and z>=636:
            return mix('chest','upper_arm'+d,ease((abs(x)-58)/35))
        if name.endswith(('gold sleeve','smocked sleeve')):
            return mix('forearm'+d,'upper_arm'+d,ease((z-564)/64))
        if name.startswith('Cherry '):return {'fruit'+name[-2:]:1}
        if name=='Left shoulder plait':
            return chain(['head','plait','plait_tip'],(790-z)/76)
        if name==APRON:return mix('hips','apron',ease((547-z)/59))
        if name.endswith('embroidered point'):
            a=ease((551-z)/47)
            b=ease((y+60)/104)
            return {k:v for k,v in [('hips',1-a),('point'+d,a*(1-b)),('back',a*b)] if v>0}
        if name==FAN:return mix('chest','fan',ease((z-628)/85))
        if name=='Right bell sleeve':
            return mix('upper_arm.R','forearm.R',ease((640-z)/95))
        if name=='Right trailing sleeve':
            return chain(['forearm.R','sleeve','lining'],(591-z)/162)
        if name in ('Gathered skirt','Plum train','Branches in the train','Gathered hip'):
            f=ease((541-z)/66)
            rear=ease((y+64)/116)
            drop=ease((423-z)/137)
            if self.k==3 and z<258:
                slide=ease((258-z)/180)
                return {k:v for k,v in [('hem',1-rear),('back',rear*(1-slide)),('train',rear*slide)] if v>0}
            return {k:v for k,v in [('hips',1-f),('panel',f*(1-rear)*(1-drop)),
                    ('hem',f*(1-rear)*drop),('back',f*rear)] if v>0}
        return super().weights(name,p)

    def move(self,key,offset):
        joint=self.rig.pose.bones[key]
        joint.location=self.rest[key].inverted()@(V(offset)*self.unit)
        joint.keyframe_insert('location',frame=self.frame,group=key)

    def point(self,key,delta,m,p=None):
        """Forward kinematics in the same drawing axes as the garment patterns."""
        p=self.points[key].copy() if p is None else V(p)
        bone=self.rig.data.bones[key]
        while bone:
            pivot=self.points[bone.name]
            p=pivot+m.get(bone.name,Q())@(p-pivot)
            bone=bone.parent
        return p+delta

    def reach_to(self,d,delta,m,goal,attitude,strength):
        # Elbow pole opens to the outside of the reaching side.
        base=self.point('upper_arm'+d,delta,m)
        chest=m['spine']@m['chest']
        a,b,c=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
        target=chest.inverted()@(goal-base)
        l,h=(b-a).length,(c-b).length
        r=min(target.length,l+h-.1)
        line=target.normalized()
        along=(r*r+l*l-h*h)/(2*r)
        pole=V((1,.8,-.25)) if d=='.L' else V((-.75,-.4,-1.25))
        bend=(pole-line*pole.dot(line)).normalized()
        elbow=line*along+bend*sqrt(max(0,l*l-along*along))
        upper=(b-a).rotation_difference(elbow)
        lower=(c-b).rotation_difference(line*r-elbow)
        for key,q in (('upper_arm',upper),('forearm',upper.inverted()@lower),
                      ('hand',(chest@lower).inverted()@attitude)):
            m[key+d]=m[key+d].slerp(q,strength)


    def motion(self,clip,t):
        work=clip.startswith('action_')
        self.frame=round(FRAME.get(clip,64)*t)
        phase=t*tau
        push=sin(pi*t)**2 if work else 0
        delta,m=super().motion('idle-loop' if work else clip,t)
        if work and self.k<3:
            delta.z-=(34,71,9)[self.k]*push
            lean=(22,36,6)[self.k]*push
            yaw=(-7,5,45)[self.k]*push
            m.update(spine=rot(.48*lean),chest=rot(.52*lean,0,.19*yaw),
                     neck=rot(-.34*lean,0,.29*yaw),head=rot((16*push if self.k==0 else -.42*lean),0,.52*yaw))
        if work and self.k==3:
            advance=ease((t-.25)/.66)
            roll=sin(phase)*5*(1-advance)
            delta=V((12*sin(phase),-125*advance,-6+82*advance-25*sin(pi*t)**2+roll))
            m.update(spine=rot(4*push,roll),chest=rot(3*push,0,8*sin(phase)),
                     neck=rot(-2*push),head=rot(8*push,0,14*sin(phase)))
        for s,d in SIDES:
            q=phase+(pi if s<0 else 0)
            m['ear'+d]=rot(1.7*sin(q-.53),s*2.7*sin(phase-.24))
            m['ear_tip'+d]=rot(2*sin(q-.91),s*3*sin(phase-.7))
            if work:
                end=self.points['foot'+d].copy()
                if self.k==0 and s>0:
                    end+=V((22,-154,181))*push
                if self.k==1:end+=V((s*83,-88,0))*push
                if self.k==3:
                    step=min(1.,max(0.,2*t-(0 if s==1 else 1)))
                    end.y-=150*ease((step-.16)/.84)
                    end.z+=82*ease(step*1.96)+42*sin(pi*step)**2+roll*(1-ease(step*2))
                a,b,c=self.leg(d,delta,end,V((s*(.24 if self.k!=1 else .8),-1,0)))
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            if self.k==0 and work:
                m['upper_arm'+d]=rot(-14*push,-s*(12+13*push))
                m['forearm'+d]=rot(-14-21*push)
            if self.k==1:
                if work:
                    m['upper_arm'+d]=rot(-62*push,-s*14)
                    m['forearm'+d]=rot(-18-38*push,0,-s*21*push)
                m['ribbon'+d]=rot(8*push+4*sin(q-.4),s*6*sin(phase-.41))
                m['fringe'+d]=rot(12*push+6*sin(q-.99),s*8*sin(phase-.79))
            if self.k==2:
                m['upper_arm'+d]=rot(0,-s*6)@m['upper_arm'+d]
            if self.k==3:
                # The long right sleeve needs a smaller arm swing and an open elbow.
                m['upper_arm'+d]=rot((6 if s<0 else 14)*sin(q),-s*(10+3*push))
                m['forearm'+d]=rot(-6-7*push)
        lead=min(0,*[degrees(m['thigh'+d].to_euler().x) for s,d in SIDES])
        if self.k==0:
            m['temple']=rot(-3+2*sin(phase-.58),2*sin(phase-.2))
            m['map']=rot(lead-4)
            m['crease']=rot(-2+2*sin(phase-.64))
            m['cross']=rot(lead-9,3)
            for name in FINGERS:m[name]=rot(0,6*sin(phase))
            if work:
                lift=ease((t-.04)/.34)*(1-ease((t-.66)/.32))
                m['map']=rot(-4-78*lift)
                m['crease']=rot(-9*(1-lift)-2)
                m['cross']=rot(-7-43*lift,23*lift)
                offset=V((64,-52,5.25))*lift
                self.move('map',offset)
                edge=self.point('map',delta,m,(27,-84,472))+offset
                goal=edge+V((18+21*(1-ease((lift-.78)/.21)),18,59))
                self.reach_to('.L',delta,m,goal,rot(0,4,-7),ease(1.3*lift))
                grip=ease((lift-.77)/.22)
                for j,name in enumerate(FINGERS):
                    m[name]=rot(0,48*ease((lift-.15)/.41) if j==4 else (50.5,45,38,31)[j]*grip)
        if self.k==1:
            m['racing_point']=rot(0,0,.5*sin(phase))
            if work:self.move('racing_point',(0,.62*push,-22.95*push))
        if self.k>=2:
            hang=min(0,lead)*(.77 if self.k==3 else .88)-5
            m['panel']=rot(hang+.5*sin(phase-.3))
            m['hem']=rot(-3+1.5*sin(phase-.68)-(.46 if self.k==3 else .12)*lead)
            m['back']=rot(6+2*sin(phase-.6))
        if self.k==2:
            m['apron']=rot(hang-4+1.2*sin(phase-.65))
            for s,d in SIDES:m['point'+d]=rot(hang,-s*3)
            m['plait']=rot(-1+1.6*sin(phase-.75),-1.6*sin(phase-.44))
            m['plait_tip']=rot(3*sin(phase-.97),4*sin(phase-1.1))
            for j in range(6):m['fruit%02d'%(j+1)]=rot(3*sin(phase-j*.13))
            if work:
                lift=ease(t/.4)
                release=ease((t-.47)/.37)
                fruit=self.point('fruit06',delta,m)
                goal=fruit+V((-18,-74,-33))
                goal=goal.lerp(V((-147,-158,714)),release)
                attitude=rot(-146+41*release,0,9)
                self.reach_to('.R',delta,m,goal,attitude,lift)
                grip=self.point('hand.R',delta,m,(-154,-38,410))
                pull=ease((t-.48)/.12)
                head=m['spine']@m['chest']@m['neck']@m['head']
                self.move('fruit06',head.inverted()@(grip-fruit)*pull)
        if self.k==3:
            # Remove the vertical gait offset at the train. Leave the fan upright.
            m['fan']=(m['spine']@m['chest']).inverted()
            m['train']=rot(-4+2*sin(phase-.75))
            m['sleeve']=rot(7*sin(phase-.72)+14*push,0,4*sin(phase-.36))
            m['lining']=rot(8*sin(phase-1.12)+7*push,0,5*sin(phase-.96))
            self.move('train',(0,12,-delta.z+16))
            self.move('hem',(0,0,10+(66*(1-ease((t-.05)/.25)) if work else 0)))
        return delta,{k:r for k,r in m.items() if k in self.points}


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Elf(plate)
        rig.animate()
        rig.save()
