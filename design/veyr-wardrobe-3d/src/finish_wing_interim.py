"""Baked flight check and orchard reach for S103 and S303."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finish_wing_cuts import *


class Fitting(Orchard):
    def __init__(self,code):
        super().__init__(code,{'S103':'check_harness','S303':'reach_trunk'}[code])

    def accessories(self,bone):
        super().accessories(bone)
        if self.plate=='S103':
            bone('lead','hips',(-83,-44,538),(-113,-58,451))
        else:
            bone('ribbon','hips',(69,-108,533),(83,-129,409))
            bone('tassel','ribbon',(83,-129,409),(87,-134,317))

    def weights(self,name,p):
        x,y,z=p
        if name=='Power coil':
            return mix('lead','thigh.R',ease((478-z)/75))
        if name=='Ribbon falls':return mix('ribbon','tassel',ease((462-z)/96))
        if name in ('Rosette','Striped girdle'):return {'hips':1.}
        return super().weights(name,p)

    def motion(self,clip,t):
        delta,m=super().motion(clip,t)
        p=t*tau
        action=clip.startswith('action_')
        push=pulse(t,.03,.43,.68,.97) if action else 0
        if self.plate=='S103':
            m['lead']=rot(x=-2.2*sin(p-.6),y=3*cos(p-.63))
            m['head']=m['head']@rot(x=-14*push,z=17*push*sin(p))
            for s,d in SIDES:
                m['upper_arm'+d]=m['upper_arm'+d]@rot(-17*push,-s*22*push)
                m['forearm'+d]=m['forearm'+d]@rot(-33*push)
        else:
            run=clip=='run-loop'
            m['ribbon']=rot(x=-(23 if run else 18 if clip in ('turn','walk-loop') else 8)+1.8*sin(p-.62))
            m['tassel']=rot(x=2.7*sin(p-1.1),y=3*sin(p-.98))
            for s,d in SIDES:
                m['upper_arm'+d]=m['upper_arm'+d]@rot(x=-79*push,y=s*11*push)
                m['forearm'+d]=m['forearm'+d]@rot(x=-19*push,z=-s*17*push)
                m['hand'+d]=rot(z=-s*24*push)
            m['head']=m['head']@rot(x=-7*push,z=14*push)
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Fitting(plate)
        rig.animate()
        rig.save()
