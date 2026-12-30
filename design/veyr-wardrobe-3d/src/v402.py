"""V402. Tea at the Customs House, Merefolk."""
from knyt_women import *

MOSS='53603a'
SAGE='69733e'
JADE='485833'
SAFFRON='ecb054'


def collar():
    section('Wire funnel')
    def edge(t,a):
        r=76+145*t
        z=663+t*(143-120*cos(a))
        return (r*sin(a),17-(r+4)*cos(a),z-46*max(0,cos(a))**3+4*sin(11*a)*t)
    skin([[edge(t,tau*i/40) for i in range(40)] for t in (0,.25,.5,.75,1)],
         lambda i,j:CREAM if j%4 else WHITE,cap=False)
    section('Funnel trim')
    pipe([edge(1,tau*i/40) for i in range(40)],4,b.brass,5,True)
    # Gold cloud arches repeat on the rear and sides of the funnel.
    for j in range(3):
        for i in range(5+j):
            a=pi+(i-(4+j)/2)*.59
            def cloud(t):
                x,y,z=edge(.36+j*.22+.09*abs(sin(t*pi*3)),a+(t-.5)*.49)
                return x+3*sin(a),y-3*cos(a),z
            cord(cloud,9,2.4,HONEY)
    section('Brow stars')
    for s in (-1,0,1):
        bloom((s*34,-43+abs(s)*8,901-8*abs(s)),13,HONEY,n=5)


def kimono():
    section('Jacket body')
    shape([(449,109,91),(509,102,97),(561,117,108),(610,122,109),
           (651,128,112),(685,127,109),(705,105,95),(721,72,61)],MOSS,24)
    section('Brocade folds')
    for j in range(5):
        def row(u,a):
            r=109+11*j+10*sin(pi*u)
            z=548+30*j+u*42+(1 if j%2 else -1)*47*sin(a)
            if j==4:z-=22+18*cos(a)
            return r*sin(a),-(r*.83)*cos(a),z
        skin([[row(u,tau*i/28) for i in range(28)] for u in (0,.2,.77,1)],
             lambda i,k:HONEY if i==0 else CREAM if j==0 else SAGE if j%2 else MOSS,cap=False)
    section('Brocade blossoms')
    for s in (-1,1):
        for back in (False,True):
            for x,z in [(53,663),(89,718),(38,608)]:
                bloom((s*x,(1 if back else -1)*126,z),18,PEARL,back,n=6)
    m.press('Brocade blossoms','Brocade folds')
    section('Under robe')
    shape([(187,113,103),(213,115,106),(330,108,97),(429,107,94),(457,101,87)],JADE,22)
    section('Overlapping skirts')
    def edge(j,t,a):
        hem=193+67*j+16*sin(4*a+j)+11*sin(7*a+j)+40*j*sin(a)*cos(a)
        start=566
        rise=cos(min(pi/2,1.9*max(0,abs(pi-a)-.31)))**11
        z=hem+(start-hem)*t+(560-hem)*rise*(1-t)
        r=103+9*j+(566-z)*.13+8*sin(7*a+j*.08)
        return r*sin(a),-(r-8)*cos(a),z
    for j in range(3):
        skin([[edge(j,t,tau*i/32) for i in range(32)] for t in (0,.14,.4,.7,1)],
             [MOSS,CREAM,SAGE][j],cap=False)
        pipe([edge(j,0,tau*i/32) for i in range(32)],3,SAFFRON,5,True)
    section('Lotus')
    for back in (False,True):
        for x,z,r in [(-49,425,31),(57,340,19),(-64,301,21)]:
            reed((x,(1 if back else -1)*145,z),r,CREAM if z>380 else HONEY,back)
    m.press('Lotus','Overlapping skirts')


def build():
    start(4)
    collar()
    kimono()
    tail(4)
    section('Tassel setting')
    pipe([(55,72,534),(66,111,534)],12,b.brass,8)
    orb((66,111,534),(18,15,20),b.brass,9,5)
    section('Ivory tassel')
    pipe([(66,112,535),(76,137,511),(80,154,471)],5,b.brass,6)
    orb((80,154,467),14,b.brass,8,4)
    for i in range(10):
        a=tau*i/10
        pipe([(80,154,466),(83+15*sin(a),162+14*cos(a),439),
              (89+21*sin(a),172+21*cos(a),346+3*sin(a*3))],[6,7,9],CREAM,6)
    for s,side in SIDES:
        section(side+' leg')
        x=s*55
        shape([(86,27,34,x),(119,32,38,x),(165,37,42,x),(208,35,43,x),
               (245,36,47,x),(298,40,52,x),(372,44,55,x),(444,40,53,x),
               (487,38,47,x)],lambda i,j:JADE if i!=1 else BRONZE,14)
        shoes(4,s,side)
        section(side+' sleeve')
        shape([(481,20,22,s*166,-20),(504,21,24,s*164,-20),(553,27,32,s*149,-9),
               (591,30,36,s*137,0),(616,28,34,s*128,0),(679,28,37,s*104,0)],
              GREEN,14)
        # Split the outer face below the wrist. The hand can come forward
        # while the train of organza continues nearly to the shoes.
        section(side+' organza')
        def sheer_edge(t,u):
            a=tau*u
            x=112+72*t+16*sin(t*pi)
            r=46+16*sin(t*pi)+6*sin(a*5+5*t)
            cutoff=max(0,cos(a))**2
            y=-5+51*t-r*cos(a)-22*sin(t*pi)
            z=673-t*(529-341*cutoff)+19*sin(a*3+t*4)*t
            return (s*(x+r*sin(a)),y+7*t,z)
        skin([[sheer_edge(t,j/24) for j in range(24)] for t in (0,.21,.4,.59,.79,.92,1)],
             lambda i,j:CREAM if j%4 else WHITE,cap=False)
        section(side+' sheer piping')
        pipe([sheer_edge(1,j/24) for j in range(24)],2.8,HONEY,5,True)
        hands(4,s,side)
