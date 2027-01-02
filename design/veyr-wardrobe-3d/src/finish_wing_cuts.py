"""Rig the close-range Orchard cuts while preserving all four wing openings."""
import sys
import bpy
from math import sin,cos,tau,pi
from pathlib import Path
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_glade import Glade,Horn,Bear,CUT,SIDES,rot,mix,chain,pulse,ease
from wing_cuts import SIZES,UPPER,LOWER,LIGHT,pivot,WINGS


class Orchard(Glade):
    def __init__(self,code,verb,root=None):
        self.k=0
        height,reach,stance=SIZES[code]
        CUT[code]=(height/900,stance,92 if reach<180 else 113,(reach+92)/2,reach,verb)
        self.names={}
        self.paths={}
        for s,d in SIDES:
            for i,label in enumerate(WINGS):
                name=('Left ' if s>0 else 'Right ')+label
                self.names[name]=[('fore','hind')[i]+joint+d for joint in ('_root','_mid','_tip')]
                self.paths[name]=[pivot(code,s,i,j/3) for j in range(4)]
        Horn.__init__(self,code,root)
        self.rig.name=self.rig.data.name='Wingfolk'
        self.rig['lineage']='Wingfolk'

    def fit(self):
        pass

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name in self.paths:
            pts=self.paths[name]
            return chain(self.names[name],(pts[0].z-z)*3/(pts[0].z-pts[3].z)-.5)
        if name in ('Crown','Pollen','Combed hair','Cheeks and nose bridge','Brows and mouth','Visor'):
            return {'head':1.}
        if name.endswith(' feelers'):return mix('head','feel'+d,ease((abs(x)-33)/18))
        if name=='Nape':return chain(['chest','neck','head'],(z-730)/31)
        if name=='Wing sockets':return {'chest':1.}
        if name.endswith(' hand'):return {'hand'+d:1.}
        if (name==UPPER and self.sleeve) or name.endswith((' pear spray',' elbow plate')):
            return Bear.weights(self,'sleeve',p)
        if name.endswith((' shoe',' greave')) or z<99 and name==LOWER:
            return Bear.weights(self,'boot',p)
        if name==LOWER or name.endswith((' thigh inlay',' lacing')):
            if z>=353:return mix('hips','thigh'+d,ease((488-z)/97)*ease(abs(x)/31))
            return mix('shin'+d,'thigh'+d,ease((z-228)/78))
        return chain(['hips','spine','chest'],(z-520)/78)

    def motion(self,clip,t):
        delta,pose=super().motion(clip,t)
        p=t*tau
        if clip.startswith('action_'):
            open_wing=pulse(t,.05,.39,.65,.95)
            for s,d in SIDES:
                for j,root in enumerate(('fore','hind')):
                    pose[root+'_root'+d]=rot(x=9+2*sin(p-.51*j)+8*open_wing,
                        y=-s*(5+(57-j*18)*open_wing+2*sin(p-.32*j)))
        return delta,pose
