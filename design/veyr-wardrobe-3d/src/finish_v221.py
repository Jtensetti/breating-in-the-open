"""V221: seated lean and independent head turn beneath pinned hood."""
from pathlib import Path
from math import sin,cos,pi,tau,sqrt
from functools import lru_cache
import sys,bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_horn_women import Horn,CUT,rot,ease,mix,chain,SIDES
UNIT=2.035780/910
CUT['V221']=(UNIT,53,91,130,135,'saddle')
DUR={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36,'action_V221_saddle':64}

@lru_cache(None)
def hood_spring(clip):
    # Shared flexure below the rigid ridge pins, settled at 120 Hz.
    n=4*DUR[clip];dt=1/120;f=tau/(n*dt)
    x=v=0.;rows=[]
    for i in range(10*n+1):
        p=i*dt*f
        if i>=9*n and i%4==0:rows.append(x)
        v+=dt*(.20*f*f*sin(p)-11*v-55*x)
        x=max(-.039,min(.039,x+dt*v))
    return rows

class Tentmaker(Horn):
    def accessories(self,bone):
        arm=self.rig.data.edit_bones
        def put(name,start,end):
            j=arm[name];j.head=V(start)*self.unit;j.tail=V(end)*self.unit
            self.points[name]=V(start)
        for name,a,b in [('hips',(0,0,450),(0,0,498)),('spine',(0,0,498),(0,0,575)),
            ('chest',(0,0,575),(0,0,650)),('neck',(0,0,650),(0,0,723)),('head',(0,0,723),(0,0,800))]:
            put(name,a,b)
        for s,d in SIDES:
            a,b,c=V((s*89,0,649)),V((s*130,-1,535)),V((s*135,-35,425))
            for k,start,end in [('upper_arm',a,b),('forearm',b,c),('hand',c,c+V((s*4,-8,-72)))]:
                put(k+d,start,end)
                if k!='hand':
                    for i,f in enumerate((.27,.68),1):put(k+'_twist'+str(i)+d,start.lerp(end,f),start.lerp(end,f+.25))
            put('shoulder'+d,(s*20,0,660),a)
            put('Grip'+d[1:],c+V((0,-10,-43)),c+V((0,-42,-43)))
            a,b,c=V((s*44,0,440)),V((s*55,-4,227)),V((s*53,0,48))
            put('thigh'+d,a,b);put('shin'+d,b,c);put('foot'+d,c,(s*55,-65,15))
            put('toe'+d,(s*55,-65,15),(s*58,-91,12));put('Sole'+d,(s*53,-54,0),(s*53,-85,0))
        bone('tent','chest',(0,0,689),(0,26,790))
        bone('roll','hips',(0,54,480),(0,111,450))

    def fit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy(); inv=tr.inverted()
            for v in o.data.vertices:
                p=tr@v.co/self.unit
                s=(1 if p.x>=0 else -1)
                if name in ('Wound roll','Tool flower') or name.endswith(('wound end','harness')):
                    q=ease((p.y-42)/35)
                    p.z+=40*q
                    if name.endswith('harness'):
                        p.z+=18*ease((485-p.z)/70)
                    p.y+=12*q
                if name=='Canvas peak':
                    p.z+=14*ease((p.z-804)/18)
                if name.endswith(('full sleeve','cuff','hand')):
                    p.x+=s*7*ease((650-p.z)/180)
                if name=='Breeches':
                    p.x=s*(51+(abs(p.x)-51)*.88) if p.z<380 else p.x
                    p.y*=.82
                v.co=inv@(p*self.unit)
            ratio=.38 if name in ('Porcelain','Night crown','Face lining') or name.endswith(('lens','small ear','hand','riding boot')) else .23 if name.endswith(('full sleeve','wound end','harness','brace')) else .26 if name in ('Market hood','Canvas peak','Breeches') else .19
            mod=o.modifiers.new('Motion cut','DECIMATE');mod.ratio=ratio
            bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
            o.data.validate();o.data.update()
            if name.endswith('riding boot'):
                low=min((tr@v.co).z for v in o.data.vertices)
                for v in o.data.vertices:v.co.z-=low

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left') else '.R' if name.startswith('Right') else '.L' if x>=0 else '.R'
        if name in ('Night crown','Freckles','Face lining','Porcelain','Brow ridges') or name.endswith(('small ear','lens')):return {'head':1}
        if name=='Nape':return chain(['chest','neck','head'],(z-650)/38)
        if name in ('Market hood','Canvas peak','Ridge pins','Inner folds'):return {'tent':1}
        if name=='Neck wrap':return {'chest':1}
        if name in ('Wound roll','Tool flower') or name.endswith(('wound end','harness')):return {'roll':1}
        if name=='Waistband':return {'hips':1}
        if name=='Breeches' or name.endswith('trouser spray'):
            if z>=310:return mix('thigh'+d,'hips',ease((z-310)/145))
            return mix('shin'+d,'thigh'+d,ease((z-200)/56))
        if name.endswith(('riding boot','boot fern','turned cuff')):
            return mix('foot'+d,'shin'+d,ease((z-52)/65))
        if name.endswith('full sleeve'):
            if z>566:return mix('chest','upper_arm'+d,ease((659-z)/82))
            return mix('upper_arm'+d,'forearm'+d,ease((566-z)/65))
        if name.endswith('cuff'):return {'forearm'+d:1}
        if name.endswith('hand'):return mix('forearm'+d,'hand'+d,ease((424-z)/25))
        return chain(['hips','spine','chest'],(z-497)/78)

    def motion(self,clip,t):
        p=t*tau;walk=clip=='walk-loop';run=clip=='run-loop'
        action=clip.startswith('action_');turn=clip=='turn'
        stride=94 if run else 66 if walk else 0
        seat=(ease(t/.22)-ease((t-.8)/.2)) if action else 0
        lean=seat*(10+12*sin(pi*t)**2)
        delta=V((4*cos(p)*(1-seat),-19*seat,-(18 if run else 12 if walk else 4)-3*cos(2*p)-97*seat))
        pose={'hips':rot(z=90*ease(t) if turn else 0),'spine':rot(.7*lean+1.6*sin(p)),
              'chest':rot(.3*lean-1.6*sin(p),0,1.3*sin(p)),
              'neck':rot(-.35*lean),'head':rot(-.65*lean+2*sin(p),0,(40*seat+7)*sin(p)),
              'tent':rot(x=hood_spring(clip)[round(t*DUR[clip])]*180/pi),
              'roll':rot(x=2*sin(p)*(1-seat))}
        for s,d in SIDES:
            u=(t+(.5 if s<0 else 0))%1;q=u*tau
            foot=self.points['foot'+d].copy()
            contact=.38 if run else .54
            if stride:
                if u<contact:foot.y+=stride*(2*u/contact-1)
                else:
                    phase=pi*(u-contact)/(1-contact);foot.y+=stride*cos(phase)
                    foot.z+=(49 if run else 36)*sin(phase)**2
            if action:foot=foot.lerp(V((s*112,-57,94)),seat)
            a,b,c=self.leg(d,delta,foot,V((s*(.15+.68*seat),-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=a,b,c
            swing=(12 if run else 8 if walk else 1.4)*cos(q)
            pose['upper_arm'+d]=rot(swing-18*seat,-s*(4+10*seat))
            pose['forearm'+d]=rot(-8-37*seat+2*sin(q))
            pose['hand'+d]=rot(8*seat)
        return delta,pose

if __name__=='__main__':
    model=Tentmaker('V221');model.rig.name=model.rig.data.name='Shadowfolk'
    model.rig['lineage']='Shadowfolk'
    model.animate();model.save()

