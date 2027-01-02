"""Owner of the Lock Stair. Three separately pinned drops of claret silk."""
from shadow_interim import *
import random

CLARET=form.mat('Claret faille','77182a',.13,.37)
WINE=form.mat('Lock red','9c2637',.1,.38)
MERLOT='480f22'
BRASS=form.mat('Chased wave','e3ac56',.69,.32)
PALE='ffd990'
ONX='271e26'


def enamel():
    """Adapt the pierced shell from 441 to this shorter, jewelled brow."""
    from m441 import b,l,grid,shape,skinmesh,mat,U
    rng=random.Random(404)
    skin=mat('Vault violet','302a47',0,.58)
    skinhi=mat('Ear edge','49364b',0,.59)
    night=mat('Velvet shadow','181829',0,.84)
    blue=mat('Cowl piping','48506a',.02,.66)
    copper=mat('Clasp shadow','774622',.56,.36)
    gold=mat('Worn brass','ce9355',.66,.32)
    thread=mat('Flax cord','c2a073',.05,.65)
    seed=mat('Dusted pearl','f4e1b5',.11,.45)
    ivory=mat('Bone porcelain','f6e1bf',0,.46)
    glaze=mat('Lustre glaze','fff0d9',.06,.31)
    bone=mat('Ochre recess','b89168',0,.62)
    eye=mat('Deep well','0c1723',.24,.18)
    water=mat('Pool glass','277c91',.22,.16)
    iris=mat('Daylight turquoise','68edff',.12,.16)
    def dust(p,count,size=1):
        for i in range(count):
            b(p(i),rng.uniform(.32,1.08)*size,(seed,thread,skinhi,blue,gold)[i%5],5,4)
    section('Bare crown and throat')
    neck=shape([(62,24,29,0,9),(83,27,32,0,7),(114,21,24,0,4),(136,22,25,0,3),
              (159,33,33),(178,49,41)],skin,34,2)
    head=shape([(13,6,6,0,4),(16,19,23,0,5),(25,31,37,0,6),(39,38,44,0,6),
                (54,40,47,0,6),(70,39,45,0,3),(80,36,39,0,-1),
                (92,31,32,0,-5),(107,24,26,0,-9),(118,15,21,0,-15),(121,7,10,0,-18)],skin,52,3)
    section('Starlit crown')
    dust(lambda i:head(rng.uniform(.64,5.64),rng.uniform(16,106),.25),194,1.07)
    dust(lambda i:neck(rng.uniform(.81,5.31),rng.uniform(97,134),.2),65,.9)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' ear')
        b((37*s,-2,77),(8,11,14),skinhi,18,11,(.44,-.4*s,0))
        b((s*42,-5,76),(4.1,7.85,10),night,16,8,(.4,-.54*s,.2*s))
        l([(s*(41+4*cos(a)),-5+8*cos(a)+3*sin(a),76-11*sin(a)-6*cos(a))
           for a in [tau*i/30 for i in range(30)]],1.65,skinhi,7,True)
        l([(s*x,y,t) for x,y,t in [(39,-12,84),(44,-8,81),(46,-3,75),(46,-5,72),(44,-7,77)]],
          [1.8,2,2,1.55,.6],skinhi,7,False,4)

    # A curved porcelain cap with two actual almond apertures. Radial eye rims
    # cover the sampled cut edges and meet the recessed glass on the other side.
    section('Mask gasket')
    def edge(a):
        return 36*sin(a)*(1+.19*cos(a)),-32-7*cos(a)+5*sin(a)**2,70-55*cos(a)
    l([edge(i*tau/84) for i in range(84)],4.45,night,9,True)
    def mask(x,t,d=0):
        v=(70-t)/55
        q=x/(36*(1+.19*v))
        f=max(0,1-v*v-q*q)
        ridge=exp(-((t-84)/26)**2-(x/6)**2)
        return x,-32-7*v+5*q*q-31*sqrt(f)-3.4*ridge-d,t
    def at(a,d):
        x,y,t=edge(a)
        return mask(x,t,d)
    n,m=58,50
    def point(i,j):
        a=.018+(pi-.036)*j/m
        return mask(36*(1+.19*cos(a))*sin(a)*sin(pi*(i/n-.5)),70-55*cos(a))
    vs=[point(i,j) for j in range(m+1) for i in range(n+1)]
    faces=[]
    for j in range(m):
        for i in range(n):
            k=j*(n+1)+i
            x,y,t=point(i+.5,j+.5)
            if ((abs(x)-16.7)/8.6)**2+((t-70+.57*(abs(x)-16.7))/5.3)**2<1:continue
            faces.append((k,k+1,k+n+2,k+n+1))
    section('Pierced porcelain mask')
    skinmesh(vs,faces,ivory)
    l([at(i*tau/80,2.1) for i in range(80)],1.9,bone,7,True)
    for side in (-1,1):
        l([mask(side*x,z,.5) for x,z in [(30,77),(28.4,83),(22,94),(13,107),(6,113)]],
          [1.75,1.15,.88,.57,.1],glaze,6,False,3)
    for i in range(3):
        w=33-i*3.1
        z=60-i*8.45
        path=[(w*j/24,z-14.9*(1-(abs(j)/24)**2)**.78) for j in range(-24,25)]
        for dz,c,r in [(2.6,bone,1.26),(0,glaze,2.28)]:
            l([mask(x,t+dz,.86) for x,t in path],[.52+r*(1-(abs(x)/w)**3) for x,t in path],c,7)
    for i in range(48):
        t=rng.uniform(81,115)
        x=rng.uniform(-.74,.74)*37*sqrt(max(0,1-((70-t)/55)**2))*(1+.19*(70-t)/55)
        b(mask(x,t,.3),rng.uniform(.23,.52),glaze if i%2 else bone,5,3)
    section('Inset eyes')
    for s in (-1,1):
        def lens(u,v,h=0):
            x=5.8+22*u
            z=75.7-11.4*u+(v-.5)*16*(max(0,sin(u*pi))**.81)
            return mask(s*x,z,-2+1.6*sin(pi*u)*sin(pi*v)+h)
        grid(lens,26,9,eye)
        for k in (0,1):
            l([lens(j/24,k,1.87) for j in range(25)],2.3,bone,7)
            l([lens(j/24,k,2.6) for j in range(25)],1.33,night,7)
        b(lens(.5,.53), (4.2,1.95,4.52),water,18,9,(0,-.17*s,.39*s))
        b(lens(.5,.53,1.72), (2.18,1,2.75),iris,12,8)
        b(lens(.5-.04*s,.44,2.59),1.09,'ffffff',9,5)
    section('Forehead ruby')
    b(mask(0,30,3),(6,3,9),gold)
    b(mask(0,30,5),(4,2,7),'b01826')
    for s in (-1,1):
        for i in range(2):
            l([mask(s*x,z,1.6) for x,z in [(3,48+i*7),(13,42+i*7),(22,49+i*7),(26,54+i*7)]],1.2,copper)
    return U


def collar():
    section('Sculpted collar')
    for j in range(3):
        def rim(t,u):
            a=.21+(tau-.42)*u
            r=41+12*j+t*(32-j*5)+6*sin(pi*t)+5*sin(4*a+5*t)
            z=707+10*j+t*(56+16*j-45*cos(a))+6*sin(3*a+2*j)
            return r*sin(a),-(r+11)*cos(a)+9,z
        sheet(rim,9,52,lambda i,k:MERLOT if i==0 else CLARET if j!=2 else WINE)
        for t in (0,1):
            cord(lambda u:rim(t,u),52,2.7,MERLOT)
        cord(lambda u:rim(.95,u),52,1.4,BRASS)
        if j==2:
            cord(lambda u:rim(.79+.12*sin(34*pi*u),u),224,1.36,GOLD)
        for u in (0,1):
            cord(lambda t:rim(t,u),16,2.6,BRASS)
    section('Throat fastening')
    pipe([(-21,-85,759),(-13,-64,740),(0,-61,739),(13,-64,740),(21,-85,759)],4,BRASS)
    pipe([(0,-24,712),(0,-61,734),(0,-61,754)],6,MERLOT)
    orb((0,-62,739),(11,6,12),BRASS)
    orb((0,-68,739),6,'c9602e')


def jacket():
    p,f,c,_=form._parts['Dress body']
    c[:]=[CLARET]*len(c)
    section('Gold placket')
    for i in range(7):
        z=551+27*i
        orb(on(TORSO,0,z,2),6,BRASS,11,6)
    for s in (-1,1):
        pipe([on(TORSO,s*9,z,1.2) for z in range(535,725,4)],1.26,GOLD)
        pipe([on(TORSO,s*x,z,1.6) for x,z in [(44,528),(39,551),(36,584),(47,632),
                                          (58,666),(51,691),(39,708)]],2,MERLOT)
        section('Split peplum')
        def peplum(t,u):
            a=s*(.25*t+u*(pi-.25*t))
            r=55+t*56
            z=558-t*(66+28*exp(-((u-.17)/.15)**2))-12*t*cos(a*3)
            return r*sin(a),-(43+61*t)*cos(a),z
        sheet(peplum,10,26,CLARET)
        cord(lambda t:peplum(t,0),12,2.3,BRASS)
        cord(lambda u:peplum(1,u),35,2.2,BRASS)
        cord(lambda u:peplum(.905,u),35,1.1,GOLD)
        for i in range(7):
            cord(lambda t:peplum(.94-.048*sin(t*pi),.02+(t+i)*.04),7,1.1,GOLD)
        section('Gold placket')


def arm(s,side):
    section(side+' fluted sleeve')
    # Bloom out at the elbow, collapse into a small ring over the gauntlet.
    rows=[(488,22,25,147,-28),(504,30,34,152,-23),(518,52,54,157,-15),
          (540,63,62,162,-8),(573,67,65,161,-4),(608,59,61,151,-1),
          (637,49,53,133,2),(655,41,46,116,2),(682,32,36,101,0),
          (705,31,34,90,0),(719,21,24,80,0),(724,9,13,70,0)]
    def at(i,a):
        z,w,d,x,y=rows[i]
        fluting=1+(.11*sin(10*a+i*.51)+.035*sin(16*a-i))*(1 if i<9 else .4)
        return s*(x+w*sin(a)*fluting),y-d*cos(a)*fluting,z-10*sin(a)*sin(pi*i/11)
    skin([[at(i,tau*k/48) for k in range(48)] for i in range(12)],
        lambda i,k:MERLOT if i==0 else WINE if k%5==1 else CLARET)
    section(side+' gold cuff')
    shape([(447,17,21,s*151,-36),(455,18,22,s*151,-36),(482,18,20,s*148,-29),
           (496,24,26,s*147,-28),(503,24,26,s*147,-26)],lambda i,k:BRASS if i in (0,3) else '975425',24)
    for j in range(4):orb((s*150,-55+j*2,457+j*10),3,PALE)


def locks():
    # The centre of each tier rises to a pin on her left rear hip.
    for j in range(3):
        section(['Top lock','Middle lock','Lower lock'][j])
        def panel(t,u):
            a=(1.001+.23*j)+u*(3.44-.43*j)
            q=abs(u-.32)
            xoff=12+4*j+7*(1-t)*j
            flare=1+(.104*sin(17*a+5*t)+.06*cos(8*a-4*t))*t
            width=(81+24*t+9*sin(t*pi))*flare-6*j
            depth=(76+38*t+38*sin(pi*t))*flare
            y0=19+9*j+23*t
            z=519-j*81-t*(115+31*j)+53*exp(-((q/.145)**2))*t-26*t*sin(2*pi*u)**2+15*t*sin(5*pi*u+1.6*j)
            if j==2:z-=t*(103*sin(u*pi)**2+20*sin(5*a))
            return xoff+width*sin(a),y0-depth*cos(a),z
        sheet(panel,24,80,lambda i,k:MERLOT if i==23 else CLARET if j%2==0 else WINE)
        cord(lambda u:panel(1,u),96,2.1,MERLOT)
        cord(lambda u:panel(.97,u),96,1.1,GOLD)
        for u in (0,1):cord(lambda t:panel(t,u),25,2.4,WINE)
        section(['Upper pin','Middle pin','Lower pin'][j])
        x,y,z=panel(.74,.387+.036*j)
        pipe([(x-9,y-12,z+5),(x,y+4,z)],5,BRASS)
        orb((x,y,z),11,BRASS)
        bloom((x,y+8,z),15,PALE,True,7)


def wave():
    # Raised, overlapping breakers follow the right shin and thigh.
    section('Right toll waves')
    for j in range(8):
        def crest(t,r):
            a=-1.24+t*2.9
            h=106+45*j+22*sin(a+.5)+r
            return (-44+36*sin(a),-100,h)
        for r in (-8,-1,6):
            cord(lambda t:crest(t,r),28,1.65,BRASS if r else GOLD)
        x,y,z=crest(.34,6)
        for i in range(5):petal((x+3*i,y,z+1.6*i),11+i*2,12-3*i,2.7,GOLD)
        for r in (8,13):
            cord(lambda t:(x+r*cos(t*5),y,z+14+r*sin(t*5)),26,1.3,PALE)
    press('Right toll waves','Right leg',1.8)


def build():
    b.scale(1.776,897)
    old=enamel()
    for pts,*_ in form._parts.values():
        for i,p in enumerate(pts):
            x,y,z=V(p)/old
            pts[i]=tuple(xyz((x,y,833+.92*(z-853))))
    body(1)
    for s,side in SIDES:
        del form._parts[side+' sleeve']
        if s<0:
            for tag in (' hand',' crescent'):
                pts=form._parts[side+tag][0]
                pts[:]=[(x+29*b.unit,y,z) for x,y,z in pts]
        arm(s,side)
    jacket()
    collar()
    wave()
    locks()
    for s,side in SIDES:
        section(side+' arch shoe')
        def shape_at(y,w,z,r,a):
            return s*(43-y*.127+w*sin(a)),y,max(0,z-r*cos(a))
        shoe=[(-95,3,5,4),(-88,16,10,10),(-61,24,13,12),(-44,25,17,16),
              (-32,24,32,20),(-15,23,48,23),(5,23,62,25),(22,19,66,23),(29,9,67,15)]
        skin([[shape_at(*row,tau*j/18) for j in range(18)] for row in shoe],
             lambda i,j:BRASS if j in (0,17) or i==0 else ONX)
        shape([(0,4,5,s*43,20),(6,5,6,s*43,20),(35,4,6,s*43,17),(54,11,11,s*43,15)],BRASS,12)
        shape([(49,19,22,s*44,4),(67,22,28,s*44,2),(82,22,29,s*44,0)],ONX,18)
        for j in range(6):orb((s*46,-27+5*j,65-7*j),3,BRASS)
