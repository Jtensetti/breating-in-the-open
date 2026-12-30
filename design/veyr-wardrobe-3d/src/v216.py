"""V216 · The Golden Hoof. A matched pair of independent coat backs."""
from math import sin,cos,tau,pi,sqrt
from form import section,mat
import bear_men as b
from bear_tailoring import patch,sleeve,tail,shoot,leaf


def crown(gold,blue):
    section('Tall felt hat')
    ink='2e2020'
    def pitch(i,a,x,y,z):
        return x,y+.19*(z-875),z-.26*y+26*max(0,min(1,(abs(x)-17)/31))*max(0,min(1,(950-z)/65))
    b.shape([(870,82,89),(877,85,91),(881,84,89),(882,59,64),
             (899,54,60),(960,46,52),(994,48,53),(1000,51,55),(1005,49,53)],
            lambda i,j:gold if i in (1,7) else ink,24,warp=pitch)
    section('Sapphire fringe')
    circle=[pitch(0,a,49*sin(a),-55*cos(a),959) for a in [tau*i/14 for i in range(14)]]
    b.pipe(circle,2,gold,5,True)
    for x,y,z in circle:
        k=(y-16)/55
        b.orb((x,y,z),4,gold,6,3)
        b.shape([(z+h,w,w,x*1.07,y+4*k) for h,w in ((-32,2),(-29,6),(-22,7),(-10,3),(-2,2))],blue,7)
    section('Horse finial')
    b.shape([(1006,28,12,0,24),(1011,28,13,0,24)],gold,12)
    b.orb((0,24,1028),(16,7,9),gold)
    for path,width in [
        ([(10,24,1023),(14,24,1039),(21,24,1047),(29,24,1040)],[7,7,5,3]),
        ([(21,24,1046),(18,24,1053)],[3,.4]),
        ([(-12,24,1030),(-20,25,1032),(-25,25,1017)],[3,4,1])]:
        b.pipe(path,width,gold,6)
    for x,y,k in ((10,28,5),(9,20,-1),(-9,28,-9),(-9,20,5)):
        b.pipe([(x,y,1029),(x+k,y,1018),(x+k-2,y,1009)],[4,2,2],gold,5)


def build():
    b.scale(2.19,900)
    fur,light='b36824','efba65'
    red,lining,ink,cream='971f1c','521d1a','342a4a','f6dab4'
    gold=mat('Hammered gilt','efb555',.56,.34)
    blue='416ea5'
    b.portrait(fur,light,'61311c','bd834a','784122','391d17',1.08,1.05,53,4,beard=15)
    crown(gold,blue)
    b.legs('653125','903028','b55534','982921',200,89,'351f17',strapped=True,skirt=True)
    body=[(477,133,109),(522,137,118),(567,133,120),(610,140,126),
          (689,150,119),(731,155,100),(758,132,90),(777,87,85)]
    section('Riding coat')
    b.shape(body,red,24)
    section('Piped collar')
    b.shape([(732,87,84),(790,93,96),(798,92,95),(802,88,91)],lambda i,j:(red,ink,gold)[i],
            24,warp=lambda i,a,x,y,z:(x,y,z-52*max(0,cos(a))**4),cap=False)
    tail(98,448,fur,light)
    section('Panel of the two stallions')
    def panel(x,z,k=12):
        return b.on(body,x,z,k)
    grid=[[panel(x,z,4) for x in range(-96,97,16)] for z in range(488,714,25)]
    patch(grid,'a3652d')
    for line in (grid[0],grid[-1],[r[0] for r in grid],[r[-1] for r in grid]):
        b.pipe(line,5,gold)
    shoot(lambda x,z:panel(x,508+z,10),179,39,gold,blue,gold,7)
    for s,side in b.SIDES:
        for i,z in enumerate((510,585,662)):
            if s<0:
                x,y,_=panel(-102,z)
                b.buckle((x,y,z),33,13,4,-.54,gold)
        shoot(lambda x,z:panel(s*(60+x),620+z,10),68,23,gold,blue,gold)
        b.orb(panel(s*56,557,11),(25,9,13),gold,10,5,(0,.54*s,0))
        for line in [[(52,556),(39,586),(30,596),(19,588)],[(72,552),(78,536),(70,519)],
                     [(60,555),(63,536),(51,521)],[(47,567),(26,562),(29,549)],[(69,549),(79,560),(83,534)]]:
            b.pipe([panel(x*s,z,12) for x,z in line],[7,7,6,3] if len(line)>3 else [5,3,2],gold)
        section(side+'moon half')
        def moon(u,a):
            return b.on(body,s*(5+107*u*cos(a)),616+96*sin(a),4,True)
        rows=[[moon(k/8,-1.55+3.1*j/16) for k in range(9)] for j in range(17)]
        patch(rows,'d29242')
        for line in ([r[-1] for r in rows],[r[0] for r in rows]):
            b.pipe(line,2.7,gold,5)
        for k in (.81,.57):
            b.pipe([b.on(body,s*(8+k*107*cos(a)),616+96*k*sin(a),6,True)
                    for a in [-1.46+2.92*j/12 for j in range(13)]],2,gold,4)
        section(side+'vented coat skirt')
        skirt=[(245,198,150),(270,191,146),(356,169,134),(428,148,127),(489,135,116),(511,135,115)]
        b.skirt(s,skirt,[(.21,.50),(.14,.46),(.10,.43),(.05,.34),(.02,.07),(.02,.02)],red,lining,ink,12)
        for rear in (False,True):
            shoot(lambda x,z:b.on(skirt,s*((110 if rear else 88)+x),279+z,5,rear),148,35,gold,blue,gold,7,rear)
        sleeve(s,side,[(436,39,44,213,-17),(447,42,45,214,-16),(504,53,57,212,-9),
                (533,55,61,208,-5),(552,56,66,201,-4),(574,57,63,193,-2),(600,52,61,185,0),
                (677,53,69,166,1),(718,51,68,155,2),(750,25,33,145,2)],red,fur,'482218',ink)
        section(side+'turned cuff')
        b.shape([(417,46,49,213*s,-21),(421,46,49,213*s,-21),(474,53,60,213*s,-16),
                 (478,53,60,213*s,-16)],lambda i,j:cream if i==1 else gold,16,
                warp=lambda i,a,x,y,z:(x,y,z-11*s*sin(a)),cap=False)
        shoot(lambda x,z:(s*(206+x-.16*z),-70+8*(x/25)**2,493+z),153,26,gold,blue,gold,6)
        section(side+'projecting yoke')
        def shoulder(u,t):
            return s*(47+u*177),t*(105-26*u),778-89*t*t-27*u+27*u**4
        yoke=[[shoulder(i/8,j/8-1) for i in range(9)] for j in range(17)]
        patch(yoke,red)
        for line in (yoke[0],yoke[-1],[r[-1] for r in yoke]):
            b.pipe(line,4,gold,5)
        for t in (-1,1):
            line=[shoulder(i/10,t*(.77+.09*sin(i))) for i in range(11)]
            b.pipe(line,3,gold,4)
            for i in range(1,10):
                leaf(line[i],shoulder((i+1)/10,t*(.63 if i%2 else .93)),5,gold,(0,t,1))
