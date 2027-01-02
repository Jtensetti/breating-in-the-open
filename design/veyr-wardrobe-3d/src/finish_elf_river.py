"""Motion rigs for the patent dress, moon rider, bather and market widow."""
from pathlib import Path
from math import sin, cos, pi, tau, radians, degrees, atan2
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from finish_elf_town import Elf, pulse
from elf_river import FIT, LENGTH, plait_y

CUT={plate:(i,verb,LENGTH[i]) for i,(plate,verb) in enumerate([
    ('V118','zip_turn'),('V218','gallop'),('V318','unwind'),('V418','market_turn')])}


class River(Elf):
    """Reuse the two-link leg solver, twist weights and sampled GLB exporter."""
    def __init__(self,plate):
        self.plate=plate
        self.k,self.verb,reach=CUT[plate]
        self.stance,shoulder,elbow,wrist,self.waist,top,height=FIT[self.k]
        self.unit=height/top
        self.shoulder,self.elbow,self.wrist=695,590,454
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Elf')
        self.rig=bpy.data.objects.new('Elf',arm)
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
            knee=(s*(self.stance-8),-5,270)
            ankle=(s*self.stance,0,53)
            bone('thigh'+d,'hips',(s*51,0,452),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-56,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-56,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            middle=(s*(40+(reach-40)*.5),5,833)
            bone('ear'+d,'head',(s*40,-2,816),middle)
            bone('ear_tip'+d,'ear'+d,middle,(s*reach,12,836))
            if self.k in (1,3):
                bone('drop'+d,'ear'+d,(s*42,-15,814),(s*52,-25,757))
            if self.k==1:
                last='chest'
                for j in range(3):
                    name='train_'+str(j)+d
                    bone(name,last,(s*(100+21*j),57+46*j,700-140*j),
                         (s*(121+21*j),103+46*j,560-140*j))
                    last=name
            if self.k==3:
                bone('panel'+d,'hips',(s*48,-53,551),(s*119,-91,287))
                bone('hem'+d,'panel'+d,(s*119,-91,287),(s*130,-116,60))
        if self.k==0:
            bone('lap','hips',(0,-71,473),(0,-93,347))
            bone('return','hips',(0,71,473),(0,93,347))
            bone('shell','chest',(86,-1,692),(114,0,705))
            bone('chain','ear.L',(54,-20,818),(55,-60,701))
            bone('bangs','head',(-36,-41,851),(-53,-32,745))
            bone('point','hips',(-88,-28,496),(-139,0,360))
            bone('end','point',(-139,0,360),(-161,11,245))
        if self.k in (1,3):
            self.end=553 if self.k==1 else 346
            last='head'
            for j in range(6):
                name='plait_'+str(j)
                def point(t):return (0,plait_y(self.k,t),817-(817-self.end)*t)
                bone(name,last,point(j/6),point((j+1)/6))
                last=name
            y=plait_y(self.k,1)
            bone('brush',last,(0,y,self.end-12),(0,y+17,self.end-75))
        if self.k==2:
            bone('ribbons','neck',(0,34,746),(4,57,665))
            self.grid=['wrap_'+str(i) for i in range(18)]
            for j,key in enumerate(self.grid):
                bone(key,'hips',(0,0,524),(0,0,136))
        if self.k==3:
            bone('rear','hips',(0,68,551),(0,168,288))
            bone('train','rear',(0,168,288),(0,174,59))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.fit()
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def space_teeth(self):
        # The static pattern samples arc length. At sharp bends the chord
        # can be shorter, so solve 42 centre distances with both ends pinned.
        verts=bpy.data.objects['Zip teeth'].data.vertices
        assert len(verts)==43*8
        centres=[sum((verts[8*i+j].co for j in range(8)),V())/8 for i in range(43)]
        rest=[p.copy() for p in centres]
        pitch=sum((a-b).length for a,b in zip(rest,rest[1:]))/42
        for _ in range(200):
            for j in range(42):
                v=centres[j+1]-centres[j]
                q=v.normalized()*(v.length-pitch)
                if j:centres[j]+=q*(1 if j==41 else .5)
                if j<41:centres[j+1]-=q*(1 if not j else .5)
        for v in verts:
            i=v.index//8
            v.co+=centres[i]-rest[i]

    def fit(self):
        if self.k==0:self.space_teeth()
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                if self.k==0 and name=='Patent point':
                    x-=17*ease((485-z)/122)
                    y+=21*ease((490-z)/130)
                elif self.k==0 and name=='Patent overlap':
                    y*=1+.11*ease((475-z)/49)
                    x*=1+.055*ease((465-z)/54)
                elif self.k in (1,3) and name in ('Plait','Plait clasp','Pendant brush'):
                    y+=(21 if self.k==1 else 26)*ease((819-z)/124)
                elif self.k==1 and name=='Riding belt':
                    y*=1.14
                    x*=1.08
                elif self.k==1 and ('train' in name or 'lining vines' in name):
                    y+=23*ease((713-z)/85)
                elif self.k==2 and name in ('Rose wrap','Gathered band','Hip tie','Cream hip panel','Stem border'):
                    q=ease((529-z)/115)
                    y*=1+.17*q
                    x*=1+.037*q
                elif self.k==3 and name in ('Gathered silk','Black overskirt','Apron return',
                                             'Left swags','Right swags'):
                    y*=1+.04*ease((524-z)/190)
                    z+=11*ease((132-z)/80)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

        if self.k==1:
            self.attach('Fan leaves',['Navy fan'],1.2)
            self.attach('Cape vines',['Shoulder cape'])
            for side in ('Left','Right'):
                self.attach(side+' lining vines',[side+' train'])

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name=='Nape':return chain(['chest','neck','head'],(z-702)/36)
        if 'long ear' in name:
            reach=LENGTH[self.k]
            return chain(['head','ear'+d,'ear_tip'+d],.47+2.35*(abs(x)-36)/(reach-36))
        if name in ('Brows and mouth','Cheeks and nose bridge','Cheek paint','Copper crop',
                    'Combed hair','Hair cushion','Swept crown','Pleated brim','Navy fan','Fan leaves'):
            return {'head':1.}
        if name=='Platinum bob':
            return mix('head','bangs',ease((-x-20)/21)*ease((855-z)/78))
        if name=='Ear drops':return {'chain':1.}
        if 'earring' in name or 'garnets' in name:return {'drop'+d:1.}
        if name=='Plait':return chain(['head']+['plait_'+str(i) for i in range(6)],.52+(817-z)*6/(817-self.end))
        if name=='Plait clasp':return {'plait_5':1.}
        if name=='Pendant brush':return {'brush':1.}
        if name=='Neck ribbons':return {'ribbons':1.}
        if 'hand' in name:return Bear.weights(self,'paw',p)
        if 'sleeve' in name:return Bear.weights(self,'sleeve',p)
        if name in ('Shoulder cup','Mechanical root'):return {'shell':1.}
        if name in ('Hinge','Upper casing'):return {'upper_arm.L':1.}
        if name=='Forearm casing':return {'forearm.L':1.}
        if any(c in name for c in ('shoe','heel','platform','block','sandal')):return {'foot'+d:1.}
        if 'leg' in name:
            if z>=376:return mix('hips','thigh'+d,ease((484-z)/87))
            if z<101:return mix('foot'+d,'shin'+d,ease((z-54)/45))
            return mix('shin'+d,'thigh'+d,ease((z-240)/64))
        if name in ('Waist yoke','Riding belt','Skirt pins','Patent clasp'):return {'hips':1.}
        if name=='Garter':return {'thigh.R':1.}
        if name=='Patent point':return chain(['hips','point','end'],(518-z)/105)
        if name=='Patent overlap':
            f=ease((473-z)/50)
            front=ease((51-y)/102)
            return {'hips':1-f,'lap':front*f,'return':(1-front)*f}
        if name in ('Patent dress','Patent collar','Zip teeth','Zip tape','Zip pull',
                    'Smoke insert','Diagonal piping'):return chain(['hips','spine','chest'],(z-485)/68)
        if 'train' in name or 'lining vines' in name:
            return chain(['chest']+['train_'+str(i)+d for i in range(3)],(737-z)/134+.14)
        if name in ('Rose wrap','Gathered band','Hip tie','Cream hip panel','Stem border'):
            # Both edges of the cut have distinct guide columns.
            arc=(.65-atan2(x,-y))%tau
            if name=='Hip tie':arc=min(.3,arc) if arc<3 else 0
            return chain(self.grid,arc*17/tau)
        if name in ('Gathered silk','Black overskirt','Apron return') or 'swags' in name:
            front=ease((42-y)/84)
            drop=ease((566-z)/104)
            hem=ease((356-z)/140)
            if drop<1:return {'hips':1-drop,'panel'+d:front*drop,'rear':(1-front)*drop}
            return {'panel'+d:front*(1-hem),'hem'+d:front*hem,'rear':(1-front)*(1-hem),'train':(1-front)*hem}
        if name in ('Shoulder cape','Cape vines','Gorget','Neck tie','Pearl buttons'):return {'chest':1.}
        return chain(['hips','spine','chest'],(z-485)/68)

    def train_state(self,s,t):
        """Integrate three damped angular springs per shoulder at 120 Hz.
        Wind load rises with the riding speed. The side facing the turn
        gets a different moment from the outer one.
        """
        state=[0.]*3
        velocity=[0.]*3
        for tick in range(round(t*256)):
            u=tick/256
            wind=ease(u*4)
            bank=sin(tau*u)
            target=wind*(27+6*s*bank+2.7*sin(6*tau*u))
            upstream=target
            for i in range(3):
                velocity[i]+=(155*(upstream-state[i])-19*velocity[i])/120
                state[i]+=velocity[i]/120
                upstream=state[i]*.52
        return state

    def unwrap(self,t,pose):
        # The guides first turn around the waist and then leave the
        # cylinder on a common tangent. Continue in order from the hip tie.
        release=ease((t-.26)/.67)
        pull=release*tau
        for j,name in enumerate(self.grid):
            arc=tau*j/17
            rotation=min(pull,arc)
            pose[name]=rot(z=degrees(rotation))
            a=.65-arc+rotation
            radial=27*ease((t-.17)/.14)
            travel=max(0,pull-arc)*112
            xyz=V((radial*sin(a)+travel*cos(a),-radial*cos(a)+travel*sin(a),0))
            joint=self.rig.pose.bones[name]
            joint.location=self.rest[name].inverted()@(xyz*self.unit)
            joint.keyframe_insert('location',frame=round(t*64),group=name)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        zip_turn=work and self.k==0
        ride=work and self.k==1
        unwrap=work and self.k==2
        widow=work and self.k==3
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn' or zip_turn or widow
        p=t*tau
        progress=ease(t) if turn else 0
        pivot=116 if zip_turn else 90
        reach=pivot*progress
        lift=ease((t-.01)/.16) if unwrap else 0
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=17*sin(pi*progress)**2
        if ride:
            reach=29*sin(p)
            delta=V((14*sin(p),-43,-109+11*cos(3*p)))
        lean=14+2*sin(3*p) if ride else 11 if run else 3.5 if gait else 1.4
        torso=(9 if run else 4)*sin(p)
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),y=9*sin(p)*ride,z=.42*torso),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torso),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55),z=(19 if widow else 9 if turn else 3)*sin(p))}
        if zip_turn:
            # Turn at the hips and keep the zipped front at its pattern length.
            pose.update(spine=rot(),chest=rot())
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                contact=.42 if run else .60
                span=(94 if run else 72) if self.k!=2 else (77 if run else 52)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(52 if run else 28)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=pivot*ease(phase)-reach
                if self.k in (2,3):end.x+=s*24*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=35*sin(pi*phase)**2
                sole=rot(z=foot_angle)
            if ride:
                end=V((s*128,-94,77))
                sole=rot(x=6)
            a,b,c=self.leg(d,delta,end,V((s*(.57 if ride else .09),-1,0)))
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(24 if run else 14)*cos(q) if gait else 2*sin(q)
            bend=(24 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=[10,7,9,12][self.k]
            roll=3*sin(q-.15)
            if zip_turn:
                swing-=13*s*sin(p)
                spread+=10*sin(pi*t)
            if ride:
                swing=-43+3*cos(p*3)
                bend=31+4*sin(3*p)
                spread=-4
            if unwrap:
                spread+=56*lift
                swing-=18*lift
                bend+=28*lift
            if widow:
                swing-=12*sin(pi*t)
                bend+=29*sin(pi*t)
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-8*lift,0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            pose['ear'+d]=rot(x=sin(q-.61),y=s*2*sin(p-.43),z=s*1.6*cos(q))
            pose['ear_tip'+d]=rot(y=s*2.5*sin(p-.96),z=s*2.7*cos(q-.66))
            if self.k==0 and s==1:
                pose['shell']=rot(.48*swing,-.59*spread,0)
            if self.k in (1,3):
                pose['drop'+d]=rot(x=4*sin(q-.52),y=3*cos(p-.47))
            if self.k==1:
                springs=self.train_state(s,t) if ride else [0]*3
                for j,wind in enumerate(springs):
                    f=[8,4,3][j]
                    pose['train_'+str(j)+d]=rot(x=f+wind+3*sin(p-j*.45),
                            y=-s*(6+2*sin(q-j*.54)+6*ride),z=3*sin(p-j*.34))
            if self.k==3:
                pose['panel'+d]=rot(x=-(14 if run else 9 if gait else 4)+1.4*sin(q-.4))
                pose['hem'+d]=rot(x=1.5*cos(q-.79))
        if self.k in (1,3):
            for j in range(6):
                pitch=(3 if j==0 else .17)+.25*sin(p-.32*j)
                pose['plait_'+str(j)]=rot(x=pitch,y=(1.1 if not widow else 1.5)*sin(p-.3*j))
            pose['brush']=rot(x=2+2*sin(p-1.11),y=7*sin(p-1.4))
        if self.k==0:
            flare=23 if run else 16 if gait or turn else 3
            pose['lap']=rot(x=-flare+1.5*sin(p))
            pose['return']=rot(x=.5*flare+2*cos(p))
            pose['point']=rot(x=9+9*sin(p-.43),y=6+3*sin(p-.7))
            pose['end']=rot(x=7*sin(p-.9),y=4*cos(p-1.14))
            pose['chain']=rot(x=-4+4*sin(p-.78),y=-3+3*cos(p-.65))
            pose['bangs']=rot(x=2*sin(p-.75),y=3*sin(p-.66))
        if self.k==2:
            pose['ribbons']=rot(x=8+2*sin(p-.49),y=4*sin(p-.98))
            if unwrap:self.unwrap(t,pose)
            else:
                for j,name in enumerate(self.grid):
                    a=.65-tau*j/17
                    angle=(14 if run else 9 if gait else 6 if turn else 2)
                    pose[name]=rot(x=-angle*cos(a)+1.4*sin(p-a),y=-4*sin(a))
        if self.k==3:
            pose['rear']=rot(x=(11 if gait else 3)+2*sin(p-.51))
            pose['train']=rot(x=3*cos(p-.86))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=River(plate)
        wearer.animate()
        wearer.save()
