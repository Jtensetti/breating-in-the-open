"""The Weaver of Mushroom Baskets. Bound rods with a connected outer rim."""
from horn_seeds import *


RODS=24


def basket(t,a,raise_by=0):
    r=raise_by+2.6*t*sin(6*a)
    x=72+61*t+22*sin(pi*t)
    y=58+45*t+21*sin(pi*t)
    return (x+r)*sin(a),-(y+r)*cos(a),545-t*(155+4*cos(8*a))


def weave():
    section('Upright rods')
    for j in range(RODS):
        a=tau*j/RODS
        pipe([basket(i/6,a,1.3*cos(i*pi)) for i in range(7)],
             [7,9,11,12,13,13,14],('784524','ae6b30','986137')[j%3],5)
    section('Between ribs')
    patch([[basket(i/6,tau*j/RODS,-1) for j in range(RODS)] for i in range(7)],
          lambda i,j:'5d3b20' if j%2 else '64411f',closed=True)
    for i,t in enumerate((.047,.31,.65,1)):
        section('Woven rim' if i==3 else 'Upper bindings')
        pipe([basket(t,tau*j/(RODS*2),9+4*t+2*cos(pi*j)) for j in range(RODS*2)],
             6.3 if i==3 else 3.9,GOLD,6 if i==3 else 4,True)
        section('Cross lashings')
        for j in range(i%2,RODS,2):
            a=tau*j/RODS
            for sign in (-1,1):
                pipe([basket(t+.055*f,a+sign*.076*f,15+4*t) for f in (-1,1)],2.3,LINEN,4)


def apron():
    section('Petal apron')
    def at(t,u,h=0):
        v=2*u-1
        a=v*(.64-.24*t-.10*t*t)
        p=V(basket(t,a,24+h))
        p.z+=t**4*(11+24*abs(v)**.53)
        return p
    sheet(at,10,10,CREAM)
    section('Petal piping')
    for u in (0,1):
        pipe([at(i/10,u,1) for i in range(11)],2,RED,4)
    pipe([at(1,i/10,1) for i in range(11)],2,RED,4)
    vine(lambda x,z:at(.83-z/170,.5+x/126,4),33,60,MOSS,RED)
    for u in (.25,.75):
        bloom(at(.53,u,8),10,RUST)


def build():
    k=2
    portrait(k)
    rows=jacket(lambda i,j:RUST if i<4 else PINE if 7<=i<=11 and min(j,31-j)<8 else SKIN[k])
    weave()
    apron()
    for s,side in SIDES:
        section('Flowered wrap')
        def at(t,u,h=0,back=False):
            x=s*(4+38*sin(2.31*t)+(u-.5)*(28+16*sin(pi*t)))
            if back:x=s*(-41+77*t+(u-.5)*30)
            return on(rows,x,572+150*t,2+h+(3 if s>0 and back else 0),back)
        for back in (False,True):
            sheet(lambda t,u:at(t,u,0,back),12,5,lambda i,j:GILT if j in (0,4) else PINE)
            for t in (.42,.73):
                bloom(at(t,.48,5,back),11,CREAM,back,6)
            leaf(at(.15,.43,4,back),at(.36,.6,3,back),5,MOSS,(0,1 if back else -1,0))
        band([at(1,.5), (s*35,0,722),at(1,.5,0,True)],26,7,PINE,(0,0,1))
        band([on(rows,s*x,z,4) for x,z in [(0,580),(25,573),(42,566),(58,557)]],7,4,MOSS)
        section('Silk streamers')
        plate([(s*3,-69,581),(s*30,-104,531),(s*28,-135,478),
               (s*6,-122,512)],(0,-1,0),3,5,PINE,GOLD)
        bloom((s*19,-119,511),12,CREAM,n=5)
        forearm=sleeve(k,s,side,SKIN[k])
        section(side+' arm threads')
        filaments(forearm,s,481,569)
        filaments(forearm,s,607,679)
        shin=legs(k,s,side)
        section(side+' leg threads')
        filaments(shin,s,111,225)
    section('Flowered wrap')
    orb((0,-57,581),17,PINE)
    b.buckle((0,-75,582),12,15,2)
