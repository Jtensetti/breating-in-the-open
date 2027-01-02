"""Fanfare at the Gate. A crane in a striped bell skirt with three apron drops."""
from bird_women import *

SKIRT='Flowered bell skirt'
PANEL='Cream embroidered apron'
RED='aa2020'
BLUE='213866'
LEAF='2f5a46'
BAND='f8c56d'
BELL=[(235,174,158),(241,174,158),(247,172,156),(252,171,155),(284,166,151),
      (289,165,150),(296,163,148),(330,156,138),(368,147,129),(422,132,117),
      (460,116,104),(500,101,89),(530,83,74),(551,70,62),(562,63,59)]


def bell(a,z,r=0):
    return spot(BELL,a,z,r+(1.4+1.6*max(0,(490-z)/266))*cos(16*a))


def build():
    k=2
    rows=start(k)
    section('Golden crest')
    for j in range(2):
        for i in range(43):
            a=2.22*(i-21)/21+.017*j
            length=71+11*sin(23*a)+5*cos(31*a)-10*j
            pipe([(14*sin(a),23+j*7,833+14*cos(a)),(47*sin(a),58+j*8,834+44*cos(a)),
                  (length*sin(a),77+j*10,836+length*cos(a))],[1,2.1,.37],
                 (GOLD,STRAW,'d48127')[i%3],3)
    section('Cheek rosettes')
    for s,side in SIDES:
        orb((s*34,-4,804),(7,19,23),RED,9,5)
        for i in range(7):
            a=tau*i/7
            orb((s*40,6+12*sin(a),831+12*cos(a)),(10,9,10),RED,7,4)
        orb((s*48,6,831),8,GOLD,8,4)
        section(side+' hair ribbon')
        def ribbon(t,u):
            return s*(14+12*t+(u-.5)*18+3*sin(6*t)),36+43*t+8*sin(5*t)+7*u,833-169*t+7*u
        sheet(ribbon,13,4,lambda i,j:GOLD if j in (0,3) and i%2 else RED)
        section('Cheek rosettes')
    section('Lace collar')
    for j in range(26):
        a=tau*j/26
        z=691+30*abs(sin(a))
        p=spot(rows,a,z,5)
        pipe([spot(rows,a+.126*t,z-10*(1-t*t),6) for t in (-1,-.5,0,.5,1)],2.3,CREAM,4)
        orb(p,(6,6,7),CREAM,6,4)
    section('Laced bodice')
    for s in (-1,1):
        for i in range(4):
            path=[spot(rows,s*(1.1+.44*t),565+17*(i+t),4) for t in (0,.5,1)]
            pipe(path,1.8,GOLD,4)
            pipe([spot(rows,s*(1.1+.44*t),565+17*(i+1-t),4) for t in (0,.5,1)],1.8,GOLD,4)
        for a in (.95,1.58):
            stroke([spot(rows,s*a,h,4) for h in range(562,638,15)],1.6,GOLD,(s,0,0))
    for back in (False,True):
        def path(x,z):return V(on(rows,x,z,4,back))
        stroke([path(0,h) for h in range(561,639,9)],1.8,GOLD)
        for s in (-1,1):
            stroke([path(0,584),path(s*13,607),path(s*25,620),path(s*30,650)],1.9,GOLD)
            for i in range(3):petal(path(s*(8+i*7),597+i*15),s*11,14,4,BAND,back)
            bloom(path(s*30,651),11,RED if not back else CREAM,back,5)
        bloom(path(0,634),17,CREAM if not back else RED,back,6)
    section(SKIRT)
    b.skin([[bell(tau*j/48,z) for j in range(48)] for z,*_ in BELL],
           lambda i,j:BAND if i in (0,2,4,12,13) else LEAF if (j+1)//3%2==0 else RED,
           cap=False)
    section('Flower border')
    for j in range(16):
        a=tau*(j+.5)/16
        for i in range(6):
            t=tau*i/6
            pts=[bell(a+(h*cos(t)-w*sin(t))/165,267+h*sin(t)+w*cos(t),4.6)
                 for h,w in ((1,0),(8,4.2),(14,0),(8,-4.2))]
            form.mesh([b.xyz(p) for p in pts],[(0,1,2),(0,2,3)],BAND if j%2 else CREAM)
        orb(bell(a,267,5.5),4.2,GOLD if j%2 else RED,6,3)
    section(PANEL)
    def embroidery(t,q,h=0):
        u=q*2-1
        z=550-t*(169-25*abs(u)+21*cos(2*pi*u)*t**3)
        return bell(u*(.39+.191*t),z,9+h)
    sheet(embroidery,14,18,lambda i,j:GOLD if i==13 or j in (0,17) else CREAM)
    for s in (-1,1):
        for i in range(4):
            t=.41+.088*i
            stroke([embroidery(t+.13,.5,3),embroidery(t+.06,.5+s*.13,3),
                    embroidery(t,.5+s*.21,3)],[.7,4.6,.33],LEAF)
        p=embroidery(.69,.5+s*.32,4)
        bloom(p,14,RED,False,6)
    for j in range(7):
        a=pi*.2+.31*j
        stroke([embroidery(.44,.5,4),embroidery(.44-.136*sin(a),.5+.123*cos(a),4),
                embroidery(.44-.218*sin(a),.5+.19*cos(a),4)],[1.6,6,.6],RED)
    for i in range(3):
        section('Gold tassel '+str(i))
        p=embroidery(1,.5*i)
        pipe([p,p+V((0,-4,-14))],2.2,GOLD,5)
        orb(p+(V((0,-4,-13))),5,b.brass,7,4)
        for j in range(5):
            a=tau*j/5
            pipe([p+V((0,-4,-16)),p+V((6*sin(a),-6+5*cos(a),-42))],[2.5,4],BAND if j%2 else GOLD,5)
