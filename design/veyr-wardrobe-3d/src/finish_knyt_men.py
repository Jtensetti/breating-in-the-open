"""Three adult Knytlings in motion. Keep moulds and waist wraps rigid.
Follow the curl of the tail with a fitted chain, never with a height mask.
"""
from pathlib import Path
from math import sin, cos, pi, tau
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from knyt_men import U, tail_path
from v210 import BELLS
from v310 import ROWS, BUTTONS, on
from v410 import plume


def pulse(t,start,stop,end,finish):
    return ease((t-start)/(stop-start))-ease((t-end)/(finish-end))


class Knyt(Bear):
    """Reuse the two-link leg solver, twist weights and sampled GLB exporter."""
    def __init__(self,plate):
        self.plate=plate
        self.k=int(plate[1])
        self.verb={2:'mounted_stride',3:'seated_bend',4:'seated_inspection'}[self.k]
        self.unit=U
        self.stance=68
        self.shoulder,self.elbow,self.wrist={2:(583,468,353),3:(607,482,364),4:(592,484,378)}[self.k]
        shoulder,elbow,wrist={2:(103,138,156),3:(121,176,189),4:(121,166,188)}[self.k]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Knytling')
        self.rig=bpy.data.objects.new('Knytling',arm)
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
        bone('hips','root',(0,0,361),(0,0,443))
        # Flex around the front of the caster's fitted waistcoat.
        pivot=-71 if self.k==3 else 0
        bone('spine','hips',(0,pivot,443),(0,pivot,529))
        bone('chest','spine',(0,pivot,529),(0,0,603))
        bone('neck','chest',(0,0,603),(0,0,678))
        bone('head','neck',(0,0,678),(0,0,804))
        bone('Seat','hips',(0,18,321),(0,18,342))
        self.path=tail_path(self.k)[0]
        self.tail_names=[]
        self.tail_steps=[0,2,4,7,10,14,18,22,27,32,36,39]
        for j,(a,b) in enumerate(zip(self.tail_steps,self.tail_steps[1:])):
            key='tail_'+str(j)
            bone(key,self.tail_names[-1] if j else 'hips',self.path[a],self.path[b])
            self.tail_names.append(key)
        for s,d in SIDES:
            a=V((s*shoulder,0,self.shoulder))
            b=V((s*elbow,2,self.elbow))
            c=V((s*wrist,-12,self.wrist))
            bone('shoulder'+d,'chest',(s*29,0,self.shoulder+15),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*68,-4,190)
            ankle=(s*68,0,51)
            bone('thigh'+d,'hips',(s*64,0,361),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*79,-56,15))
            bone('toe'+d,'foot'+d,(s*79,-56,15),(s*85,-86,10))
            bone('Sole'+d,'foot'+d,(s*68,-23,0),(s*68,-50,0))
            if self.k==2:
                bone('earflap'+d,'head',(s*123,-43,747),(s*176,-75,579))
                bone('tassel'+d,'earflap'+d,(s*176,-75,579),(s*196,-103,488))
                for i,(k,y,z) in enumerate(BELLS,1):
                    bone('bell_'+str(i)+d,'shin'+d,(s*(68+30*k),y*.91,z+31),(s*(68+44*k),y,z))
        if self.k==2:
            bone('fan','head',(0,-58,688),(0,-102,591))
            bone('wrap','hips',(0,186,405),(0,-48,360))
        if self.k==3:
            bone('coat_lift','hips',(0,99,392),(0,-143,360))
            bone('apron','coat_lift',(0,-166,360),(0,-164,257))
            bone('border','apron',(0,-164,257),(0,-168,174))
            bone('placket','coat_lift',(0,-168,391),(0,-114,588))
            for j,h in enumerate(BUTTONS,1):
                p=V(on(ROWS,0,h,9))
                bone('cast_'+str(j),'placket',p,p+V((0,-15,0)))
        if self.k==4:
            bone('plume','head',plume(0),plume(.5))
            bone('barbs','plume',plume(.5),plume(1))
            bone('return','hips',(-103,-118,412),(-119,-146,240))
            bone('silk','hips',(-101,116,438),(-127,131,256))
            bone('silk_tip','silk',(-127,131,256),(-151,145,91))
            bone('fringe','silk_tip',(-151,145,91),(-151,145,49))
            bone('placket','hips',(0,-170,400),(0,-110,606))
            for s,d in SIDES:
                bone('skirt'+d,'hips',(s*65,0,361),(s*67,-51,294))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        for o in self.parts:
            if not o.name.endswith(' leg'):continue
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            for v in o.data.vertices:
                x,y,z=tr@v.co/U
                s=1 if x>0 else -1
                f=ease((z-170)/105)
                x+=(s*67-x)*.12*f
                y*=1-.29*ease((z-170)/72)
                v.co=inv@(V((x,y,z))*U)
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R'
        if name in ('Grasping tail','Tail scutes'):
            # Project on the nearest segment so even the overlapping loops
            # of the spiral soften across their own pair of joints.
            best=float('inf')
            for j,(a,b) in enumerate(zip(self.path,self.path[1:])):
                v=b-a
                f=max(0,min(1,(p-a).dot(v)/v.length_squared))
                distance=(p-a-v*f).length_squared
                if distance<best:
                    best=distance
                    k=j+f
            for j,(a,b) in enumerate(zip(self.tail_steps,self.tail_steps[1:])):
                if k<=b:
                    return chain(self.tail_names,j+(k-a)/(b-a)-.5)
            return {self.tail_names[-1]:1.}
        if name=='Tail cuff':return {'tail_1':1.}
        if name=='Throat':return chain(['chest','neck','head'],(z-598)/41)
        if name=='Throat fan':return mix('head','fan',ease((690-z)/90))
        if any(a in name for a in ('skull','Crown','Smile','eye','Russet','Cap studs','Gathered','Ruby','glasses')):
            return {'head':1.}
        if 'earflap' in name:return mix('head','earflap'+d,ease((758-z)/81))
        if 'hat tassel' in name:return {'tassel'+d:1.}
        if 'bell ' in name:return {'bell_'+name[-1]+d:1.}
        # A detached back leaf shares the hand selection in V210.
        if self.k==2 and name=='Right hand' and z>422:
            return chain(['hips','spine','chest'],(z-449)/73)
        if 'hand' in name:return super().weights('paw',p)
        if any(a in name for a in ('sleeve','cuff','forearm','ruffle')):
            return super().weights('sleeve',p)
        if 'shoe' in name or 'curled toe' in name:
            if z>=108:return {'shin'+d:1.}
            if z<39:return mix('foot'+d,'toe'+d,ease((-y-52)/30))
            return mix('foot'+d,'shin'+d,ease((z-39)/42))
        if any(a in name for a in ('leg','gaiter','boot shaft')):
            if z>306:return mix('hips','thigh'+d,ease((407-z)/88))
            if z<82:return mix('foot'+d,'shin'+d,ease((z-39)/42))
            return mix('shin'+d,'thigh'+d,ease((z-170)/59))
        if name=='Gilt buttons':return {'placket':1.}
        if self.k==4 and z<403 and name in ('Jacket body','Coat braid','Damask'):
            side='.L' if x>=0 else '.R'
            return mix('hips','skirt'+side,ease((414-z)/96)*ease((119-y)/141))
        if self.k==3 and name in ('Jacket body','Coat braid','Left piping','Right piping','Button loops') and z<448:
            return mix('hips','coat_lift',ease((449-z)/68)*ease((124-y)/93))
        if self.k>=3 and name in ('Jacket body','Button loops','Damask'):
            seam=ease((-y-71)/54)*ease((99-abs(x))/64)
            base=chain(['hips','spine','chest'],(z-449)/73)
            return {'placket':seam,**{j:w*(1-seam) for j,w in base.items()}}
        if name.startswith('Sample'):return {'cast_'+name[-1]:1.}
        if name in ('Bird apron','Apron embroidery'):
            return mix('apron','border',ease((303-z)/91))
        if name in ('Seat','Waist belt','Waist wraps','Sash knot'):return {'hips':1.}
        if name=='Sash return':return mix('hips','return',ease((416-z)/58))
        if name=='Trailing silk':
            return chain(['hips','silk','silk_tip'],(475-z)/143)
        if name=='Sash fringe':return {'fringe':1.}
        if name=='Ostrich plume':
            t=min(range(21),key=lambda j:(p-plume(j/20)).length)
            return mix('plume','barbs',ease((t-5)/10))
        if self.k==2 and z<425:return mix('hips','wrap',ease((425-z)/73)*ease((99-y)/97))
        return chain(['hips','spine','chest'],(z-449)/73)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        seat=pulse(t,.04,.33,.72,.98) if work else 0
        mounted=seat if self.k==2 else 0
        show=seat if self.k==3 else 0
        inspect=seat if self.k==4 else 0
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau
        progress=ease(t) if turn else 0
        reach=90*progress
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=17*sin(pi*progress)**2
        delta.y+=(106*show+102*inspect+63*mounted)
        delta.z-=93*show+92*inspect+mounted*(76+8*sin(4*p))
        lean=(10 if run else 4 if gait else 1.4)+9*show+7*mounted+9*inspect
        torsion=sin(p)*(8 if run else 3)+16*inspect
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torsion),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torsion),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+9*inspect-5*show,
                         z=(8 if turn else 3)*sin(p)+15*inspect)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                contact=.42 if run else .60
                span=87 if run else 59
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 23)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-reach
                if self.k==2:end.x+=s*14*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=26*sin(pi*phase)**2
            beat=2*p+(.0 if s==1 else pi)
            if work:
                end.x+=s*(47*mounted+8*seat)
                end.y-=mounted*(19+42*cos(beat))+19*show+22*inspect
                end.z+=mounted*(15+11*sin(beat))
            a,b,c=self.leg(d,delta,end,V((s*(.13+.30*mounted),-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if run else 12)*cos(q) if gait else 1.3*sin(q)
            bend=(19 if run else 6)+(5 if gait else 1.1)*sin(q)
            spread=8 if self.k==2 else 9
            roll=3*sin(q-.15)
            swing-=29*mounted+15*show+(25 if s==1 else 6)*inspect
            bend+=38*mounted+31*show+(54 if s==1 else 19)*inspect
            spread+=5*mounted+11*show+5*inspect
            roll+=s*7*show
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-8*inspect,0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            if self.k==2:
                pose['earflap'+d]=rot(x=-6+2*sin(p-.47),y=-s*4)
                pose['tassel'+d]=rot(x=-8+3*sin(q-.92),y=-s*(7+4*sin(p-.79)))
                for i in range(1,len(BELLS)+1):
                    phase=beat if work else q
                    amp=18*mounted+(.0 if work else 16 if run else 13 if gait else 3)
                    pose['bell_'+str(i)+d]=rot(x=amp*sin(phase-i*.13),z=s*amp*.21*cos(phase-.22*i))
        for i,key in enumerate(self.tail_names):
            stroke=sin(p-.39*i)
            flare=1 if turn or gait else .67
            if self.k==2:
                # The coil tightens around a small saddle peg as the rider settles.
                pose[key]=rot(x=(-2.3+1.8*stroke)*(1-mounted),
                              z=(5 if i<2 else 1.9)*stroke*(1-mounted))
            else:
                pose[key]=rot(x=flare*(1.9*stroke)+1.4*inspect,
                              z=flare*(4.4 if i<2 else 1.5)*stroke-6*inspect*max(0,1-i*.4))
        if self.k==2:
            pose['fan']=rot(x=3*sin(p-.62),y=1.8*cos(p-.9))
            pose['wrap']=rot(x=-2-.85*sin(p-.53)-12*mounted,y=1.4*cos(p-.64))
        if self.k==3:
            lift=29 if run else 16 if gait else 10 if turn else 3
            pose['coat_lift']=rot(x=-10*show)
            pose['placket']=rot(x=.54*lean+10*show,z=.45*torsion)
            pose['apron']=rot(x=-lift-71*show+1.7*sin(p-.24))
            pose['border']=rot(x=-3+39*show+3*sin(p-.78))
        if self.k==4:
            pose['return']=rot(x=-(24 if run or turn else 12)+2*sin(p-.43)-58*inspect)
            pose['silk']=rot(x=(21 if run or turn else 10)+3*sin(p-.57)+30*inspect,y=11+15*inspect)
            pose['silk_tip']=rot(x=-4+5*sin(p-.91),y=5*sin(p-1.11)+13*inspect)
            pose['fringe']=rot(x=6*sin(p-1.47),y=8*sin(p-1.41))
            pose['placket']=rot(x=.54*lean,z=.45*torsion)
            for s,d in SIDES:
                pose['skirt'+d]=pose['thigh'+d]@rot(x=-5,y=-s*4)
            pose['plume']=rot(y=4*sin(p-.4),z=2*sin(p-.72))
            pose['barbs']=rot(x=4*sin(p-.87),y=6*sin(p-1.07))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Knyt(plate)
        wearer.animate()
        wearer.save()
