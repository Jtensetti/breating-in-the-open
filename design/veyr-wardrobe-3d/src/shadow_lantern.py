"""Fittings for three Shadowfolk travellers, in scaled drawing units."""
from math import *
from mathutils import Vector as V
from bear_men import section, shape, skin, pipe, orb, on, xyz, buckle, sample
from bear_dress import SIDES, sheet, cord, bloom, petal
from shadow_interim import portrait, dots, twig, SKIN, SHADOW, RIDGE, SHELL, INK
from elf_river import TORSO
import elf_summer as summer
import bear_men as b
import form

# stance, shoulder, elbow, wrist, waist, unit denominator, scale in metres
FIT={'V104':(34,87,117,131,557,915,1.746),
     'V204':(43,87,117,141,557,914,1.768),
     'V404':(44,87,127,144,557,912,1.722)}
PEARL='fff0de'
GOLD='e2ad56'
BRONZE='97572d'
OCHRE='c5904c'
VELVET='211e2c'
NIGHT='17141f'
BLUE='312d42'
WINE='71182b'
CRIMSON='9b273a'
MADDER='6b151a'
RED='c73438'
ROSE='a8204b'
PINK='da3667'
SILVER='b9ad9c'
SMOKE='635558'
LINING='413640'


def sheer(parts,code):
    name,alpha,targets={
        'V104':('Smoked rain shell',.36,(' translucent shell',' storm sleeve')),
        'V112':('Turquoise rinse vest',.48,(' rinse vest',' clear pocket'))
    }[code]
    shells=[part for part in parts if part.name.endswith(targets)]
    assert shells
    cloth=shells[0].data.materials[0].copy()
    cloth.name=name
    cloth.surface_render_method='BLENDED'
    cloth.use_backface_culling=False
    node=cloth.node_tree.nodes.get('Principled BSDF')
    node.inputs['Alpha'].default_value=alpha
    node.inputs['Roughness'].default_value=.31
    for part in shells:
        assert len(part.data.materials)==1
        part.data.materials[0]=cloth


def face(code):
    portrait(int(code=='V404'))
    _,_,_,_,_,height,scale=FIT[code]
    factor=(scale/height)/b.unit
    b.scale(scale,height)
    for name,(pts,_,cols,_) in form._parts.items():
        for i,p in enumerate(pts):
            pts[i]=tuple(V(p)*factor)
        if name=='Porcelain':
            cols[:]=['f0d7b6' for c in cols]
        if name.endswith('lens') and code!='V404':
            cols[:]=[('bc281d' if code=='V104' else 'ba9157') if c=='aa7553' else
                     ('38222a' if c=='21d0ef' else c) for c in cols]
    if code=='V104':
        section('Head band')
        silver=form.mat('Watch silver','cfb99f',.63,.37)
        pipe([(57*cos(a),1,817+77*sin(a)) for a in (pi*i/28 for i in range(29))],4,silver,7)
        for s,side in SIDES:
            section(side+' earpiece')
            for x,r,c in [(46,19,LINING),(52,17,silver),(55,12,SMOKE),(57,7,silver)]:
                orb((s*x,0,817),(5,r,r),c,10,5)
            section('Signal blaze')
            pipe([(s*28,-46,821),(s*25,-49,813),(s*16,-53,805),(s*14,-51,789)],
                 [1.4,2.1,2.3,.7],RED)
        pipe([(0,-53,867),(0,-59,851),(0,-62,842)],[1,.85,1.3],RED)
    if code=='V404':
        for s,side in SIDES:
            section(side+' lens')
            orb((s*16,-55,829),(4,5,4),'191220',7,4)
        section('Ruby crown')
        orb((0,-51,871),(6,3,9),GOLD)
        orb((0,-54,871),(4,2,7),RED)
        for s,_ in SIDES:
            pipe([(s*3,-58,852),(s*12,-55,858),(s*23,-49,861)],[1.6,2,1],MADDER)
    if code=='V204':
        section('Third eye')
        orb((0,-58,856),(9,2,6),BRONZE)
        orb((0,-60,856),(7,2,4),SHELL)
        orb((0,-62,856),3,SHADOW,7,4)


def body(code,cloth):
    stance,shoulder,elbow,wrist,*_=FIT[code]
    section('Fitted jacket')
    shape(TORSO,cloth,24)
    section('Waist yoke')
    shape([(396,24,31),(414,57,51),(441,77,58),(473,78,58),(496,70,53)],INK,20)
    summer.arms(1)
    for s,side in SIDES:
        del form._parts[side+' sleeve']
        hand,_,col,_=form._parts[side+' hand']
        for i,p in enumerate(hand):
            x,y,z=V(p)/b.unit
            hand[i]=tuple(xyz((x+s*(wrist-151),y,458+(z-458)*1.13)))
        col[:]=[SKIN for c in col]
        section(side+' crescent')
        for q in (-1,1):
            sheet(lambda t,u:(s*(wrist+3+(8+2*u)*sin(t*4.8-.6)),
                    -39+q*(14+u),406+(8+2*u)*cos(t*4.8-.6)),12,1,PEARL)
        section(side+' sleeve')
        puff=code!='V104'
        extra=10*(code=='V404')
        profile=[(447,13,16,wrist,-37),(459,13,16,wrist,-35),(470,14,17,wrist,-33),
                 (492,15,17,wrist-3,-26),(512,16,19,wrist-6,-21),
                 (526,19,21,wrist-7,-17),(537,31,37,wrist-6,-15),
                 (547,43+extra,46+extra,wrist-5,-10),(572,48+extra,53+extra,wrist-8,-4),
                 (591,49+extra,56+extra,elbow+9,0),(611,45+extra,52+extra,elbow+4,0),
                 (642,34+extra,41+extra,elbow-3,0),(670,27,34,shoulder+12,0),
                 (693,26,32,shoulder,0),(706,20,26,shoulder-4,0),(716,12,16,shoulder-16,0)]
        def fold(i,a,x,y,z):
            r=0 if not puff or i<5 or i>=15 else (5.7 if code=='V404' else 3.1)
            magnitude=r*cos(9*a+.42*i+1.6*sin(i*.88)*extra/10)
            return x+magnitude*sin(a),y-magnitude*cos(a),z+.55*magnitude
        def dye(i,j):
            if not puff:return SKIN if i<=6 else LINING
            if i<5:return BRONZE if i in (0,4) else BLUE if code=='V204' else OCHRE
            return cloth if j%3 or i>12 else BLUE if code=='V204' else CRIMSON
        shape([(z,r if puff or i<6 else 19,d if puff or i<6 else 22,s*x,y) for i,(z,r,d,x,y)
               in enumerate(profile)],dye,20 if puff else 12,warp=fold)
        section(side+' leg')
        rows=[(45,18,19),(58,18,19),(75,17,20),(90,18,20),(140,22,25),
              (200,25,30),(245,22,28),(260,21,28),(274,22,28),(288,24,29),(302,25,31),
              (343,30,39),(387,35,46),(419,37,48),(454,38,51),(483,36,47)]
        shape([(h,min(r,stance-2),d,s*stance,-5*exp(-((h-270)/44)**2)) for h,r,d in rows],
              INK if code!='V204' else SKIN,16)


def footwear(code):
    silver=form.mat('Weathered silver',SILVER,.66,.36)
    gold=form.mat('Chased gold',GOLD,.62,.34)
    for s,side in SIDES:
        x=FIT[code][0]*s
        section(side+' shoe')
        boot={'V104':silver,'V204':MADDER,'V404':NIGHT}[code]
        rows=[(0,21,31,x,-65),(5,26,37,x,-64),(11,27,40,x,-62),(18,27,43,x,-58),
             (26,24,48,x,-41),(34,22,44,x,-26),(42,21,35,x,-12),
             (57,21,26,x,-4),(69,21,24,x,0),(76,22,24,x,0)]
        shape(rows,lambda i,j:SHADOW if i==0 else boot,16,.68)
        section(side+' heel')
        shape([(0,10,10,x,8),(4,11,11,x,8),(19,12,12,x,8),(36,17,15,x,6)],boot,10,.63)
        section(side+' boot')
        if code=='V104':
            shape([(h,r,d,x) for h,r,d in [(63,21,24),(76,23,26),(88,21,25),
                  (97,24,26),(142,26,32),(187,31,36),(206,33,37),(246,32,36),(259,34,37)]],
                  lambda i,j:SMOKE if i==6 else silver,16,.84)
            section(side+' greaves')
            for z in (131,169,207):
                pipe([(x+s*28*sin(a),-(31+(z-131)*.066)*cos(a),z+8*sin(a)) for a in (-1.6,-1,-.5,0,.5,1,1.6)],5,SMOKE,5)
                buckle((x+s*16,-(31+(z-131)*.066),z+4),15,11,2,s*.32,silver)
            pipe([(x,-101,5),(x,-101,15),(x,-93,22),(x,-81,27)],2,NIGHT)
        if code=='V204':
            rows=[(63,23,26),(83,23,26),(102,24,27),(160,26,31),(218,29,34),
                  (243,26,34),(256,26,35),(266,26,35),(282,29,37),(305,31,38),
                  (352,36,46),(376,38,49),(385,39,50)]
            shape([(h,r,d,x,-5*exp(-((h-270)/44)**2)) for h,r,d in rows],
                  lambda i,j:BRONZE if i==11 else boot,16,.92)
            section(side+' buckle')
            shape([(72,25,27,x),(82,26,29,x),(94,25,28,x)],BRONZE,14)
            buckle((x,-30,83),26,18,2,0,gold)
        if code=='V404':
            shape([(62,22,25,x),(80,22,24,x),(90,25,26,x),(103,24,26,x)],
                  lambda i,j:gold if i==1 else boot,16)
            section(side+' boot lilies')
            pipe([(x,-102,11),(x,-89,24),(x,-63,31),(x,-33,45),(x,-24,67),(x,-27,91)],2,gold)
            bloom((x,-85,24),9,gold)


def start(code,cloth):
    face(code)
    body(code,cloth)
    footwear(code)
