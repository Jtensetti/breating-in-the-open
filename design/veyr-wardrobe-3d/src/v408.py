"""Spring auction banker. Open hanging cuffs and folded brocade over a pleated column."""
from bear_dress import *


def build():
    fur='6e3c2a'
    wine='58233c'
    iris='874261'
    citron='d7c329'
    head(3,(fur,'824c33','301c1b','d7a470'),900,2.095,55)
    lower(3,'53223b',GOLD,'472a23',86)
    body=torso(3,wine,iris,fur)
    skirt(3,'493432','372528',INK,66,182,144,419,fur)
    for s,side in SIDES:
        section('Parted crown')
        orb((s*65,-23,877),(7,6,8),b.brass,8,4)
        for k in range(5):
            pipe([(s*3,-37+9*k,891),(s*35,-50+10*k,886),(s*65,-35+10*k,856),
                  (s*70,0+8*k,817),(s*38,50+5*k,780)],
                 [4,9,10,9,4],'48232b' if k%2 else '2f1e21',6)
        section(side+' crossover lapel')
        def fold(t,v):
            x=s*(76-159*t)
            z=780-160*t+34*(v-.5)
            return on(body,x,z,12+6*s)
        sheet(fold,15,4,lambda i,j: GOLD if j==0 else iris if i%2 else wine)
        section(side+' mantle')
        def mantle(t,u):
            a=pi*u
            return s*((95+85*t)*sin(a)), -(80+37*t)*cos(a),739-68*t+14*cos(2*a)*t
        sheet(mantle,6,13,lambda i,j:iris if (i+j)%3==1 else wine)
        cord(lambda u:mantle(1,u),14,2,FLAX)
        section(side+' brocade panels')
        def lobe(t,u):
            a=-.16*(1-t)+u*(pi+.16*(1-t)-.018-.105*t)
            x=sin(a)
            peak=sin(a)**2
            z=573-(133+260*peak+74*sin(2*a)+23*s)*t
            return s*((112+82*t**.73)*x+7*t*sin(a*8)), -(102+71*t**.71+8*sin(a*6+t*4)+s*6)*cos(a),z
        sheet(lobe,13,24,lambda i,j:'723654' if (i+2*j)%5==0 else wine)
        cord(lambda u:lobe(1,u),26,2,iris)
        for j in range(1,8):
            x,y,z=lobe(.50+.10*sin(j),j/8)
            petal((x,y+(-4 if y<0 else 4),z),s*11,18,6,iris,y>0)
        section(side+' weighted sleeve')
        # A long open cuff narrows to a coin below the wrist. The lining faces the paw.
        def cuff(t,u,lining=0):
            a=tau*u
            d=sin(a)
            raised=(.5+.5*cos(a))**1.8
            return (s*(165+44*t+(52+17*t-lining)*d),-4+(-59-14*t+lining)*cos(a),
                    654-(365-260*raised)*t+15*d*t)
        sheet(cuff,9,20,lambda i,j:iris if (i+2*j)%5==0 else wine)
        sheet(lambda t,u:cuff(t,u,3),9,20,citron)
        cord(lambda u:cuff(1,u),23,2.4,GOLD)
        section(side+' counterweight')
        orb(cuff(1,.50),(11,11,12),b.brass,9,5)
    section('Raised collar')
    shape([(712,83,79),(734,81,78),(771,83,80)],wine,22,cap=False)
    cord(lambda u:(83*sin(u*tau),-80*cos(u*tau),771),22,1.8,GOLD)
    section('Embossed girdle')
    waist=[(553,117,99),(561,114,97),(589,114,102),(615,124,118),(625,130,124)]
    shape(waist,b.brass,28)
    for z,w,d in (waist[0],waist[-1]):
        cord(lambda u:(w*sin(u*tau),-d*cos(u*tau),z),28,3,GOLD)
    for i in range(-3,4):
        for s in (-1,1):
            petal(on(waist,i*28,578,6),s*12,18,6,'ffd779')
    for z in (568,608):
        orb(on(waist,80,z,10),(12,6,12),GOLD,9,4)
