"""V223. The Bride of the Little House."""
from knyt_trade import *

RUBY='892728'
WINE='691f20'
RUSSET='a54c23'
FIRE='c56831'
SLATE='3d4458'


def headdress():
    section('Circlet')
    shape([(723,98,103),(734,97,102),(744,95,101),(758,92,99),(763,90,98)],
          lambda i,j:[b.brass,RUBY,TEAL,b.brass][i],28,
          warp=lambda i,a,x,y,z:(x,y,z+37*cos(a)),cap=False)
    pinwheel((0,-101,777),19,b.brass,5)
    orb((0,-106,778),15,TEAL,10,5)
    pinwheel((0,103,712),23,b.brass,5)
    orb((0,107,712),17,TEAL,10,5)
    for s,side in SIDES:
        section(side+' fan')
        def fold(u,v):
            angle=-1.24+2.9*v
            r=u*(112+54*v+13*sin(2*pi*v))+9
            return (s*(74+r*cos(angle)),55+45*u+14*cos(v*tau*12)*u,
                    728+r*sin(angle)+9*u*sin(v*pi*3))
        sheet(fold,4,36,lambda i,j:RUSSET if j%3 else FIRE)
        cord(lambda v:fold(1,v),36,2.1,GOLD)
        for j in (2,6,9,10):
            pipe([fold(.13,j/12),fold(.6,j/12),fold(1,j/12)],2.3,HONEY,4)
        section(side+' fan spray')
        for q in (1,-1):
            first=len(form._parts.get(side+' fan spray',([],))[0])
            band([(s*104,56+q*12,735),(s*135,79+q*16,753),
                  (s*147,84+q*19,783),(s*146,90+q*19,806)],4,4,HONEY)
            for i in range(5):
                petal((s*(120+6*i),70+3*i+q*19,743+10*i),
                      s*23*(-1)**i,14,5,TEAL if i%2 else IVORY,q==1)
            from mathutils.bvhtree import BVHTree
            points,faces,_,_=form._parts[side+' fan']
            surface=BVHTree.FromPolygons([V(p)/U for p in points],faces)
            pts=form._parts[side+' fan spray'][0]
            for i in range(first,len(pts)):
                x,y,z=V(pts[i])/U
                hit=surface.ray_cast(V((x,220,z)),V((0,-1,0)))[0]
                if hit is not None:pts[i]=tuple(U*V((x,hit.y+q*3,z)))
        section('Circlet')
        orb((s*93,-44,732),(16,28,34),b.brass,10,5)
        orb((s*101,-62,733),14,RUBY,9,4)
        section(side+' beads')
        for j in (-1,0,1):
            for i in range(8):
                x=s*(100+j*10+4*sin(i*.36))
                y=-53+j*8-i*4
                z=710-15*i+10*abs(j)
                orb((x,y,z),(6,6,8),b.brass if i in (0,7) else TEAL if i%4<2 else RUBY,6,3)


def coat():
    section('Jacket body')
    shape([(312,94,83),(399,75,75),(432,66,63),(466,68,71),
           (501,84,86),(532,94,92),(571,95,84),(598,76,71)],RUBY,20)
    section('Trouser yoke')
    shape([(268,55,50),(302,78,65),(365,77,66)],'6e412a',16)
    section('Collar')
    def edge(t,u):
        a=.15+t*.37+u*(tau-.30-t*.74)
        return ((56+18*t)*sin(a),-(61+14*t)*cos(a),550+68*t-59*t*cos(a))
    sheet(edge,4,20,lambda i,j:GOLD if i==3 or j in (0,19) else WINE)
    section('Shoulder cape')
    def flap(t,a):
        r=72+t*(67+25*abs(sin(a)))
        return r*sin(a),-(69+t*47)*cos(a),593-51*t+31*t*sin(a)**6-11*t*cos(a)
    skin([[flap(t,j*tau/32) for j in range(32)] for t in (0,.29,.72,1)],RUBY,cap=False)
    pipe([flap(1,j*tau/32) for j in range(32)],3,GOLD,5,True)
    section('Belt and loops')
    shape([(430,79,79),(454,77,76)],BROWN,20,cap=False)
    orb((0,-83,440),22,b.brass,10,5)
    orb((0,-96,440),13,TEAL,9,4)
    for z in (474,503,532):
        y=-87-(z-474)*.14
        pipe([(-27,y,z),(27,y,z)],3.7,b.brass,6)
        for s in (-1,1):orb((s*23,y,z),7,b.brass,6,3)
    section('Cape flowers')
    for q in (-1,1):
        for s in (-1,1):
            bloom((s*65,118*q,558),18,GOLD,q==1,n=7)
            for x in (44,92):
                petal((s*x,116*q,555),s*(x-70)*.6,13,6,TEAL,q==1)
    m.press('Cape flowers','Shoulder cape')
    section('Belt fringe')
    for s in (1,-1):
        for i in range(6):
            orb((43+s*i*2,-68-5*i,438-i*15),7,b.brass if i%2 else TEAL,6,3)
        pipe([(43+s*12,-98,359),(50+s*14,-107,305)],[4,10],
             TEAL if s==1 else RUST,7)
    for s,side in SIDES:
        def edge(t,u):
            a=.036+.38*(1-t)**1.4+(pi-.157-.809*(1-t)**1.4)*u
            r=70+(1-t)**.74*82
            return (s*r*sin(a),-(r-6)*cos(a),434-(283-29*sin(a)**2)*taper(t))
        def taper(t):return 1-t
        section('Coat skirts')
        sheet(edge,7,18,lambda i,j:RUBY if j!=10 else WINE)
        section('Gold edges')
        for u in (0,1):
            cord(lambda t:edge(t,u),8,3.8,GOLD)
        cord(lambda u:edge(0,u),18,3.7,GOLD)
        section('Twin fish')
        orb((s*72,143,289),(13,8,36),CREAM,8,5,(0,-s*.55,0))
        orb((s*60,149,306),9,HONEY,7,4)
        orb((s*57,155,309),4,BROWN,6,3)
        for j in (-1,1):
            petal((s*87,143,262),s*11*j,-26,7,IVORY,True)
        section('Sprays')
        for q in (-1,1):
            path=[(s*(86-25*sin(pi*t)-19*t),q*139,174+t*149) for t in [i/8 for i in range(9)]]
            pipe(path,2.3,HONEY,4)
            for i in range(7):
                petal(path[i],s*(23 if i%2 else -18),28,5,TEAL if i%2 else GOLD,q==1)
            bloom((s*73,q*134,194),18,CREAM,q==1,n=6)
    for name in ('Twin fish','Sprays'):m.press(name,'Coat skirts')


def build():
    start(2)
    headdress()
    coat()
    tail(2)
    for s,side in SIDES:
        section(side+' sleeve')
        shape([(342,18,24,s*169,-13),(376,25,31,s*160,-10),(430,32,36,s*143,-4),
               (471,36,41,s*128),(504,37,42,s*117),(554,42,45,s*99),(583,32,31,s*85)],RUBY,14)
        section(side+' cuff')
        shape([(343,34,41,s*168,-12),(351,34,42,s*167,-12),(401,38,44,s*151,-9),
               (409,38,44,s*149,-9)],lambda i,j:SLATE if i==1 else GOLD,14)
        for z,y,x in [(379,-57,158),(481,-42,129)]:
            bloom((s*x,y,z),17,HONEY,n=6)
        hand(2,s,side)
        legs(2,s,side)
