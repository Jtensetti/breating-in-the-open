"""Under a Black Sun. The brim tilts down the right cheek and velvet parts over red boots."""
from shadow_lantern import *


def build():
    start('V204',VELVET)
    gold=form.mat('Sun filigree',GOLD,.51,.36)
    section('Brim')
    def edge(a,r=1):
        x=175*cos(a)*r
        y=160*sin(a)*r
        return x,y,897+.257*x-.14*y+7*r*r
    skin([[edge(j*tau/44,r) for j in range(44)] for r in (.19,.25,.58,.77,.94,1)],
         lambda i,j:BLUE if i in (0,3) else NIGHT,cap=False)
    pipe([edge(j*tau/48) for j in range(48)],3.5,BRONZE,6,True)
    orb((0,3,888),(51,53,33),VELVET,16,6,(0,-.17,.06))
    section('Brim flowers')
    for j in range(14):
        a=tau*j/14
        points=[V(edge(a+.15*t,.77+.11*sin(t*pi)))+V((0,0,-1.7)) for t in (0,.25,.5,.75,1)]
        pipe(points,1.8,OCHRE,4)
        for t in (.05,.22,.46):
            p=V(edge(a+.15*t,.77+.11*sin(t*pi)))+V((0,0,-2.4))
            orb(p,(4,2,2),GOLD,5,3,(0,.32,a+1.6))
    for s,side in SIDES:
        section(side+' pearl drops')
        for q in (-1,1):
            points=[(s*(44+t*8),-25+q*7+6*t,901+.257*44*s-132*t) for t in [i/9 for i in range(10)]]
            pipe(points,.86,OCHRE,4)
            for i,p in enumerate(points):orb(p,2.7+.17*i,PEARL,5,3)
            orb(points[-1],(5,5,9),PEARL,8,4)
    section('Black cowl')
    shape([(700,56,48),(725,73,58),(748,66,54),(758,56,51)],VELVET,18)
    for i in range(3):
        pipe([(65*sin(a),-54*cos(a),717+13*i+8*sin(a*2+i))
              for a in (j*tau/24 for j in range(24))],8,BLUE if i==1 else NIGHT,6,True)
    section('Bow')
    orb((0,-71,705),(18,27,22),BLUE,10,6)
    for s,side in SIDES:
        def butterfly(t,u):
            return s*(9+t*57),-76-11*sin(pi*t)-4*sin(4*pi*u+t),704+(u-.5)*(28+43*t)+5*t
        sheet(butterfly,5,6,lambda i,j:BLUE if j%2 else VELVET)
        cord(lambda u:butterfly(1,u),7,1.6,OCHRE)
        def end(t,u):
            return s*(13+t*27+(u-.5)*(24+t*17)),-80-7*sin(pi*t)-4*cos(t*5+u*6),698-t*(117+s*18)+14*u*t
        sheet(end,8,4,lambda i,j:BLUE if j%2 else VELVET)
        cord(lambda t:end(t,0),8,2,OCHRE)
        petal(end(.82,.5),11*s,28,5,GOLD)
    for s,side in SIDES:
        section(side+' velvet')
        def robe(t,u):
            # A narrow front overlap closes at the hip. The back opens above both knees.
            a=(-s*.125+.165*t+.225*t**.5)+u*(pi+s*.125-.165*t-.225*t**.5-.29*max(0,(t-.47)/.53))
            w=69+44*min(1,3*t)+44*t**3
            depth=58+36*min(1,3*t)+41*t**3
            drape=(3+6*t)*sin(11*a+.67*t)
            return s*(w+drape)*sin(a),-(depth+drape)*cos(a)+15*t*t,554-485*t+7*sin(a*5)*t
        sheet(robe,14,18,lambda i,j:VELVET if j%3 or i<4 else BLUE)
        section(side+' border')
        for u in (0,1):
            cord(lambda t:robe(t,u),17,1.8,OCHRE)
        cord(lambda u:robe(1,u),22,3,BRONZE)
        section(side+' velvet blooms')
        for rear in (False,True):
            for i in range(2):
                pts=[V(robe(.965-j*.045,1-u if rear else u))+V((0,2.8 if rear else -2.8,0))
                     for j,u in enumerate([.03+i*.05+k*.006+.012*sin(.63*k) for k in range(7-i)])]
                twig(pts,1.85,OCHRE,GOLD,rear)
        section(side+' belt tab')
        orb((s*51,-53,551),(16,5,19),BLUE)
        orb((s*51,-58,551),(8,4,8),gold,8,4)
    section('Setting sun')
    orb((0,110,336),(16,7,17),gold,10,5)
    for j in range(14):
        a=tau*j/14
        petal((12*sin(a),109,336+12*cos(a)),sin(a)*23,cos(a)*23,3.8,OCHRE,True)
