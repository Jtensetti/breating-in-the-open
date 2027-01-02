"""V313 · The Wrestler Before Roll Call. Grips, gathers and a two-point apron."""
from math import sin,cos,tau,pi,asin
from horn_men import (b,form,SIDES,SKIN,INK,LINEN,HAIR,shape,skin,pipe,orb,
                      band,section,portrait,limbs,hand,body,leg,patch,leaf,bloom)

WINE='911d1d'
FLAX='dca65a'
SAGE='736537'


def flower_stem(origin,h,rear=False,fit=None):
    vs=form._parts[form._current][0]
    start=len(vs)
    x,y,z=origin
    m=1 if rear else -1
    pipe([(x,y,z),(x+3,y,z+h*.5),(x,y,z+h)],1.9,FLAX,4)
    for i in range(6):
        v=z+i*h*.11
        leaf((x,y,v),(x+18*(-1)**i,y+m*2,v+h*.23),4.8,SAGE if i<4 else LINEN,(0,m,0))
    bloom((x,y+m*2,z+h),13,LINEN,rear,6)
    if fit:
        for i in range(start,len(vs)):
            u,d,v=vs[i]
            vs[i]=(u,d+(fit(u/b.unit,v/b.unit)-y)*b.unit,v)


def skirt():
    section('Gathered seat')
    # One uninterrupted gathered sheet across the back and around both hips.
    def fold(i,j):
        t=i/8
        u=j/52
        ang=.67*(1-t)+.37+(tau-2*(.67*(1-t)+.37))*u
        pinch=(7+10*sin(t*pi))*sin(13*tau*u+2.6*t)
        r=(121+31*sin(t*pi)-26*t)+pinch*.58
        d=93+19*sin(pi*t)-11*t+pinch*.69
        z=326+195*t+16*sin(8*pi*u)*(1-t)+8*cos(4*t+17*pi*u)
        return r*sin(ang),-d*cos(ang),z
    rows=[[fold(i,j) for j in range(53)] for i in range(9)]
    patch(rows,lambda i,j:WINE if j in (1,50) else FLAX if j in (2,49) else 'e9c99b')
    section('Forked apron')
    def edge(u):return 296+89*abs(abs(u)-.49)**.8+20*abs(u)
    def point(u,v):
        x=u*(77-12*v)
        z=edge(u)+(537-edge(u))*v
        return x,-122+31*v+20*u*u-5*sin(pi*v),z
    grid=[[point(j/8,v/7) for j in range(-8,9)] for v in range(8)]
    b.panel(grid,LINEN,3)
    for line in (grid[0],[r[0] for r in grid],[r[-1] for r in grid]):
        pipe(line,3.8,WINE,5)
    for s,side in SIDES:
        flower_stem((s*45,-121,350),101,False,lambda x,z:-124+20*(x/74)**2+27*(z-348)/190)
        bloom((s*26,-113,402),18,'a82b1d',False,8)


def barefoot(s,side):
    section(side+' foot')
    shape([(0,34,61,s*91,-24),(7,37,66,s*91,-23),(16,37,63,s*90,-23),
           (23,33,59,s*89,-18),(35,30,44,s*85,-6),(47,26,32,s*84,-1),
           (61,24,29,s*84,-1),(76,24,29,s*84,-1)],SKIN[2],18,
          warp=lambda i,a,x,y,z:(x+15*s*max(0,cos(a)),y,z))
    for j in range(5):
        x=s*(76+j*14)
        y=-87+5*j
        orb((x,y,10),(10-j*.86,19-j*1.9,10),SKIN[2],7,4)
        orb((x,y-9,17),(5-j*.4,5,2),'d19370',6,3)
    section(side+' bindings')
    for j in range(7):
        z=67+15*j
        w=28+j*1.85+max(0,j-4)*2.8
        shape([(z,w,w+4,s*84,1),(z+18,w+3,w+7,s*84,1)],LINEN if j%2 else 'd7b78d',16,
              warp=lambda i,a,x,y,z:(x,y,z+(-1)**j*9*sin(a)),cap=False)


def build():
    portrait(2)
    section('Close curls')
    for i in range(20):
        a=tau*i/20
        orb((35*sin(a),-39*cos(a),875+5*cos(3*a)),(13,15,19),'30201b' if i%2 else HAIR[2],6,3)
    shape([(852,38,43,0,6),(872,48,54,0,1),(885,43,50,0,1),(898,34,38,0,0),(906,17,19,0,0)],HAIR[2],20,
          warp=lambda i,a,x,y,z:(x,y,z-(42 if i==0 else 0)*max(0,-cos(a))))
    for j in range(9):
        a=pi+(j-4)*.26
        orb((35*sin(a),-41*cos(a)+6,830+8*sin(j)),(10,11,21),HAIR[2],6,3)
    rows=[(492,92,77,0,0),(544,88,77,0,0),(578,90,81,0,-3),
          (611,94,83,0,-4),(647,98,80,0,-4),(675,109,78,0,-4),
          (706,119,76,0,-2),(737,109,66,0,0),(756,74,55,0,4),(777,40,40,0,6)]
    profile=body(2,rows)
    section('Cropped embroidered jacket')
    def at(t,u):
        a=.49+(tau-.98)*u
        z=618+147*t+13*max(0,cos(a))**4
        return profile(a,z,13)
    jacket=[[at(i/8,j/36) for j in range(37)] for i in range(9)]
    patch(jacket,WINE)
    for line in (jacket[0],jacket[-1],[r[0] for r in jacket],[r[-1] for r in jacket]):
        pipe(line,3.4,'efbe92',5)
    def tailoring(x,z):
        a=asin(min(1,max(-1,x/(b.sample(rows,z)[0]+13))))
        return profile(a,z,15)[1]
    def reverse(x,z):
        return b.on([(v,r+14,d+14,0,y) for v,r,d,_,y in rows],x,z,0,True)[1]
    flower_stem((0,92,646),76,True,reverse)
    skirt()
    section('Geometric sash')
    shape([(507,103,92),(513,104,94),(529,102,92),(535,100,91),
           (579,97,88),(586,98,90),(593,98,89)],
           lambda i,j:INK if i in (1,3,5) else FLAX,32,cap=False)
    for j in range(24):
        a=tau*j/24
        def at(u,z):
            return 103*sin(u),-94*cos(u),z
        leaf(at(a,539),at(a,576),13,LINEN,(sin(a),-cos(a),0))
        leaf(at(a,547),at(a,568),7,WINE,(sin(a),-cos(a),0))
    for s,side in SIDES:
        limbs(2,s,side)
        hand(2,s,side)
        section(side+' grip')
        # Opening plane inclined forwards. Its upper bridge enters the sash.
        pipe([(s*(59+16*sin(a)),-112+23*cos(a),500+31*cos(a))
              for a in [tau*j/18 for j in range(18)]],7.6,'e0b784',8,True)
        section(side+' jacket sleeve')
        shape([(661,46,57,s*141,1),(673,49,59,s*139,1),
               (708,54,63,s*126,0),(732,49,60,s*111,0),(747,39,47,s*103,1)],
              lambda i,j:WINE if i else 'd88a55',18,
              warp=lambda i,a,x,y,z:(x,y,z+15*s*sin(a)))
        flower_stem((s*78,-83,642),88,False,tailoring)
        bloom((s*134,-64,691),15,LINEN)
        flower_stem((s*69,74,640),74,True,reverse)
        leg(s,side,[(54,22,22,84,1),(96,26,30,84,1),(151,33,37,84,2),
                    (174,40,43,84,2),(188,43,46,82,3),(214,39,44,80,0),(226,45,46,80,-2),
                    (241,44,47,78,-6),(263,48,53,75,-7),(283,46,52,73,-7),
                    (312,53,58,68,-3),(378,55,69,62,1),(457,53,69,53,3),(517,47,63,45,3)],
            lambda i,j:SKIN[2] if i<5 else '302427',.64)
        barefoot(s,side)
