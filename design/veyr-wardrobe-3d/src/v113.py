"""V113 · The Rail Breaker. Paired wrist bearings and a heavy cutaway vest."""
from math import sin,cos,tau
from horn_men import (b,form,SIDES,SKIN,INK,LINEN,LIMBS,shape,skin,pipe,orb,
                      band,section,portrait,limbs,hand,body,leg,shoe,plate)


def build():
    portrait(0)
    ink='30272a'
    hide='4e3627'
    steel=form.mat('Blackened steel','5d5250',.7,.35)
    tin=form.mat('Scuffed plate','a58d76',.59,.48)
    ochre=form.mat('Yellow enamel','d69b34',.39,.38)
    rust='c8581c'
    rows=[(458,111,85,0,2),(481,124,94,0,-12),(505,126,107,0,-21),
          (538,130,118,0,-25),(566,128,119,0,-25),(611,119,111,0,-17),
          (643,111,91,0,-8),(677,116,82,0,-6),(714,124,76,0,0),
          (739,109,66,0,2),(764,80,54,0,5),(787,38,38,0,8)]
    profile=body(0,rows,emit=False)
    section('Striped work vest')
    def edge(a):
        return 774-62*max(0,cos(a))**4-32*min(0,cos(a))**4
    rings=[]
    angles=[tau*j/36 for j in range(36)]
    for z,bias in ((459,0),(468,0),(481,9),(505,25),(542,52),(570,52),(607,52),
                   (626,51),(652,50),(672,34),(691,18),(702,7)):
        rings.append([profile(a,z+bias*sin(a)-16*max(0,cos(a))**4,6+2*sin(z*.23)) for a in angles])
    for n in range(5):
        rings.append([profile(a,(edge(a)-5 if n==0 else edge(a)+(787-edge(a))*(n-1)/3),
                              8 if n<2 else 1) for a in angles])
    skin(rings,lambda i,j:SKIN[0] if i>12 else LINEN if i in (4,7) else
         'ec8028' if i in (0,12) else rust)
    section('Web belt')
    shape([(454,126,106),(487,130,111)],hide,24)
    section('Trouser seat')
    shape([(348,71,57),(384,111,78),(428,125,94),(466,117,91),(481,111,86)],ink,20)
    for s,side in SIDES:
        arm=limbs(0,s,side)
        section(side+' vest buttons')
        for z in (523,561,603):
            orb(profile(s*1.41,z,11),8,tin,8,4)
        section(side+' battery pocket')
        x=s*125
        shape([(339,21,28,x,-24),(354,28,44,x,-24),(419,29,44,x,-25),
               (433,24,39,x,-23)],'705236' if s>0 else ink,12,.54)
        band([(x,-43,457),(x,-72,430),(x,-74,399)],48,7,'806044' if s>0 else '463839')
        orb((x,-79,412),6,tin,8,4)
        section(side+' cuff')
        shape([(467,32,33,s*196,-26),(477,36,37,s*194,-24),(495,36,40,s*189,-20),
               (546,43,51,s*181,-9),(555,43,53,s*179,-7),(565,42,52,s*179,-7)],
              lambda i,j:tin if i in (1,4) else steel,16,.87)
        rim=[(s*x,y,z) for x,y,z in [(148,-56,539),(189,-64,552),(212,-61,530),
                                     (219,-61,480),(179,-62,480)]]
        plate(rim,(0,-1,0),10,6,(tin,tin,ochre,tin,tin),steel)
        x,y,z=LIMBS[0][2]
        section(side+' wrist pivot')
        for start,end,r,color in ((19,36,23,steel),(35,40,18,tin),(40,43,12,steel),(43,46,8,ochre)):
            pipe([(s*(x+start),y,z),(s*(x+end),y,z)],r,color,14)
        at=hand(0,s,side,steel)
        section(side+' gauntlet scales')
        plate([at(-14,-18,-9),at(22,-18,-9),at(23,-15,-40),at(-15,-15,-41)],
              (s*.55,-.84,0),6,4,ochre if s>0 else tin,steel)
        for j in range(4):
            u=(j-1.5)*10.2+2
            for v in (-48,-63):
                pipe([at(u,-7,v),at(u,-7,v-9)],5.4,tin,6)
        leg(s,side,[(91,41,46,95,0),(104,59,57,95,-3),(121,68,67,95,-4),
                    (148,84,78,94,-8),(181,77,74,92,-8),(207,65,68,92,-10),
                    (228,54,59,92,-11),(245,58,66,92,-11),(267,58,68,91,-12),
                    (285,69,77,88,-6),(311,80,85,85,-2),(367,72,81,75,0),
                    (415,67,81,66,0),(464,61,73,55,0)],ink,1.3)
        section(side+' knee guard')
        shape([(226,61,73,s*91,-9),(248,66,81,s*91,-9)],hide,16,cap=False)
        rim=[(s*(91+u),y,z) for u,y,z in [(-57,-71,277),(-36,-85,299),(34,-85,300),
                  (59,-70,274),(47,-79,224),(23,-92,196),(-34,-92,202)]]
        plate(rim,(0,-1,0),17,31,steel,hide)
        pipe(rim,2.4,tin,4,True)
        for j in (-1,1):
            pipe([(s*(91+j*r),-51,249) for r in (48,66)],19,steel,10)
            pipe([(s*(91+j*r),-51,249) for r in (66,70)],12,tin,10)
        shoe(s,side,95,'49362e','211918','856344',0)
        section(side+' toe cap')
        shape([(26,47,43,s*107,-72),(49,47,43,s*107,-72),
               (60,38,36,s*107,-72),(63,25,24,s*107,-72)],steel,14,.77)
        for z in (74,86):
            band([(s*95-29,-52,z),(s*95,-62,z+5),(s*95+29,-51,z)],7,4,hide)
