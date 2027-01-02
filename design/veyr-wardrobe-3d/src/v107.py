"""Tunnel shortcut. Each of the twelve pleats and each stud row has its own mesh."""
from fox_womenswear import *


def build():
    plum,edge,oxblood,bark='602d3c','955959','492334','4b3430'
    cloth,shade,paper='f6e8d9','cfafa1','fff6e8'
    silver=mat('Skate steel','eaded2',.78,.24)
    bronze=mat('Buckle bronze','b88f6d',.54,.35)
    face(45,50,91,747,'bb702f')
    brush(114,180,52,-3)
    shape=tights(oxblood,63,bark,220,silver)
    body,seam=bodice(plum,plum,oxblood,160)
    section('Tall zip collar')
    collar(oxblood,edge)
    stripe([ellipse(body,0,z,2.1) for z,*_ in body],2.7,silver,5)
    buckle((0,-56,722),3.1,7.3,silver)
    section('Plum yoke')
    for s,side in SIDES:
        patch([[ellipse(body,s*(.42+.9*u/5),z+8*sin(u),4) for u in range(6)]
               for z in (692,712,723)],lambda i,j:bark if j in (1,2) else edge)
        for a in (.47,2.47):
            foil([ellipse(body,s*(a+.11*sin((z-550)*.026)),z,3) for z,*_ in body],1.7,edge)
    section('Cartridge belt')
    belt(549,66,56,bark,edge,19)
    for s,side in SIDES:
        for i in range(6):
            section(side+' hinged silk '+str(i))
            # The outside edge hangs over the next panel. A raised central
            # ridge and alternating folds keep each point legible from behind.
            def silk(u,t):
                gap=.15+.47*min(1,2.6*t)**.73
                step=(pi-gap)/6
                a=(i+.48+u*.635)*step
                fold=(1-abs(u))*8*(.92+.57*cos(t*4*pi))+4*u
                size=fold+2*sin(2*t*pi)
                w=73+59*t**.68+size
                d=64+43*t**.68+size
                z=552-t*(163+24*sin(a)+24*cos(1.6*a)+11*cos(5*a)-18*abs(u))+s*11*t
                return s*w*sin(a),3-d*cos(a),z
            rows=[[silk(j/2,t/8) for j in range(-2,3)] for t in range(9)]
            grid(rows,lambda t,j: shade if j==0 else paper if (j==1)!=(t%4<2) else cloth,
                 closed=False,cap=False,smooth=False)
            foil(rows[-1],1.5,shade)
            foil([r[-1] for r in rows],1.16,'bc9786')
            for k in (3,6):
                patch([[silk(u,t/8) for u,t in [(-.98,k-2),(0,k+.09),(.98,k-2)]],
                       [silk(u,t/8) for u,t in [(-.98,k-2.28),(0,k-.1),(.98,k-2.28)]]],shade)
        section(side+' hinge tab')
        box((s*51,-53,551),(20,9,47),bark,2,(0,-s*.34,s*.46))
        buckle((s*51,-62,551),9,7,bronze)
        section(side+' elbow guard')
        hard=s<0
        metal=silver if hard else bark
        for z,r,x in ((585,28,114),(626,23,105)):
            grid([[(s*(x+w*sin(a)),-d*cos(a),z+h+5*sin(a))
                  for a in [tau*i/12 for i in range(12)]]
                  for w,d,h in ((r-2,r-2,-16),(r,r+1,-13),(r,r+1,12),(r-2,r-2,16))],
                 lambda i,j:metal if i==1 else bronze,smooth=hard)
        ball((s*133,0,585),(20,25,32),metal,10,5)
        for k in range(-2,3):
            foil([(s*143,-20,582+k*7),(s*154,0,587+k*7),(s*143,20,590+k*7)],
                 .94 if hard else 1.65,bronze if hard else '816157')
        section(side+' cuff zip')
        foil([seam(s,j,1,3) for j in range(9,17)],1.8,silver)
        section(side+' knee shield')
        grid([[ellipse(shape,a,z,3.8) for a in [j*.20 for j in range(-5,6)]]
              for z in (260,269,290,315)],lambda i,j:bark if i==1 else edge,closed=False,cap=False)
        if s<0:
            pts=form._parts[side+' knee shield'][0]
            pts[:]=[(-x,y,z) for x,y,z in pts]
        section(side+' boot detail')
        stripe([(s*(63+31*sin(a)),-36*cos(a),203+14*sin(a)) for a in [tau*i/18 for i in range(18)]],
               6,'826053',5,True)
        foil([(s*84,-19,85),(s*87,-22,146),(s*92,-23,214)],1.8,silver)
        buckle((s*80,-32,211),10,7,bronze)
        section(side+' retracting studs')
        for k in (-1,1):
            for y in (-70,-46,-22,1):
                x=s*(63-y*.15+13*k)
                loft([(2,1.4,1.4,x,y),(5,3.75,3.75,x,y),(13,4,4,x,y)],silver,6,smooth=False)
    section('Orange hinge plates')
    for i in range(3):
        z=532+14*i
        path=[(j*(5+i),74-4*i-1.12*j*j,z-.72*j*j) for j in range(-4,5)]
        stripe(path,7,'d26925',7)
        pip((0,81-i*5,z),3.6,silver)
    metres(1.81)
