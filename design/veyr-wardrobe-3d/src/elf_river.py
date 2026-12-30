"""Willowmere evening dress, riding clothes, bathing wrap and market silks."""
from math import *
from mathutils import Vector as V
from bear_men import shape, on, pipe, band, orb, skin, section, xyz, buckle
from bear_dress import sheet, cord, petal, bloom, SIDES
from elf_men import press
import elf_women as earlier
import elf_town as town
import bear_men as b
import form

# Ankle X, shoulder X, elbow X, wrist X, waist Z, crown Z, height in metres.
FIT=[(86,88,122,169,570,898,1.88),(62,86,109,136,536,895,1.804),
     (52,83,112,151,557,893,1.768),(46,87,126,169,590,897,1.812)]
LENGTH=[112,103,91,101]
SKIN=['844728','ae663f','d59169','bd7852']
HAIR=['eed6bb','dcc9a9','7a321d','ae9781']
IVORY='f7e5cd'
FLAX='ca9e62'
PATENT='9e191d'
WINE='670e19'
SKY='29294b'
NAVY='282432'
BROWN='623f31'
BLACK='241d24'
OLIVE='706031'
CORAL='ad4b3b'
EMERALD='205645'
JADE='47826a'
CREAM='f9dcad'
OAK='b27a44'
BRASS='d99854'


def patent(parts):
    """Retain the vertex palette but use a narrow specular lobe for red vinyl."""
    mat=None
    for part in parts:
        if part.name not in ('Patent dress','Patent overlap','Patent collar','Patent point'):continue
        for slot in part.material_slots:
            if slot.material.name!='Dyed surfaces':continue
            if mat is None:
                mat=slot.material.copy()
                mat.name='Patent vinyl'
                shader=mat.node_tree.nodes.get('Principled BSDF')
                shader.inputs['Roughness'].default_value=.24
                shader.inputs['Coat Weight'].default_value=.32
                shader.inputs['Coat Roughness'].default_value=.17
            slot.material=mat


def start(k):
    earlier.face(k)
    del form._parts['Crown']
    b.scale(FIT[k][-1],FIT[k][-2])
    for name,(p,f,c,sm) in form._parts.items():
        for i,dye in enumerate(c):
            if dye==earlier.SKIN[k]:c[i]=SKIN[k]
            if dye==earlier.HAIR[k]:c[i]=HAIR[k]
            if name=='Cheek paint':c[i]='fff1d2'
        for i,(x,y,z) in enumerate(p):
            if 'ear' in name:
                s=copysign(1,x)
                x=s*(35+(abs(x)-35)*(LENGTH[k]-35)/([91,94,105,106][k]-35))
                y*=.25
                z+=4
            if name=='Nape':x*=.93
            p[i]=tuple(xyz((x,y,z)))
    if k in (0,1,3):
        section('Hair cushion')
        orb((0,7,859),(49,55,38),HAIR[k],18,8)
    if k in (1,3):
        section('Swept crown')
        for s,side in SIDES:
            for j in range(6):
                pipe([(s*3,-43+j*7,869+j*4),(s*26,-42+j*7,866+j*4),
                      (s*42,-23+j*7,847+j*4),(s*47,8+j*4,838+j*4),
                      (s*32,42+j*3,821+j*4),(s*6,61,810+j*4)],
                     [6,9,10,9,9,6],HAIR[k] if j%3 else IVORY,6)


def hair_plait(k):
    end=553 if k==1 else 346
    section('Plait')
    for j in range(3):
        points=[]
        radius=[]
        for i in range(31):
            t=i/30
            a=i*1.12+j*tau/3
            points.append(((13-8*t)*sin(a),plait_y(k,t)+(10-6*t)*cos(a),817-(817-end)*t))
            radius.append(16-9*t)
        pipe(points,radius,HAIR[k] if j else ('f5e1ba' if k==1 else 'cfbda3'),6)
    if k==3:
        for s in (-1,1):
            cord(lambda t:(s*(28-16*t)*sin(30*t),plait_y(k,t)+(25-14*t)*cos(30*t),816-469*t),60,2,FLAX)
    section('Plait clasp')
    y=plait_y(k,1)
    orb((0,y,end-4),(14,14,16),JADE if k==3 else b.brass,8,4)
    for i in (-1,1):
        shape([(end+12*i-3,13,12,0,y),(end+12*i+4,13,12,0,y)],b.brass,10)
    section('Pendant brush')
    for j in range(5):
        h=end-(103 if k==3 else 73)
        x=j*4-8
        pipe([(x*.5,y,end-13),(x*1.26,y+4,end-28),(x*1.56,y+14,h+24),
              (x*2,y+26,h+7*sin(j))],[4,7,5,.65],HAIR[k] if j%2 else IVORY,5)


def plait_y(k,t):
    return 70+38*sin(t*pi/2)+(0 if k==1 else 101*t**2)


def arms(k):
    _,shoulder,elbow,wrist=FIT[k][:4]
    town.arms(3,SKIN[k],BLACK)
    for s,side in SIDES:
        steel=k==0 and s==1
        del form._parts[side+' sleeve']
        p,_,c,_=form._parts[side+' hand']
        for i,point in enumerate(p):
            x,y,z=V(point)/b.unit
            p[i]=tuple(xyz((s*wrist+(x-159*s)*.8,y,454+.91*(z-454))))
        c[:]=[b.iron if steel else SKIN[k]]*len(c)
        section(side+' sleeve')
        rows=[(448,12,15,wrist,-37),(458,12,16,wrist,-35),(474,14,17,wrist-3,-31),
              (502,16,19,wrist-8,-22),(527,18,21,elbow+16,-16),(556,20,22,elbow+10,-9),
              (573,18,21,elbow+6,-4),(590,19,21,elbow,-2),(606,19,23,elbow-3,-1),
              (633,22,25,shoulder+14,0),(661,24,28,shoulder+10,1),(690,26,31,shoulder,0),
              (705,22,26,shoulder-5,0),(717,11,15,shoulder-15,0)]
        def profile(i,a,x,y,z):
            q=1
            if k==3:q=[1.11,1.11,1.14,1.2,1.2,2.4,2.91,2.69,2.31,1.68,1.51,1.21,1.17,1.14][i]
            if k==2 and i>=10:q=1.21
            if steel:q=.67
            if k==3 and i>=5:q+=.12*sin(7*a+.48*i)
            cx=s*rows[i][3]
            cy=rows[i][4]
            return cx+(x-cx)*q,cy+(y-cy)*q,z+(4*sin(6*a+i) if k==3 and 5<=i<=10 else 0)
        def shade(i,j):
            if steel:return BLACK
            if k==3:return BLACK if i<=3 else IVORY
            if k==2 and i>=10:return OLIVE if i>=11 else CORAL
            return SKIN[k]
        shape([(z,r,d,s*x,y) for z,r,d,x,y in rows],shade,16,warp=profile)


TORSO=[(484,77,59),(525,67,55),(548,61,48),(563,58,46),(584,56,47),
       (604,59,48),(621,64,55,0,-6),(642,74,63,0,-9),(662,77,64,0,-8),
       (682,79,56,0,-2),(699,81,49),(716,73,43),(730,43,33),(744,29,30)]


def legs(k):
    stance=FIT[k][0]
    section('Waist yoke')
    shade=[BLACK,NAVY,OLIVE,BLACK][k]
    shape([(406 if k==0 else 393,26,32),(427 if k==0 else 417,62,54),(450,83,63),(481,84,66),(515,74,57),(534,66,54)],shade,24)
    for s,side in SIDES:
        section(side+' leg')
        rows=[(45,15,19),(58,17,20),(83,17,21),(101,18,23),(139,22,26),(173,27,32),
              (201,30,36),(223,27,31),(239,25,28),(256,25,29),(270,25,31),(284,25,30),
              (301,28,33),(328,32,38),(355,37,43),(376,41,49),(403,44,55),(431,48,60),
              (457,48,64),(487,43,58),(510,36,51)]
        def profile(i,a,x,y,z):
            amount=0
            if k==0 and 1<=i<=14:amount=6+3*sin(i*1.94+a*4)
            if k==1 and i<=14:amount=3+2*sin(6*a+.8*i)
            if k==0 and i==14:amount=9
            if k==1 and i==7:amount=7
            return x+amount*sin(a),y-amount*cos(a),z+.62*amount
        def tone(i,j):
            if k==0:return BLACK if i<14 else SKIN[k]
            if k==1:return (WINE if i<6 else BRASS if i==6 else NAVY)
            if k==2:return SKIN[k] if i<15 else OLIVE
            return '6e5346'
        shape([(h,r,d,s*(stance-(stance-42)*max(0,min(1,(h-160)/265))),-5*exp(-((h-270)/57)**2))
               for h,r,d in rows],tone,12 if k==3 else 18,warp=profile)


def footwear(k):
    stance=FIT[k][0]
    for s,side in SIDES:
        x=s*stance
        if k==2:
            section(side+' platform')
            shape([(18,31,72,x,-31),(23,33,74,x,-31),(33,33,74,x,-31),(36,31,72,x,-31)],OAK,16,.55)
            section(side+' shoe')
            shape([(34,27,64,x,-26),(44,28,65,x,-26),(53,27,55,x,-19),
                   (62,22,39,x,-6),(73,17,22,x,1)],SKIN[k],14)
            section(side+' sandal strap and toes')
            for i in range(5):
                orb((x+s*(22-i*10),-80-9*sin(pi*i/4),45),(5.5,12,7),SKIN[k],7,4)
            for q in (-1,1):
                pipe([(x+q*28,-46,36),(x+q*19,-51,53),(x+q*7,-66,57),(x,-73,49)],5,OLIVE,7)
            for name,y in [('toe',-74),('heel',6)]:
                section(side+' '+name+' block')
                shape([(0,23,16,x,y),(5,24,17,x,y),(21,25,18,x,y)],'8b5a2c',10,.38)
            continue
        section(side+' shoe')
        heel=54 if not k else 23
        drop=20 if not k else 0
        shoes=[(-105,5,7,12),(-93,22,13,14),(-67,30,16,17),(-44,28,21,23),
               (-27,23,22,34),(-12,22,23,44),(3,24,26,50),(20,21,25,50),(34,11,13,56)]
        if k==3:shoes[1]=(-82,13,12,14)
        def foot(y,w,d,z,j):
            a=tau*j/14
            f=max(0,min(1,(y+57)/52))
            return x+w*sin(a),y,max(0,z-d*cos(a)-4)+drop+f*(heel-23-drop*.6)
        skin([[foot(*row,j) for j in range(14)] for row in shoes],WINE if k==1 else BLACK)
        section(side+' heel')
        if not k:
            shape([(0,30,40,x,-67),(7,32,41,x,-67),(27,32,42,x,-67),(31,31,41,x,-67)],'392b26',16,.72)
            for j in range(4):
                form.box(xyz((x+(j-1.5)*15,-103,6)),xyz((10,7,12)),BLACK)
        shape([(0,22 if not k else 13,19,x,13),(6,23 if not k else 14,20,x,13),
               (heel+9,21 if not k else 16,18,x,13)],'392b26',12,.61)
