"""First collection Knytling men. Work only on in-memory copies of the four patterns."""
from pathlib import Path
from math import sin,cos,pi,tau,exp
import sys
import bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_harbour import Harbour, Bear, SIDES, ease, rot, chain, mix, pulse

TAIL=['Spiral tail','Curl','Quay spiral','Speckled coil']


class Canal(Harbour):
    cuts={
        '212':(434,90,248,57,795,(178,0,752),(204,5,614),(242,-27,455),'ladder'),
        '222':(397,82,218,80,728,(125,1,680),(185,0,557),(228,-22,439),'sit'),
        '232':(479,88,254,77,814,(151,1,743),(203,1,592),(214,-31,452),'carry'),
        '242':(434,87,242,73,780,(158,1,711),(216,1,578),(233,-32,443),'beam')
    }

    def plan_tail(self,k):
        # The four plates have different seam heights and winding planes.
        if k==1:
            line=[(0,89,372),(0,114,370),(0,140,362),(-12,156,350),(-14,166,337)]
            for j in range(50):
                t=j/49
                r=36-31*t
                a=pi+tau*1.38*t
                line.append((20+r*cos(a),173+19*t,331+r*sin(a)))
        elif k==2:
            line=[(0,71,265),(0,100,260),(0,128,255),(3,149,252),(10,169,252)]
            for i in range(75):
                a=-pi/2+i*.118
                r=52*exp(-i*.023)
                line.append((15+.41*r*cos(a),182+r*cos(a),305+r*sin(a)))
        elif k==3:
            line=[(-45,46,349),(-52,72,338),(-66,98,323),(-76,119,311),(-75,136,307)]
            for j in range(56):
                t=j/55
                r=48-42*t
                a=-pi/2+tau*1.52*t
                line.append((-65+r*.81*cos(a),154+r*.86*cos(a)+6*t,355+r*sin(a)))
        else:
            line=[(0,70,359),(0,104,358),(-8,132,343),(-6,156,321)]
            for j in range(55):
                t=j/54
                a=pi+tau*1.41*t
                r=44-37*t
                line.append((36+r*cos(a),174+24*t,323+r*sin(a)))
        self.path=[V(p)*1120/900 for p in line]
        self.steps=[0,2,4]+[4+round((len(line)-5)*q/8) for q in range(1,9)]

    def side_controls(self,bone,k,s,d):
        if k==1:bone('vest'+d,'chest',(s*126,0,768),(s*155,-34,514))
        if k==4:bone('oilskin'+d,'chest',(s*75,0,758),(s*255,-35,631))

    def controls(self,bone,k):
        if k==1:bone('coil','hips',(139,-127,498),(148,-130,403))
        if k==2:
            bone('lap','hips',(0,-106,492),(0,-155,302))
            bone('fleece','lap',(0,-155,302),(0,-187,163))
            bone('weights','lap',(100,-172,518),(121,-193,338))
            bone('vent','hips',(0,100,452),(0,159,186))
        if k==3:
            bone('apron','hips',(0,-110,546),(44,-138,338))
            bone('border','apron',(44,-138,338),(47,-148,264))
            bone('knot','hips',(-114,-104,548),(-148,-146,374))
            bone('fringe','knot',(-148,-146,374),(-152,-149,237))
        if k==4:
            bone('front','hips',(0,-149,524),(0,-147,325))
            bone('hood','chest',(0,133,827),(0,171,793))
            bone('rope','front',(83,-169,527),(94,-181,381))

    def refit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            if any(key in name for key in ('boot','splayed foot','shoe')) and 'cuff' not in name:
                o.location.z-=min((tr@v.co).z for v in o.data.vertices)
            # The two piping tubes at the rear seam touch x=0. Keep
            # every vertex of a tube on its own side of the vent.
            if name=='Rear piping':
                islands={v.index:[v.index] for v in o.data.vertices}
                for e in o.data.edges:
                    a,b=[islands[i] for i in e.vertices]
                    if a is b:continue
                    if len(a)<len(b):a,b=b,a
                    a.extend(b)
                    for i in b:islands[i]=a
                sides={i:1 if sum((tr@o.data.vertices[j].co).x for j in c)>0 else -1 for i,c in islands.items()}
            for v in o.data.vertices:
                x,y,z=tr@v.co/self.unit
                if self.k==1 and name.endswith('pebbled arm'):
                    sign=1 if x>0 else -1
                    h=ease((z-572)/116)
                    mid=sign*(167+.32*(750-z))
                    x+=sign*19*h+.34*(mid-x)*h
                    y*=1-.28*h
                    z-=13*ease((z-732)/54)
                elif name=='Speckled breast and belly':
                    # Extend the deltoid through the centre of each armhole.
                    x+=(1 if x>0 else -1)*47*ease((abs(x)-100)/38)*ease((z-623)/85)*ease((808-z)/50)*ease((71-abs(y))/51)
                elif name.endswith('open vest'):
                    # Re-cut only the armhole, retaining the line at the brace.
                    x-=(1 if x>0 else -1)*44*ease((abs(x)-98)/63)*ease((z-687)/61)*ease((101-abs(y))/51)
                elif name.endswith('brace'):
                    y+=10*max(-1,min(1,y/58))*ease((z-514)/119)
                    z+=6*ease((z-761)/56)
                elif name=='Canvas seat':
                    y-=7*ease((y-86)/38)*ease((z-389)/48)
                elif name=='Central back strap and keepers':
                    y+=16*ease((702-z)/123)
                elif self.k==2 and ('ankle boot' in name):
                    x=(x-(84 if x>0 else -84))*.91+(84 if x>0 else -84)
                    z-=36*ease((z-102)/103)
                elif self.k==2 and name in ('Left skirt','Right skirt','Mirror sprays','Rear piping','Bound hem','Facing'):
                    if name.endswith(' skirt'):
                        x+=(6 if name.startswith('Left') else -6)
                    side=sides[v.index] if name=='Rear piping' else (1 if x>0 else -1)
                    x+=31*side*ease((y-63)/42)*ease((468-z)/98)*ease((125-abs(x))/77)
                    z+=49*ease((297-z)/112)
                elif name=='Knot and weights':
                    y-=15*ease((536-z)/76)
                elif name=='Right hip knot':
                    x-=36*ease((568-z)/100)
                    y+=24*ease((576-z)/72)
                elif self.k==4 and name=='Folded hood':
                    z-=14*ease((z-747)/54)
                    x*=.82
                elif self.k==4 and name in ('Linen undershirt','Left slate wrap','Right slate wrap'):
                    x*=1+.39*ease((546-z)/83)
                    if y>61 and abs(x)<96 and name=='Linen undershirt':
                        x+=21*(1 if x>=0 else -1)*ease((y-65)/40)*ease((80-abs(x))/42)
                    if y<0:y*=1+.32*ease((501-z)/89)
                elif self.k==4 and name.endswith('tucked breeches'):
                    x=(x-(79 if x>0 else -79))*.88+(79 if x>0 else -79)
                    y*=.75-.32*ease((z-319)/78)
                elif self.k==4 and name.endswith('full sleeve'):
                    x=(x-(202 if x>0 else -202))*.76+(202 if x>0 else -202)
                    y*=.81
                elif self.k==4 and name in ('Cropped oilskin','Canal vine'):
                    x*=1+.10*ease((abs(x)-98)/99)
                    y*=1+.12*ease((abs(x)-85)/77)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R' if name.startswith('Right ') or x<0 else '.L'
        if name==TAIL[self.k-1]:
            j=min(range(len(self.path)),key=lambda i:(self.path[i]-p).length_squared)
            i=next(i for i,end in enumerate(self.steps[1:]) if j<=end)
            return chain(self.tails,i+(j-self.steps[i])/(self.steps[i+1]-self.steps[i])-.5)
        if name in ('Muzzle and throat','Neck scales'):return chain(['chest','neck','head'],(z-self.neck+34)/45)
        if name in ('Smile and eyes','Olive scales','Nuchal knobs','Pale scar above left eye',
                    'Brow crowns','Crown embroidery','Crown fleece','Hood','Granite spots and nuchal knobs',
                    'Mottled cheek pebbles'):return {'head':1.}
        if 'grip' in name or 'mottled hand' in name or 'palm' in name:
            return Bear.weights(self,'paw',p)
        if any(k in name for k in ('sleeve','pebbled arm','gathered cuff','fleece cuff','shoulder cap')):
            if self.k==1 and z>self.shoulder-55:
                if z>738:return mix('shoulder'+d,'chest',ease((z-738)/35))
                return mix('shoulder'+d,'upper_arm'+d,ease((self.shoulder-14-z)/41))
            return Bear.weights(self,name+' sleeve',p)
        if 'splayed foot' in name or 'shoe' in name:return {'foot'+d:1.}
        if any(k in name for k in ('boot','ankle binding','trouser','darned knee','bellows pocket',' leg',' shin','breeches')):
            if z>=self.hip-88:return mix('hips','thigh'+d,ease((self.hip+28-z)/115))
            if z<self.ankle+49:return mix('foot'+d,'shin'+d,ease((z-self.ankle+14)/56))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+50)/99))
        if name in ('Canvas seat','Seat and tail root','Clove seat','Hardware belt','Fly and slanted pocket welts',
                    'Buttonhole welt','Tail socket','Wound apple sash','Double rope belt','Rope girdle') or 'seat pocket' in name:
            return {'hips':1.}
        if self.k==1:
            if name=='Line coil':return {'coil':1.}
            if 'vest' in name or 'patchwork' in name:return mix('chest','vest'+d,ease((742-z)/151))
            if 'brace' in name or 'Central back' in name:
                return mix('hips','chest',ease((z-511)/282))
        if self.k==2:
            if name=='Knot and weights':return mix('hips','weights',ease((543-z)/81))
            if z<532 and any(s in name for s in ('skirt','Mirror sprays','Rear piping','Bound hem','Facing','clasps')):
                f=ease((529-z)/115)
                front=ease((86-y)/147)
                trim=ease((318-z)/98)
                return {'hips':1-f,'lap':front*f*(1-trim),'fleece':front*f*trim,'vent':f*(1-front)}
        if self.k==3:
            if name=='Front diagonal apron':
                return chain(['hips','apron','border'],(548-z)/136)
            if name=='Rear diagonal apron':return {'hips':1.}
            if name=='Right hip knot':return chain(['hips','knot','fringe'],(561-z)/134)
        if self.k==4:
            if name=='Folded hood':return mix('chest','hood',ease((y-93)/57))
            if name=='Knotted rope ends':return mix('front','rope',ease((541-z)/97))
            if name in ('Cropped oilskin','Canal vine','Canal brooch'):
                return mix('chest','oilskin'+d,ease((abs(x)-58)/104))
            if z<554 and ('slate wrap' in name or name=='Linen undershirt'):
                return mix('hips','front',ease((550-z)/111)*ease((88-y)/32))
        return chain(['hips','spine','chest'],(z-self.hip-74)/102)

    def animate(self):
        super().animate()
        if self.k!=1:return
        action=bpy.data.actions['action_212_ladder']
        self.rig.animation_data.action=action
        for frame in range(65):
            t=frame/64
            for s,d in SIDES:
                name='vest'+d
                b=self.rig.pose.bones[name]
                b.location=self.rest[name].inverted()@V((0,0,.026*pulse(t,.05,.38,.64,.96)))
                b.keyframe_insert('location',frame=frame,group=name)
        self.rig.animation_data.action=None
        for bone in self.rig.pose.bones:bone.matrix_basis.identity()

    def motion(self,clip,t):
        k=self.k
        p=t*tau
        work=pulse(t,.05,.38,.64,.96) if clip.startswith('action_') else 0
        high,sit,carry,low=(work if k==v else 0 for v in range(1,5))
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        pivot=ease(t) if turn else 0
        delta=V((0,100*sit+94*low,-5+1.6*sin(p)-148*sit-143*low))
        if gait:
            delta.x=11*cos(p)
            delta.z-=(26 if run else 16)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*pivot)
            delta.z-=21*sin(pi*pivot)**2
        lean=(8 if run else 3 if gait else 1.4)+7*sit+9*low-4*high
        twist=sin(p)*(6 if run else 2)*(1-work)
        pose={'hips':rot(z=90*pivot),'spine':rot(x=lean*.45,z=twist*.36),
              'chest':rot(x=lean*.55,z=twist*.64),'neck':rot(x=-.34*lean-3*low,z=-.35*twist),
              'head':rot(x=-.46*lean+sin(p-.55)-9*high-10*low+7*carry,z=4*sin(p))}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                contact=.42 if run else .60
                span=95 if run else 64
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 25)*sin(pi*flight)**2
            if turn:
                step=min(1.,max(0.,2*pivot-(0 if s==1 else 1)))
                foot_angle=90*ease(step)-90*pivot
                end.x+=s*36*sin(pi*pivot)**2
                end=rot(z=foot_angle)@end
                end.x+=s*11*sin(pi*pivot)**2
                end.z+=32*sin(pi*step)**2
            a,b,c=self.leg(d,delta,end,V((s*(.12-.12*low),-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(18 if run else 11)*cos(q) if gait else 1.3*sin(q)
            bend=(20 if run else 6)+(5 if gait else 1.1)*sin(q)
            spread=[0,7,10,9,7][k]
            roll=3*sin(q-.15)
            swing-=20*sit
            bend+=19*sit
            spread+=13*sit
            overhead=high+(low if s==1 else .27*low)
            tilt=15 if k==1 else 28
            pose['shoulder'+d]=rot(x=-tilt*overhead,y=-s*(5 if k==1 else 2)*overhead)
            pose['upper_arm'+d]=rot(swing-(124-tilt)*overhead,-s*(spread+1*overhead))
            pose['forearm'+d]=rot(-bend-13*overhead,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-13*overhead,0,-s*.56*roll)
            if carry:
                a,b,c=[self.points[j+d] for j in ('upper_arm','forearm','hand')]
                target=V((s*195,-231,547))
                vec=target-a
                line=vec.normalized()
                pole=V((s*.48,.18,-1))
                l,h=(b-a).length,(c-b).length
                r=min(l+h-.01,vec.length)
                along=(r*r+l*l-h*h)/(2*r)
                elbow=line*along+(pole-line*pole.dot(line)).normalized()*max(0,l*l-along*along)**.5
                up=(b-a).rotation_difference(elbow)
                fore=(c-b).rotation_difference(line*r-elbow)
                for joint,goal in [('upper_arm',up),('forearm',up.inverted()@fore),('hand',fore.inverted()@rot(-46,-s*16))]:
                    pose[joint+d]=pose[joint+d].slerp(goal,carry)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            if k==1:pose['vest'+d]=rot(x=-1.4*high,y=-s*(1+2*high))
            if k==4:pose['oilskin'+d]=rot(x=-72*overhead,y=-s*(5+69*overhead+1.8*sin(q)))
        if k==1:pose['coil']=rot(x=-9+3*sin(p-.35)-7*high)
        if k==2:
            pose['lap']=rot(x=-(21 if run else 15 if gait or turn else 5)-57*sit+1.2*sin(2*p))
            pose['fleece']=rot(x=3*sin(p-.58)+6*sit)
            pose['weights']=rot(x=-6+2*sin(p))
            pose['vent']=rot(x=2+.75*cos(p)+7*sit)
        if k==3:
            pose['apron']=rot(x=-(39 if run else 29 if gait or turn else 7)+2*sin(p)*(1-carry))
            pose['border']=rot(x=3*sin(p-.58)*(1-carry))
            pose['knot']=rot(x=-(18 if run else 13 if gait or turn else 6),y=8+8*carry)
            pose['fringe']=rot(x=3*sin(p-.8),y=6)
        if k==4:
            pose['front']=rot(x=-(30 if run else 23 if gait or turn else 6)-81*low+1.3*sin(p))
            pose['hood']=rot(x=-3+2*sin(p-.46))
            pose['rope']=rot(x=-8+3*sin(p-.79))
        for i,key in enumerate(self.tails):
            pose[key]=rot(x=(.35 if i<2 else 1.7)*sin(p-.4*i),z=1.5*cos(p-.26*i))
        pose['tail_0']=rot(x=7*sit+4*high+5*low,z=-3*sin(pi*pivot))@pose['tail_0']
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Canal(plate)
        rig.animate()
        rig.save()
