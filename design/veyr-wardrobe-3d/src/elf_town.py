"""Old hands and a younger canal owner. Drawing coordinates increase up, back and left."""
from math import *
from mathutils import Vector
import form
import bear_men as b
from bear_men import shape, on, pipe, band, orb, skin, section, xyz, buckle
from bear_dress import sheet, cord, petal, bloom, SIDES

DYES=['975433','a86540','834024','945134']
HAIR=['ded1bc','f2dfbd','3d241d','2e1d17']
GOLD='c59148'
BONE='ecd8b4'
WHITE='fff1d2'
GREEN='364333'
INK='312424'
BLUE='344365'
ROSE='cc706c'
WINE='72212a'
JADE='677947'
# Stance, shoulder, elbow, wrist, waist, anatomical head height and stature.
FIT=[(72,116,146,176,489,906,1.805),(71,115,146,175,499,903,1.783),
     (69,108,141,175,567,900,1.738),(50,95,124,159,576,907,1.901)]


def head(k):
    stance,shoulder,elbow,wrist,waist,top,height=FIT[k]
    b.scale(height,top)
    dye,hair=DYES[k],HAIR[k]
    narrow=k==3
    section('Nape')
    shape([(678,39,39),(716,35,34),(745,32,33),(769,31,34),(804,38,38)],dye,18)
    section('Brow cheek and chin')
    rows=[(770,16,19,0,-29),(775,28,30,0,-25),(789,41,43,0,-17),
          (801,45,49,0,-11),(811,46,49,0,-10),(817,47,50,0,-8),
          (823,50,51,0,-6),(832,51,52,0,-3),(840,52,53,0,-4),
          (848,51,56,0,-3),(860,49,54),(878,45,47),(890,32,37),(896,14,18)]
    def cheeks(i,a,x,y,z):
        n=(0,0,1,1,5,14,11,7,3,1,0,0,0,0)[i]
        return x*(.89 if narrow else 1),y-n*max(cos(a),0)**49,z+max(0,7-i)*2*(x/51)**2
    shape(rows,dye,32,warp=cheeks)
    for s,side in SIDES:
        section(side+' expression')
        def eye(dx,dd,z):
            return s*(21+.9*dx+.39*dd),-51+.39*dx-.9*dd,834+z+.1*dx
        for amt,w,d,h,c in [(0,11,4,4.6,BONE),(3,5,2.4,4.1,'56311c'),(4.5,3.3,1.7,3.4,INK)]:
            orb(eye(0,amt,0),(w,d,h),c,9,5,(0,-s*.10,s*.43))
        orb(eye(-1.6,6,1),1.2,'ffefcb',6,3)
        pipe([eye(-11,1,0),eye(-4,3.8,4),eye(4,4,4.7),eye(12,1,1)],[.7,1.7,1.4,.4],INK)
        pipe([eye(-15,5,10),eye(-6,7,12),eye(4,6,16),eye(12,5,15),eye(24,5,21 if k==0 else 13)],
             [1.2,5.3,6.6,4.1,.4],'574137' if k<2 else INK,6)
        orb((s*7,-61,816),(6,5,4),dye,8,4)
        orb((s*7,-65,814),(3,2,1.8),'642e1f',6,3)
        for j in range(2):
            pipe([eye(2,-1,-11-7*j),eye(11,2,-10-6*j),eye(19,1,-7-5*j)],[.5,2.6,.6],
                 'eab988' if k!=2 else 'dda689',5)
        section(side+' long ear')
        reach=[107,133,109,91][k]
        def ear(t,u):
            a=u*tau
            q=(1-t)**.82
            return s*(40+(reach-40)*t),-2+14*t-q*10*cos(a),816+20*t+q*19*sin(a)+7*sin(pi*t)
        skin([[ear(t/10,j/12) for j in range(12)]for t in [0,1,2,3,4,5,6,7,8,9,9.96]],
             lambda i,j:'843e2b' if j in (0,11) and i<6 else dye)
        section(side+' ear rim')
        pipe([(s*43,-12,814),(s*57,-13,822),(s*69,-6,831),(s*reach,12,836)],
             [1.8,3.5,2,.25],'ba7246',6)
        section(side+' moustache')
        reach=[32,69,46,35][k]
        for j in range(3):
            pipe([(s*2,-63,805+j*3),(s*14,-65,806+j*3),(s*31,-59,797+j*3),
                  (s*reach*.86,-51,789+j*3),(s*reach,-42,805+j*2 if k==1 else 792+2*j)],
                 [3+j,5,5,3.5,.4],hair if k!=2 else '735443',6)
    section('Lower lip')
    pipe([(-17,-60,796),(0,-63,797),(17,-60,796)],[1.2,3,1.2],'6b3124',6)
    if k!=2:
        section('Chin tuft')
        for j in range(-4,5):
            n=abs(j)
            pipe([(j*5,-52,785),(j*6,-60,779),(j*4,-65,765+2*n),
                  (j*2,-75,730+8*n if k==0 else 750+n*5)],
                 [5,7,6,.45],hair if j%2 else ('cbb695' if k<2 else '412a20'),6)
    if k==0:
        section('Left ear receiver')
        orb((57,-12,820),(17,11,18),b.brass,14,6)
        for r in (10,16):
            pipe([(57+r*cos(j*tau/15),-22,820+r*sin(j*tau/15)) for j in range(15)],2.2,GOLD,5,True)
        pipe([(67,-13,830),(81,-6,833),(95,1,835)],2.6,b.brass,6)
        return
    section('Crown')
    orb((0,11,862),(57,58,43),hair,15,7)
    for s,side in SIDES:
        section(side+' hairline')
        for i in range(5):
            pipe([(s*3,-43+i*7,890),(s*29,-45+i*6,891-i*2),(s*50,-24+i*8,866),
                  (s*51,6+i*7,847),(s*43,38+i*4,829)], [5,8,8,9,6],
                 hair if i%2 else ['','d0ab88','513328','472b1f'][k],7)
        if k==1:
            section(side+' ear pendant')
            pipe([(s*110,3,835),(s*111,1,821),(s*117,-1,805),(s*116,-2,782)],
                 [2.4,2.5,6,.6],b.brass,7)
    section('Loose locks')
    long=[0,238,115,175][k]
    for j in range(-6,7):
        x=j*8
        pipe([(x*.8,31,865),(x,51,833),(x+9*sin(j),62,788),(x-8*cos(j),73,755),
              (x*1.1,74,845-long+12*cos(j*2))],
             [8,14,14,11,.5],hair if j%2 else ['','d8b697','513329','472b23'][k],6)
    if k==1:
        section('Braid')
        for d in (-1,1):
            pipe([(d*46,-2,869),(d*31,57,823),(0,72,805)]+
                 [(d*7*sin(i*1.5),87+4*d*cos(i*1.5),795-i*11) for i in range(19)],
                 [7,11,8]+[6]*18+[1.1],'9c6a37' if d<0 else 'dfbf91',6)
    else:
        section('Hair brooch')
        if k==3:
            orb((22,60,844),(12,14,11),GOLD,8,4)
            bloom((22,72,844),32,WHITE,True,7)
        else:
            orb((0,74,829),(13,8,12),JADE)
            for s in (-1,1):pipe([(0,80,824),(s*6,85,801),(s*12,89,770)],[4,3,.6],GOLD)


def jacket(k,c):
    section('Jacket body')
    body=[[(441,107,82),(482,108,84),(524,106,88,0,-5),(551,104,84,0,-5),(586,101,83),
           (628,105,82),(673,111,85,0,-3),(696,115,75),(716,104,64),(733,72,51),(756,42,38)],
          [(484,95,71),(505,105,82),(520,109,93,0,-6),(545,120,114,0,-17),
           (577,121,118,0,-19),(611,111,108,0,-16),(658,108,94,0,-7),(690,116,79),
           (710,100,64),(729,62,47),(753,42,40)],
          [(539,92,76),(562,101,81),(579,99,81),(599,103,87),(631,109,93),(668,115,91),
           (696,119,82),(717,98,63),(730,70,50),(745,46,42),(768,46,42)],
          [(489,78,59),(523,73,55),(553,67,52),(577,61,46),(611,63,48),(645,74,55),
           (675,83,60),(709,94,54),(726,80,48),(746,43,37),(761,39,36)]][k]
    def shade(i,j):
        front=min(j,31-j)
        if k==0 and i==0:return 'e29b12'
        if k in (0,3) and front<=3 and (k==0 or i>=3):return DYES[k]
        if k==1 and i>=6 and front<max(1,i-6):return DYES[k]
        if k==2 and front<2:return WHITE
        return c
    shape(body,shade,32)
    if k in (0,3):section('Trouser yoke')
    if k==0:
        shape([(367,27,42),(391,56,62),(430,97,82),(467,108,89),(488,107,88)],'eaa516',24)
    if k==3:
        shape([(411,22,32),(439,54,49),(488,73,56),(521,69,55)],'ebcc99',24)
    return body


def arms(k,c,edge):
    stance,shoulder,elbow,wrist,waist,top,height=FIT[k]
    for s,side in SIDES:
        section(side+' sleeve')
        rows=[(449,16,18,wrist,-37),(466,18,19,wrist,-34),(479,19,20,wrist-3,-31),
              (508,22,25,wrist-10,-24),(536,26,29,wrist-14,-17),(559,29,30,elbow+9,-10),
              (573,28,29,elbow+5,-6),(585,28,29,elbow+3,-2),(600,27,29,elbow,1),
              (621,31,33,elbow-7,1),(650,33,36,shoulder+18,2),(678,36,40,shoulder+10,1),
              (695,36,38,shoulder,-1),(710,27,32,shoulder-8,0),(716,13,16,shoulder-16,0)]
        def profile(i,a,x,y,z):
            amount=(1.74 if 5<=i<=8 else 1.28 if i>8 else 1) if k==0 else (1.19 if 3<=i<=10 and k!=3 else 1)
            if k==3:amount=.82
            cx=s*rows[i][3]
            cy=rows[i][4]
            return cx+(x-cx)*amount,cy+(y-cy)*amount,z+(4*sin(5*a+i) if 4<=i<=11 else 0)
        def dye(i,j):
            if k==0 and i<4:return DYES[k]
            if i==(5 if k==0 else 1):return edge
            if k==2 and i<3:return WHITE
            return c
        shape([(z,r,d,s*x,y) for z,r,d,x,y in rows],dye,16,warp=profile)
        section(side+' hand')
        shape([(391,17,11,s*(wrist+7),-37),(410,20,14,s*(wrist+6),-39),
               (438,19,14,s*(wrist+4),-38),(454,15,16,s*wrist,-36),(462,14,16,s*wrist,-34)],DYES[k],12)
        for i in range(4):
            x=s*(wrist-7+9*i)
            pipe([(x,-38,410),(x,-41,394),(x+s*3,-45,372+3*abs(i-1)),
                  (x+s,-52,367+5*abs(i-1))],[5.3,5.1,4.5,3],DYES[k],7)
        pipe([(s*(wrist-9),-40,433),(s*(wrist-19),-48,422),(s*(wrist-22),-55,408),
              (s*(wrist-21),-56,401)],[8,7,6,3],DYES[k],7)


def trousers(k,c,shoe):
    stance=FIT[k][0]
    for s,side in SIDES:
        section(side+' leg')
        r=[(51,21,24,stance),(78,22,25,stance),(91,23,26,stance),
           (108,25,29,stance),(134,34,41,stance),(184,38,44,stance-1),
           (221,37,42,stance-4),(247,37,42,stance-6),(261,38,43,stance-8),
           (279,38,46,stance-9),(295,39,47,stance-10),(321,42,53,stance-11),
           (368,48,62,stance-15),(414,54,70,53),(451,56,71,51),(479,55,72,48),
           (501,52,68,46)]
        def loose(i,a,x,y,z):
            w=[1.49,1.08,.94,1.05][k]
            if k in (0,3) and i>=3:
                d=(54+11*sin(pi*i/12)) if k==0 else (39+7*sin(pi*i/10))
                x=s*((72 if k==0 else 52)-max(0,i-10)*3)+(d+6*cos(9*a+.33*i))*sin(a)
                y=(-48-25*sin(i*pi/22)+6*cos(7*a+.45*i))*cos(a)
                z+=6*sin(8*a+.52*i)
            else:
                x=s*r[i][3]+(x-s*r[i][3])*w
                y*=w
                z+=4*sin(a*4+i) if 5<i<13 else 0
            return x,y,z
        def dye(i,j):
            if k in (0,3) and i<2:return DYES[k]
            if k==0 and (i==2 or i+j in (15,23)):return 'b27d24'
            if k==3 and j%4==0:return 'eacc9c'
            return c
        shape([(z,rw,d,s*x) for z,rw,d,x in r],dye,20,warp=loose)
        section(side+' shoe')
        sole=[(0,37,74,-29),(7,38,75,-29),(15,37,74,-29),(22,35,72,-27)]
        if k==0:
            shape([(z,w,d,s*stance,y) for z,w,d,y in sole],shoe,14,.77)
            section(side+' open sandal and foot')
            shape([(19,30,62,s*stance,-25),(26,32,63,s*stance,-26),(38,29,55,s*stance,-21),
                   (53,26,39,s*stance,-11),(72,22,25,s*stance)],DYES[k],12)
            for i in range(5):orb((s*(stance-24+12*i),-86,27),(7,14-i,6),DYES[k],7,4)
            for z,y in ((28,-69),(40,-31),(47,11)):
                band([(s*(stance-31),y,17),(s*(stance-26),y,z+9),(s*(stance-6),y,z+16),
                      (s*(stance+22),y,z+10),(s*(stance+33),y,17)],16,7,shoe,out=(0,0,1))
        else:
            sole+=[(26,34,68,-26),(35,32,59,-19),(43,30,51,-13),(56,29,37,-6),(65,28,30,-1)]
            if k==1:sole.extend([(92,29,32,0),(127,39,46,0),(153,44,50,0),(162,45,51,0)])
            shape([(z,w,d,s*stance,y) for z,w,d,y in sole],lambda i,j: INK if i==0 else
                  GOLD if i in (1,len(sole)-2) else shoe,16,.85)
            if k==1:
                for t in (1,-1):petal((s*stance,-48,118),t*23,26,5,GOLD)
            if k>1:
                section(side+' shoe laces')
                for j in range(2):
                    pipe([(s*stance-15,-80+10*j,32+6*j),(s*stance,-79+10*j,38+6*j),
                          (s*stance+18,-73+10*j,32+6*j)],2.3,GOLD)


def band_neck(rows,z,w):
    section('Torque and stone')
    for s,side in SIDES:
        pipe([on(rows,s*w*(1-t/10),z+min(rows[-1][0]-z,74)*(1-t/10),6) for t in range(11)],3,b.brass,6)
    orb(on(rows,0,z,10),(13,8,15),JADE,10,6)
    for s in (-1,1):
        cord(lambda t:on(rows,s*(3+6*t),z-14-61*t,8),8,3,GOLD)


def stem(body,s,x,z,back=False,hue=ROSE):
    # Sample the stalk and each floret on the fitted body.
    def pos(dx,dz):return on(body,s*(x+dx),z+dz,5,back)
    pipe([pos(0,0),pos(-5,23),pos(5,46),pos(0,60)],2,GOLD)
    for i in range(3):
        for d in (-1,1):
            pipe([pos(0,2+14*i),pos(11*d,15+14*i),pos(19*d,18+14*i)],[2.5,4,.35],GOLD)
    bloom(pos(0,63),17,hue,back,6)
