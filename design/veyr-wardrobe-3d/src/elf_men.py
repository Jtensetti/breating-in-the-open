"""Cable dancer, card player, acrobat and canal pageant master.

The earlier adult elf patterns supply the facial features, ear shells and hands.
Dimensions are drawing units. The wearer's left is positive X.
"""
from elf_town import *
import elf_town as town

V=Vector
RED='ab3326'
SCARLET='9e201f'
FLAX='d59c44'
CREAM='ffe6bc'
WALNUT='473031'
LEMON='eda935'
PALE='f8ceb1'
MOSS='6a6b45'
SAGE='a6996a'
RIVER='337376'
RUST='8b3920'
MOON='f3e7d4'
SKIN=['c27f5d','8f4e2c','8d4426','a8603b']
LOCKS=['a53320','422119','e3c697','8e3622']
LENGTH=[98,110,103,103]
FIT=[(67,92,118,144,518,897,1.840),(70,92,116,132,549,895,1.861),
     (49,91,117,129,561,900,1.855),(53,99,129,158,558,899,1.888)]


def start(k):
    town.head(k)
    # The card player and pageant master keep slender curled moustaches.
    for name in list(form._parts):
        if any(key in name for key in ('moustache','Chin tuft','hairline','Loose locks',
                                        'ear pendant','Crown','Hair brooch','Braid','ear receiver')):
            del form._parts[name]
            continue
        pts,faces,cols,_=form._parts[name]
        for j,c in enumerate(cols):
            if c==town.DYES[k]:cols[j]=SKIN[k]
            if c in ('574137','312424') and k==0:cols[j]='572a20'
            if c in ('eab988','dda689') and k not in (1,2):cols[j]=SKIN[k]
        for i,p in enumerate(pts):
            x,y,z=V(p)/b.unit
            if 'ear' in name:
                s=copysign(1,x)
                x=s*(36+(abs(x)-40)*(LENGTH[k]-36)/([107,133,109,91][k]-40))
                if k==1:z-=10*max(0,(abs(x)-43)/64)
            else:
                x*=.90 if k!=3 else .97
                if name=='Nape':x*=.89
            z=833+.93*(z-833) if name!='Nape' else z
            pts[i]=(x,y,z)
    b.scale(FIT[k][-1],FIT[k][-2])
    for pts,*_ in form._parts.values():
        for i,p in enumerate(pts):pts[i]=tuple(xyz(p))
    if k in (1,3):
        for s,side in SIDES:
            section(side+' moustache')
            pipe([(0,-64,807),(s*10,-66,807),(s*19,-63,805),(s*30,-55,807),
                  (s*32,-51,810)],[3.1,4,3.8,2,.4],LOCKS[k] if k==1 else '662818',7)
    if k==0:
        for s,side in SIDES:
            section(side+' plug')
            orb((s*43,-13,813),(8,7,9),b.iron,8,4)
            orb((s*43,-18,813),6,INK,7,4)


def sleeves(k,dye):
    stance,shoulder,elbow,wrist=FIT[k][:4]
    # Generate the same hand construction as the town group on this
    # character's wrist line, discarding the old sleeves before export.
    town.arms(3,dye,GOLD)
    for s,side in SIDES:
        pts,_,col,_=form._parts[side+' hand']
        for i,c in enumerate(col):col[i]=SKIN[k]
        for i,p in enumerate(pts):
            x,y,z=V(p)/b.unit
            pts[i]=tuple(xyz((s*wrist+(x-s*159)*.88,y,454+.91*(z-454))))
        del form._parts[side+' sleeve']
        section(side+' sleeve')
        rows=[(448,13,15,wrist,-37),(458,14,16,wrist,-35),(474,14,17,wrist-2,-30),
              (501,17,19,wrist-8,-22),(535,21,24,elbow+9,-15),(559,20,24,elbow+5,-9),
              (578,19,21,elbow+2,-4),(590,19,21,elbow,-2),(604,21,23,elbow-3,-1),
              (631,25,27,shoulder+14,0),(661,27,32,shoulder+10,1),(690,29,33,shoulder,0),
              (705,24,27,shoulder-5,0),(716,12,16,shoulder-15,0)]
        def profile(i,a,x,y,z):
            q=1
            if k==1:q=1.12+.32*(i<3)
            if k==2:q=1 if i<=5 else 1.53+.85*exp(-((i-7)/2.3)**2)
            if k==3:q=1.17+.28*exp(-((i-8)/2.1)**2)
            if k==0 and 8<i<12:q=1.15
            cx=s*rows[i][3]
            cy=rows[i][4]
            return (cx+(x-cx)*q,cy+(y-cy)*q,z+2*sin(5*a+i)*(i not in (0,1,2,13)))
        def color(i,j):
            if k==0:return SKIN[0]
            if k==2 and i<5:return SKIN[2]
            if k==3 and i<=1:return CREAM
            return GOLD if i==(5 if k==2 else 0) else dye
        shape([(z,r,d,s*x,y) for z,r,d,x,y in rows],color,16,warp=profile)


TORSO=[(490,64,43),(517,63,45),(545,60,44),(586,63,48),(616,72,54),
       (651,84,59),(674,88,61),(696,89,54),(714,76,45),(734,42,35),(747,32,32)]


def body(k):
    section('Jacket body')
    shape(TORSO,SKIN[k],32,warp=lambda i,a,x,y,z:(x,y-6*max(0,cos(a))*sin(2*a)**2*(5<=i<=6),z))
    if k!=3:
        section('Necklace')
        for s in (-1,1):
            p=[on(TORSO,s*x,z,9) for x,z in [(0,647),(14,657),(29,678),(37,703),(35,724)]]
            if k==1:p=[on(TORSO,s*x,z,10) for x,z in [(0,618),(8,642),(25,680),(32,710),(35,724)]]
            pipe(p,3,b.brass,6)
        orb(p[0],(10,9,13),JADE,9,5)


def press(name,target,amount=1.8):
    """Press applied embroidery against the front or back of a curved surface."""
    from mathutils.bvhtree import BVHTree
    vs,fs,_,_=form._parts[target]
    tree=BVHTree.FromPolygons([V(v)/b.unit for v in vs],fs)
    pts=form._parts[name][0]
    for i,point in enumerate(pts):
        x,y,z=V(point)/b.unit
        q=copysign(1,y)
        hit=tree.ray_cast(V((x,q*220,z)),V((0,-q,0)))[0]
        if hit is None:
            v,_,_,_=tree.find_nearest(V((x,y,z)))
            if v is None:continue
            hit=v
        hit.y+=q*(amount+.7*atan(.06*q*(y-hit.y)))
        pts[i]=tuple(xyz(hit))


def shoes(k,s,side):
    x=FIT[k][0]*s
    section(side+' shoe')
    colors=['594033','873629','aa3e2d','791923']
    dims=[(0,32,67,-29),(4,33,68,-29),(8,33,68,-28),(16,32,65,-27),
          (23,31,61,-23),(30,28,47,-15),(42,23,36,-7),(58,20,24,-1),(69,19,21,0)]
    if k==1:dims.extend([(93,23,26,0),(117,26,31,0)])
    if k==2:dims=dims[:7]+[(46,23,28,-1)]
    def shade(i,j):
        if i==0:return WALNUT
        if i==1:return FLAX if k else '926d49'
        return colors[k]
    shape([(z,r,d,x,y) for z,r,d,y in dims],shade,18,.84)
    if k in (0,1,3):
        section(side+' shoe straps')
        for z,y in ((27,-56),(42,-24)) if not k else [(32,-47)]:
            band([(x-28,y,12),(x-22,y,z+1),(x,y,z+7),(x+22,y,z+1),(x+28,y,12)],
                 14,5,INK if k==0 else WINE,out=(0,0,1))
        if not k:buckle((x,-62,32),19,11,2,dye=b.iron)
    if k==3:
        section(side+' shoe bow')
        for q in (-1,1):
            pipe([(x,-50,37),(x+21*q,-49,55),(x+28*q,-51,51),(x,-56,37)],4,WINE,6)
            band([(x,-51,37),(x+25*q,-67,27)],13,3,WINE,out=(0,0,1))
        orb((x,-54,37),7,WINE,7,4)


def yoke(c,height):
    section('Trouser yoke')
    shape([(405,21,26),(416,35,39),(449,64,49),(488,69,55),(height,63,49)],c,22)
