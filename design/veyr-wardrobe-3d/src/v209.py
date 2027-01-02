"""V209. The Card Player in the Tent."""
from elf_men import *

BRICK='983a25'
SAPPHIRE='2f6891'
INDIGO='1d4167'
LILY='fff0cf'


def hat():
    section('Curled cap')
    orb((0,5,852),(47,45,38),LOCKS[1],16,8)
    for s,side in SIDES:
        for i in range(5):
            pipe([(s*9,-45,864),(s*26,-52,868-i*4),(s*51,-27,849-i*2),(s*46,-2,839-i*3)],
                 [4,9,10,3],LOCKS[1] if i%2 else '4d271b',6)
    section('Curls')
    for j in range(-6,7):
        x=j*8
        pipe([(x*.8,26,851),(x,58,838),(x+8*cos(j*2.7),60,815+4*cos(j)),(x-11*sin(1.9*j),63+4*cos(j),789),
              (x+10*sin(3*j),63,765),(x-7*cos(j),73,743),(x+11*sin(j*2.4),77,723+12*cos(j))],
             [8,10,14,13,16,15,4],LOCKS[1] if j%2 else '572918',7)
    section('Hat')
    def edge(t,a):
        r=44+119*t
        return (r*sin(a),-r*.93*cos(a),868+28*t*cos(a)-22*t*sin(a)-15*t**2)
    skin([[edge(t,tau*i/48) for i in range(48)] for t in (0,.25,.6,.84,1)],BRICK,cap=False)
    pipe([edge(1,i*tau/48) for i in range(48)],4,FLAX,6,True)
    shape([(854,54,54),(869,55,53),(881,51,48),(905,46,43),(920,31,34)],
          lambda i,j:WALNUT if i==1 else BRICK,24,
          warp=lambda i,a,x,y,z:(x+i*2,y+2*i,z-.13*x))
    for s,side in SIDES:
        section(side+' coins')
        for j in range(11):
            a=s*pi*(j+.5)/11
            x,y,z=edge(1,a)
            pipe([(x,y,z),(x,y,z-15)],1.9,b.brass,5)
            orb((x,y,z-18),(7,3,8),b.brass,8,4,(0,0,a))
    section('Blue plume')
    def spray(t,w):
        return (21+158*t, -53+36*t+13*w*sin(pi*t), 889+182*t-208*t*t+16*w*sin(pi*t))
    pipe([spray(i/17,0) for i in range(18)],2.3,INDIGO,6)
    for i in range(19):
        for s in (-1,1):
            t=i/21
            pipe([spray(t,0),spray(t+.019,s*.7),spray(t+.066,s)],
                 [2.4,5,.3],SAPPHIRE if i%3 else INDIGO,5)
    pipe([spray(1,0),(182,-15,852),(177,-15,843),(165,-15,842),(160,-15,851)],
         [2.5,2.4,2,1.9,1],SAPPHIRE,5)


def coat():
    rows=[(568,72,61),(590,75,63),(628,86,66),(655,92,69),
          (689,98,61),(709,94,58),(722,72,49),(734,42,37)]
    section('Bolero')
    def front(t,u):
        h=568+166*t
        r,d=b.sample(rows,h)
        a=.37+.12*t+u*(tau-.74-.24*t)
        return (r*sin(a),-d*cos(a),h+9*cos(a)*(1-t))
    sheet(front,9,32,lambda i,j:GOLD if j in (0,31) or i==0 else SAGE)
    for s,side in SIDES:
        section('Lilies')
        bloom((s*61,-72,686),29,LILY,n=8)
        stem(rows,s,49,586,False,FLAX)
        section('Watching eyes')
        for i,(r,h,c) in enumerate([(32,15,SCARLET),(26,11,CREAM),(10,10,RIVER),(5,5,INDIGO)]):
            def eye(t,u):
                a=tau*u
                x=s*(40+t*r*sin(a))
                z=659+t*h*cos(a)+.21*(x*s-40)
                return on(rows,x,z,3+1.6*i,True)
            rim=[b.xyz(eye(t,j/16)) for t in (1,.62,.18) for j in range(16)]
            form.mesh(rim,form._skin(3,16,cap=False)+[tuple(range(32,48))],c)
        section('Back sprays')
        stem(rows,s,34,580,True,RED)
        petal((s*9,70,669),s*41,20,7,FLAX,True)
    for name in ('Back sprays','Lilies'):press(name,'Bolero',2.2)
    section('Waistband')
    shape([(519,69,55),(528,70,56),(546,70,56),(550,69,55)],
          lambda i,j:WALNUT if i==1 else FLAX,20)
    for s in (-1,1):
        pipe([(s*9+13*sin(i*pi/8),-61,533+13*cos(i*pi/8)) for i in range(16)],3,b.brass,6,True)


def build():
    start(1)
    hat()
    sleeves(1,SAGE)
    body(1)
    coat()
    yoke(SAGE,530)
    rows=[(61,56,66,79),(69,55,62,78),(105,47,52,77),(152,35,41,75),(203,29,34,72),
          (241,28,32,68),(259,26,34,65),(275,28,36,64),(295,31,40,61),(322,34,43,59),
          (353,36,46,56),(382,38,47,50),(417,40,50,45),(453,41,53,41),(491,37,48,38),(524,31,39,33)]
    for s,side in SIDES:
        section(side+' leg')
        shape([(z,r,d,s*x) for z,r,d,x in rows],
              lambda i,j:FLAX if not i or j in (5,6) and s>0 or j in (17,18) and s<0 else SAGE,24,
              warp=lambda i,a,x,y,z:(x,y,z+6*sin(5*a+i*.25)*max(0,1-i*.17)))
        shoes(1,s,side)
        section(side+' sleeve lilies')
        for x,z in [(135,501),(102,658)]:
            bloom((s*x,-70,z),15,RED,n=7)
            for i in (-1,1):petal((s*x,-60,z-29),i*13,15,4,RIVER)
        press(side+' sleeve lilies',side+' sleeve')
        section(side+' leg sprays')
        line=[]
        for i in range(21):
            z=77+21*i
            r,d,x=b.sample(rows,z)
            line.append((s*(x+r*.62+5*sin(i)), -d, z))
        pipe(line,2.2,FLAX,4)
        for i,p in enumerate(line[1:-1]):
            if i%5==1:bloom(p,14 if i<5 else 11,RED,n=6)
            else:petal(p,s*14*(-1)**i,17,5,RIVER)
        press(side+' leg sprays',side+' leg')
