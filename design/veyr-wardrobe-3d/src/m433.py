"""433 · Baking Day in Old Kettle. Separated apron panels clear the knees."""
from math import sin, cos, pi, tau
from random import Random
from form import section, loft, ball, curve, mat
from fox_men import SIDES, grid, stripe, patch, ring, ellipse, metres

SKIN, MOON, BLUE = '28203c', 'ffe3a2', '3b4c68'
PLUM, EDGE, EMBER = '61253f', '421d35', '993b36'
CREAM, LINEN, BRAN = 'f7e2bb', 'ddbe95', '805339'
SAFFRON, WHEAT, WOOD = 'd59751', 'ecc385', 'ab6b36'


def legs(s, side):
    section(side+' baker breeches')
    rows=[(90,31,34,58,0),(95,34,34,58,0),(106,33,35,58,0),
          (112,32,31,58,0),(123,43,41,60,1),(141,53,56,62,3),
          (164,57,60,62,4),(197,54,60,61,1),(222,52,59,61,-4),
          (254,57,61,61,-8),(308,54,60,57,-4),(368,51,58,50,0),
          (436,49,60,47,0)]
    def at(a,z,w,d,x,y):
        q=1+.075*sin(7*a+.026*z+s)+.04*sin(4*a-.041*z)
        return s*(x+w*sin(a)*q),y-d*cos(a)*q,z+4*sin(3*a+.02*z)
    grid([[at(j*tau/32,*row) for j in range(32)] for row in rows],BLUE)
    section(side+' stocking')
    loft([(22,23,26,s*58,0),(65,24,26,s*58,0),(99,23,26,s*58,0)],SKIN,20)
    section(side+' ash clog')
    def foot(x,y,z):
        return s*(58+x-.15*y), y+.15*x,z
    shoe=[(0,32,69,-32),(5,36,73,-32),(15,39,76,-32),(32,39,75,-32),
          (43,35,66,-28),(49,32,46,-12),(56,30,34,-3),(58,29,32,-3)]
    def point(a,z,w,d,y):
        return foot(w*sin(a),y-d*cos(a),z+max(0,cos(a))**4*max(0,1-abs(z-27)/24)*16)
    grid([[point(j*tau/32,*row) for j in range(32)] for row in shoe],
         lambda i,j:[BRAN,'88522d',WOOD,'bf8042',WOOD,WOOD,BRAN][i])
    for row in [shoe[2],shoe[-1]]:
        stripe([point(j*tau/32,*row) for j in range(32)],2.3,WHEAT,6,True)
    for i in range(-2,3):
        curve([foot(x,-77-i*4+.02*x*x,53+.034*x*x*(-.5)) for x in range(-20,21,5)],.8,SAFFRON,5,2)


def arms(s,side):
    section(side+' flour sleeve')
    rows=[(469,29,30,139,-20),(474,28,30,139,-20),(486,20,20,139,-19),
          (492,21,23,139,-18),(504,34,37,144,-17),(521,38,44,145,-15),
          (538,38,43,142,-13),(559,31,37,138,-11),(589,30,33,122,-7),
          (626,28,30,103,-2),(660,27,30,94,0),(684,24,29,82,0),(700,16,19,73,0)]
    rows=[(z,w,d,x*s,y) for z,w,d,x,y in rows]
    loft(rows,CREAM,44,11,.091)
    for z,col in ((470,LINEN),(486,WHEAT),(492,LINEN)):
        ring(rows,z,2.4,col,32)
    section(side+' open hand')
    def hand(x,y,z):
        return (s*(147+.88*x+.47*y-.065*(z-410)),-28-.47*x+.88*y,z)
    grid([[hand(w*sin(j*tau/18),-d*cos(j*tau/18),z) for j in range(18)]
          for z,w,d in [(403,17,11),(416,21,14),(434,19,12),(454,13,12),(481,15,14)]],SKIN)
    for i,tip in enumerate([371,364,369,380]):
        x=i*10-15
        curve([hand(x*.9,0,411),hand(x,0,397),hand(x*1.14,0,tip+6),
               hand(x*1.13,3,tip)],[5.3,5.1,4.7,3.8],SKIN,8,3)
    curve([hand(-13,-1,437),hand(-23,-2,427),hand(-30,0,411),
           hand(-29,4,404)],[9,7,5.5,4],SKIN,8,4)
    section(side+' moon inlay')
    stripe([hand(1+10*cos(a*.32),-12.5,424+10*sin(a*.32)) for a in range(-7,8)],
           [.4+3.1*cos(j*pi/15) for j in range(-7,8)],MOON,7)


def aprons():
    for back in (False,True):
        section('Rear apron' if back else 'Front apron')
        def pt(a,t,h=0):
            q=3*sin(a*22+.4*t)+2*cos(a*13+t)+h
            return ((89+32*t+12*sin(pi*t)+q)*sin(a),
                    (1 if back else -1)*(78+14*t+q)*cos(a),
                    535-t*((208 if back else 236)-16*a*a)+t*3*sin(6*a))
        patch([[pt(i*.022,j/22) for i in range(-56,57)] for j in range(23)],
              lambda i,j:['8f7a76','978581','c8ac89',LINEN,CREAM,'f1d9b2',LINEN,'b49778'][j%8])
        for t in (1,.94):
            stripe([pt(i*.022,t,1) for i in range(-56,57)],1.9,CREAM)
        for i in range(-19,20):
            for d in (-1,1):
                stripe([pt(i*.061+x*.021,.97+d*.017*x,2.1) for x in (-1,1)],1.32,EMBER)
    section('Flour scatter')
    rng=Random(433)
    for x,z in [(-.45,.63),(-.58,.73),(.46,.79),(-.31,.53)]:
        for i in range(46):
            a=max(-.9,min(.9,rng.gauss(x,.105)))
            t=min(.89,rng.gauss(z,.055))
            X,Y,Z=pt(a,t,1.5)
            r=rng.uniform(.85,3.6)
            ball((X,-Y,Z),(r,r*.68,r*1.05),'fff7e5',6,4)
    section('Folded sash')
    loft([(513,94,83),(533,94,82),(562,86,74)],'9a7070',48)
    for j in range(5):
        stripe([((92-j)*sin(a),-(81-j)*cos(a),517+8*j+5*sin(2*a+.7*j))
                for a in [i*tau/64 for i in range(64)]],6.1,'b68c7f' if j%2 else '976961',8,True)
    section('Apron knot')
    ball((64,-64,537),(19,21,17),'986963')
    for s in (-1,1):
        patch([[(63+10*i/6+18*s*t,-78-3*t+9*s*t+3*sin(i*.88+t*5),
                 537-(107+s*17)*t+i*.54) for i in range(-6,7)] for t in [j/18 for j in range(19)]],'b58c7d')


def vest():
    section('Ivory shirt')
    loft([(507,83,70),(580,76,58),(638,78,56),(685,74,51),
          (707,53,45),(727,37,37),(737,36,38)],CREAM,44,11,.035)
    for j in range(7):
        a=(j-3)*.125
        stripe([(39*sin(a),-39*cos(a),729),(63*sin(a),-55*cos(a),692),
                (49*sin(a),-58*cos(a),655)],1.3,LINEN)
    rows=[(556,87,75,0,0),(578,82,69,0,0),(621,83,64,0,0),
          (675,87,59,0,0),(696,91,54,0,0),(707,78,51,0,0),(719,40,44,0,0)]
    for s,side in SIDES:
        section(side+' plum vest')
        def cut(i,j,d=0):
            z=556+j*163/40
            a=.104+max(0,(z-647)/73)*.86
            return ellipse(rows,s*(a+(pi-a)*i/40),z,d)
        patch([[cut(i,j) for i in range(41)] for j in range(41)],PLUM)
        for j in (0,40):
            stripe([cut(i,j) for i in range(41)],2.1,EDGE)
        stripe([cut(0,j,.8) for j in range(41)],2.2,EDGE)
        for i in range(0,40,2):stripe([cut(i,1,1.5),cut(i+1,1,1.5)],1.1,WHEAT)
        section(side+' wheat spray')
        def sprig(t,k=0):
            return ellipse(rows,s*(.52+.22*t+.075*sin(6*t)+k),572+115*t,1.5)
        stripe([sprig(j/30) for j in range(31)],1.3,WHEAT)
        for i in range(7):
            t=i*.13
            for n in (-1,1):
                stripe([sprig(t),sprig(t+.05,.067*n),sprig(t+.102,.094*n)],[.8,2.7,.5],WHEAT)
    section('Waistcoat lacing')
    metal=mat('Brushed eyelet','c68845',.68,.31)
    for s in (-1,1):
        for j in range(4):
            z=571+25*j
            ball(ellipse(rows,s*.21,z,2),5.5,metal,12,6)
            if j<3:
                stripe([ellipse(rows,s*a,z+dz,6) for a,dz in [(.21,0),(0,12),(-.21,25)]],2.65,BRAN if s==1 else WHEAT)
        curve([(0,-81,569),(20*s,-85,585),(20*s,-85,566),(0,-83,569),(13*s,-94,537)],2.6,BRAN)


def shawl():
    section('Folded kerchief')
    def fold(a,t,d=0):
        v=max(0,-cos(a))
        ripple=5*sin(13*t+4*a)*t+d
        return ((43+64*t+ripple)*sin(a),-(45+29*t+ripple+v**3*(8+10*t))*cos(a),
                737-t*(26+13*sin(a)**2+104*v**3)+9*sin(a*4)*t)
    grid([[fold(i*tau/80,j/18) for i in range(80)] for j in range(19)],CREAM,cap=False)
    for j in range(3):
        stripe([fold(i*tau/80,.06+.19*j,3) for i in range(80)],6,LINEN if j==1 else CREAM,8,True)
    stripe([fold(i*tau/80,1) for i in range(80)],2,LINEN,7,True)
    section('Laurel selvage')
    for s in (-1,1):
        def at(t,u=0):return fold(pi+t*s,.85+u,2)
        stripe([at(i*.04) for i in range(31)],1.6,PLUM)
        for j in range(10):
            t=.055+.108*j
            for d in (-1,1):
                stripe([at(t),at(t+.044,d*.054),at(t+.09,d*.092)],[1,2.6,.6],PLUM,5)


def build():
    from nave_child import head
    head(433)
    section('Trouser seat')
    loft([(382,82,58),(418,92,68),(459,87,65),(530,76,64)],BLUE)
    for s,side in SIDES:
        legs(s,side)
        arms(s,side)
    aprons()
    vest()
    shawl()
    metres(1.235)
