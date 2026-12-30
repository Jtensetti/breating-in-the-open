"""Air survey, sprint, hop picking and a single reluctant wingbeat."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import wing_men
from finish_wing_cuts import *


class Fitting(Orchard):
    def __init__(self,code):
        super().__init__(code,{'V111':'sample_current','V211':'sprint','V311':'check_purse',
                              'V411':'reluctant_beat'}[code],wing_men.fitted_root(code))

    def accessories(self,bone):
        super().accessories(bone)
        if self.plate=='V111':
            bone('crest','head',(0,31,867),(0,31,914))
        elif self.plate=='V211':
            bone('lock','head',(0,-27,848),(0,-43,873))
        elif self.plate=='V311':
            bone('bag','hips',(-75,-41,540),(-134,-98,361))
            for s,d in SIDES:
                bone('cuff'+d,'forearm'+d,(s*185,-8,536),(s*214,-26,466))
        else:
            bone('wrap','hips',(86,3,548),(144,4,197))
            for s,d in SIDES:
                bone('chain'+d,'chest',(s*73,-47,734),(s*73,-73,656))
                bone('pendant'+d,'chain'+d,(s*73,-73,690),(s*73,-76,663))

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R'
        if name in ('Profile','Side locks','Altimeter','Wave','Nape clasp'):return {'head':1.}
        if name in ('Vented stock','Pale stock'):return {'chest':1.}
        if name=='Race curls':return mix('head','lock',ease((z-843)/36)*ease(-y/36))
        if name=='Topknot':return mix('head','crest',ease((z-875)/31))
        if name=='Left chart pouch':return {'upper_arm.L':1.}
        if name.endswith(' leg straps'):return {'thigh'+d if z>275 else 'shin'+d:1.}
        if name in ('Fly','Replacement seat','Order','Woven sash'):return {'hips':1.}
        if name.endswith(' Chains'):
            return chain(['chest','chain'+d,'pendant'+d],ease((727-z)/63)*2)
        if name.endswith(' Brocade'):return Bear.weights(self,'sleeve',p)
        if name=='Right hop bag':return mix('hips','bag',ease((542-z)/105))
        if self.plate=='V311' and (name.endswith(' hops') or name==UPPER and self.sleeve):
            initial=Bear.weights(self,'sleeve',p)
            d='.L' if x>0 else '.R'
            q=ease((542-z)/77)
            if q>0:
                return mix('forearm'+d,'cuff'+d,q)
            return initial
        if name in ('Sepals','Court wrap'):
            side=ease((x-48)/68) if self.plate=='V411' else 0
            front=ease((27-y)/54)
            follow=ease((533-z)/94)
            return {k:v for k,v in {'hips':1-follow,'wrap':follow*side,
                    'front':follow*(1-side)*front,'rear':follow*(1-side)*(1-front)}.items() if v>0}
        return super().weights(name,p)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        push=pulse(t,.05,.38,.65,.95) if work else 0
        if self.plate=='V211' and work:
            delta,m=super().motion('run-loop',(3*t)%1)
        else:
            delta,m=super().motion(clip,t)
        if self.plate=='V111':
            m['head']=m['head']@rot(x=-13*push,z=push*18)
            m['crest']=rot(x=3*sin(p-.58)+6*push)
            for s,d in SIDES:
                m['feel'+d]=m['feel'+d]@rot(x=10*push,z=s*11*push)
                m['upper_arm'+d]=m['upper_arm'+d]@rot(x=-36*push,y=-s*17*push)
        elif self.plate=='V211':
            m['lock']=rot(x=4*sin(p-.39)+7*push)
            if work:
                m['chest']=m['chest']@rot(x=14*push)
                for s,d in SIDES:
                    for j,root in enumerate(('fore','hind')):
                        m[root+'_root'+d]=rot(x=10+16*push,y=-s*(5+(42-12*j)*push+11*sin(3*p)*push))
                    m['forearm'+d]=m['forearm'+d]@rot(x=-19*push)
        elif self.plate=='V311':
            m['bag']=rot(x=-9+3*sin(p-.63),y=5+3*sin(p-.82))
            m['head']=m['head']@rot(x=24*push,z=-23*push)
            for s,d in SIDES:
                m['cuff'+d]=rot(x=3*sin(p-.78),y=s*1.1*cos(p-.19))
                m['upper_arm'+d]=m['upper_arm'+d]@rot(x=-14*push,y=s*(4*push))
                m['forearm'+d]=m['forearm'+d]@rot(x=-13*push)
        else:
            m['wrap']=rot(x=-3+3*sin(p-.71),y=-9+3*cos(p-.88))
            m['head']=m['head']@rot(x=-11*push,z=15*push)
            beat=pulse(t,.19,.44,.49,.79) if work else 0
            late=pulse(t,.28,.53,.58,.88) if work else 0
            for s,d in SIDES:
                m['chain'+d]=rot(x=-1.2*sin(p-.28)-7*late)
                m['pendant'+d]=rot(x=1.6*sin(p-.81)-4*late)
                if work:
                    for j,root in enumerate(('fore','hind')):
                        m[root+'_root'+d]=rot(x=10+12*beat,y=-s*(5+(41-j*11)*beat))
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Fitting(plate)
        rig.animate()
        rig.save()
