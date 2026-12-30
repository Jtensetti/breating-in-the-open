"""333 · On the Way to the Harvest Festival. Draft in 910 drawing units."""
from math import sin, cos, pi, tau
from form import section, loft, ball, mat, curve
from fox_men import SIDES, grid, patch, ellipse, stripe, ring

SAFFRON, EDGE, SUN = 'ca791c','8d4617','f1bb53'
FLAX, CREAM, MADDER = 'ddbc91','f9dfae','b55135'
GREEN, LEAF, BUD = '676727','3d5429','dd5018'
OAK, SOLE, CORD = '6b3f2a','412a20','bf8246'


def shoes(s,side):
    section(side+' ribbed stocking')
    rows=[(60,22,25),(90,21,24),(120,24,28),(166,30,34),(209,28,30),
          (261,31,34),(321,37,42),(411,44,55),(458,41,49)]
    loft([(z,x,y,s*49,0) for z,x,y in rows], 'b48d62',40,20,.034)
    for i in range(20):
        a=tau*i/20
        stripe([(s*49+x*sin(a),-y*cos(a),z) for z,x,y in rows[:6]],1,FLAX,4)
    section(side+' ankle boot')
    def at(x,y,z):
        return s*(49+x-y*.12),y+x*.12,z
    shoe=[(0,30,63,-29,SOLE),(5,34,67,-29,SOLE),(10,35,67,-29,CORD),
          (14,35,67,-29,SOLE),(26,34,64,-28,OAK),(34,31,57,-22,OAK),
          (44,28,42,-10,OAK),(57,25,31,-3,OAK),(64,26,30,-2,OAK),
          (74,27,30,-2,OAK),(82,26,29,-1,OAK),(86,27,30,-1,CORD)]
    grid([[at(w*sin(j*tau/24),y-d*cos(j*tau/24),z) for j in range(24)]
          for z,w,d,y,_ in shoe], lambda i,j:shoe[i+1][-1])
    stripe([at(35*sin(a*tau/24),-29-67*cos(a*tau/24),13) for a in range(24)],1.2,FLAX,5,True)
    section(side+' knotted laces')
    for n in (-1,1):
        for j,y in enumerate((-61,-46,-37)):
            stripe([at(n*14,y,37+10*j),at(0,y-1,44+10*j),at(-n*14,y+9,47+10*j)],2.3,CORD)
        curve([at(0,-35,70),at(n*18,-39,77),at(n*26,-40,69),
               at(n*16,-41,65),at(0,-36,70),at(n*17,-45,49),at(n*22,-58,30)],2.3,CORD,6,3)
    ball(at(0,-37,70),5,CORD,8,5)


def skirt():
    section('Gathered skirt')
    def at(a,t,d=0):
        wave=sin(a*16+.38*t)
        r=(2+7*t)*wave+2*t*cos(7*a)+d
        return ((89+71*t+r)*sin(a),-(74+43*t+r)*cos(a),529-334*t+t*(4*wave+5*cos(3*a)))
    grid([[at(tau*i/128,j/14) for i in range(128)] for j in range(15)],GREEN,cap=False)
    for t,col in ((.93,'b7a24a'),(.975,FLAX),(1,'414b20')):
        stripe([at(i*tau/128,t,1) for i in range(128)],1.65,col,5,True)
    for i in range(64):
        a=i*tau/64
        stripe([at(a,.93,2),at(a+.03,.911,2),at(a+.047,.894,2)],[.6,2.4,.4],'e9cb74')
    section('Striped apron')
    def apron(a,t,d=0):
        r=12+d+2.6*cos(a*38)-min(12,max(0,12-160*t))
        return at(a,(.045+.757*t-.178*t*a*a),r)
    patch([[apron(.02*i,j/20) for i in range(-40,41)] for j in range(21)],
          lambda i,j:(MADDER,MADDER,CREAM,FLAX,CREAM,'d18e61',FLAX,CREAM)[j%8])
    for t in (0,.955,1):
        stripe([apron(.02*i,t,1.2) for i in range(-40,41)],2,CREAM)
    for s in (-1,1):
        stripe([apron(s*.8,j/20,1) for j in range(21)],1.6,FLAX)
    section('Square patch pocket')
    def pocket(i,j):
        return apron(-.717+.048*i,.245+.025*j,0.5+7*sin(pi*i/12))
    patch([[pocket(i,j) for i in range(13)] for j in range(11)],'c8a47a')
    for j in (0,1,10):stripe([pocket(i,j) for i in range(13)],1.9,CREAM)
    for i in (0,12):stripe([pocket(i,j) for j in range(11)],1.6,CREAM)
    for j in range(4,10,2):
        for i in range(1,11,2):stripe([pocket(i,j),pocket(i+1,j+1)],1.2,FLAX,4)


def flower(fn,size):
    for i in range(8):
        a=i*tau/8
        stripe([fn(k*size*cos(a),k*size*sin(a)) for k in (.16,.65,1)],
               [.8,size*.24,1],BUD,6)
    ball(fn(0,0),size*.27,CREAM,8,5)


def arms(s,side,skin):
    section(side+' festival sleeve')
    rows=[(452,24,29,133,-24),(458,26,30,133,-23),(484,25,30,130,-20),
          (509,26,33,127,-18),(535,29,34,122,-13),(552,28,30,120,-10),
          (566,30,35,116,-7),(606,30,34,108,-1),(649,31,38,100,0),
          (677,28,33,92,0),(697,20,23,84,0),(705,8,11,77,0)]
    rows=[(z,w,d,x*s,y) for z,w,d,x,y in rows]
    loft(rows,SAFFRON,24,6,.026)
    for z,col in ((453,EDGE),(461,SUN),(468,EDGE)):
        ring(rows,z,2,col)
    section(side+' wrist flower')
    def fn(x,z):return ellipse(rows,s*x/26,z+492,2)
    flower(fn,12)
    for n in (-1,1):
        stripe([fn(n*6,-7),fn(n*10,-13),fn(n*19,-15)],[1,3.8,.4],LEAF)
    section(side+' hand')
    loft([(394,14,18,s*138,-27),(408,16,20,s*137,-27),(424,14,18,s*136,-26),
          (438,12,14,s*135,-25),(462,14,15,s*132,-23)],skin,14)
    for j,end in enumerate((367,361,365,372)):
        y=-40+9*j
        curve([(s*138,y,400),(s*139,y,384),(s*136,y,end+5),(s*131,y,end)],
              [5.1,5,4.1,2.5],skin,7,3)
    curve([(s*131,-36,416),(s*125,-45,405),(s*124,-47,391),(s*126,-47,385)],
          [8,6.6,5,3],skin,8,3)


def build():
    from orchard_child import portrait,wings
    skin=portrait(333)
    brass=mat('Antique buttons','bb8545',.7,.3)
    for s,side in SIDES:
        shoes(s,side)
        arms(s,side,skin)
    skirt()
    section('Petticoat')
    loft([(250,100,82),(399,94,77),(476,90,72),(567,73,61)],'c7ab80',32)
    section('Woven waistband')
    loft([(489,102,93),(496,104,96),(503,103,92),(513,97,88)],OAK,48)
    stripe([(104*sin(a*.05),-96*cos(a*.05),496-7*cos(a*.25)) for a in range(-16,17)],2.3,FLAX)
    section('Cream underblouse')
    loft([(505,83,70),(578,72,61),(670,71,57),(703,55,49),
          (719,39,42),(739,35,40),(748,36,39)],CREAM,32)
    for z in range(696,742,14):
        ball((0,-52+(z-696)*.236,z),4,OAK,9,6)
    rows=[(506,107,94,0,0),(520,102,90,0,0),(539,88,78,0,0),(565,81,69,0,0),
          (604,82,66,0,0),(658,91,63,0,0),(690,88,57,0,0),(704,80,54,0,0),
          (720,46,43,0,0),(745,42,44,0,0)]
    def cut(t,z):
        open_front=.014+max(0,(560-z)/60)**1.9*.83+max(0,(z-663)/85)**1.13*.89
        return open_front+(pi-open_front)*t
    for s,side in SIDES:
        section(side+' mustard jacket')
        def panel(i,j,d=0):
            z=506+239*j/48
            return ellipse(rows,s*cut(i/40,z),z,d)
        patch([[panel(i,j) for i in range(41)] for j in range(49)],SAFFRON)
        for offset,c in ((0,EDGE),(1,SUN)):
            stripe([panel(offset,j,1) for j in range(49)],2,c)
            for j in (offset,48-offset):
                stripe([panel(i,j,1) for i in range(41)],2,c)
        section(side+' flower spray')
        def fn(x,z):return ellipse(rows,s*(.63+x/83),z+677,3)
        flower(fn,18)
        stripe([fn(-4,-13),fn(-8,-27),fn(-16,-42),fn(-27,-58)],1.7,LEAF)
        for i in range(3):
            x=-9-6*i
            z=-24-11*i
            for n in (-1,1):
                stripe([fn(x,z),fn(x+n*10,z+3),fn(x+n*17,z+12)],[.7,4,.5],LEAF,6)
        section(side+' side straps')
        for z in (552,579,606):
            patch([[ellipse(rows,s*(.58+i*.051),z+j,4) for i in range(12)]
                   for j in (-6,0,6)],OAK)
            stripe([ellipse(rows,s*(.58+i*.051),z,6) for i in range(12)],1.3,EDGE)
        section(side+' side clasps')
        for z in (552,579,606):
            ball(ellipse(rows,s*.65,z,7),7,brass,12,7)
            ball(ellipse(rows,s*.65,z,13),2.5,CREAM,7,4)
        section(side+' back embroidery')
        def rear(x,z):return ellipse(rows,s*(pi-x/85),z,3)
        stripe([rear(8,z) for z in range(537,707,7)],1.7,LEAF)
        for z in range(550,705,18):
            stripe([rear(8,z),rear(15,z+4),rear(20,z+12)],[1,3.2,.7],LEAF)
        flower(lambda x,z:rear(17+x,690+z),10)
    section('Centre buttons')
    for z in (566,597,628,659):
        ball(ellipse(rows,0,z,4),8,brass,12,7)
        ball(ellipse(rows,0,z,10),3,CREAM,8,5)
    wings(333,54,660)
