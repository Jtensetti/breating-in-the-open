"""Second group of adult guardians from the Cinderweald, +X to the wearer's left."""
from math import cos,sin,pi,tau,sqrt
from mathutils import Vector as V
import form
import horn_garden
import horn_snow
from horn_snow import b,SIDES,orb,pipe,band,shape,skin,section,on,xyz,sheet,petal,bloom,cord,leaf,vine
from bear_tailoring import patch,plate

# Scale, ankles, shoulders, elbows, wrists, action.
CUT={
    'V122':(1.806/900,66,92,128,169,'step'),
    'V222':(1.775/900,64,87,122,157,'watch'),
    'V322':(1.786/900,77,85,118,164,'spring'),
    'V422':(1.821/900,54,86,127,162,'dusk')
}
SKIN=('885035','955339','794126','9b5430')
HAIR=('2d201d','332120','35231c','882415')
LOCK=('5e4536','77513b','614031','bd481d')
INK='251c1c'
AMBER='db8320'
BRANCH='8c6038'
LOAM='533424'
LINEN='d4b28e'
CREAM='ffe1b9'
GOLD='e2ad61'
GILT='b77737'
PINE='263f2e'
MOSS='646624'
FERN='808125'
RUST='9d2918'
RED='c54317'
BLUE='28273a'


def portrait(k):
    code='V'+str(k+1)+'22'
    scale=CUT[code][0]
    # Fit the Cinderweald face with its white cheek veins and branched crown.
    # Work in the same portrait units, then make the individual hairstyles.
    old=horn_garden.SKIN,horn_garden.HAIR,horn_garden.LOCK
    horn_garden.SKIN=[SKIN[k]]*4
    horn_garden.HAIR=[HAIR[k]]*4
    horn_garden.LOCK=[LOCK[k]]*4
    try:
        horn_garden.portrait(3)
    finally:
        horn_garden.SKIN,horn_garden.HAIR,horn_garden.LOCK=old
    for name in list(form._parts):
        if name=='Gathered locks' or name.endswith((' earring',' ear plait')):
            del form._parts[name]
            continue
        if k==2 and name in ('Right inner leaves','Right outer leaves'):
            del form._parts[name]
            continue
        vs=form._parts[name][0]
        for j,p in enumerate(vs):
            x,y,z=V(p)/b.unit
            if name.endswith((' antler',' forks',' leaves')) and z>=846:
                # The watch and queen have taller, narrower sprays.
                x*=1+(.09 if not k else -.07)*min(1,(z-846)/31)
                z+=(z-846)*(.09 if k in (1,3) else 0)
            vs[j]=(x*scale,y*scale,z*scale)
    b.scale(scale*900,900)
    # The left cheek was grouped with a removed ear ornament in the parent portrait.
    vs,fs,ms,ss=form._parts['Mycelium markings']
    if max(p[0] for p in vs)<0:
        n=len(vs)
        vs.extend([(-x,y,z) for x,y,z in vs])
        fs.extend([tuple(i+n for i in reversed(f)) for f in fs])
        ms.extend(ms)
        ss.extend(ss)
    section('Nape locks')
    orb((0,42,824),(49,31,43),HAIR[k],13,8)
    if k==2:
        for i in range(13):
            a=1+i*.36
            pipe([(39*sin(a),-36*cos(a),866),(48*sin(a),-48*cos(a),837),
                  (54*sin(a),-56*cos(a),811),(62*sin(a),-60*cos(a),794),
                  (54*sin(a),-49*cos(a),768+7*sin(6*a))],
                 [11,14,14,11,5],HAIR[k] if i%4 else LOCK[k],6)
    if k in (0,3):
        section('Copper curls' if k==3 else 'Braided mantle')
        # The free locks emerge behind the horn roots. Their tips follow separate bones.
        for i in range(-7,8):
            x=i*7
            pts=[]
            for j in range(13):
                t=j/12
                a=4*t*tau+.82*i
                wave=11 if k==3 else 5
                pts.append((x*(.79+.68*sin(t*pi*.82))+wave*sin(a),
                     39+55*sin(t*1.72)+18*sin(t*pi)+wave*cos(a)-abs(i)*2.1,
                     855-(290-12*abs(i)+9*sin(i*3))*t))
            pipe(pts,[10,13,16,15,14,14,13,11,10,9,8,7,1],LOCK[k] if i%4==2 else HAIR[k],6)
            if i%2==0:
                x,y,z=pts[7+abs(i)%4]
                leaf((x,y+8,z),(x+(-1 if i<0 else 1)*23,y+17,z-19),9,
                     AMBER if k==3 else '98912c',(0,1,0))
    if k==1:
        section('Three plaits')
        for s in (-1,0,1):
            for j in range(3):
                pts=[]
                for i in range(16):
                    t=i/15
                    a=tau*(j/3+3.1*t)
                    r=(13 if s==0 else 9)*(1-.51*t)
                    pts.append((s*(27+16*sin(pi*t))+r*sin(a),
                                56+40*sin(1.9*t)+r*cos(a),831-(289-48*abs(s))*t))
                pipe(pts,[(11 if s==0 else 9)*(1-.43*i/15) for i in range(16)],
                     LOCK[k] if j==0 else HAIR[k],6)
    return CUT[code][1:5]


def jacket(dye):
    return horn_snow.body(0,dye)


def sleeve(k,s,side,c,wide=None):
    old=horn_snow.CUT['V120'],horn_snow.SKIN
    horn_snow.CUT['V120']=CUT['V'+str(k+1)+'22']
    horn_snow.SKIN=[SKIN[k]]*4
    try:
        return horn_snow.arms(0,s,side,c,wide or [1]*16)
    finally:
        horn_snow.CUT['V120'],horn_snow.SKIN=old


def filaments(rows,s,low,high):
    # Fine branching marks on exposed arm and shin skin.
    def p(i,v):
        z=low+(high-low)*i/4
        w,_,x,_=b.sample(rows,z)
        return on(rows,x+s*w*v,z,1.3)
    pipe([p(i,v) for i,v in enumerate((-.29,.16,.38,.07,.29))],
         [.15,.88,1.04,.7,.21],'e4b695',4)
    pipe([p(2,.38),p(2.5,.57),p(3.21,.66)],[.9,.68,.19],'e4b695',4)


def legs(k,s,side):
    section(side+' leg')
    d=CUT['V'+str(k+1)+'22'][1]
    rows=[(43,17,18,d,0),(68,17,20,d,0),(95,19,21,d,2),(135,25,30,d-1,4),
          (181,31,35,d-3,6),(211,31,36,d-4,5),(241,27,30,d-6,1),(260,26,30,d-7,-3),
          (276,27,32,d-7,-6),(291,30,35,d-8,-4),(323,34,41,d-11,0),
          (351,38,47,d-13,1),(355,39,48,d-14,1),(401,43,54,d-17,1),
          (437,45,58,43,2),(465,43,61,42,3),(492,38,53,39,2),(511,31,45,36,0)]
    def cut(i,a,x,y,z):
        if k==0 and 3<=i<=13 or k==1 and 7<=i<=13:
            dx=(11 if k==0 else 7)+4*sin(6*a+.56*i)+3*cos(3*a-i)
            x+=dx*sin(a)
            y-=dx*cos(a)
            z+=min(7,abs(z-353)*.14)*sin(2*a+.86*i)
        return x,y,z
    def colour(i,j):
        if k==0:return '3e322a' if i%6 else '503e2e'
        if k==1:return RUST
        if k==2 and i>=11:return LINEN if i==11 else RUST
        return SKIN[k]
    rows=[(z,w,h,s*x,y) for z,w,h,x,y in rows]
    shape(rows,colour,16,warp=cut)
    sole=[(0,27,62,d,-24),(8,29,65,d,-24),(12,30,66,d,-24),(16,30,65,d,-23),
          (25,29,61,d,-21),(32,28,52,d,-14),(40,25,39,d,-8),(51,24,29,d,-2),
          (61,23,26,d,0)]
    if k==0:sole+=[(90,25,30,d,2),(105,30,36,d,3),(119,30,36,d,3)]
    if k==1:sole+=[(100,27,32,d,3),(146,31,38,d-1,4),(184,36,41,d-3,6),
                   (216,37,44,d-4,5),(225,38,44,d-4,5),(233,39,45,d-4,4)]
    if k==3:
        sole=[(0,24,32,d,-57),(9,27,33,d,-57),(32,28,35,d,-56),
              (38,28,65,d,-24),(44,28,63,d,-24),(53,26,54,d,-16),
              (61,22,40,d,-8),(74,21,28,d,0)]
    shoe=[(z,w,h,s*x,y) for z,w,h,x,y in sole]
    def dye(i,j):
        if k>=2:
            if k==2:return GILT if i<2 else SKIN[k]
            return GOLD if i in (0,2,3) else PINE if i==1 else SKIN[k]
        return INK if i==0 else LINEN if i in (1,len(shoe)-2) else CREAM if k==0 else LOAM
    section(side+' shoe')
    shape(shoe,dye,14,.79,warp=lambda i,a,x,y,z:(x-s*min(0,y+8)*.09,y,z))
    section(side+' footwear')
    if k==0:
        band([(s*(d-25),-33,37),(s*(d-4),-48,46),(s*(d+27),-25,33)],11,4,LINEN)
        b.buckle((s*(d+14),-24,85),18,14,2,s*.47)
    if k==1:
        for i in range(7):
            z=66+i*20
            for sign in (-1,1):
                pipe([on(shoe,s*(d-10),z-7*sign,3),on(shoe,s*d,z,3),
                      on(shoe,s*(d+10),z+7*sign,3)],1.9,LINEN,4)
        b.buckle((s*(d+22),-27,210),16,12,2,s*.45)
    if k>=2:
        high=36 if k==3 else 0
        trim=PINE if k==3 else GILT
        if k==3:
            shape([(0,8,8,s*d,23),(8,9,9,s*d,23),(28,11,13,s*d,18),
                   (45,14,16,s*d,16)],PINE,9)
        for u in (-1,1):
            pipe([(s*d-u*23,-28,28+high*.69),(s*d,-33,44+high*.61),
                  (s*d+u*18,-19,72+high*.37),(s*d+u*21,8,86+high*.33)],5.4,trim,5)
        for a in (0,pi):
            pts=[(s*d+21*sin(a+i*tau/15),-24*cos(a+i*tau/15),77+high*.3+2*sin(6*a+i*1.3))
                 for i in range(15)]
            pipe(pts,3.8,trim,5,True)
        band([(s*(d-19),-63,25+.68*high),(s*(d+5),-71,36+.54*high),
              (s*(d+32),-62,24+.71*high)],14,4,trim,(0,0,1))
    return rows
