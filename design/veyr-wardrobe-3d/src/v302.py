"""V302. The Lacemaker Beneath the Square, Hearthbound."""
from knyt_women import *

LACE='261d23'
JACKET='18223a'
BANDS=['9f3026','cf5426','ec9e27','8b8735','557481','333859','714261']
ROWS=[(461,94,83),(492,87,84),(523,93,91,0,-6),(555,105,95,0,-10),
      (589,105,91,0,-4),(614,89,79),(629,54,59)]


def lace():
    section('Pointed lace')
    def edge(t,a):
        f=1-t
        z=708+65*max(0,cos(a))+22*abs(sin(a*5))
        return (110*f**.34*sin(a),-118*f**.33*cos(a),z+(863-z)*t)
    skin([[edge(t,tau*i/40) for i in range(40)] for t in (0,.09,.16,.41,.69,.87,.96,.999)],
         lambda i,j:INK if i==0 else HONEY if i==1 else LACE if (i+j)%3 else '432c22',cap=False)
    # Open diamonds spring from the points of the border.
    for i in range(20):
        a=tau*i/20
        x,y,z=edge(0,a)
        p=V((x,y,z))
        cross=V((cos(a),sin(a),0))*10
        pipe([p,p+cross+V((0,0,9)),p+V((0,0,18)),p-cross+V((0,0,9))],2.2,HONEY,4,True)
    section('Lace pearls')
    for i in range(22):
        a=tau*i/22
        x,y,z=edge(.65,a)
        orb((x*1.04,y*1.05,z+3),5,WHITE,6,3)
    for i in range(-2,3):
        orb((i*24,0,867-4*i*i),8,b.brass,7,4)


def ruff():
    section('Pleated ruff')
    def pleat(a,t,d):
        outer=63+101*t
        z=626-45*max(0,cos(a))**2-23*t*max(0,cos(a))
        r=outer+4*cos(25*a)
        return (r*sin(a),-r*.87*cos(a),z+(4+11*t)*sin(25*a)+d)
    def row(j):
        a=.15+j*(tau-.30)/100
        return [pleat(a,t,h) for t,h in [(0,2),(.55,5),(1,5),(1,-5),(.55,-5),(0,-2)]]
    skin([row(j) for j in range(101)],lambda i,j:WHITE if j in (0,1) else CREAM)


def apron():
    section('Rainbow apron')
    def lap(t,u,extra=0):
        v=u*2-1
        return ((76+70*t)*v,-106-32*sin(pi*.7*t)-20*t+(15+14*t)*v*v+5*sin(8*pi*u)-extra,
                468-(218-38*v*v)*t)
    sheet(lap,14,24,lambda i,j:BANDS[i//2])
    section('Scallops')
    def piece(t,u):
        x,y,z=lap(1,u)
        return x*(1+.07*t),y-6*t,z-t*(34+25*abs(sin(7*pi*u)))
    sheet(piece,2,42,CREAM)
    cord(lambda u:piece(1,u),42,2.1,RUST)
    for i in range(7):
        x,y,z=piece(.51,(i+.5)/7)
        bloom((x,y-2,z),13,BERRY,n=5)
    section('Apron loops')
    for s in (-1,1):
        for j in range(4):
            p=lap((j+.5)/4,1 if s==1 else 0)
            x,y,z=p
            orb((x+4*s,y-1,z),(15,5,28),CREAM,8,4)
            bloom((x+5*s,y-8,z),12,RUST,n=5)


def build():
    start(3)
    lace()
    ruff()
    tail(3)
    section('Jacket body')
    shape(ROWS,JACKET,24)
    section('Tulips')
    for s,side in SIDES:
        reed(on(ROWS,s*58,543,3),23,'d8462b')
        pipe([on(ROWS,s*(25+5*cos(i*.45)),472+i*11,4) for i in range(11)],2.5,HONEY,5)
    reed(on(ROWS,0,558,3,True),28,RUST,True)
    m.press('Tulips','Jacket body')
    section('Button row')
    for i in range(6):
        x,y,z=on(ROWS,0,480+i*19,3)
        orb((x,y-5,z),7,b.brass,7,4)
        band([(x-17,y,z),(x+17,y,z)],6,5,BROWN)
    section('Seat')
    shape([(327,44,55),(367,95,91),(421,110,96),(467,88,84)],LACE,18)
    section('Notched waist')
    def edge(t,a):
        w,d=92+41*t,85+30*t
        rise=52*abs(cos(a))**15
        return w*sin(a),-d*cos(a),483-(61-rise)*t
    skin([[edge(t,tau*i/32) for i in range(32)] for t in (0,.4,.8,1)],
         lambda i,j:JACKET if i<2 else NAVY,cap=False)
    section('Notch braid')
    pipe([edge(1,tau*i/32) for i in range(32)],3,HONEY,5,True)
    apron()
    for s,side in SIDES:
        section(side+' sleeve')
        shape([(433,36,39,184*s,-15),(473,37,42,167*s,-2),(493,34,38,161*s),
               (505,40,44,156*s,1),(530,47,51,149*s,0),(563,42,48,135*s),
               (593,34,36,122*s),(613,24,26,104*s)],JACKET,16,warp=m.wave)
        section(side+' cuff')
        shape([(424,42,46,188*s,-13),(431,43,46,185*s,-11),(477,43,48,166*s,-3),
               (484,43,47,165*s,-3)],lambda i,j:HONEY if i in (0,2) else CREAM,16)
        bloom((s*177,-56,452),18,RUST,n=6)
        section(side+' wrist')
        shape([(391,19,21,s*202,-24),(415,22,25,s*197,-19),(453,27,30,s*181,-10)],GREEN,12)
        hands(3,s,side)
        section(side+' leg')
        x=s*81
        def folds(i,a,u,v,h):
            f=max(0,min(1,(h-100)/65))
            return u+f*(3.3*sin(7*a+i*.33)+s*6),v+f*6*cos(6*a+i*.51),h+f*3*sin(4*a+i)
        shape([(29,28,32,x),(68,36,42,x),(91,36,42,x),(98,78,94,x),
               (108,79,98,x),(124,80,99,x),(133,81,101,x),(163,87,105,x),
               (197,89,108,x),(224,88,111,x),(257,87,109,x),(316,85,107,x),
               (373,72,93,x*.91),(401,66,79,x*.85),(444,59,68,x*.77),(470,46,58,x*.63)],
              lambda i,j:GREEN if i<2 else BRONZE if i in (3,5) else HONEY if i==4 and j%2 else
                         '2f2322' if j%4 else '3f3026',22,warp=folds)
        shoes(3,s,side)
