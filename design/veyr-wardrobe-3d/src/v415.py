"""Youngest Partner. White puffs, a high fork, asymmetric silk and a chained purse."""
from fox_tailoring import *


def build():
    gold=mat('Gaming gold','efb14d',.72,.31)
    pine,moss,plum,gilt,cream='152f20','415239','281828','ebba6f','f5dec0'
    portrait(43,54,94,695,whiskers=True)
    brush(68,196,55,-4)
    breeches(plum,pine,55,-10,66,HIDE)
    # Pull the baggy riding cut into fitted stockings and taper to the ankle.
    points=form._parts['Joined seat and folded trousers'][0]
    calf=[(54,18,19,55,0),(70,20,20,55,0),(112,18,19,55,1),
          (161,22,25,55,1),(190,25,27,55,0),(213,26,28,55,-1),
          (250,29,31,55,-4),(270,33,36,55,-5),(305,40,43,55,-6)]
    for i,(x,y,z) in enumerate(points):
        if z>=303:
            continue
        s=-1 if x<0 else 1
        a=tau*((i-147)%16-2)/16
        x,y,z=ellipse(calf,a,z)
        points[i]=(s*x,y,z)
    for s,side in SIDES:
        shoe=form._parts[side+' heeled boot'][0]
        for j,(x,y,z) in enumerate(shoe):
            f=max(0,(-y-50)/60)
            shoe[j]=(x+s*(5*f+6*f*f),y-23*f*f,z-3*f*f if z>8 else z)
        section(side+' boot ribbon')
        for h in (-1,1):
            def ribbon_pt(j,w):
                t=j/34
                a=h*t*3.4*pi
                x,y,z=ellipse(calf,a,78+139*t+w,1.9+.38*h)
                return s*x,y,z
            patch([[ribbon_pt(j,w) for w in (-6,6)] for j in range(35)],cream)
        foil([(s*57,-26,50),(s*67,-61,38),(s*81,-102,28),(s*88,-121,17)],1.9,gilt)
    def dye(i,j,s,c):
        if 2<=i<=5 and j%4==1:
            return cream
        if i in (12,17):
            return gilt
        return moss if i<9 and j%4==3 else c
    body,seam=tailoring(pine,pine,pine,-7,159,
        [1.04,1.12,1.23,1.54,1.46,1.49,1.05,1.18,1.03,1.06,.92,.89,.76,.75,.73,.75,1,1,1],dye,.12)
    section('Gold standing collar')
    belt(754,44,48,pine,gilt,29)
    for s,side in SIDES:
        bosses(lambda r,h: (s*(5+31*h),-50+15*h*h,751+6*r),gilt,.88)
        section('Open waistcoat')
        patch([[ellipse(body,s*(.009+.56*j/8)*u/4,616+14*j,4) for u in range(5)] for j in range(9)],
              lambda i,j:CREAM if j<2 else FOX)
        foil([ellipse(body,s*(.009+.56*j/8),616+14*j,6) for j in range(9)],2.3,gilt)
        for k in range(4):
            z=558+15*k
            pip(ellipse(body,s*.077,z,4),3.6,gold)
            z=632+16*k
            foil([ellipse(body,s*(.078+.08*k),z,6),ellipse(body,0,z+7,7),
                  ellipse(body,-s*(.158+.08*k),z+14,6)],1.25,BARK)
        bosses(lambda r,t:ellipse(body,s*(.31+.48*t+.15*r),551+158*t,3),gilt)
        bosses(lambda r,t:ellipse(body,pi+s*(.065+.57*t+.16*r),539+174*t,3),gilt)
        section(side+' sleeve flowers')
        bosses(lambda r,t:Vector(seam(s,17-round(8*t),2,3))+Vector((s*r*7,r*7,0)),gilt)
        section(side+' brocade skirt')
        def cut(u,t,bias=0):
            # The gathered drape falls to his right. The left stays clear of the purse.
            front=(.18 if s<0 else .44)+t*(.42 if s<0 else .59)
            back=.55*min(1,4*t)**.65
            a=front+u*(pi-front-back)
            flare=t**.62
            fold=(7*sin(16*u+9*t)+4*sin(30*u-6*t))*flare
            r=82+74*flare+fold+bias
            d=73+48*flare+fold+bias
            return (s*r*sin(a),4-d*cos(a),535-t*(260+138*u+66*(1-u)*(s<0))+20*t*sin(11*u+t*4))
        panel(cut,lambda i,j:cream if j==0 or j>=16 else HIDE if j in (1,15) else moss if j<7 and s<0 else pine,gilt,18,14)
        bosses(lambda r,h:cut(.883+.057*r,.87-.77*h,3),gilt,1.28)
        if s<0:
            for j in range(3):
                foil([cut(.065+i*.033,.22+.22*j+.13*sin(i*pi/12),3) for i in range(13)],3,gilt)
    section('Pointed belt')
    patch([[(77*sin(a),-65*cos(a),522-9*cos(a)+15*abs(sin(a))+w)
            for a in [tau*i/24 for i in range(25)]] for w in (-2,2,16)],lambda i,j:pine if i else gilt)
    section('Left purse')
    box((78,-104,449),(37,19,46),gold,5,(.05,-.16,.19))
    box((78,-114,452),(28,5,32),HIDE,2,(.05,-.16,.19))
    concho((78,-119,454),gold,11)
    section('Purse chain')
    for s,side in SIDES:
        stripe([(26+s*33,-57,539),(45+s*24,-84,514),(65+s*10,-99,495),(78,-104,472)],2.5,gold,5)
    metres(1.829)
