"""V102. The Steam Valve Cleaner, Skeld Watch."""
from knyt_women import *

OIL='183940'
TAN='926847'
INK_HIDE='3c2a23'
OXIDE='4b382d'
ORANGE='fd7712'
PIPE='e2d5a5'
ROWS=[(428,117,105,0,-6),(462,107,99,0,-6),(490,96,88,0,-5),
      (516,85,79,0,-3),(551,92,86,0,-3),(585,107,99,0,-6),
      (616,109,96,0,-4),(644,90,81,0,-3),(660,66,63,0,0)]
CONTROL=(63,-120,604)
RETURN=(46,-111,546)


def valves():
    section('Fixed grille')
    orb((-26,-104,630),(32,13,31),OXIDE,14,6)
    pinwheel((-26,-116,630),23,b.iron,3)
    for i in range(-2,3):
        w=20-2*i*i
        pipe([(-26-w,-119,630+7*i),(-26+w,-119,630+7*i)],2.2,b.iron,5)
    section('Brass riser')
    pipe([(46,-85,546),(46,-102,546),(66,-97,553),(74,-88,577),(73,-89,602)],
         7,b.brass,8)
    for name,p,r in [('Flow wheel',CONTROL,20),('Return wheel',RETURN,16)]:
        x,y,z=p
        pipe([(x,y+58,z),(x,y+16,z),(x,y+9,z)],[9,9,12],b.brass,9)
        section(name)
        pinwheel(p,r,b.brass,4)
        orb(p,7,b.brass,8,4)
        for i in range(5):
            a=tau*i/5
            pipe([p,(x+r*sin(a),y,z+r*cos(a))],2.7,b.brass,5)
        section('Brass riser')


def legs(s,side):
    section(side+' leg')
    x=70*s
    shape([(49,30,31,x),(111,32,34,x),(168,33,39,x),(190,34,41,x),
           (229,35,43,x),(290,42,49,x),(332,45,51,x),(390,44,55,x),
           (429,39,53,x*.8),(476,34,43,x*.61)],'bc5316',14)
    section(side+' cooling shell')
    shell=[(172,36,43,x),(182,48,57,x),(198,61,72,x),(234,68,82,x),
           (265,61,78,x),(283,60,78,x),(333,65,84,x),(386,66,83,x),(416,60,78,x*.91),
           (441,51,63,x*.81),(468,43,53,x*.69)]
    shape(shell,lambda i,j:ORANGE if (i+j)%3 else 'ffa83a',20,warp=m.wave)
    section(side+' coolant')
    for back in (False,True):
        sign=1 if back else -1
        tube=[(x+s*u,sign*y,z) for u,y,z in [(0,30,187),(3,50,207),(-17,54,248),
              (-15,53,277),(1,57,311),(13,56,350),(13,58,387),(-7,56,418),(-19,41,446)]]
        pipe(tube,8,PIPE,9)
        for j in (1,3,5,7):
            p=V(tube[j])
            d=(V(tube[j+1])-V(tube[j-1])).normalized()
            pipe([p-4*d,p+4*d],10,b.brass,8)
    section(side+' thigh case')
    p=x+43*s
    shape([(277,23,17,p,-61),(286,28,21,p,-60),(347,29,21,p,-59),
           (361,32,23,p,-60),(384,32,23,p,-61)],lambda i,j:OXIDE if i==1 else INK_HIDE,10,.39)
    pipe([(p-23,-84,354),(p+23,-84,354)],3,TAN,5)
    orb((p,-85,364),5,b.brass,6,3)
    section(side+' case strap')
    band([(p,-65,370),(p,-53,411),(s*77,-61,449)],18,6,OXIDE)
    section(side+' boot shaft')
    shape([(39,37,43,x),(68,36,40,x),(84,37,39,x),(131,39,42,x),
           (154,39,43,x),(163,43,47,x),(184,43,47,x)],
          lambda i,j:OXIDE if i<4 else BROWN if j%2 else INK_HIDE,16)
    for j in (-1,1):
        band([(x+j*42,9,139),(x+j*25,-38,119),(x-j*23,-44,67),(x-j*41,-9,45)],19,6,INK_HIDE)
    shoes(1,s,side)


def build():
    start(1)
    tail(1)
    section('Jacket body')
    def edge(a):
        return 73*max(0,-cos(a))**13+53*max(0,cos(a))**15+27*sin(a)**6
    def hem(i,a,x,y,z):
        return x,y,z+edge(a)*max(0,1-(z-428)/118)
    shape([(554,51,48,0,-3),(480,73,67,0,-3),(429,107,95,0,-6)]+ROWS,
          OIL,32,warp=hem)
    section('Coat braid')
    pipe([(117*sin(t),-6-105*cos(t),428+edge(t)) for t in [tau*i/32 for i in range(32)]],
         3,TAN,5,True)
    section('Storm collar')
    shape([(630,69,67),(649,69,68),(671,61,62),(682,65,66)],
          lambda i,j:INK_HIDE if i!=1 else OXIDE,21)
    b.buckle((-9,-70,656),27,21,3)
    b.buckle((0,67,667),26,18,3)
    section('Angular binding')
    for back in (False,True):
        edge=[(-54,458),(-33,504),(-45,555),(9,596),(71,629)]
        band([on(ROWS,x,z,2,back) for x,z in edge],9,4,TAN,out=(0,1 if back else -1,0))
        path=[]
        for a,bp in zip(edge,edge[1:]):
            for j in range(5):
                x,z=V(a).lerp(V(bp),j/5)
                path.append(on(ROWS,x,z,5,back))
        pipe(path,4.8,TAN,6)
    section('Hip harness')
    shape([(420,61,62),(444,83,87),(467,90,84),(484,85,77)],INK_HIDE,16)
    band([on(ROWS,x,461-16*x/99,5) for x in range(-98,99,11)],27,6,OXIDE)
    orb((-60,-104,474),(11,19,17),b.brass,9,5)
    valves()
    section('Vest piping')
    for s,side in SIDES:
        pipe([(s*76,-60,597),(s*77,-54,635),(s*72,-15,655),
              (s*75,22,652),(s*85,50,615)],7.5,INK_HIDE,6)
    for s,side in SIDES:
        section(side+' sleeve')
        shape([(405,20,24,176*s,-16),(441,22,25,169*s,-10),(488,31,34,154*s,-4),
               (527,32,36,142*s),(549,33,37,135*s),(572,36,41,129*s),
               (603,36,42,113*s),(633,32,35,98*s),(652,19,21,88*s)],
              lambda i,j:GREEN if (i+j)%4 else '9c9b36',16)
        section(side+' guard')
        shape([(391,24,29,178*s,-17),(405,26,32,177*s,-16),(426,24,30,175*s,-13),
               (468,34,37,162*s,-5),(498,38,43,152*s,-2),(517,42,46,146*s),
               (525,40,44,145*s)],lambda i,j:INK_HIDE if i%2 else OXIDE,14)
        for i in range(3):
            x=s*(173-10*i)
            z=428+i*33
            band([(x+s*17,-34,z),(x,-47,z),(x-s*26,-36,z)],11,5,TAN)
            orb((x,-50,z),4,b.brass,6,3)
        if s>0:
            section('Wrist gauge')
            orb((195,-24,452),(12,17,18),b.brass,9,5)
        hands(1,s,side)
        legs(s,side)
