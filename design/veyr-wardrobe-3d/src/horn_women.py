"""Four athletes and elders. Ring positions in portrait units, Z up, +X left."""
from bear_dress import (b,form,SIDES,orb,pipe,band,shape,skin,section,on,xyz,
                        sheet,petal,bloom,cord)
from math import *
from mathutils import Vector

INK='221a1e'
GILT='bc8846'
MILK='f9e4c4'
FLAX='e5b885'
SHADOW='512f23'
SCARLET='aa241e'
BLUE='213d8c'
SKIN=['995434','ae7554','c58659','ba856c']
HAIR=['2c1919','472e23','f6e2c5','d6c6b6']


def portrait(k):
    b.scale([1.764,1.74,1.688,1.69][k],900)
    dye=SKIN[k]
    hair=HAIR[k]
    elder=k>1
    section('Nape')
    shape([(677,38,33),(710,29,30),(751,24,27),(778,27,29),(791,31,34)],dye,18)
    section('Cheeks and nose bridge')
    rows=[(770,13,16,0,-29),(775,23,27,0,-22),(785,32,34,0,-16),
          (793,36,39,0,-11),(799,39,42,0,-9),(806,42,43,0,-7),
          (810,44,43,0,-7),(814,45,43,0,-7),(822,46,46,0,-4),
          (834,46,49,0,-1),(845,46,51,0,0),(858,45,48,0,1),
          (869,41,43,0,2),(880,31,36,0,4),(887,14,18,0,7)]
    def warp(i,a,x,y,z):
        n=(0,0,1,1,0,6,13,10,5,3,1,0,0,0,0)[i]
        return x,y-(1.4 if elder else 1)*n*max(cos(a),0)**67,z+(x/43)**2*max(0,8-i)*1.5
    shape(rows,dye,32,warp=warp)
    section('Brows and mouth')
    for s,side in SIDES:
        brow='594037' if not elder else '967257'
        def eye(dx,depth,z):
            return s*(18+.92*dx+.39*depth),-46+.39*dx-.92*depth,829+z+.1*dx
        for depth,w,r,h,c in [(0,10,3.8,4.7,MILK),(3,5,2,4.2,'583223'),(4,3.3,1.6,3.6,INK)]:
            orb(eye(0,depth,0),(w,r,h),c,9,5,(0,-s*.10,s*.42))
        orb(eye(-1,5.7,1),1.2,'ffffff',5,3)
        pipe([eye(-11,1,0),eye(-6,3,4),eye(1,4,4.5),eye(7,3,3),eye(12,1,1)],
             [.4,1.3,1.55,1.2,.3],INK)
        pipe([eye(-12,4,9),eye(-4,5,12),eye(5,5,13),eye(14,3,10)],[1.3,2.1,2.4,.4],brow)
        orb((s*6,-52,807),(4.5,4,3),dye,7,4)
        orb((s*6,-55,806),(2.6,1.6,1.4),SHADOW,6,3)
        if elder:
            for j in (0,1):
                pipe([eye(2,3,-7-j*3),eye(9,3,-7-j*3),eye(14,1,-5-j*3)],[.4,.86,.3],'965936')
            pipe([(s*9,-52,806),(s*16,-48,799),(s*20,-45,787)],[.35,.85,.28],'934c32')
    pipe([(x,-51.8+.014*x*x,793+(.007 if k!=3 else -.008)*x*x) for x in range(-18,19,6)],
         [.3,1.35,1.9,1.4,1.9,1.35,.3],'6a2e26')
    pipe([(-11,-51,790),(0,-52,789),(11,-51,790)],[.48,1.9,.48],'bd6b56')
    section('Combed hair')
    def cap(t,a):
        phi=t*(1.68-.71*cos(tau*a))
        return 50*sin(phi)*sin(tau*a),6-57*sin(phi)*cos(tau*a),823+69*cos(phi)
    sheet(lambda t,a:cap(.015+.985*t,a),9,22,hair)
    for s,side in SIDES:
        section(side+' tapered ear')
        orb((s*47,-3,812),(11,9,17),dye,9,5)
        pipe([(s*46,-10,822),(s*55,-11,831),(s*64,-6,840)],[10,7,1.5],dye,7)
        orb((s*49,-13,813),(5,2,9),'91432b',8,5)
        section(side+' horn')
        def helix(t):
            r=51-35*t
            a=t*(4.15 if k==3 else 5.38)-.74
            return s*(43+51*sin(t*pi*.87)),2-r*sin(a),841+r*cos(a)-(14 if k==1 else 0)
        pts=[helix(i/31) for i in range(32)]
        sizes=[(24-19*i/31)*(1 if i%2 else 1.075) for i in range(32)]
        sizes[-1]=.9
        plate=k==0 and s==1
        steel=form.mat('Hammered silver','bdb7aa',.73,.32)
        rings=[steel if plate and 2<=i<=17 and i%4!=1 else
               (INK if k==3 and i>18 else '714c35' if i%2 else '9a6d4d') for i in range(31)]
        form.tube([xyz(p) for p in pts],[r*b.unit for r in sizes],
                  [c for c in rings for j in range(10)]+[rings[0],rings[-1]],10)
        if k==0:
            section(side+' curl')
            for j in range(8):
                a=s*(.2+.37*j)
                orb((42*sin(a),-41*cos(a),865+22*sin(a*.6*s)),(14,16,13),hair if j%2 else '442822',8,5)
        else:
            section(side+' temple wave')
            for j in range(6):
                a=s*(.25+.41*j)
                pipe([(s*3,-30+8*j,885),(38*sin(a),-47*cos(a),879),
                      (48*sin(a),-49*cos(a),852),(52*sin(a),-32*cos(a)+17,828),
                      (s*32,47,816)],[5,8,7,6,4],hair if j%2 else
                      ('59372a' if k==1 else 'cfa982' if k==2 else 'baa399'),7)
    if k!=1:
        section('Coiled knot')
        z0=[822,0,812,799][k]
        orb((0,48,z0),(41,30,31),hair,13,8)
        for j in range(8):
            a=tau*j/8
            orb((31*sin(a),65,z0+24*cos(a)),(14,16,14),hair if j%2 else
                ['43261e','44261e','efd3ad','bfa894'][k],9,5)
        if k==2:
            for s,side in SIDES:
                section(side+' temple curl')
                cord(lambda t:(s*(42+6*sin(14*t)),-18+6*cos(14*t),852-88*t),22,4,hair)
                cord(lambda t:(s*(20+12*sin(16*t)),69+6*cos(16*t),821-65*t),21,5,hair)


def trunk(k,c):
    section('Fitted torso')
    w=[.98,1,.98,.91][k]
    rows=[(443,68,53,0,3),(469,80,61,0,5),(488,80,61),(514,72,57),
          (544,62,47),(566,56,44),(594,54,43),(612,56,47),
          (634,63,59,0,-6),(650,70,68,0,-9),(665,73,65,0,-8),
          (682,79,56,0,-3),(702,88,49),(712,76,44),(719,58,39),(725,32,32)]
    rows=[(r[0],w*r[1],*r[2:]) for r in rows]
    def dye(i,j):
        front=min(j,31-j)
        if k==0 and i>=5 and front<5:return SKIN[0]
        if k==1 and (3<=i<8 or (i>=8 and front<(i-7)*.53)):return SKIN[1]
        if k==2 and i>=11 and front<5:return SKIN[2]
        return c
    shape(rows,dye,32)
    return rows


def arms(k,c,trim):
    hand=SKIN[k] if k!=3 else INK
    for s,side in SIDES:
        section(side+' sleeve')
        bare=k==0 and s<0
        shoulder,elbow,wrist=[(89,118,146),(87,114,142),(88,120,157),(85,126,150)][k]
        rows=[(464,14,15,wrist,-22),(478,15,16,wrist-1,-20),(495,17,18,wrist-4,-16),
              (520,21,21,wrist-10,-12),(544,24,25,elbow+9,-6),(564,23,24,elbow+4,-3),
              (578,21,22,elbow+2,1),(589,21,23,elbow,2),(600,23,24,elbow-3,3),
              (621,25,28,elbow-8,3),(650,29,31,shoulder+13,3),(674,31,35,shoulder+7,2),
              (695,29,32,shoulder,2),(708,22,24,shoulder-6,1),(714,12,16,shoulder-14,0)]
        def profile(i,a,x,y,z):
            if k==2 and i>=6:
                q=[1.12,1.65,1.78,1.48,1.17,1.08,1.03,1,1][i-6]
            elif k==0 and not bare:
                q=[1.25,1.3,1.87,1.43,1.58,1.39,1.48,1.32,1.46,1.31,1.25,1.18,1.09,1,1][i]
            else:q=1.0
            if q>1.1:q+=.12*sin(a*7+i*2)
            return s*rows[i][3]+(x-s*rows[i][3])*q,rows[i][4]+(y-rows[i][4])*q,z+cos(a)*min(3,(q-1)*11)
        def shade(i,j):
            if bare or (k==2 and i<6):return SKIN[k]
            if k==0:return ('d8a719','f4ce41','dcb01f')[(i+2*j)%3]
            return trim if (i==0 or k==2 and i in (6,11)) else c
        shape([(z,r,d,s*x,y) for z,r,d,x,y in rows],shade,16,warp=profile)
        if k==0 and not bare:
            section('Left inner arm')
            shape([(z,r*.91,d*.91,s*x,y) for z,r,d,x,y in rows],SKIN[k],12)
        section(side+' hand')
        shape([(409,13,8,s*(wrist+5),-28),(423,18,10,s*(wrist+6),-27),
               (442,19,11,s*(wrist+5),-25),(458,14,13,s*wrist,-23),(476,12,13,s*wrist,-22)],hand,12)
        for i in range(4):
            x=s*(wrist-7+8*i)
            pipe([(x,-30,426),(x+s,-30,411),(x+s*3,-35,389+3*abs(i-1)),
                  (x+s*2,-42,384+4*abs(i-1))],[4.9,4.6,4.,2.8],hand,7)
        pipe([(s*(wrist-6),-26,447),(s*(wrist-13),-34,433),(s*(wrist-16),-40,418),
              (s*(wrist-14),-43,413)],[8,7,5.4,3],hand,7)


def legs(k):
    stance=[66,61,51,48][k]
    leather=['254399',MILK,'713925','532130'][k]
    for s,side in SIDES:
        section(side+' leg')
        rows=[(43,17,18,stance,0),(68,17,20,stance,0),(95,19,21,stance,2),
              (143,26,31,stance-1,5),(181,32,37,stance-3,7),(211,31,36,stance-4,5),
              (242,26,30,stance-6,1),(264,27,30,stance-7,-3),(277,27,32,stance-7,-6),
              (292,30,35,stance-8,-4),(324,36,42,stance-11,0),(365,43,52,stance-15,0),
              (400,46,57,stance-19,1),(437,46,61,42,2),(464,43,62,41,3),
              (493,38,53,39,2),(512,31,45,36,0)]
        def cloth(i,j):
            if k==0:return INK if i>=11 else SKIN[0]
            if k==1:return SCARLET if i%4 else 'a1221e'
            return '2a2538' if k==2 and i>1 else SKIN[2] if k==2 else INK
        def wide(i,a,x,y,z):
            if k==2 and 2<=i<=12:
                x=s*62+(60+2*cos(a*8)-(i-2)*1.3)*sin(a)
                y=-(84+4*cos(a*8)-(i-2)*2)*cos(a)
                z+=6*sin(3*a)
                if i==2:z=82+4*sin(3*a)
            return x,y,z
        if k==0 and s==1:
            rows=rows[7:]
            def cloth(i,j):return INK if i>=4 else SKIN[k]
        shape([(z,r,d,s*x,y) for z,r,d,x,y in rows],cloth,20,warp=wide)
        section(side+' shoe')
        boot=[(0,28,65,stance,-24),(7,31,67,stance,-24),(12,32,68,stance,-24),
              (18,31,66,stance,-23),(25,30,61,stance,-21),(32,28,52,stance,-14),
              (40,25,39,stance,-8),(51,24,29,stance,-2),(60,23,26,stance,0)]
        if k==1:boot.extend([(72,25,28,stance,1),(88,24,27,stance,0),(133,29,35,stance-1,4),
                              (180,36,42,stance-3,7),(214,35,42,stance-4,6),(226,36,42,stance-5,4)])
        shape([(z,r,d,s*x,y) for z,r,d,x,y in boot],lambda i,j:INK if i==0 else
              FLAX if i==1 or i==len(boot)-2 else leather,16,.79,
              warp=lambda i,a,x,y,z:(x-s*min(0,y+8)*.10,y,z))
        if k==0:
            section(side+' running laces')
            for n in range(4):
                pipe([(s*stance-15,-69+9*n,32+n*5),(s*stance,-68+9*n,38+n*5),
                      (s*stance+18,-67+9*n,33+n*5)],1.9,'597ccc')
            for n in range(4):
                band([(s*(stance+n*3),-86,19),(s*(stance+24),-73+n*8,21),
                      (s*(stance+31),-51+n*9,13)],4,2,'917456',out=(0,0,1))
        if k==1:
            section(side+' boot buckle')
            shape([(64,27,32,s*stance),(75,27,32,s*stance)],GILT,16,cap=False)
            b.buckle((s*stance,-34,70),18,14,2)
            for i in range(3):
                x=s*(stance-3)
                petal((x,-36,131+19*i),s*15,21,4,GILT)
                petal((x,-36,131+19*i),-s*14,22,4,GILT)
        if k==2:
            section(side+' culotte vine')
            for j in range(8):
                a=(j-3.5)*.37
                x,y=s*62+63*sin(a),-90*cos(a)
                petal((x,y,107),7,18,4,FLAX)
                petal((x,y,107),-7,18,4,GILT)


def trim_flower(p,s,colour):
    x,y,z=p
    t=1 if y>0 else -1
    pipe([(x,y,z),(x+s*3,y+t*3,z+16),(x+s*7,y+t*3,z+34),(x,y,z+47)],1.6,GILT)
    for i in range(3):
        for d in (-1,1):
            petal((x+s*i*2,y+2*t,z+i*12),13*d,15,4,GILT,t>0)
    bloom((x,y+5*t,z+54),15,colour,t>0,7)
