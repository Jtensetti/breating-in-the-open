"""742. Reed cutter with a pinned ochre shoulder cloth and offset rain overlap."""
from fox_men import *


def build():
    brass=mat('Worn brooch','d2943d',.69,.41)
    flax,salt,ochre,indigo='ebd2b2','fff0cd','b37329','334868'
    portrait(45,48,100,718,whiskers=True)
    brush(101,193,51,2)
    breeches('997043','40312b',55,-9,277,'805332')
    body=tunic(flax,salt,-5,167,True)
    section('Cross wrap')
    for s,side in SIDES:
        rows=[]
        for j in range(13):
            t=j/12
            z=742-151*t
            rows.append([ellipse(body,s*(.96-1.6*t+.29*u),z,7-3*s) for u in (-1,0,1)])
        patch(rows,flax)
        stripe([r[0] for r in rows],2.6,salt)
        section(side+' lower tunic')
        cut=skirt(s,551,232,115,98,.5,.18,-11,1)
        panel(cut,flax,salt,15,8)
        section(side+' rain shingle')
        def upper(u,t,d=0):
            a=.21-.35*s+.77*t+u*(pi-.21+.35*s-.77*t-.69*t**.57)
            r=79+44*t**.58+2*cos(18*u)+d
            return (s*r*sin(a),-(68+53*t**.59+d+3*s)*cos(a),
                    576-t*(173-45*cos(2*pi*u)))
        panel(upper,'e8c99e',salt,16,6)
    section('Right shoulder mantle')
    def cape(a,t,pad=0):
        width=37+126*t**.34
        depth=38+57*t**.36
        return (-(width+pad)*sin(a),-(depth+pad)*cos(a),754-137*t+12*cos(5*a)*t+6*sin(8*a))
    cloth=[[cape(-.13+j*.14,t) for j in range(24)] for t in (0,.18,.4,.6,.78,.9,1)]
    patch(cloth,ochre)
    stripe(cloth[-1],2.5,salt)
    for k in (0,-1):
        stripe([r[k] for r in cloth],2,salt)
    for back in (False,True):
        sprig(lambda v,t:cape((pi-.3 if back else .3)+.21*v,.92-.68*t,3),salt,1,6)
    section('Mantle clasp')
    pip((-35,-69,720),(11,6,11),BARK)
    stripe([(-35+12*cos(tau*i/15),-72,720+12*sin(tau*i/15)) for i in range(15)],3.6,brass,6,True)
    stripe([(-45,-75,720),(-17,-76,720)],2,brass)
    sash(1,574,indigo,'293650','cb9652',245)
    section('Indigo waist wrap')
    belt(598,81,69,indigo,'283445',32)
    metres(1.843)
