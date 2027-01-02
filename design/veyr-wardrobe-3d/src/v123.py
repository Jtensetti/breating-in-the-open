"""V123. The Pipe Sealer."""
from knyt_trade import *

SUIT=[(336,74,63),(379,105,85),(418,112,92),(462,99,81),(487,86,75),
      (510,88,80),(550,96,98),(572,105,103),(609,112,94),(634,89,76),(649,66,55)]


def goggles():
    section('Visor strap')
    shape([(770,99,101),(795,96,97)],BROWN,24,.9,lambda i,a,x,y,z:(x,y,z+31*cos(a)),cap=False)
    b.buckle((0,105,754),42,29,4,pi,b.iron)
    for s,side in SIDES:
        section('Goggles')
        pos=(s*47,-52,843)
        tilt=(-.62,0,s*.46)
        rot=Euler(tilt).to_matrix()
        def ring(r,d):return [V(pos)+rot@V((r*sin(i*pi/9),d,r*cos(i*pi/9))) for i in range(18)]
        skin([ring(40,17),ring(42,9),ring(43,-8),ring(42,-15),ring(33,-15)],
             lambda i,j:BROWN if i==0 else CURRY,cap=False)
        orb(V(pos)+rot@V((0,-10,0)),(36,8,36),mat('Smoky lens','514b52',.42,.19),14,6,tilt)
        orb(V(pos)+rot@V((-8,-18,9)),(10,2,7),'b8b2ad',7,4,tilt)
        b.buckle((s*95,-12,790),28,32,4,s*1.35,b.iron)
    pipe([(-13,-77,846),(0,-81,854),(13,-77,846)],8,CURRY,8)


def air():
    section('Air tank')
    shape([(481,20,19,0,124),(490,36,32,0,124),(503,45,41,0,124),(563,46,43,0,124),
           (590,44,40,0,124),(612,36,30,0,124),(619,22,18,0,124),(631,15,12,0,124),
           (644,22,18,0,124),(659,21,16,0,124)],lambda i,j:b.iron if i in (0,1,6,7,8) else 'cbb590',18)
    shape([(545,47,44,0,124),(559,47,44,0,124)],UMBER,16,cap=False)
    for z in (507,595):
        pipe([(0,71,z),(0,128,z)],28,b.iron,8)
    section('Pressure dial')
    for y,c,r in [(166,b.iron,26),(171,CREAM,22)]:
        orb((0,y,555),(r,5,r*.88),c,14,5)
    pipe([(-11,177,561),(0,177,550)],2.5,BROWN,6)
    section('Breathing tube')
    def axis(t):
        return V((122*sin(t),-111*cos(t),619-18*cos(t)-10*cos(2*t)))
    pipe([axis(i*tau/44) for i in range(44)],27,'d1d1ee',10,True)
    section('Tube ribs')
    for i in range(24):
        t=tau*i/24
        out=V((sin(t),-cos(t),0))
        up=out.cross((axis(t+.02)-axis(t-.02)).normalized())
        pipe([axis(t)+27*(out*cos(j*pi/5)+up*sin(j*pi/5)) for j in range(10)],
             5.2 if i%4==0 else 1.8,b.brass if i%4==0 else 'dfd3c6',4,True)
    section('Tank harness')
    for s,side in SIDES:
        band([(s*55,54,484),(s*67,75,546),(s*94,72,613),(s*88,-37,635),
              (s*77,-76,587),(s*85,-52,557)],20,9,BROWN)
        b.buckle((s*67,83,564),24,23,4,-s*2.7)
    band([(0,-140,565),(0,-147,609),(0,-128,623)],31,10,BROWN)
    b.buckle((0,-152,592),28,20,4)


def build():
    start(1)
    goggles()
    air()
    tail(1)
    section('Jacket body')
    shape(SUIT,PLUM,24)
    section('Suit seams')
    shape([(600,63,59),(629,72,69),(645,74,70),(651,74,72),(659,80,74)],lambda i,j:PRUNE if i==2 else PLUM,18)
    pipe([on(SUIT,x,z,4) for x,z in [(-37,425),(-23,471),(-8,498),(19,530),(49,560),(69,589)]],
         4.3,HONEY,6)
    band([on(SUIT,x,451-10*x/80,5) for x in range(-95,-21,10)],23,7,BROWN)
    orb(on(SUIT,-37,457,10),11,b.brass,8,4)
    for s,side in SIDES:
        section(side+' sleeve')
        shape([(392,15,17,165*s,-19),(418,21,23,161*s,-18),(448,25,29,153*s,-9),
               (479,28,33,145*s,-4),(500,31,34,136*s),(526,29,36,129*s),
               (560,34,43,116*s),(586,36,41,108*s),(621,31,31,92*s)],
              lambda i,j:'355281' if not i else PRUNE if i in (1,2,3) else PLUM,14)
        section(side+' guard')
        shape([(421,26,32,161*s,-18),(430,27,34,159*s,-15),(476,34,41,146*s,-4),
               (491,36,40,141*s,-3)],lambda i,j:b.iron if i!=1 else PEWTER if s>0 else '926438',14)
        band([(s*156,-50,442),(s*144,-45,476)],11,5,BROWN)
        hand(1,s,side)
        legs(1,s,side)
    section('Tool pouch')
    shape([(276,32,20,-90,-62),(283,34,24,-90,-65),(382,35,25,-91,-67),
           (396,31,18,-91,-66)],lambda i,j:BROWN if i==0 else 'b6792f',12,.57)
    band([(-91,-66,396),(-91,-89,395),(-91,-97,359)],64,7,CURRY)
    orb((-91,-104,367),7,b.brass,7,4)
    pinwheel((-84,-68,270),11,b.brass,3)
    section('Thigh plate')
    shape([(273,19,46,102,5),(358,19,60,106,5),(383,18,60,102,5)],
          lambda i,j:PEWTER if i==1 else UMBER,12,.84)
