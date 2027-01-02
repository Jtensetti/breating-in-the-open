"""Orrek's Throat. Men of four builds in portrait units, +X left, +Y rear."""
from math import sin, cos, tau, pi, exp, sqrt
from random import Random
from mathutils import Vector
import form
from bear_dress import (b, SIDES, orb, pipe, band, shape, skin, section, on,
                        xyz, sheet, petal, bloom, cord)
from bear_tailoring import patch, plate, leaf

SKIN=('93553c','ad6340','b97345','bb704c')
SHADE=('69412f','73412d','7e4426','904f2f')
GLOW=('d99f79','693920','754020','edb797')
HAIR=('eee1c6','2c1a17','251715','887364')
INK='21181a'
LINEN='f9dfb1'
# Upper arm, elbow and wrist anchor coordinates on the wearer's left.
LIMBS=(
    ((126,0,704),(166,-2,593),(197,-27,470)),
    ((97,0,678),(125,-4,568),(154,-37,446)),
    ((125,0,702),(163,-6,591),(185,-28,461)),
    ((127,0,699),(184,-3,587),(206,-26,469))
)


def spots(surface,side,k,seed,n,t0,t1):
    """Small pigment marks follow the contours of the bare skin."""
    rng=Random(seed+side)
    for i in range(n):
        a=rng.uniform(-.31,pi+.31)*side
        z=rng.uniform(t0,t1)
        w=rng.uniform(.9,3.8) if k in (0,3) else rng.uniform(1.0,2.7)
        points=[surface(a+sin(j*tau/5)*w/44,z+w*1.14*cos(j*tau/5),.64) for j in range(5)]
        form.mesh([xyz(p) for p in points],[(0,1,2,3,4)],GLOW[k] if i%4 else SHADE[k])


def horns(s,k):
    """One continuous, narrowing tube. Every other ring forms a raised scute."""
    h=(0,-58,0,-6)[k]
    n=42
    path=[]
    radii=[]
    colors=[]
    pigments=(('74513c','583620'),('b37b4c','765036'),
              ('956342','69432d'),('956341','62402b'))[k]
    for i in range(n+1):
        t=i/n
        a=(-.51,-.49,-.40,-.48)[k]+(5.1,4.87,4.12,5.08)[k]*t
        r=(54,37,48,46)[k]-(32,19,28,25)[k]*t
        spread=(46,43,33,40)[k]
        x=39+spread*(sin(pi*t*.84)+.22*sin(pi*t)**2)
        y=18+r*sin(a)-23*t**3
        z=838+h+r*cos(a)
        path.append(xyz((s*x,y,z)))
        rs=(23,16,21,19)[k]*(1-.49*t)*(1.08 if not i%2 else .93)
        rs*=max(.06,min(1,(1-t)*7))
        radii.append(rs*b.unit)
        color=pigments[0] if i%3 else pigments[1]
        if k==2 and 21<=i<=27:
            color='8c2922' if i in (21,27) else 'f2d5a5'
        colors.extend([color]*10)
    form.tube(path,radii,colors[:n*10]+[colors[0],colors[-1]],10)


def plait(x0,y0,z0,x1,y1,z1,w,hair,tie,threads=3):
    """Continuous underlock with alternating twists and fitted bands."""
    base=Vector((x0,y0,z0))
    tip=Vector((x1,y1,z1))
    def loc(t):
        return base.lerp(tip,t)+Vector((0,-7*sin(pi*t),0))
    phi='af8867' if hair==HAIR[0] else 'c2ab92'
    for j in range(threads):
        row=[]
        widths=[]
        for i in range(12):
            t=i/11
            a=t*3.3*pi+j*tau/threads
            q=w*(1-.45*t)*max(.072,min(1,5*(1-t)))
            row.append(loc(t)+Vector((.47*q*sin(a),.44*q*cos(a),0)))
            widths.append(.59*q)
        pipe(row,widths,phi if j==0 else hair,6)
    for t in ((.42,.65) if hair==HAIR[0] else (.53,)):
        c=loc(t)
        r=w*(1-.45*t)*1.12
        if hair==HAIR[0]:
            pipe([loc(t+u) for u in (-.044,-.035,.035,.044)],[r,r+2,r+2,r],tie,10)
            pipe([loc(t-.016),loc(t+.016)],r+3,'8c4228',10)
        else:
            for j in range(10):
                a=tau*j/10
                orb((c.x+r*sin(a),c.y-r*cos(a),c.z+1.6*sin(3*a)),4.8,tie,6,3)


def portrait(k):
    b.scale((1.912,1.96,1.895,1.836)[k],910)
    dye=SKIN[k]
    hair=HAIR[k]
    h=(0,-58,0,-6)[k]
    w=(1.03,.86,.96,1.04)[k]
    section('Nape')
    shape([(677,52,55,0,6),(711,49,50,0,9),(738+h*.45,40,44,0,8),
           (781+h,37*w,41,0,7),(816+h,41*w,43,0,3)],dye,20)
    section('Head')
    rows=[(792,18,24,0,-21),(798,29,32,0,-14),(805,35,39,0,-9),
          (814,39,43,0,-7),(823,40,45,0,-5),(830,43,47,0,-4),
          (835,44,48,0,-3),(840,45,48,0,-2),(846,46,48,0,-2),
          (854,46,49,0,-1),(862,46,51,0,0),(871,45,50,0,1),
          (884,39,45,0,2),(895,28,32,0,3),(901,15,16,0,3),(903,4,5,0,3)]
    def sculpture(i,a,x,y,z):
        def bump(u,v,r,q):return exp(-((abs(x)-u)/r)**2-((z-v)/q)**2)
        relief=(9*bump(17,863,20,6)-3*bump(17,854,11,6)+7*bump(26,840,11,8)
                +9*bump(0,848,6,15)+16*bump(0,837,9,7)+11*bump(7,835,6,4)
                +5*bump(1,807,16,11)+4*bump(0,823,15,5))
        return x*w,y-max(0,cos(a))*relief,z+h
    shape(rows,dye,34,warp=sculpture)
    def face(x,y,z):
        return x*w,y,z+h
    if k in (0,3):
        def speckle(a,z,lift):
            u,v,_,f=b.sample(rows,z)
            return face((u+lift)*sin(a),f-(v+lift)*cos(a),z)
        section('Scalp flecks')
        for s,side in SIDES:spots(speckle,s,k,93,37,872,896)
    section('Eyes and bridge')
    for s,side in SIDES:
        def eye(dx,depth,z):return face(s*(18+.92*dx+.39*depth),-45+.39*dx-.92*depth,851+z+.1*dx)
        for depth,x,r,v,c in [(0,10,3.9,4.1,'fae1bb'),(3,5,2.4,4.1,'6f3c1f'),(4,3.1,1.8,3.5,INK)]:
            orb(eye(0,depth,0),(x*w,r,v),c,9,5,(0,-s*.10,s*.42))
        orb(eye(-1,5.6,1),1.1,'fff1dd',5,3)
        pipe([eye(-11,1,0),eye(-6,3,3),eye(1,4,4),eye(7,3,3),eye(12,1,1)],
             [.4,1.3,1.55,1.2,.3],INK)
        pipe([eye(-14,8,7),eye(-6,9,9),eye(4,10,12),eye(14,9,11),eye(19,5,7)],
             [1.7,4.2,4.4,3.8,.4],hair if k!=0 else '554034',7)
        orb(face(s*7,-58,834),(5.5,5,4),dye,8,5)
        orb(face(s*7,-61,832),(3.8,2.4,1.6),SHADE[k],7,4)
        section(side+' ear')
        orb(face(s*45,-4,832),(12,9,17),dye,10,6,(0,0,s*.49))
        orb(face(s*48,-10,832),(8,5,13),SHADE[k],9,5,(0,0,s*.49))
        pipe([face(s*43,-13,837),face(s*47,-14,845),face(s*54,-12,843),
              face(s*56,-9,833),face(s*52,-12,826),face(s*47,-14,828)],[2.5,3,2,2,2,3],dye,6)
        section(side+' horn')
        horns(s,k)
        section('Eyes and bridge')
    section('Mouth and whiskers')
    smile=(-.010,-.002,-.010,.012)[k]
    pipe([face(x,-54+.013*x*x,818+smile*x*x) for x in range(-18,19,6)],
         [.3,1.2,1.65,2,1.65,1.2,.3],'582d20',6)
    pipe([face(-10,-52,815),face(0,-54,814),face(10,-52,815)],[.6,2.4,.6],'b66750',6)
    if k!=2:
        for s,side in SIDES:
            pipe([face(s*x,y,z) for x,y,z in [(0,-56,825),(9,-56,826),(18,-51,824),(27,-45,816),(32,-38,816)]],
                 [2.4,4.3,4,3,.6] if k!=0 else [5,7,7,4,1],hair,7)
    if k in (0,3):
        section('Jaw whiskers')
        for s,side in SIDES:
            for j in range(6):
                a=j*.24
                pipe([face(40*s*sin(a),-41*cos(a),826),face(43*s*sin(a),-47*cos(a),810),
                      face(38*s*sin(a),-54*cos(a)-4,793),face(31*s*sin(a),-56-8*cos(a),777)],
                     [6,10,12,4],hair if j%3 else ('dec09e' if not k else 'b29983'),6)
        if not k:
            bronze=form.mat('Beard copper','c96832',.69,.34)
            section('Long central plait')
            plait(0,-49,805,0,-135,661,29,hair,bronze)
            for s,side in SIDES:
                section(side+' side plait')
                plait(33*s,-29,815,s*62,-102,691,17,hair,bronze)
        else:
            for s,side in SIDES:
                section(side+' forked beard')
                plait(13*s,-52,806,s*27,-141,715,21,hair,'bd452a')
    if k in (1,2):
        section('Chin tuft')
        for j in range(-2,3):
            pipe([face(j*8,-41,812),face(j*7,-49,800),face(j*7,-51,786),
                  face(j*5,-58,767+abs(j)*4 if k==2 else 781+abs(j)*3)],[6,9,6,.45],hair,6)


def body(k,rows,color=None,emit=True):
    """A continuous shell from waist to neck. Relief and braces sample the same cut."""
    def point(a,z,extra=0):
        w,d,x,y=b.sample(rows,z)
        u=w*sin(a)
        def hill(px,pz,rx,rz):
            return exp(-((abs(u)-px)/rx)**2-((z-pz)/rz)**2)
        bulk=(17*hill(40,(668,653,699,680)[k],38,32)-5*hill(1,663,7,49)
              +5*hill(24,612,19,17)+4*hill(24,575,18,17)-2*hill(0,557,5,66))
        if k in (0,3):bulk*=.36
        return x+(w+extra)*sin(a),y-(d+extra+max(0,cos(a))*bulk)*cos(a),z
    if emit:
        section('Torso')
        shape(rows,color or SKIN[k],36,warp=lambda i,a,x,y,z:point(a,z))
    return point


def limbs(k,s,side,cuff=None):
    dye=SKIN[k]
    (x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=LIMBS[k]
    g=(1.21,.88,1,.97)[k]
    rows=[(z2-8,20,20,x2,y2),(z2,20,21,x2,y2),(z2+13,21,23,x2-1,y2+3),
          (z2+33,25,28,x2-4,y2+7),(z2+59,32,36,x2-10,y2+15),
          (z1-45,35,38,x1+9,-8),(z1-28,35,36,x1+6,-4),
          (z1-12,31,34,x1+2,-1),(z1,29,31,x1,y1),(z1+15,31,36,x1-5,0),
          (z1+39,36,43,x1-12,-1),(z1+66,39,43,x1-20,1),
          (z0-24,38,43,x0+11,1),(z0-6,43,45,x0+3,1),(z0+9,43,43,x0-3,1),
          (z0+27,36,36,x0-9,1),(z0+39,25,25,x0-15,1),(z0+44,10,14,x0-23,1)]
    rows=[(z,g*u,g*v,s*x,y) for z,u,v,x,y in rows]
    if k==3:
        rows=[(z,r,d,s*(142+max(0,min(1,(673-z)/79))*42),y) if 592<z<=675 else (z,r,d,x,y) for z,r,d,x,y in rows]
    if k==0:
        rows=[(z,r*.74,d*.74,x,y) if z<566 else (z,r,d,x,y) for z,r,d,x,y in rows]
    section(side+' arm')
    shape(rows,dye,18)
    def at(a,z,extra):
        w,d,x,y=b.sample(rows,z)
        return x+(w+extra)*sin(a),y-(d+extra)*cos(a),z
    section(side+' arm flecks')
    spots(at,s,k,13,112,z2+24 if k else z2+84,z0+30 if k!=2 else z0-50)
    return rows


def hand(k,s,side,dye=None):
    x,y,z=LIMBS[k][2]
    g=(1.28,.92,1.06,1)[k]
    dye=dye or SKIN[k]
    section(side+' hand')
    def at(a,f,h):return s*(x+g*(.84*a-.54*f)),y+g*(.54*a+.84*f),z+g*h
    base=[(-46,19,12,3,0),(-38,23,13,2,0),(-24,24,15,1,0),
          (-14,22,17,1,0),(0,19,18,0,0),(10,18,17,0,0)]
    skin([[at(a+w*sin(tau*j/14),f-d*cos(tau*j/14),h) for j in range(14)]
          for h,w,d,a,f in base],dye)
    for j in range(4):
        u=(j-1.5)*10.2+2
        tip=(-79,-87,-84,-74)[j]
        pts=[at(u,-1,-36),at(u,-3,-50),at(u+1,0,tip+15),at(u-2,8,tip),at(u-5,14,tip+1)]
        pipe(pts,[6.5*g,6.1*g,5.6*g,4.7*g,3.7*g],dye,7)
    pipe([at(-13,0,-11),at(-22,-2,-23),at(-27,4,-40),at(-28,10,-54)],
         [10*g,8.7*g,7.5*g,5*g],dye,8)
    return at


def leg(s,side,rows,dye,folds=0):
    section(side+' leg')
    def wrinkle(i,a,x,y,z):
        strength=folds*min(1,i*.7)
        q=strength*(3*sin(6*a+i*.67)+2*cos(4*a-i*.45))
        return x+q*sin(a),y-q*cos(a),z+strength*4*sin(3*a+i*.8)
    shape([(z,r,d,s*x,y) for z,r,d,x,y in rows],dye,20,warp=wrinkle)


def shoe(s,side,stance,dye,heel,edge,style):
    section(side+' shoe')
    wide=(1.42,.92,1,.98)[style]
    high=(1.6,1,.8,.82)[style]
    rows=[(0,32,72,-26),(9,34,73,-26),(13,35,74,-26),(19,34,72,-26),
          (25,33,68,-26),(34,31,62,-21),(43,30,51,-13),(51,28,42,-5),
          (58,27,34,-1),(67,26,32,0),(76,26,31,0)]
    rows=[(z*high,w*wide,d*wide**.57,y) for z,w,d,y in rows]
    if style==1:
        rows.extend([(88,26,32,0),(99,27,34,1),(112,28,34,1),(158,34,39,5),
                     (197,39,44,5),(210,41,46,4),(218,41,46,4),(222,39,44,4)])
    def sole(i,a,x,y,z):
        t=max(0,cos(a))
        return x+s*t**2*(24 if style==3 else 14),y-(19*t**5 if style==3 else 0),z+(8*t**6 if style==3 else 0)
    shape([(z,w,d,s*stance,y) for z,w,d,y in rows],lambda i,j:heel if i==0 else
           edge if i==1 or i==len(rows)-2 else dye,18,.84,warp=sole)
