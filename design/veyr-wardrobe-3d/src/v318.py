"""V318 · A Summer Guest at the Hot Spring."""
from elf_river import *


def copper():
    section('Copper crop')
    orb((0,11,858),(47,51,39),HAIR[2],16,8)
    for i in range(15):
        a=tau*i/15
        c='a24a25' if i%2 else HAIR[2]
        pipe([(9*sin(a),-9*cos(a),885),(24*sin(a+.3),-24*cos(a+.3),900+3*sin(i)),
              (45*sin(a),-46*cos(a),876+7*sin(a)),(44*sin(a+.13),-50*cos(a+.13),845+17*cos(a)),
              (42*sin(a+.33),-45*cos(a+.33),820+34*cos(a))],[6,9,10,7,.55],c,6)
    for i in range(-5,6):
        x=i*7
        pipe([(x*.8,41,869),(x+3*cos(i),50,838),(x-4*sin(i),48,810),
              (x,42,779+16*sin(i))],[9,10,9,1],HAIR[2] if i%2 else '9b4220',6)
    for j in range(7):
        x=j*10-30
        pipe([(x,-29,882),(x+8,-46,873+3*sin(j)),(x,-51,864),(x-3,-48,851+3*cos(j))],
             [4,6,4,.3],'9b4220' if j%2 else HAIR[2],5)


def top():
    section('Jacket body')
    shape(TORSO,SKIN[2],28)
    section('Olive top')
    def edge(t,u):
        a=tau*u
        z=587+t*(131-86*max(0,cos(a))**4-32*max(0,-cos(a))**3)
        w,d,x,y=(*b.sample(TORSO,z),0,0)[:4]
        return (w+5)*sin(a),y-(d+6)*cos(a),z
    sheet(edge,8,36,lambda i,j:OLIVE if i not in (0,7) else '8b6933')
    cord(lambda u:edge(1,u),38,2,CORAL)
    section('Top lace')
    for s in (-1,1):
        p=[(s*46,-85,624),(s*58,-85,611),(s*43,-85,601),(s*56,-85,592)]
        pipe(p,2,CORAL)
        orb(p[0],3,b.brass,6,3)
    bloom((-44,-98,653),13,CREAM)
    bloom((-31,-98,636),9,CREAM)
    press('Top lace','Olive top',3)
    section('Neck tie')
    shape([(743,28,30),(751,29,30)],BLACK,16,cap=False)
    for s in (-1,1):
        cord(lambda t:on(TORSO,s*33*t,699+36*t*t,4),9,2.4,b.brass)
    orb((0,-57,699),(10,6,7),JADE)
    section('Neck ribbons')
    for s in (-1,1):
        band([(0,28,748),(s*6,39,735),(s*12,56,701),(s*14,71,676-16*s)],9,3,BLACK)


# The cut runs from the front left hip over the left sandal. Both sides
# of this single sheet remain open to let the entire wrap unroll.
def wrap(t,u,relief=0):
    a=.53-.34*t-u*(5.99-.66*t)
    f=min(1.,t*6.8)
    r=79+36*f+6*sin(14*a+.74*t)*f+3*sin(24*a+3*t)+relief
    z=535-423*t+15*cos(3*a)*t+15*sin(7*a)*t-22*cos(a+.28)*(1-t)**5
    return V((r*sin(a),-(r-13*(1-f))*cos(a),z))


def skirt():
    section('Rose wrap')
    def dye(i,j):
        if i in (0,19) or j in (0,71):return 'd48954'
        if j%5==1:return 'd77b62'
        return CORAL if j%5 else '8d382b'
    sheet(wrap,20,72,dye)
    section('Stem border')
    for u in (.105,.79):
        points=[wrap(.96-.05*i,u+.016*sin(i*.67),4) for i in range(8)]
        pipe(points,2,CREAM,5)
        for i,p in enumerate(points[1:]):
            if i%2:bloom(p,13,CREAM,u>.5)
            else:petal(p,(-1)**(i//2)*15,21,6,FLAX,u>.5)
    section('Cream hip panel')
    def hip(t,u):
        return wrap(.07+t*(.032+.238*sin(pi*u)),.013+.45*u,7)
    sheet(hip,8,38,lambda i,j:('886342' if ((i+j)%6==0 or (i-j)%6==0) and i not in (0,7)
                                else CREAM if i!=7 or j%3 else CORAL))
    section('Gathered band')
    for j in range(3):
        cord(lambda t:wrap(.021*j+(.017+.02*j)*sin(t*pi),t,5),40,6,'a74934' if j!=1 else 'cf6b50')
    section('Hip tie')
    p=wrap(.01,0,9)
    orb(p,12,CORAL)
    for s in (-1,1):
        pipe([p,p+V((s*18,-13,-11)),p+V((s*14,-19,-27)),p,
              p+V((s*13,-34,-37)),p+V((s*18,-40,-77+14*s))],[5,4,4,4,4,2],CORAL,6)


def build():
    start(2)
    copper()
    top()
    arms(2)
    legs(2)
    footwear(2)
    skirt()
