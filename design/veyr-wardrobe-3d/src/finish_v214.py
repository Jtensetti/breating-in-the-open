"""Wind Reader. Retain the bill profile and re-cut the hat, coat and feather fans."""
import sys
from pathlib import Path
from types import SimpleNamespace
from math import sin, cos, pi, tau, radians
import bpy
from mathutils import Vector as V, Quaternion as Q
sys.path.insert(0,str(Path(__file__).resolve().parent))
import form
import bear_men as b
from bear_men import shape, pipe, orb, on, section
from bear_dress import sheet, petal, cord
from finish_fox import Fox, rot, SIDES, mix, chain, ease
from surface import prepare
from v214 import U

PINE='213f34'
MOSS='384931'
GOLD='edb452'
JET='26242d'
RUSSET='9c4728'
CREAM='ffedd6'
FLAX='debe92'
STRAW='d89b50'
BARK='6b3b27'
# x, y, z of the ball finial, length, half-width and dye.
# The shorter poles are on the side the flies leave. All flies point left (+X).
FLAGS=[(-53,30,920,144,10,'e4972a'),(-34,-26,886,171,10,'ffe8bd'),
       (-79,57,959,156,11,'437491'),(48,18,884,121,10,'51633c'),(37,-34,852,110,8,'40766d')]
TOES=('toe_inner','toe','toe_outer','hallux')
NECK=[(608,20,20,0,-12),(634,25,24,0,-2),(655,22,22,0,1),(673,22,23,0,3),
      (689,21,23,0,7),(707,20,24,0,7),(724,23,27,0,2),(735,28,30,0,-5),
      (749,34,34,0,-11),(763,33,34,0,-12),(779,30,31,0,-10),(788,19,23,0,-8),(794,7,8,0,-8)]
COAT=[(295,119,107,0,4),(321,116,102,0,4),(350,109,91,0,4),(388,98,84,0,4),
      (423,86,75,0,4),(449,70,62,0,4),(470,59,53,0,3),(486,56,48,0,1),
      (500,58,49,0,1),(512,55,48,0,2),(539,58,53,0,2),(568,67,58,0,-.5),
      (595,74,60,0,-2),(618,82,56,0,1),(630,82,50,0,2),(638,66,46,0,2),
      (646,43,37,0,2),(654,36,32,0,2),(675,40,36,0,2)]


def feather(a,bottom,r,dye,axis=(1,0,0)):
    # A folded plane with a raised shaft and tapered barb tips.
    x=V(axis).normalized()
    u=V(a)
    v=V(bottom)-u
    n=x.cross(v).normalized()
    rows=[]
    for t,w in [(0,.38),(.23,.91),(.5,1),(.78,.68),(.97,.2),(1,.024)]:
        c=u+t*v+sin(t*pi)*n*r*.27
        rows.extend([c-x*w*r,c+n*w*r*.31,c+x*w*r])
    faces=[]
    for j in range(5):
        for m in (0,1):
            k=j*3+m
            faces.append((k,k+1,k+4,k+3))
    form.mesh([b.xyz(p) for p in rows],faces,dye)


def helmet():
    def brim(a,t,upper=False):
        if upper:
            return 82*t*sin(a),-5-77*t*cos(a),832-20*t*t+6*t*cos(a)
        return 132*t*sin(a),-5-127*t*cos(a),789-13*t*t+18*t*cos(a)+2*t*t*sin(3*a)
    for high in (False,True):
        section('Upper brim' if high else 'Lower brim')
        sheet(lambda t,q:brim(tau*q,.014+.986*t,high),9,36,
              lambda i,j:('d79a4d','e3ad5a','f1c170')[(i+(j%3==0))%3])
        for r in (.64,1):
            pipe([brim(tau*j/36,r,high) for j in range(36)],2 if r==1 else 1.2,
                 'b87534' if r==1 else GOLD,4,True)
    section('Open crown')
    for i in range(16):
        a=tau*i/16
        pipe([brim(a,.41),brim(a,.62,True)],3.6,STRAW,5)
    for i,(x,y,z,length,w,dye) in enumerate(FLAGS):
        section('Finial '+str(i))
        pipe([(.42*x,.42*y,827),(x,y,z)],1.9,BARK,5)
        orb((x,y,z),4,b.brass,7,4)
        section('Pennant '+str(i))
        def fly(t,q):
            return x+length*t,y+3*t*sin(10*t+.7*i),z-8-4*t+(q-.5)*2*w*(1-.63*t*t)+4*t*sin(t*9)
        sheet(fly,16,5,lambda a,j:GOLD if j in (0,4) else dye)


def face():
    section('Crest and gorget')
    shape(NECK,lambda i,j:JET if i>=9 or i>=7 and min(j,23-j)>7 else CREAM,24)
    section('Bill')
    profile=[(-30,18,742,18),(-43,14.4,738,15),(-60,11.3,732,11.1),
             (-79,9,723,8.35),(-99,6.7,711,6.8),(-115,5.2,700,5.15),
             (-129,3.8,688,4.35),(-140,2.4,676,3.38),(-148,1.3,664,2.1),(-151,.27,658,.5)]
    b.skin([[(w*sin(tau*j/14),y,z+h*cos(tau*j/14)) for j in range(14)]
            for y,w,z,h in profile],lambda i,j:'bd6039' if min(j,13-j)<3 else '873827')
    section('Gaze')
    for s,label in b.SIDES:
        side=label.strip()
        for i in range(6):
            a=s*(.39+i*.41)
            feather((27*sin(a),-8-30*cos(a),751),
                    (29*sin(a),-4-31*cos(a),707+5*sin(3*a)),7,CREAM if i%2 else FLAX,(cos(a),sin(a),0))
        for x,y,z,r,c in [(20,-37,755,10,JET),(21,-42,755,7,'e39833'),
                          (22,-46,755,4.7,'110f16'),(21,-49,758,2,'ffffff')]:
            orb((s*x,y,z),r,c,9,5)
        pipe([(s*9,-45,762),(s*26,-37,772),(s*33,-22,768)],[3,6,2],'392b23',5)
        for j in range(6):
            feather((s*14,9,750),(s*(36+4*j),57+10*j,674+9*j),13,JET if j%2 else '4a4442')
        section(side+' hat tassel')
        pipe([(s*36,-15,784),(s*48,-19,742),(s*58,-15,704),(s*62,-20,685)],2,BARK,5)
        orb((s*62,-20,685),5,b.brass,7,4)
        pipe([(s*62,-20,683),(s*64,-20,666)],[3,8],GOLD,7)
        section('Gaze')


def tunic():
    section('Compass tunic')
    shape(COAT[5:],lambda i,j:GOLD if i==12 else PINE,24,cap=False)
    section('Embroidery')
    pipe([on(COAT,x,z,2.3) for x,z in [(25,670),(22,642),(0,600),(-27,569),
          (-47,536),(-42,501)]],2.2,GOLD,5)
    for back in (False,True):
        for s in (-1,1):
            for i in range(2):
                points=[]
                for j in range(15):
                    a=j/14
                    x=s*(25+16*a*cos(a*7.7))
                    z=(592 if back else 523)+18*i+15*a*sin(7.7*a)+s*6
                    points.append(on(COAT,x,z,2,back))
                pipe(points,1.4,GOLD,4)
    for i in range(8):
        a=i*pi/4
        size=31 if i%2==0 else 17
        pts=[]
        for da,d in [(-.4,6),(0,size),(.4,6),(0,1)]:
            x=29+.82*d*sin(a+da)
            pts.append(on(COAT,x,591+d*cos(a+da),2.6))
        form.mesh([b.xyz(v) for v in pts],[(0,1,2),(0,2,3)],GOLD)
    orb(on(COAT,29,591,4),5,b.brass,8,4)
    section('Saddle belt')
    shape([(454,72,65,0,4),(461,70,63,0,4),(475,64,59,0,3),(480,63,58,0,3)],
          lambda i,j:BARK if i==1 else 'a35428',24,cap=False)
    b.buckle((0,-62,468),38,22,3)
    for s,label in b.SIDES:
        side=label.strip()
        section(side+' tunic vent')
        def panel(t,q):
            a=.026+.44*t**1.25+q*(pi-.45-.44*t**1.25-.68*t**.48)
            z=464-169*t+32*t*t*sin(a*1.52)**2
            w,d,cx,cy=b.sample(COAT,z)
            return s*(w+6)*sin(a),cy-(d+6)*cos(a),z
        sheet(panel,10,16,lambda i,j:GOLD if i==9 or j in (0,15) else MOSS if j%3==0 else PINE)
        for j in (.06,.19,.32):
            pipe([panel(.94-v/17,j+v*.011) for v in range(6)],2,GOLD,4)
        if s>0:
            section('Belt tassels')
            for i in range(2):
                pipe([(s*53,-41,471),(62+9*i,-60,437),(72+9*i,-70,412-i*9)],2,BARK,5)
                pipe([(72+9*i,-70,412-i*9),(74+9*i,-75,378-i*9)],[4,9],GOLD,8)


def limbs():
    # Bridge the two upper legs inside the back vent, under the fan.
    section('Seat facing')
    shape([(367,27,34,0,6),(399,61,55,0,6),(428,65,57,0,5),(461,49,46,0,4)],CREAM,18)
    for s,label in b.SIDES:
        side=label.strip()
        section(side+' breeches')
        shape([(212,25,26,s*55,0),(227,30,31,s*54,-2),(238,33,34,s*53,-5),
               (253,28,30,s*52,-7),(264,30,34,s*51,-9),(279,34,37,s*50,-9),
               (305,39,41,s*49,-8),(335,41,46,s*46,-4),(376,42,50,s*43,1),
               (414,40,48,s*39,5),(456,33,36,s*36,4)],CREAM,18,
              warp=lambda i,a,x,y,z:(x+1.6*sin(8*a+i),y+cos(6*a),z+2*sin(5*a+i)))
        section(side+' tarsus')
        shape([(10,11,14,s*81,5),(22,19,18,s*81,6),(34,15,16,s*80,8),(45,12,14,s*80,9),
               (62,10,12,s*78,10),(84,11,12,s*76,11),(105,12,13,s*75,12),
               (123,14,16,s*73,12)],lambda i,j:'926240' if i%2 else '6f4934',14)
        for z in range(36,95,9):
            b.pipe([(s*(81-z*.06)+13*sin(tau*i/10),9-13*cos(tau*i/10),z) for i in range(10)],
                   1.5,BARK,4,True)
        section(side+' greave')
        armor=[(91,16,19,s*75,12),(101,17,19,s*75,12),(153,24,28,s*67,8),
               (191,30,34,s*60,4),(212,30,33,s*57,1),(221,32,35,s*56,0)]
        shape(armor,lambda i,j:GOLD if i in (0,4) else RUSSET,16)
        pipe([on(armor,x*s,z,2) for x,z in [(73,101),(66,153),(60,186)]],1.7,GOLD,5)
        for j in range(4):
            z=121+j*15
            petal(on(armor,(71-3*j)*s,z,3),13*(-1)**j,19,4,GOLD)
        orb(on(armor,s*60,190,2),8,'ee8258',8,5)
        for j,(dx,y) in enumerate([(-40,-39),(0,-63),(41,-38),(-12,49)]):
            section(side+' '+TOES[j])
            a=V((s*81,6,20))
            v=V((s*dx,y,0))
            pipe([a,a+.32*v+V((0,0,-7)),a+.68*v+V((0,0,-10)),a+.87*v+V((0,0,-8)),a+v+V((0,0,-12))],
                 [11,9,8,7,5],'88583a',8)
            pipe([a+.84*v+V((0,0,-6)),a+v+V((0,0,-9)),a+1.13*v+V((0,0,-19.42))],
                 [6,4,.65],JET,7)
        section(side+' wing')
        shape([(417,10,13,s*155,20),(440,24,27,s*147,16),(459,28,31,s*143,15),
               (494,32,34,s*133,11),(516,31,36,s*121,8),(532,32,34,s*115,5),
               (549,31,31,s*108,4),(570,30,30,s*101,3),(598,26,29,s*93,2),
               (611,22,25,s*86,1),(622,12,16,s*80,2)],CREAM,16)
        for i in range(5):
            section(side+' fan '+str(i))
            a=i/4
            x=155+43*a
            y=-26+71*a
            for j in range(3):
                feather((s*(126+22*a+j*5),y*.56,486-j*17),
                        (s*(x+10*j),y+26*j,244+46*a+14*j),24,JET if j!=2 else '4a4546',(.6,1,0))
            for j in range(2):
                feather((s*(116+18*a),y*.55,537-j*30),(s*(x+10*j),y+10*j,370+24*a-20*j),
                        21,FLAX if j else CREAM,(.55,1,0))
        section(side+' wing coverts')
        orb((s*80,1,607),(20,28,21),CREAM,12,8)
        pipe([(s*64,-29,594),(s*67,-18,619),(s*68,2,625),(s*67,22,614),
              (s*68,28,595)],[3,4,4,4,3],GOLD,6)
        for j in range(4):
            for i in range(5):
                x=91+10*j+i*5
                feather((s*x,-15+i*8,611-26*j),(s*(x+30),-36+i*15,500-28*j),
                        15,FLAX if (i+j)%3==0 else CREAM,(.5,1,0))
    for j in (-1,0,1):
        section('Tail fan '+str(j))
        for i in range(3):
            a=j+(i-1)*.28
            for layer in range(3):
                feather((a*24,69+7*layer,429),(a*51,134-12*layer,252+44*layer+19*a*a),
                        17,[JET,FLAX,CREAM][layer])


def model():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    b.scale(1.95,834)
    limbs()
    tunic()
    face()
    helmet()
    group=bpy.data.collections.new('The Wind Reader')
    bpy.context.scene.collection.children.link(group)
    root=bpy.data.objects.new('V214',None)
    group.objects.link(root)
    root['plate']='V214'
    parts=form.finish(group)
    prepare(parts)
    floor=min(v.co.z for obj in parts for v in obj.data.vertices)
    for obj in parts:
        obj.parent=root
        for v in obj.data.vertices:v.co.z-=floor
    bpy.context.view_layer.update()
    print('TRIANGLES',sum(len(o.data.loop_triangles) for o in parts),'FLOOR',floor,flush=True)
    return root


def wind(t,action):
    return rot(y=-3-4*sin(t*tau),z=11*sin(t*tau) if action else 0)


class Reader(Fox):
    def __init__(self):
        self.plate='V214'
        self.verb='wind_shift'
        self.unit=U
        root=self.root=model()
        self.parts=list(root.children)
        data=bpy.data.armatures.new('Birdfolk')
        self.rig=bpy.data.objects.new('Birdfolk',data)
        self.rig.parent=root
        self.rig['motion_owner']='baked'
        root.users_collection[0].objects.link(self.rig)
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def joint(name,parent,a,dest):
            ob=data.edit_bones.new(name)
            ob.head,ob.tail=V(a)*U,V(dest)*U
            self.points[name]=V(a)
            if parent:ob.parent=data.edit_bones[parent]
        joint('root',None,(0,0,0),(0,0,55))
        joint('hips','root',(0,4,408),(0,4,467))
        joint('spine','hips',(0,4,467),(0,3,548))
        joint('chest','spine',(0,3,548),(0,1,636))
        joint('neck','chest',(0,1,636),(0,5,721))
        joint('head','neck',(0,5,721),(0,-11,784))
        joint('belt_drop','hips',(56,-41,468),(75,-74,381))
        for s,d in SIDES:
            joint('shoulder'+d,'chest',(s*35,1,624),(s*84,1,611))
            joint('upper_arm'+d,'shoulder'+d,(s*84,1,611),(s*121,8,516))
            joint('forearm'+d,'upper_arm'+d,(s*121,8,516),(s*143,15,459))
            joint('hand'+d,'forearm'+d,(s*143,15,459),(s*154,20,418))
            for j in range(5):
                joint('fan'+str(j)+d,'hand'+d,(s*(134+j*4),j*7-11,465),
                      (s*(162+11*j),-20+j*17,276+j*13))
            joint('thigh'+d,'hips',(s*39,5,414),(s*51,-9,264))
            joint('shin'+d,'thigh'+d,(s*51,-9,264),(s*75,12,105))
            joint('tarsus'+d,'shin'+d,(s*75,12,105),(s*81,6,25))
            joint('foot'+d,'tarsus'+d,(s*81,6,25),(s*81,-15,14))
            for j,(x,y) in enumerate([(-40,-39),(0,-63),(41,-38),(-12,49)]):
                joint(TOES[j]+d,'foot'+d,(s*81,6,20),(s*(81+x),6+y,8))
            joint('panel'+d,'hips',(s*52,-42,463),(s*84,-65,312))
            joint('tassel'+d,'head',(s*36,-15,784),(s*62,-20,685))
        for j in (-1,0,1):
            joint('tail'+str(j),'hips',(j*24,69,429),(j*51,134,265))
        for i,(x,y,z,length,w,dye) in enumerate(FLAGS):
            parent='head'
            for j in range(4):
                name=f'flag_{i}_{j}'
                joint(name,parent,(x+j*length*.25,y,z-8),(x+(j+1)*length*.25,y,z-8))
                parent=name
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in data.bones}
        ends=dict(self.points)
        for _,d in SIDES:ends['foot'+d]=self.points['tarsus'+d]
        self.step_chain=SimpleNamespace(points=ends)
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left') else '.R'
        if name.startswith('Pennant '):
            i=int(name[-1])
            return chain([f'flag_{i}_{j}' for j in range(4)],(x-FLAGS[i][0])*4/FLAGS[i][3]-.48)
        if name=='Crest and gorget':return chain(['chest','neck','head'],(z-632)/45)
        if name.endswith('hat tassel'):return {'tassel'+d:1.}
        if name.startswith('Finial ') or name in ('Bill','Gaze','Upper brim','Lower brim','Open crown'):return {'head':1.}
        if name.startswith('Tail fan'):return {'tail'+name.split()[-1]:1.}
        if ' fan ' in name:return {'fan'+name[-1]+d:1.}
        if 'wing' in name:
            if z>=569:return mix('shoulder'+d,'upper_arm'+d,ease((625-z)/37))
            return chain(['upper_arm'+d,'forearm'+d,'hand'+d],(557-z)/68)
        if name.endswith('breeches'):
            if z>=323:return mix('hips','thigh'+d,ease((435-z)/77))
            return mix('shin'+d,'thigh'+d,ease((232-z)/-62))
        if name.endswith('greave'):return {'shin'+d:1.}
        if name.endswith('tarsus'):
            if z>68:return mix('tarsus'+d,'shin'+d,ease((z-79)/36))
            return mix('foot'+d,'tarsus'+d,ease((z-12)/32))
        if name.split()[-1] in TOES:return {name.split()[-1]+d:1.}
        if name.endswith('tunic vent'):return mix('hips','panel'+d,ease((461-z)/85))
        if name=='Belt tassels':return mix('hips','belt_drop',ease((471-z)/29))
        if name=='Saddle belt':return {'hips':1.}
        return chain(['hips','spine','chest'],(z-477)/65)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        turn=clip=='turn'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        p=tau*t
        sweep=ease((t-.155)/.845) if turn else 0
        yaw=90*sweep
        lean=9 if run else 5 if gait else 1.5
        delta=V((6*cos(p) if gait else 0,0,-6+1.6*sin(p)))
        if gait:delta.z-=13+4*cos(p*2)
        if turn:delta.z-=16*sin(pi*sweep)**2
        # The bill settles into a short hold before each eye movement.
        scan=sin(p)*32 if work else 6*sin(p) if turn else .9*sin(p*2)**3
        pose={'hips':rot(z=yaw),'spine':rot(x=lean*.45+.75*cos(p),z=1.6*sin(p)),
              'chest':rot(x=lean*.55+.6*sin(p),z=2*sin(p)),
              'neck':rot(x=-lean*.5,z=scan*.4),
              'head':rot(x=-lean*.5+2*cos(p),z=scan*.6-3.6*sin(p)),
              'belt_drop':rot(x=-8+3*sin(p-.8),y=-10)}
        head=Q()
        for key in ('hips','spine','chest','neck','head'):head=head@pose[key]
        for s,d in SIDES:
            u=(t+(0 if s==1 else .5))%1
            q=u*tau
            end=self.points['shin'+d].copy()
            contact=.43 if run else .58
            tuck=0
            phase=0
            if gait:
                span=89 if run else 57
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    tuck=sin(pi*flight)**2
                    end.y+=span*cos(pi*flight)
                    end.z+=(64 if run else 38)*tuck
            if turn:
                phase=min(1.,max(0.,2*sweep-(0 if s>0 else 1)))
                foot=self.points['foot'+d]
                end+=rot(z=90*ease(phase)-yaw)@foot-foot
                tuck=sin(pi*phase)**2
                end.z+=34*tuck
            # Solve to the elevated ankle. The tarsometatarsus carries the foot.
            ankle=self.points['tarsus'+d]
            end=ankle+(end-self.points['shin'+d])
            a,c,f=Fox.leg(self.step_chain,d,delta,end,V((s*.09,-1,0)))
            if turn:f=f@rot(z=90*ease(phase)-yaw)
            pose['thigh'+d]=a
            pose['shin'+d]=c
            pose['tarsus'+d]=f
            pose['foot'+d]=rot(x=6*tuck)
            for toe in TOES:pose[toe+d]=rot(x=(12 if toe!='hallux' else -14)*tuck)
            fold=sin(pi*min(t/.31,1.))**2 if turn else 0
            wing=(11 if run else 4 if gait else 0)+3*sin(q-.65)+16*sin(pi*t)**2*work
            pose['shoulder'+d]=rot(y=-s*(7+.24*wing))
            pose['upper_arm'+d]=rot(x=8+4*sin(q),y=-s*(7+.55*wing))
            pose['forearm'+d]=rot(x=6+14*fold,y=s*1.5)
            pose['hand'+d]=rot(x=3+12*fold+2*sin(q-.4),y=s*3)
            for j in range(5):
                pose['fan'+str(j)+d]=rot(x=(j-2)*(1+wing*.17)+2*sin(q-.3*j),y=-s*.12*wing)
            pose['tassel'+d]=rot(x=2*sin(q-.64),y=-s*3)
            pose['panel'+d]=rot(x=min(0,a.to_euler().x*48)-5,y=-s*(8+9*gait))
        for j in (-1,0,1):
            pose['tail'+str(j)]=rot(x=10+8*gait+4*sin(p-.5),y=-j*(3+7*sin(pi*t)**2))
        # Transform a common world heading to head space. Add only bending on the child links.
        for i in range(len(FLAGS)):
            pose[f'flag_{i}_0']=head.inverted()@wind(t,work)
            for j in range(1,4):
                pose[f'flag_{i}_{j}']=rot(y=(3.6+j)*sin(2*p-j*.91-i*.44),
                                          z=1.5*cos(2*p-j*.77-i*.44))
        return delta,pose


if __name__=='__main__':
    reader=Reader()
    reader.animate()
    reader.save()
