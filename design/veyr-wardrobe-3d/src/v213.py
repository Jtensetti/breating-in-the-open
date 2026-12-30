"""V213 · The Bareback Rider. Continuous braces and a reinforced seat."""
from math import sin,cos,tau,pi,asin
from horn_men import (b,form,SIDES,SKIN,INK,LINEN,HAIR,shape,skin,pipe,orb,
                      band,section,portrait,limbs,hand,body,leg,shoe,patch,leaf)


def hat(gold):
    section('Rolled riding brim')
    def edge(i,a,x,y,z):
        return x,y,z+9+35*(abs(x)/73)**2+.05*y
    shape([(823,26,32),(822,72,78),(830,73,79),(837,61,73),(838,31,38)],'291c1f',32,warp=edge,cap=False)
    shape([(838,39,44),(845,37,42),(872,29,33),(879,24,31)],INK,22,.86)
    for s,side in SIDES:
        pipe([edge(0,0,s*73*sin(a),-79*cos(a),830) for a in [j*pi/12 for j in range(13)]],
             1.8,'6d4430',5)
        for i in range(4):
            leaf((s*9*i,-58,842+2*i),(s*(6+9*i),-61,853+2*i),3,gold)
    section('Riding feathers')
    for j in range(2):
        def quill(t,w):
            width=9*sin(pi*t)**.68*w
            return 29+(16+j*18)*t+width,-24+24*t+w*(3+j),843+66*t-4*width/9
        patch([[quill(i/10*.98+.01,w) for w in (-1,0,1)] for i in range(11)],
              lambda i,j:'21202b' if j else '343041')
        pipe([quill(i/7,0) for i in range(8)],1.2,'675041',4)


def build():
    portrait(1)
    leather,denim,thread='542c1c','24293a','ce9255'
    gold=form.mat('Tarnished brass','d09552',.66,.35)
    hat(gold)
    section('Mane')
    shape([(767,35,23,0,29),(795,43,33,0,24),(824,38,33,0,22)],HAIR[1],16)
    for i in range(10):
        s=(-1,1)[i%2]
        n=i//2
        path=[]
        for j in range(13):
            t=j/12
            x=s*(8+n*4+38*sin(t*pi/2)*n/5+6*sin(17*t+i))
            z=838-t*(211-15*n+8*cos(i*3))
            y=12+96*sin(1.63*t)-n*6+9*cos(t*18+n)
            path.append((x,y,z))
        pipe(path,[min(11,(12-j)*3.1+.2) for j in range(13)],
             '432419' if i%3 else HAIR[1],5)
    rows=[(501,75,53,0,2),(536,73,54,0,2),(552,71,55,0,1),(573,73,57,0,0),
          (602,78,61,0,0),(627,87,63,0,0),(646,95,64,0,0),(670,100,63,0,0),
          (693,100,60,0,0),(708,92,55,0,1),(720,78,45,0,2),(735,48,37,0,4),(748,34,32,0,4)]
    profile=body(1,rows)
    section('Old diagonal scars')
    for x,z,d in ((-42,648,82),(-36,598,94)):
        path=[]
        for j in range(11):
            a=x+d*j/10
            v=z+6*j+sin(j*3)
            path.append(profile(asin(a/b.sample(rows,v)[0]),v,2))
        pipe(path,[.3]+[1.6]*9+[.3],'d69876',4)
    section('Reinforced seat')
    seat=[(392,42,38,0,3),(421,79,61,0,4),(454,89,75,0,7),
          (489,83,66,0,5),(512,76,59,0,3),(532,74,57,0,3)]
    shape(seat,denim,24)
    section('Trouser belt')
    shape([(506,83,63),(510,83,64),(533,81,62),(536,80,61)],
          lambda i,j:'283246' if i==1 else thread,22,cap=False)
    b.buckle((0,-64,524),24,14,3,0,gold)
    for s,side in SIDES:
        limbs(1,s,side)
        hand(1,s,side)
        section(side+' temple curls')
        for u in (-1,1):
            pipe([(s*(39+3*t+5*sin(2*t+u)),-9+u*5+5*cos(1.9*t),797-12*t)
                  for t in range(9)],[7,7,9,9,8,7,5,4,.4],'39211a',6)
        pipe([(s*(46+7*cos(j*tau/10)),-15,747+11*sin(j*tau/10)) for j in range(10)],
             2,gold,5,True)
        section(side+' brace')
        def line(x,z,rear=False):
            a=asin(min(.98,max(-.98,x/b.sample(rows,z)[0])))
            return profile(pi-a if rear else a,z,5+(s>0)*2*rear)
        front=[[line(s*(49+15*j/12+k),522+j*16) for k in (-8,0,8)] for j in range(13)]
        back=[[line(s*((z-607)*.60+k),z,True) for k in (-8,0,8)] for z in range(714,521,-16)]
        over=[[(s*(64+k),y,729-abs(y)*.12) for k in (-8,0,8)] for y in (-30,-7,15,32)]
        strip=front+over+back
        patch(strip,leather)
        for n in (0,-1):
            pipe([row[n] for row in strip],1.4,thread,4)
        for lane in (front,back):
            for i in range(2,len(lane)-1):
                x,y,z=lane[i][1]
                a=1 if y>0 else -1
                leaf((x,y+a*2,z-6),(x+(-1)**i*5,y+a*3,z+6),2.6,
                     'c84c2a' if i%3==0 else LINEN,(0,a,0))
        b.buckle(front[2][1],18,12,2,.61*s,gold)
        section(side+' embroidered pocket')
        def panel(u,v):
            x=s*(47+u*(21+6*v))
            z=434+12*abs(u)+v*(61-12*abs(u))
            return b.on(seat,x,z,8,True)
        grid=[[panel(j/4-1,i/4) for j in range(9)] for i in range(5)]
        b.panel(grid,denim,-3)
        for line in (grid[0],grid[-1],[r[0] for r in grid],[r[-1] for r in grid]):
            pipe(line,1.8,thread,4)
        def eagle(x,z):
            a,c,d=panel(x,z)
            return a,c+5,d
        wing='c24b28'
        pipe([eagle(0,v) for v in (.23,.49,.70)],[2.5,4,3],wing,6)
        for u in (-1,1):
            for i in range(3):
                leaf(eagle(0,.39+i*.06),eagle(u*(.40+i*.15),.53+.082*i),3,wing,(0,1,0))
            leaf(eagle(0,.35),eagle(u*.31,.22),2.3,wing,(0,1,0))
        cuts=[(201,29,34,77,2),(218,34,41,77,3),(231,37,46,76,1),
              (246,34,40,74,0),(262,38,43,73,-4),(278,36,43,71,-8),
              (290,39,45,70,-8),(307,40,50,68,-7),(336,47,51,63,-4),
              (372,52,61,58,0),(411,52,67,51,2),(456,46,64,45,2),(493,39,57,41,2)]
        leg(s,side,cuts,denim,.64)
        section(side+' topstitching')
        pipe([(s*(x+.72*r),y-.78*d,z) for z,r,d,x,y in cuts],1.6,thread,4)
        pipe([(s*55,-48,268),(s*77,-54,285),(s*100,-42,307)],1.8,thread,4)
        shoe(s,side,78,'553022','28191a','aa7344',1)
        section(side+' riding boot tooling')
        pipe([(s*78,-34,94),(s*78,-36,164),(s*78,-42,214)],2,thread,5)
        for i in range(6):
            z=105+15*i
            leaf((s*78,-34-i,z),(s*(78+21*(-1)**i),-27-i*1.6,z+24),4,thread)
        b.buckle((s*96,-29,72),19,15,2,.48*s,gold)
    section('Brace disc')
    orb((0,72,607),(15,7,20),leather,12,6)
    leaf((0,80,593),(0,81,620),7,gold,(0,1,0))
