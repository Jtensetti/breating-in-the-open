"""Banquet Speaker. Pendant chains, hopped waistcoat and fringed linen napkin."""
from fox_tailoring import *


def build():
    gold=mat('Banquet medallions','ffca5c',.76,.29)
    claret,amber,poppy,mustard='8f1b1d','e87721','ba341d','e8b82d'
    portrait(54,56,94,712)
    brush(90,189,55,2)
    breeches('283451','992c21',69,-4,69,HIDE)
    body,seam=tailoring(claret,CREAM,mustard,7,168,
        [1.01,1.10,1.19,1.36,1.41,1.52,1.46,1.72,1.82,1.87,1.69,1.72,1,1,.89,.86,1.08,1.09,1],pleat=.09)
    section('Open orange shirt')
    def edge(z):
        return .62-.16*sin((z-538)/175*pi)
    rows=[[ellipse(body,edge(z)*u/4,z,6) for u in range(-4,5)] for z in range(536,737,10)]
    patch(rows,amber)
    for s,side in SIDES:
        stripe([row[0 if s<0 else -1] for row in rows],2.6,HONEY,4)
        foil([ellipse(body,s*(.08+.22*i/6),637+12*i,9) for i in range(7)],2,OAK)
        for i in range(3):
            z=647+17*i
            foil([ellipse(body,s*(.12+i*.045),z,9),ellipse(body,0,z+7,10),
                  ellipse(body,-s*(.16+i*.045),z+14,9)],1.8,OAK)
        patch([[(s*19,-66,710),(s*44,-47,752),(s*56,-31,763)],
               [(s*31,-77,688),(s*51,-63,719),(s*77,-37,729)]],amber)
    for z,label in ((565,'Long'),(606,'Short')):
        section(label+' chain')
        chain(lambda x:(51*x,-86+23*x*x,z+13+(694-z)*x*x),gold,18)
        section(label+' medallion')
        concho((0,-86,z),gold,15 if z<600 else 14)
    section('Banquet belt')
    belt(524,90,77,'793523',HIDE,28)
    buckle((0,-83,524),16,13,gold)
    section('Front apron')
    def apron(u,t):
        return ((70+10*sin(t*3))*u,-75-39*sin(t*pi/2)+23*u*u+3*cos(4*pi*u+t),
                517-224*t+34*abs(u)*t**3)
    patch([[apron(j/8,i/16) for j in range(-8,9)] for i in range(17)],
          lambda i,j:poppy if i in (12,14) or j in (0,15) else 'f3d9ac')
    for j in range(-15,16):
        x,y,z=apron(j/15,1)
        foil([(x,y,z),(x+1,y,z-12-2*sin(j))],[2.2,1.3],LINEN)
    for k in range(-3,4):
        foil([apron(.24*k+u*.104,.845+t*.046) for u,t in [(0,-1),(-1,0),(0,1),(1,0),(0,-1)]],1.7,poppy)
    bosses(lambda r,h:apron(.45*r,.694-.43*h),'706528',2)
    for j in range(7):
        a=tau*j/7
        foil([apron(.30*t*sin(a),.288+.10*t*cos(a)) for t in (0,.56,1)],[1,5,1],poppy)
    for s,side in SIDES:
        section(side+' banquet skirt')
        def cut(u,t,bias=0):
            a=.57+u*(pi-.57-.68*min(1,2.1*t)**.59)
            r=90+42*t**.69+bias+3*sin(a*12+t)*t
            d=78+29*t**.64+bias
            return s*r*sin(a),4-d*cos(a),532-(143+47*u)*t+6*sin(8*a)*t
        panel(cut,claret,HONEY,15,7)
        for u in (.11,.89):
            bosses(lambda r,h:cut(u+.053*r,.91-.73*h,2),HONEY,1.3)
        section('Hop cones and leaves')
        for a in (s*.79,pi+s*.31):
            bosses(lambda r,h:ellipse(body,a+.16*r,614+107*h,5),'c4a24e',1.45)
            for i in range(3):
                for j in range(3-i):
                    p=ellipse(body,a+.086*(j-1+.5*i),621-9*i,8)
                    foil([(p[0],p[1],p[2]+5),(p[0],p[1],p[2]),(p[0],p[1],p[2]-10)],
                         [1,6,1],HONEY if i%2 else mustard)
        section(side+' sleeve flowers')
        foil([seam(s,j,1) for j in range(2,12)],1.9,poppy)
        for j in (5,8):
            x,y,z=seam(s,j,3)
            for i in range(6):
                a=tau*i/6
                foil([(x+s*4*t*sin(a),y+9*t*sin(a),z+14*t*cos(a)) for t in (0,.5,1)],[1,4,1],poppy if j==5 else '84742d')
        section(side+' boot buckle')
        buckle((s*78,-53,43),14,11,gold)
    metres(1.891)
