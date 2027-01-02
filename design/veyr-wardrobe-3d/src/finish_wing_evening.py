"""Motion on four Cloud Orchard evening cuts. Units are 1/900 standing height."""
from pathlib import Path
import sys
import math
from math import sin,cos,tau,pi
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
import wing_evening
from finish_wing_cuts import Orchard,SIDES,SIZES,pulse,ease,mix,chain,rot,UPPER,LOWER
from wing_cuts import WING_LABELS

IDS=['V119','V219','V319','V419']
UNIT=[SIZES[k][0]/900 for k in IDS]


class Evening(Orchard):
    verbs=['spread_to_tuck','open_under_brim','solo_liftoff','pivot_stride']

    def __init__(self,plate):
        super().__init__(plate,self.verbs[IDS.index(plate)],wing_evening.fitted_root(plate))

    def accessories(self,bone):
        for name,keys in self.names.items():
            parent='chest'
            for i,key in enumerate(keys):
                bone(key,parent,*self.paths[name][i:i+2])
                parent=key
        for s,d in SIDES:
            high=40 if self.plate=='V219' else 0
            bone('feel'+d,'head',(s*29,-30,848),(s*58,-35,879+high))
            bone('sensor'+d,'feel'+d,(s*58,-35,879+high),(s*83,-38,865+high*2))
            if self.plate=='V119':
                bone('load'+d,'hips',(s*74,-45,497),(s*96,-48,424))
            if self.plate=='V319':
                bone('cascade'+d,'hips',(s*76,0,535),(s*130,0,397))
                bone('silk'+d,'cascade'+d,(s*130,0,397),(s*147,0,241))
            if self.plate=='V419':
                bone('fold'+d,'hips',(s*77,0,528),(s*131,0,330))
                bone('selvedge'+d,'fold'+d,(s*131,0,330),(s*147,0,84))
        if self.plate in ('V319','V419'):
            bone('front','hips',(0,-68,533),(0,-108,342))
            bone('rear','hips',(0,68,533),(0,108,342))
            if self.plate=='V419':
                bone('train','rear',(0,108,342),(0,147,55))
                bone('apron','front',(0,-108,342),(0,-147,92))
        if self.plate=='V119':
            bone('plait','head',(0,72,859),(0,86,736))
            bone('tress','plait',(0,86,736),(0,82,611))
            bone('ribbon','tress',(0,82,611),(0,81,487))
            bone('lace','spine',(0,-59,618),(0,-65,565))
        if self.plate=='V219':
            bone('knot','spine',(0,-58,557),(0,-82,498))
            bone('tie','knot',(0,-82,498),(0,-82,452))
            bone('fan','head',(72,38,875),(154,55,939))

    def fit(self):
        for ob in self.parts:
            name=ob.name
            tr=ob.matrix_world.copy()
            inv=tr.inverted()
            for v in ob.data.vertices:
                x,y,z=tr@v.co/self.unit
                if self.plate=='V319' and name in ('Green pleats','Left floral point','Right floral point'):
                    q=ease((536-z)/104)
                    x*=1+.066*q
                    y*=1+.17*q
                elif self.plate=='V319' and name.endswith(' pale cascade'):
                    q=ease((544-z)/82)
                    x*=1+.17*q
                    y*=1+.16*q
                elif self.plate=='V419' and name=='Coral wrap':
                    q=ease((538-z)/146)
                    x*=1+.17*q
                    y*=1+.36*q
                    z+=18*ease((142-z)/106)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.endswith(' feelers'):
            q=(abs(x)*(1.37 if self.plate=='V219' else 1)-29)/24
            return chain(['head','feel'+d,'sensor'+d],q)
        if name in ('Brim','Blossom crown','Pendant'):return {'head':1.}
        if name in ('Gilt leaves','Necklace'):return {'chest':1.}
        if name=='Sun fan':return mix('head','fan',ease((V((x,y,z))-V((72,38,875))).length/38))
        if name=='Plait':return chain(['head','plait','tress','ribbon'],(872-z)/124+.28)
        if name=='Orange ties':return mix('spine','lace',ease((618-z)/24))
        if name=='Teal knot':return chain(['spine','knot','tie'],(562-z)/48+.31)
        if name.endswith(' cuff'):return {'forearm'+d:1.}
        if name.endswith((' thigh harness','knee brace')):return {'thigh'+d:1.}
        if name.endswith(' pouch'):return {'load'+d:1.}
        if name=='Load straps':return mix('hips','load'+d,ease((493-z)/22)*ease((abs(x)-53)/24))
        if name in ('Hip seam','Waist oval','Hip clasp','Blue tie'):
            return {'hips':1.}
        if name.endswith((' riding boot',' ribbons')):return super().weights(name+' shoe',p)
        if name=='Leg spiral':return super().weights(LOWER,V((-max(5,abs(x)),y,z)))
        if name.endswith(' pale cascade'):
            return chain(['hips','cascade'+d,'silk'+d],(538-z)/125+.09)
        if name.endswith(' floral point') or name=='Green pleats':
            f=ease((539-z)/84)
            v=ease((68-y)/136)
            return {'hips':1-f,'front':v*f,'rear':(1-v)*f}
        if name=='Coral wrap':
            v=ease((89-abs(y))/67)
            f=ease((534-z)/109)
            a,b=('rear','train') if y>0 else ('front','apron')
            h=ease((375-z)/132)
            if h:return {a:(1-h)*(1-v),b:h*(1-v),'fold'+d:(1-h)*v,'selvedge'+d:h*v}
            return {'hips':1-f,a:f*(1-v),'fold'+d:f*v}
        return super().weights(name,p)

    def motion(self,clip,t):
        delta,m=super().motion(clip,t)
        m={name:q for name,q in m.items() if name in self.rest}
        p=t*tau
        work=clip.startswith('action_')
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        launch=pulse(t,.08,.42,.67,.95) if work else 0
        spread=pulse(t,.03,.23,.34,.57) if work and self.plate=='V119' else 0
        tuck=pulse(t,.32,.61,.78,.99) if work and self.plate=='V119' else 0
        pivot=pulse(t,.02,.38,.77,.99) if work and self.plate=='V419' else 0
        step=pulse(t,.38,.68,.77,.96) if work and self.plate=='V419' else 0
        if self.plate=='V119':
            m['plait']=rot(x=.6+.35*sin(p),y=.25*cos(p))
            m['tress']=rot(x=1.6*sin(p-.8)+1.4*tuck)
            m['ribbon']=rot(x=3*sin(p-1.42),y=2*cos(p-.9))
            m['lace']=rot(x=-2+3*sin(p-.26)-11*tuck,y=3*cos(p))
            delta.z+=112*launch+53*tuck
            m['spine']=m['spine']@rot(x=8*tuck)
            m['chest']=m['chest']@rot(x=5*tuck)
            m['head']=m['head']@rot(x=6*tuck)
        if self.plate=='V219':
            m['head']=m['head']@rot(z=-24*launch,x=7*launch)
            m['fan']=rot(y=.9*sin(p-.37),z=1.4*cos(p-.59)+4*launch)
            m['knot']=rot(x=-5+1.6*sin(p)-6*launch)
            m['tie']=rot(x=2.2*sin(p-.68),y=4*cos(p-.3))
        if self.plate=='V319':
            delta.z+=101*launch
            m['front']=rot(x=-(26 if run else 18 if turn or gait else 7)-12*launch+2*sin(p-.5))
            m['rear']=rot(x=(16 if run else 11 if turn or gait else 4)+12*launch+1.8*sin(p-.8))
            m['head']=m['head']@rot(x=-12*launch)
        if self.plate=='V419':
            if work:
                m['hips']=rot(z=59*pivot)
                m['chest']=m['chest']@rot(z=-14*pivot)
                m['head']=m['head']@rot(z=-13*pivot)
                delta.z-=17*step+8*pivot
            m['front']=rot(x=-(15 if run else 13 if turn or gait else 6)-12*step+1.2*sin(p))
            m['rear']=rot(x=(9 if gait or turn else 3)+14*step+1.4*sin(p-.3))
            m['train']=rot(x=1.6*sin(p-.66),z=6*sin(p-.5)*pivot)
            m['apron']=rot(x=-2+1.8*sin(p-.73),y=-2*step)
        for s,d in SIDES:
            m['sensor'+d]=rot(x=2*cos(p-.8),z=s*2.6*sin(p-.4))
            if self.plate=='V119':
                m['load'+d]=rot(y=-s*(14*spread+22*tuck))
            if self.plate=='V319':
                offset=.04 if s<0 else 0
                flutter=pulse(t,.11+offset,.45+offset,.69,.99) if work else 0
                m['cascade'+d]=rot(x=3*cos(p-.56*s),y=-s*(8+29*flutter+2*sin(p)))
                m['silk'+d]=rot(x=5*sin(p-1.17),y=-s*(3+11*flutter+2*sin(p-.83)))
            if self.plate=='V419':
                m['fold'+d]=rot(x=2*sin(p+s*.4)+s*6*step,y=-s*(5+4*step+1.5*sin(p)))
                m['selvedge'+d]=rot(x=2*sin(p-1.27),y=-s*(1.9*sin(p-.82)+3*step))
            if self.plate in ('V119','V319','V419') and work:
                foot=self.points['foot'+d].copy()
                pole=V((s*.19,-1,0))
                if self.plate=='V119':
                    foot+=V((s*104,-13,36))*spread+V((-s*19,-82,155))*tuck
                    foot.z+=delta.z+5
                    pole.x+=s*.18*tuck
                    m['upper_arm'+d]=rot(x=-33*tuck,y=-s*(9+61*spread+7*tuck))
                    m['forearm'+d]=rot(x=-7-46*tuck)
                if self.plate=='V319':
                    foot+=V((s*(27+21*s),s*28,31+(1-s)*14))*launch
                    foot.z+=delta.z+5
                    m['upper_arm'+d]=rot(x=-10*launch,y=-s*(14+67*launch))
                    m['forearm'+d]=rot(x=-11-12*launch)
                if self.plate=='V419':
                    foot+=V((s*6,s*103,0))*step
                    foot.z+=14*sin(pi*step)**2+13*sin(pi*pivot)**2
                    m['upper_arm'+d]=rot(x=-16*s*step,y=-s*(13+25*pivot))
                a,b,c=self.leg(d,delta,foot,pole)
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            if self.plate=='V219':
                m['upper_arm'+d]=m['upper_arm'+d]@rot(x=-18*launch,y=-s*17*launch)
            for i,stem in enumerate(('fore','hind')):
                lag=.026*i
                fan=pulse(t,.065+lag,.39+lag,.67+lag,.96+lag) if work else 0
                if self.plate=='V119':fan=spread+.21*tuck
                if self.plate=='V419':fan*=.46
                flick=(pulse(t,.18+lag,.25+lag,.275+lag,.41+lag) if clip=='idle-loop' else 0)
                reach=(58-19*i)*fan+6*flick
                stroke=7*sin(2*p-.6*i)*fan if self.plate=='V319' else 0
                wav=(2 if gait else 1)*sin(p-.44*i)
                m[stem+'_root'+d]=rot(x=10+wav+6*fan+stroke,y=-s*(4+reach+wav))
                m[stem+'_mid'+d]=rot(x=1.1*sin(p-.6)+stroke*.2,y=-s*(1.4+sin(p-.7)))
                m[stem+'_tip'+d]=rot(x=1.5*sin(p-.91),y=-s*2*sin(p-1.18))
        return delta,m


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        rig=Evening(code)
        rig.animate()
        rig.save()
