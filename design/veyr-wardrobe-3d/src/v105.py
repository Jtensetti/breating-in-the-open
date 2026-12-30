"""On the Last Shift. Metal on the wearer's left, with a matching tan case."""
from horn_shift import *


def shoe(d,s,side,steel):
    section(side+' shoe')
    sole=[(0,30,74,d,-28),(7,32,77,d,-28),(13,32,78,d,-28),(16,29,76,d,-26)]
    shape([(z,w,h,s*x,y) for z,w,h,x,y in sole],
          lambda i,j:BARK if i==0 else LINEN,14,.77)
    section(side+' upper')
    upper=[(13,27,53,d,-47),(25,31,56,d,-47),(34,31,53,d,-42),
           (44,30,48,d,-30),(48,29,54,d,-12),(55,29,55,d,-9),
           (69,25,41,d,-3),(91,26,32,d,1),(102,28,34,d,2)]
    shape([(z,w,h,s*x,y) for z,w,h,x,y in upper],lambda i,j:LINEN if i in (0,5) else CREAM,
          14,.81)
    section(side+' shoe laces')
    for i in range(4):
        y=-84+12*i
        z=38+8*i
        band([(s*d-18,y,z-8),(s*d,y-5,z),(s*d+18,y,z-8)],5,3,LINEN,(0,0,1))
    section(side+' heel coil')
    pipe([(s*d+12*sin(7*pi*t),29+11*cos(7*pi*t),15+34*t)
          for t in [i/45 for i in range(46)]],2.65,steel,5)


def case(s,side):
    section(side+' tool case')
    colour=STRAW if s==1 else BARK
    x=s*151
    rows=[(286,14,32),(290,18,40),(300,18,43),(375,18,43),
          (377,22,44),(411,22,44),(415,18,39)]
    shape([(z,w,d,x,-7) for z,w,d in rows],
          lambda i,j:OCHRE if i in (1,3) else colour,12,.37)
    for n in (-1,1):
        dy=-7+19*n
        band([(x+s*17,dy,297),(x+s*20,dy,334),(x+s*22,dy,396)],12,4,
             OCHRE if s==1 else '7b573a',(s,0,0))
        b.buckle((x+s*22,dy,339),17,23,2.4,s*pi/2,b.iron)
    band([(x,-50,406),(x,-53,371),(x,-52,347)],14,5,LINEN)
    b.buckle((x,-57,358),19,15,2.8,dye=b.iron)
    section(side+' webbing')
    band([(s*64,-44,545),(s*77,-58,500),(s*97,-59,454),
          (s*119,-28,418),(x,-27,401)],18,6,OCHRE)
    band([(s*46,64,537),(s*72,62,491),(s*107,51,441),(x,24,395)],17,6,OCHRE)
    b.buckle((s*87,-62,481),17,20,2)


def build():
    k=0
    d,*_=portrait(k)
    steel=form.mat('Spring steel','bdbdb7',.75,.28)
    rows=body(k,lambda i,j:COAL if i<4 else SKIN[k] if i<6 or min(j,31-j)<2 else
              BARK if 6<=j%16<=9 and i<11 else SPICE)
    section('Work collar')
    sheet(lambda t,u:(45*sin(.35+5.58*u),-45*cos(.35+5.58*u),706+38*t),
          5,22,lambda i,j:OCHRE if i==4 else SPICE)
    section('Broad belt')
    shape([(511,104,72),(521,102,71),(535,94,67),(541,91,62)],
          lambda i,j:BARK if i==1 else OCHRE,24,warp=lambda i,a,x,y,z:(x,y,z-10*cos(a)))
    b.buckle((0,-73,514),31,24,3,dye=b.iron)
    for s,side in SIDES:
        section('Orange vest')
        pipe([on(rows,s*b.sample(rows,z)[0]*.39,z,3) for z in range(578,726,10)],3,b.iron,5)
        pipe([on(rows,s*x,z,3,True) for x,z in [(0,721),(17,682),(36,664),(78,634)]],
             [6,12,6,3],LINEN)
        plate([on(rows,s*x,z,3) for x,z in [(51,677),(63,686),(83,677),(67,669)]],
              (0,-1,0),3,3,STRAW)
        b.buckle(on(rows,s*55,604,6),18,14,2.5,s*.66,dye=b.iron)
        shade=SKIN[k] if s<0 else (lambda i,j:steel if i<7 or i==9 else INK if i in (7,8)
                                         else SKIN[k])
        forearm=arms(k,s,side,shade,
              [1.12,1.14,1.21,1.23,1.28,1.29,1.19,1.24,1.22,1.26,1.36,1.4,1.34,1.26,1.12,1.03])
        if s>0:
            # One metal palm with the same five individually modelled fingers.
            colours=form._parts[side+' hand'][2]
            colours[:]=[steel]*len(colours)
            section('Left elbow cap')
            orb((s*172,2,588),(8,18,17),b.iron,9,6)
            orb((s*179,2,588),(5,9,9),steel,8,4)
            for z in (474,546,607):
                _,_,x,_=b.sample(forearm,z)
                orb(on(forearm,x,z,2),4,b.iron,7,4)
        legs(k,s,side)
        section(side+' trouser darts')
        band([(s*55,-65,510),(s*61,-70,478),(s*56,-67,424),
              (s*47,-73,383),(s*64,-77,341),(s*66,-73,298)],10,4,'77563d')
        band([(s*71,66,489),(s*61,73,453),(s*75,67,402),(s*87,69,362)],8,4,'665042')
        section('Orange vest')
        band([on(rows,s*x,z,3,True) for x,z in [(53,650),(42,624),(39,604),(37,580)]],
             7,5,BARK,(0,1,0))
        case(s,side)
        shoe(d,s,side,steel)
