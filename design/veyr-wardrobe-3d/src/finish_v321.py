"""V321: folded glassblower's apron, breathing clearance and independent leather leaves."""
from pathlib import Path
from math import sin,cos,pi,tau,sqrt
from functools import lru_cache
import sys,bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_horn_women import Horn,CUT,rot,ease,mix,chain,SIDES
CUT['V321']=(1.896571/910,62,112,151,164,'fold')
DUR={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36,'action_V321_fold':64}

# Fraction of the standing study retained by the moving cut.
REDUCTION={
    'Ivory mask':.148, 'Blue pin lights':.22, 'Horn mask seat':.052,
    'Nape and speckled head':.107, 'Lowered hood':.05,
    'charcoal gathers':.158, 'forearm':.25, 'crescent hand':.25,
    'bare ankle':.25, 'rolled cuff':.046, 'maple clog':.081,
    'front apron':.11, 'rear apron':.11, 'Plum back':.055,
}

@lru_cache(None)
def leather(clip):
    # Independent damped responses to periodic belt acceleration. Soft
    # acceleration stop at the attached waistband, bounded lower hinges.
    n=4*DUR[clip];dt=1/120
    omega=tau/(n*dt);amp=.007 if clip=='idle-loop' else .018
    theta=[0.]*4;vel=theta.copy();rows=[]
    for i in range(10*n+1):
        p=i*omega*dt
        if i>=9*n and i%4==0:rows.append(tuple(theta))
        for j in range(4):
            w=sqrt(9.81/(.42+.03*j))
            target=amp*omega**2*sin(p+(j%2)*pi+.4*(j//2))/.46
            vel[j]+=dt*(target-2*.45*w*vel[j]-w*w*theta[j])
            theta[j]+=dt*vel[j]
            theta[j]=max(-.066,min(.066,theta[j]))
    return rows

class Glass(Horn):
    def accessories(self,bone):
        arm=self.rig.data.edit_bones
        def put(name,start,end):
            j=arm[name];j.head=V(start)*self.unit;j.tail=V(end)*self.unit
            self.points[name]=V(start)
        for name,a,b in [('hips',(0,0,500),(0,0,574)),('spine',(0,0,574),(0,0,645)),
            ('chest',(0,0,645),(0,0,745)),('neck',(0,0,745),(0,0,789)),('head',(0,0,789),(0,0,885))]:
            put(name,a,b)
        for s,d in SIDES:
            a,b,c=V((s*112,0,722)),V((s*153,1,602)),V((s*165,-17,475))
            for k,start,end in [('upper_arm',a,b),('forearm',b,c),('hand',c,c+V((s*4,-8,-101)))]:
                put(k+d,start,end)
                if k!='hand':
                    for i,f in enumerate((.27,.68),1):put(k+'_twist'+str(i)+d,start.lerp(end,f),start.lerp(end,f+.25))
            put('shoulder'+d,(s*24,0,734),a)
            put('Grip'+d[1:],c+V((0,-10,-60)),c+V((0,-42,-60)))
            a,b,c=V((s*56,0,488)),V((s*66,-2,291)),V((s*61,-3,58))
            put('thigh'+d,a,b);put('shin'+d,b,c);put('foot'+d,c,(s*62,-74,15))
            put('toe'+d,(s*62,-74,15),(s*62,-106,12));put('Sole'+d,(s*62,-55,0),(s*62,-85,0))
            for name,y in [('front',-73),('rear',72)]:
                bone(name+d,'hips',(s*53,y,550),(s*66,y*1.2,401))
                bone(name+'_tip'+d,name+d,(s*66,y*1.2,401),(s*85,y*1.35,279))
        bone('bow','hips',(0,-77,557),(0,-104,409))
        bone('hood','chest',(0,54,739),(0,82,685))

    def fit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy(); inv=tr.inverted()
            for v in o.data.vertices:
                p=tr@v.co/self.unit
                s=1 if p.x>=0 else -1
                if name.endswith('charcoal gathers'):
                    side=1 if name.startswith('Left') else -1
                    p.x=side*(64+(side*p.x-64)*.76)
                    p.y*=.73
                if name.endswith('apron'):
                    q=ease((548-p.z)/170)
                    p.y*=1+(.53 if name.endswith("front apron") else .28)*q
                    p.x*=1+.035*q
                if name.endswith(('crescent hand','forearm','rolled cuff')):
                    p.x+=s*9*ease((650-p.z)/125)
                if name.endswith('gathered linen'):
                    # Keep lower blousing above folded leather.
                    p.z+=8*ease((634-p.z)/60)
                v.co=inv@(p*self.unit)
            # Keep the hands, the four embroidered leaves and the eye inlays
            # at their original moving density. Take most of the savings from
            # the mask backing, the loose trouser folds and the hood.
            section=name.removeprefix('Left ').removeprefix('Right ')
            ratio=REDUCTION.get(section,.075)
            mod=o.modifiers.new('Reduced moving cut','DECIMATE');mod.ratio=ratio
            bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
            o.data.validate();o.data.update()
            if name.endswith('maple clog'):
                low=min((tr@v.co).z for v in o.data.vertices)
                for v in o.data.vertices:v.co.z-=low

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left') else '.R' if name.startswith('Right') else '.L' if x>=0 else '.R'
        if name in ('Horn mask seat','Blue pin lights','Ivory mask') or name.endswith('open ear'):return {'head':1}
        if name=='Nape and speckled head':return chain(['chest','neck','head'],(z-735)/36)
        if name=='Lowered hood':return mix('chest','hood',ease((752-z)/65))
        if name in ('Double sash','Seat'):return {'hips':1}
        if name=='Tan bow':return mix('hips','bow',ease((550-z)/85))
        if name.endswith('front apron'):return chain(['hips','front'+d,'front_tip'+d],(550-z)/117)
        if name.endswith('rear apron'):return chain(['hips','rear'+d,'rear_tip'+d],(550-z)/117)
        if name.endswith('charcoal gathers'):
            if z>=365:return mix('thigh'+d,'hips',ease((z-365)/110))
            if z>=177:return mix('shin'+d,'thigh'+d,ease((z-255)/88))
            return mix('foot'+d,'shin'+d,ease((z-63)/59))
        if name.endswith('maple clog'):return {'foot'+d:1}
        if name.endswith('bare ankle'):return mix('foot'+d,'shin'+d,ease((z-58)/35))
        if name.endswith('work sleeve'):return mix('chest','upper_arm'+d,ease((754-z)/88))
        if name.endswith('rolled cuff'):return mix('upper_arm'+d,'forearm'+d,ease((627-z)/47))
        if name.endswith('forearm'):return mix('upper_arm'+d,'forearm'+d,ease((618-z)/47))
        if name.endswith('crescent hand'):return mix('forearm'+d,'hand'+d,ease((482-z)/35))
        return chain(['hips','spine','chest'],(z-574)/70)

    def motion(self,clip,t):
        p=t*tau;walk=clip=='walk-loop';run=clip=='run-loop'
        action=clip.startswith('action_');turn=clip=='turn'
        stride=87 if run else 62 if walk else 0
        # The worker bows toward the tied fold, takes a deep breath, then
        # rests his palms at the waist above the apron before straightening.
        dip=sin(pi*t)**2 if action else 0
        delta=V((5*cos(p),0,-(18 if run else 13 if walk else 5)-3*cos(2*p)-22*dip))
        pose={'hips':rot(z=90*ease(t) if turn else 0),'spine':rot(8*dip+1.6*sin(p)),
              'chest':rot(-3*dip-1.6*sin(p),0,1.3*sin(p)),
              'neck':rot(-4*dip),'head':rot(8*dip+2*sin(p),0,6*sin(p)),
              'hood':rot(x=2*sin(p-.5)), 'bow':rot(x=-2-3*sin(p-.5))}
        sample=leather(clip)[round(t*DUR[clip])]
        for j,(s,d) in enumerate(SIDES):
            u=(t+(.5 if s<0 else 0))%1;q=u*tau
            foot=self.points['foot'+d].copy()
            contact=.38 if run else .54
            if stride:
                if u<contact:foot.y+=stride*(2*u/contact-1)
                else:
                    phase=pi*(u-contact)/(1-contact);foot.y+=stride*cos(phase)
                    foot.z+=(54 if run else 38)*sin(phase)**2
            a,b,c=self.leg(d,delta,foot,V((s*.115,-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=a,b,c
            swing=(12 if run else 8 if walk else 1.4)*cos(q)
            pose['upper_arm'+d]=rot(swing,-s*4)
            pose['forearm'+d]=rot(-8+2*sin(q))
            pose['hand'+d]=rot(0)
            if action:
                # Two-link reach: fingers approach the crease above the apron
                # with the elbow outside the loose sleeve.
                A,B,C=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
                target=C.lerp(V((s*83,-134,623)),dip)-A
                l,h=(B-A).length,(C-B).length
                r=min(target.length,l+h-.03)
                direction=target.normalized()
                along=(r*r+l*l-h*h)/(2*r)
                pole=V((s*.85,.30,-1))
                bend=(pole-direction*pole.dot(direction)).normalized()
                elbow=direction*along+bend*sqrt(max(0,l*l-along*along))
                upper=(B-A).rotation_difference(elbow)
                fore=(C-B).rotation_difference(direction*r-elbow)
                pose['upper_arm'+d]=upper
                pose['forearm'+d]=upper.inverted()@fore
                pose['hand'+d]=fore.inverted()@rot(-5*dip,0,s*7*dip)
            thigh=a.to_euler().x*180/pi
            for k,name in enumerate(('front','rear')):
                sign=-1 if k==0 else 1
                # Follow the advancing leg but keep the fixed top of each leaf.
                move=min(17,max(-17,thigh))
                r=sample[j*2+k]*180/pi
                pose[name+d]=rot((.75 if k==0 else .7)*move+sign*(10 if k==0 else 4)+r,0,-s*4)
                pose[name+'_tip'+d]=rot(sign*(3 if k==0 else 2)+.4*r)
        return delta,pose

if __name__=='__main__':
    model=Glass('V321');model.rig.name=model.rig.data.name='Shadowfolk'
    model.rig['lineage']='Shadowfolk'
    model.animate();model.save()
