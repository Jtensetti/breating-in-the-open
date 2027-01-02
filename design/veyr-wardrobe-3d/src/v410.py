"""V410. Chief Customs Clerk of the Canal, Merefolk in Merrowen."""
from knyt_men import *

BROCADE='8d1719'
SILK='ffdcac'
VELVET='2e2023'
ROWS=[(281,136,135,0,-13),(341,128,134,0,-18),(380,119,132,0,-19),
      (419,120,141,0,-20),(462,129,148,0,-21),(499,130,135,0,-15),
      (541,127,118,0,-9),(590,124,102,0,-3),(624,103,87,0,1),(639,82,75,0,1)]


def plume(t):
    return V((43+146*sin(2.07*t),2-45*cos(3*t),895+56*sin(1.48*pi*t)-132*t*t))


def cap():
    section('Gathered velvet')
    def fold(i,a,x,y,z):
        f=1+.054*cos(a*14+i*.7)
        return x*f-7,y*f+10,z+.17*x+max(0,cos(a))*max(810-z,0)*.88
    hat=[(755,91,92),(771,118,119),(800,139,136),(829,144,135),
         (858,130,129),(885,104,101),(898,58,50),(902,15,12)]
    shape(hat,VELVET,36,warp=fold)
    for i in range(14):
        def seam(j):
            z,w,d=hat[j]
            a=tau*(i-.5)/14-.05*j
            return fold(j,a,(w+8)*sin(a),-(d+8)*cos(a),z)
        pipe([seam(j) for j in (0,1,2,4,5,7)],2.3,'bb8142',4)
    section('Ruby pin')
    orb((66,-112,856),(20,13,23),b.brass,10,5)
    orb((66,-122,856),(13,9,16),'b61934',10,5)
    section('Ostrich plume')
    pipe([plume(i/16) for i in range(17)],5,BONE,6)
    for i in range(11):
        t=i/12
        for sign in (-1,1):
            def barb(q):
                v=plume(t+q*.17)
                d=(plume(t+.01)-plume(t)).normalized()
                return v+V((-d.z,-.12,d.x))*(sign*31*q*(1-t*t))+V((0,-2*i%5,-21*q*q))
            pipe([barb(q) for q in (0,.4,.8,1)],[8,11,8,.35],BONE if i%3 else 'ffeeda',5)
    section('Reading glasses')
    pipe([(-36,-133,752),(-17,-149,750),(0,-151,754),(17,-149,750),(36,-133,752)],2,b.brass,5)
    for s,side in SIDES:
        pipe([(s*(57+25*cos(a)),-137+13*cos(a),755+17*sin(a)) for a in [tau*i/16 for i in range(16)]],
             2.2,b.brass,5,True)
        pipe([(s*82,-124,755),(s*100,-73,752),(s*97,-23,748)],2,b.brass,5)


def silk():
    section('Waist wraps')
    for j in range(4):
        def row(i,a):
            r=132+9*sin(i*pi/4)+j
            y=-15-(143+10*sin(i*pi/4)+j)*cos(a)
            return r*sin(a),y,359+20*j+i*8+23*sin(a+.45*j)-14*cos(a)
        skin([[row(i,tau*k/22) for k in range(22)] for i in range(5)],
             lambda i,j:SILK if i in (1,2) else PALE,cap=False)
    section('Sash knot')
    orb((-103,86,422),(51,45,43),SILK,11,6)
    section('Trailing silk')
    # The right-hand knot faces front on one drawing and back on the
    # other. Let a short return emerge in front of the long rear end.
    def fall(t,u,extra=0):
        return (-101-51*t+91*(u-.5),116+29*t+13*sin(5*pi*u+1.6*t)+extra,438-(288+90*u)*t)
    sheet(fall,9,13,lambda i,j:PALE if j in (0,12) or i==8 else SILK)
    for i in range(2):
        cord(lambda u:fall(.84+.06*i,u,2),13,2,FLAX)
    for i in range(4):
        u=(i+.5)/4
        sprig(fall(.69,u,4),13,FLAX,True)
    section('Sash fringe')
    for i in range(11):
        x,y,z=fall(1,i/10)
        pipe([(x,y,z+1),(x-2,y+2,z-16),(x+3,y,z-33)],[3.5,2,5],FLAX,5)
        orb((x-2,y+2,z-16),4,b.brass,5,3)
    section('Sash return')
    def short(t,u):
        return -103-18*t+63*(u-.5),-118-34*t+9*sin(4*pi*u+t),412-(100+73*u)*t
    sheet(short,6,12,lambda i,j:SILK if i<5 else FLAX)
    cord(lambda u:short(.85,u),14,2,PALE)


def build():
    start()
    head(4)
    cap()
    breeches(4)
    tail(4)
    jacket(ROWS,BROCADE,FLAX,131,75)
    silk()
    section('Raised collar')
    shape([(593,86,85),(618,84,86),(654,93,91),(665,95,96)],
          lambda i,j:BROCADE if i<2 else FLAX,22,
          warp=lambda i,a,x,y,z:(x,y,z-31*max(0,cos(a))**15))
    section('Gilt buttons')
    for j in range(14):
        z=367+19*j
        x,y,z=on(ROWS,0,z,6)
        orb((x,min(y,-172) if z<443 else y,z),(11,10,10),b.brass,8,4)
    for s,side in SIDES:
        section('Damask')
        for back in (False,True):
            for x,z,r in [(64,581,27),(43,525,20),(76,481,28),(73,349,21)]:
                p=on(ROWS,s*x,z,5,back)
                sprig(p,r,FLAX if z in (581,481) else 'e38b4e',back)
                petal(p,s*30,23,5,'bea04c',back)
        section(side+' sleeve')
        shape([(398,28,32,s*184,-6),(415,27,34,s*180,-4),(443,32,36,s*173,1),
               (470,36,37,s*170,5),(495,36,37,s*165,6),(523,35,34,s*158,3),
               (576,43,47,s*134,0),(604,38,43,s*122,0),(616,22,32,s*107,0)],
              lambda i,j:WINE if j%4 else BROCADE,16,warp=wave)
        section(side+' sleeve damask')
        for x,y,z,r in [(144,-46,566,24),(169,-34,477,19),(149,42,548,21)]:
            sprig((s*x,y,z),r,FLAX,y>0)
        section(side+' ruffle')
        shape([(369,37,44,s*186,-10),(379,38,40,s*186,-9),
               (400,26,32,s*184,-6),(409,32,38,s*183,-5)],
              lambda i,j:FLAX if i==2 else BONE,16,warp=wave)
        hand(s,side,188,-10,378)
        press(side+' sleeve damask',side+' sleeve')
    press('Damask','Jacket body')
