"""522 · The Stallion Handler. Stormkin in Tavara.
Portrait adapted from 512, anatomical relief and boot last adapted from 322.
Pattern coordinates follow the painted elevation, negative Y forward.
"""
from form import *

U = 1.905/905
def xyz(p):
    return (p[0]*U,p[1]*U,(926-p[2])*U)
def b(p,r,c,n=12,m=7,rot=None):
    if isinstance(r,(int,float)): r=(r,)*3
    ball(xyz(p),tuple(U*t for t in r),c,n,m,rot)
def l(pts,r,c,n=6,cl=False,k=1):
    rr=r*U if isinstance(r,(int,float)) else [t*U for t in r]
    if k==1: tube([xyz(p) for p in pts], rr, c, n, closed=cl)
    else: curve([xyz(p) for p in pts], rr, c, n, steps=k, closed=cl)
def skinmesh(pts,faces,c):
    mesh([xyz(p) for p in pts],faces,c)

def grid(f,N,M,c,loop=False,seal=False):
    """Sample a sewn cloth panel, or its entire circumference."""
    w=N if loop else N+1
    pts=[f(i/N,j/M) for j in range(M+1) for i in range(w)]
    faces=[]
    colours=[]
    for j in range(M):
        for i in range(N):
            a=j*w+i
            h=j*w+(i+1)%w
            faces.append((a,h,h+w,a+w))
            if callable(c): colours.append(c((i+.5)/N,(j+.5)/M))
    if seal:
        faces.extend([tuple(range(w-1,-1,-1)), tuple(range(w*M,w*M+w))])
        if callable(c): colours.extend([c(0,0),c(0,1)])
    skinmesh(pts,faces,colours or c)
def profile(rows):
    a=[tuple(r)+(0,)*(6-len(r)) for r in rows]
    def get(t):
        if t<=a[0][0]: return a[0][1:]
        if t>=a[-1][0]: return a[-1][1:]
        i=1
        while t>a[i][0]: i+=1
        p,q,r,s=a[max(0,i-2)],a[i-1],a[i],a[min(len(a)-1,i+1)]
        h=r[0]-q[0]
        u=(t-q[0])/h
        w=u*u*(3-2*u)
        j=h*u*(1-u)**2/(r[0]-p[0])
        k=h*u*u*(1-u)/(s[0]-q[0])
        return tuple(q[z]*(1-w)+r[z]*w+(r[z]-p[z])*j-(s[z]-q[z])*k for z in range(1,6))
    return get
def shape(rows,col,n=32,sub=2,folds=0,mod=None):
    sample=profile(rows)
    def point(a,t,d=0):
        rx,ry,x,y,m=sample(t)
        if folds:
            d+=m*(cos(a*folds+.006*t)+.43*sin(a*(folds-2)-.009*t)+.23*sin(a*2*folds-.02*t))
        p=(x+(rx+d)*sin(a),y-(ry+d)*cos(a),t)
        return mod(*p,a,d) if mod else p
    def at(u,v):
        j=min(len(rows)-2,int(v*(len(rows)-1)))
        t=rows[j][0]+(rows[j+1][0]-rows[j][0])*(v*(len(rows)-1)-j)
        return point(tau*u,t)
    grid(at,n,(len(rows)-1)*sub,col,True,True)
    return point
def loop(f,t,r,c,d=0,n=40):
    l([f(tau*i/n,t,d) for i in range(n)],r,c,6,True)
def leaf(f,x,y,xx,yy,r,c,h=1.6,sway=0):
    """A domed stitch with a raised central vein, tapering at both ends."""
    dx=xx-x
    dy=yy-y
    a=max(.001,hypot(dx,dy))
    vx,vy=-dy/a,dx/a
    pp=[f(x,y,.4), f(xx,yy,.35)]
    ff=[]
    for j in range(1,5):
        t=j/5
        w=sin(pi*t)**.86
        X,Y=x+dx*t+vx*sway*w,y+dy*t+vy*sway*w
        for sign,d in [(-1,0),(0,h),(1,0),(0,-.8)]:
            pp.append(f(X+sign*r*w*vx,Y+sign*r*w*vy,.55+d*w))
        for i in range(4):
            i0=2+4*(j-1)+i
            i1=i0+1 if i<3 else i0-3
            ff.append((0,i1,i0) if j==1 else (i0-4,i1-4,i1,i0))
            if j==4: ff.append((i0,i1,1))
    skinmesh(pp,ff,c)
def hands(sign,x,y,t,skin,nails):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.72*u-.69*w+3*sin(v*.05)-max(0,v-41)*.163),y+.69*u+.72*w-.11*v,t+v)
    b(hand(0,22), (19,12,26),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[14,15.7,15,14],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-13+i*8.8
        h=34+i*.6
        w=(5.36,5.21,4.91,4.5)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.75,skin,8,5)
        b(hand(u*1.12-2,h+dl-3,5.79),(w*.63,1.15,3.98),nails,8,5,(.63,0,s*.77))
        l([hand(u*.91,h-2,-4.32),hand(u*.75,h-11,-9),hand(u*.48,h-18,-8.97)],
          [1.71,1.25,.18],skin,6,False,2)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-22,45,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)


def build():
    rng=random.Random(522)
    skin=mat('Warm russet','a65438',.0,.56)
    copper='bb4714'; orange='e17124'; braid='913815'; silk='f39344'; seam='a74717'
    base='9e5e2e'; stone='c0843c'; charcoal='49362e'; knee='4c382a'; dark='292125'
    leather='503027'; cognac='62382d'; saddle='82523d'; soles='33251e'
    lace='bc9058'; hemp='bd8650'; straw='d8aa6d'; flax='eac68b'; twine='94602f'
    gold=mat('Spun gold','f6b960',.57,.35)
    bronze=mat('Aged brass','b37a3f',.57,.38)
    rim=mat('Polished buckle','db9d56',.63,.32)
    def stitch(ps,c,r=.78,step=9):
        for a,bp in zip(ps,ps[1:]):
            a,bp=Vector(a),Vector(bp)
            n=max(1,round((bp-a).length/step))
            for i in range(n):
                link(xyz(a.lerp(bp,(i+.16)/n)),xyz(a.lerp(bp,(i+.69)/n)),r*U,r*U,c,4)

    sun=mat('Citrine silk','daa75b',.13,.45)
    thread=mat('Gilt stems','b57b34',.12,.51)
    felt=mat('Hunting green wool','303923',0,.86)
    lap=mat('Woven edge','45442a',0,.78)
    under='212618'
    fold='262918'
    lily,petal,heart='cd5b29','f39141','963919'
    ginger='bd6241'
    ochre='ebaa87'
    umber='632918'
    cream='f4dfc6'
    ivory='fff0d6'
    pewter='b1917f'
    def portrait():
        def off(p): return (p[0]*1.053,p[1]*1.065-4,p[2]*1.107-29)
        def b0(p,r,*args): b(off(p),r*1.058 if isinstance(r,(float,int)) else [t*1.058 for t in r],*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r*1.058 if isinstance(r,(float,int)) else [t*1.058 for t in r],*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Wider jaw, short nasal bridge and a higher outside brow.
        section('Neck and face')
        shape([(98,32,31,0,4),(125,34,32,0,5),(138,33,31,0,5),(154,35,34,0,4),(171,38,38,0,3),(188,50,43,0,1)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(41,13,23,0,2),(45,27,34,0,2),(53,38,44,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,36.5,43,0,-7),(130,35,38,0,-12),(136,28,31,0,-18),
             (140,19,23,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(6.6*hill(19,82,15,7)-2.9*hill(17,89,10,6)+
                    6.7*hill(24,100,11,8)+-1.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+11.7*hill(0,103,8.5,6.3)+
                    8.6*hill(7,104,5.1,3.4)+1.45*hill(0,106,2,4)+
                    2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                    3.4*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                    1.14*hill(14,115,3.2,3.1))
            return x,y-relief*max(0,cos(a))**.35,z
        head=shape(face_rows,skin,68,2,mod=lambda *args:off(sculpture(*args)))
        spec=profile(face_rows)
        def face(x,z,d=0):
            w,h,_,y,_=spec(z)
            X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
            return X,Y-d,Z
        ear=mat('Warm blush','83412c')
        lid=mat('Rose shadow','883d28')
        lip=mat('Vermilion','713428',0,.47)
        lower=mat('Soft coral','b6664e',0,.43)
        cocoa=mat('Coffee','4c231b',0,.53)
        iris=mat('Hazel','775439',0,.42)
        pupil=mat('Darkest brown','1e1212',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        freckle=mat('Clay fleck','edac84',0,.78)
        for s in (-1,1):
            b0((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
            b0((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
            l0([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
            b0((42*s,-7,109),2.65,skin,9,6)
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Crow lines and walnut eyes')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(5,84),(10,82),(16,80),(22,79),(27,80),(32,83)]],
              [2.1,3.6,4.14,3.3,2.72,.28],cocoa,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+20*u
                z=91.6-2*u+(v-.57)*6.21*w
                return brow(x,z,.85+(1.42+1.24*sin(pi*v))*w+d)
            grid0(lens,16,6,white)
            def disc(t,r,d):
                # The iris follows the curvature of the sculpted eye.
                u=.47+r*sin(t)*.198
                v=.485+r*cos(t)*.488
                return lens(u,v,d)
            grid0(lambda u,v:disc(u*tau,.01+v,.2),17,3,iris,True)
            l0([disc(i*tau/20,.98,.3) for i in range(20)],.44,cocoa,5,True)
            grid0(lambda u,v:disc(u*tau,.01+v*.63,.49),15,3,pupil,True)
            b0(lens(.47-.078*s,.28,.8),.97,white,8,5)
            b0(lens(.47+.09*s,.65,.7),.46,white,6,4)
            l0([lens(i/14,0,.45) for i in range(15)]+[brow(29.5,86.6,.68),brow(31,84.6,.41)],
                [.28+1.15*sin(i*pi/18) for i in range(15)]+[.83,.08],pupil,7)
            l0([lens(i/14,1,.28) for i in range(15)], [.25+.65*sin(i*pi/15) for i in range(15)],lid,6)
            l0([brow(x,z,.45) for x,z in ((9,85.8),(15,83),(20,82.5),(25,83.5),(29,85))],
               [.09,.77,.71,.55,.09],ear,6,False,3)
            for i in range(26):
                x=rng.uniform(22,36)
                z=rng.uniform(94,103)-.023*(x-24)**2
                if i>=13:x,z=rng.uniform(21,35),rng.uniform(75,88)
                if i>=24:x,z=rng.uniform(10,30),rng.uniform(89,96)
                b0(brow(x,z,.71),rng.uniform(.34,1.23),freckle,5,3)
            for path in [[(11,83),(16,81),(24,82)],[(20,96),(26,96),(32,95)],[(6,75),(12,74),(21,73)]]:
                l0([brow(x,z,.61) for x,z in path],[.19,.47,.12],ear,5,False,2)
        section('Crooked smile')
        def lips(u,v,top):
            x=(u-.5)*38
            n=abs(x/19)
            z=118.6-1.6*n**2-1.21*(x/19)**3
            w=(sin(pi*u))**.76
            dz=-(2.3+1.06*exp(-((n-.30)/.17)**2)) if top else 3.78
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(14,117),(17,116.3),(21,114.4)]],[.22,.75,.19],lid,6,False,3)
    portrait()

    section('Close ivory curls')
    # The hair mass stops behind the ears. Short swept locks lie between the horns.
    hair=shape([(15,8,24,0,4),(22,28,42,0,3),(34,42,53,0,1),(43,45,46,0,5),
                (59,46,33,0,25),(76,45,29,0,30),(96,40,25,0,26),(106,29,17,0,22),
                (111,16,13,0,18)],'d2b29a',30,2)
    for j in range(7):
        z=22+12*j
        n=22-j
        for i in range(n):
            a=pi+((i+rng.random()*.7)/n-.5)*(tau if j<2 else 3.64)
            if j<3 and abs(sin(a))>.87:continue
            base_z=z+rng.uniform(-4,4)
            c=rng.choice([cream,'e4c9ac','d5b39a','ebd0bc'])
            def strand(k,d,h):
                t=k/8
                return hair(a+.18*sin(6.6*t+.69*j)+d,base_z+t*19,3.8+3*sin(pi*t)+h)
            path=[strand(k,0,0) for k in range(9)]
            l(path,[2.8,5.6,7.1,7.5,7.3,6.6,5.6,3.5,.4],c,6)
            l([strand(k,.056,6*sin(pi*k/9)) for k in range(9)],[.36,.71,1.36,1.38,1.31,1.24,1.02,.58,.21],ivory,4)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Close ivory curls')
        for i in range(7):
            q=i/6
            path=[(s*x,y,z) for x,y,z in [(7+23*q,-16,28+7*q),(3+26*q,-34,19+7*q),
                     (6+27*q,-47,22+10*q),(13+27*q,-52+8*q,29+17*q),(8+30*q,-55+13*q,39+16*q),
                     (2+32*q,-56+17*q,43+14*q),(5+31*q,-56+16*q,39+13*q)]]
            l(path,[5,6.67,6.77,7.33,4.1,2.52,.46],cream if i%2 else 'dec0a2',7,k=3)
            l([(x,y-4,z-4) for x,y,z in path],[1,1.19,1.54,1.18,.88,.4,.16],ivory,5,k=3)
        for i in range(5):
            l([(s*(x+i),y+3*i,z+3*sin(i)) for x,y,z in [(34,-38,40),(41,-33,47),(39,-29,56),
                        (42,-25,64),(38,-22,73)]],[4.43,5.6,4.8,3.1,.42],cream if i%2 else 'd7b6a1',7,k=2)
        section(side+' ram horn')
        horn=profile([(0,33,-29,46),(.09,42,-30,37),(.22,53,-15,33),(.35,59,15,37),
                      (.49,65,41,57),(.61,66,48,80),(.72,65,36,98),(.82,60,14,106),
                      (.91,54,-7,104),(.97,50,-15,98),(1,47,-17,93)])
        keratin=mat('Hazel horn','835338',.04,.45)
        annulus=mat('Winter grain','482c1a',.07,.6)
        worn=mat('Horn wear','c09263',.09,.49)
        def centre(t):
            x,y,z,*_=horn(t)
            return Vector((s*x,y,z))
        def flank(t,a,d=0):
            vec=(centre(t+.003)-centre(t-.003)).normalized()
            u=vec.cross(Vector((.49*s,-1,.2))).normalized()
            v=vec.cross(u)
            w=(19.4*(1-t**1.99)**.74+.28)*(1+.035*sin(4*a+t*3)+.052*cos(tau*19*t+1.6))
            return centre(t)+(u*sin(a)+v*cos(a))*(w+d)
        grid(lambda a,t:flank(t,a*tau),21,76,keratin,True,True)
        for k in range(19):
            t=(k+.39)/19
            f=(1-t*.68)
            l([flank(t+.005*sin(3*a),a,.09) for a in [i*tau/17 for i in range(17)]],1.58*f,annulus,5,True)
            l([flank(t+.016+.005*sin(3*a),a,.2) for a in [i*tau/17 for i in range(17)]],1.34*f,worn,5,True)
        for j in range(3):
            l([flank(t,j*pi*.66+.7*t,.12) for t in (i/37 for i in range(37))],.62,annulus,5)

    section('Breastbone and abdomen')
    def torso(x,y,t,a,d):
        X=abs(x)
        def hill(u,z,w,h):return exp(-((X-u)/w)**2-((t-z)/h)**2)
        pec=(17.8*hill(29,220,28,28)+12.8*hill(29,239,26,13)-
             6.15*hill(0,222,4.3,38)+5.2*hill(27,180,28,6)-4.3*hill(24,255,28,4))
        belly=sum(13.72*hill(17,z,14.4,13.4) for z in (267,295,323))-3.96*hill(0,290,2.63,44)
        side=8.5*hill(48,306,18,42)+6*hill(22,356,35,20)
        navel=-5*hill(0,343,5,2.4)
        return x,y-(pec+belly+side+navel)*max(0,cos(a))**.45,t
    chest=shape([(143,33,36),(153,40,38),(161,63,41),(172,84,47),(185,94,55),(204,97,57),
           (221,96,60),(239,92,60),(252,88,58),(265,82,56),(280,78,54),(294,75,53),
           (309,71,51),(322,68,51),(338,67,51),(347,67,52),(364,71,54),(375,74,55),
           (392,75,56)],skin,64,3,mod=torso)
    l([chest(i*.026,343+abs(i)*.45,.9) for i in range(-3,4)],[.2,.72,1.2,1.42,1.2,.72,.2],umber,6)
    for s in (-1,1):
        # Flattened sternocleidomastoid relief fades into the collarbone.
        l([(s*x,y,t) for x,y,t in [(29,-17,110),(24,-28,132),(15,-33,150),(7,-36,169),
            (3,-41,179)]],[2.5,4.1,4.2,3.3,.51],skin,7,k=3)
    for i in range(104):
        a=rng.uniform(-.46,.46)
        t=rng.uniform(173,363)
        b(chest(a,t,.29),rng.uniform(.46,1.53),ochre if i%2 else ginger,6,3)
    for s in (-1,1):
        for j in range(5):
            a=s*(.11+.074*j)
            l([chest(a+k*.009,176+3*j+k*1.1,.38) for k in range(6)],
              [.28,.76,.98,.89,.67,.23],ochre,4)
    section('Riding breeches seat')
    hips=shape([(370,75,54,0,3),(389,80,61,0,2),(411,86,67,0,5),(436,90,73,0,8),
                (459,90,71,0,9),(476,79,63,0,7),(484,37,47,0,4),(492,13,26,0,3)],stone,40,2)
    for a in [0,.18,pi]:
        path=[hips(a,t,1.1) for t in range(382,479,4)]
        l(path,1.28,base,6)
        stitch(path,straw,.57)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' laced breeches')
        pantrows=[(393,28,41,42*s,1,.6),(412,37,50,46*s,5,.9),(440,45,62,49*s,8,1.1),
            (469,49,65,50*s,7,1.3),(500,53,64,52*s,5,1.2),(537,50,59,54*s,3,1.2),
            (570,43,50,54*s,0,1.5),(597,37,45,55*s,-3,1.8),(619,37,44,55*s,-5,2.2),
            (632,37,40,57*s,-3,3.6),(648,34,37,60*s,2,2.6),(662,35,36,61*s,4,2.1),
            (678,31,34,63*s,3,1.2),(697,30,31,65*s,3,.8)]
        def fold_knee(x,y,t,a,d):
            k=exp(-((t-638)/39)**2)
            v=(4.6*sin(3*a-.101*t)+3.36*sin(4*a+.071*t))*k
            return x+sin(a)*v,y-cos(a)*v,t+k*(6*cos(3*a+t*.064)+7*sin(2*a-t*.078))
        leg=shape(pantrows,stone,36,3,7,fold_knee)
        for sign in (-1,1):
            l([leg(s*(1.46+sign*.115),z,1.04) for z in range(433,673,4)],1.26,base,6)
        for j in range(13):
            z=439+15*j
            for sign in (-1,1):
                a=1.46+sign*.105
                b(leg(a*s,z,1.5),2.3,bronze,7,5)
                l([leg(a*s,z,2.2),leg(1.46*s,z+6,3.1),leg((2.92-a)*s,z+12,2.2)],1.2,hemp,5)
        path=[hips(s*a,t,1.83) for a,t in [(.6,392),(.67,405),(.76,417),(.99,426),(1.23,448)]]
        l(path,2.32,base,7,k=3)
        stitch(path,hemp)
        section(side+' riding boot')
        bootrows=[(672,36,40,s*64,1,.65),(684,38,43,s*64,0,1.2),(711,39,44,s*65,1,1.1),
             (731,37,41,s*66,2,.8),(758,33,35,s*67,0,.4),(781,29,31,s*68,0,.7),
             (798,26,28,s*69,-1,1.3),(813,27,30,s*70,-2,1.86),(823,24,27,s*70,-1,1.8),
             (835,27,30,s*71,-3,1.7),(849,26,30,s*72,-3,1.3),(869,26,32,s*72,-5,.9),
             (888,26,34,s*72,-6,1)]
        def slope(x,y,z,a,d):
            return x,y,z-8*s*sin(a)*max(0,(710-z)/38)-3*sin(2*a+z*.13)*exp(-((z-818)/25)**2)
        boot=shape(bootrows,leather,30,2,5,slope)
        for a in (.12,1.47,pi):
            path=[boot(s*a,z,1.2) for z in range(675,877,7)]
            l(path,1.33,saddle,5)
            stitch(path,hemp,.58,10)
        loop(boot,674,2.65,saddle,1.28,36)
        def cuff(u,v):return boot(s*u,694+8*v,3.2)
        grid(lambda u,v:cuff(u*tau,2*v-1),32,3,cognac,True)
        for v in (-1,1):
            l([cuff(i*tau/32,v) for i in range(32)],1.62,saddle,6,True)
        l([boot(s*(1.51+x/42),694+z,7) for x,z in [(-9,-7),(-8,-11),(8,-11),(10,-7),(10,9),(8,11),(-8,11),(-9,8)]],2.08,gold,7,True)
        l([boot(s*a,694,8) for a in (1.29,1.34,1.57)],1.44,gold,6)
        for a in (.96,1.16,1.79,1.99):
            b(boot(s*a,694,3.76),1.65,dark,7,5)
        section(side+' welt and heel')
        def foot(x,y,z): return (s*(72+1.12*x-.159*y),1.12*y+.116*x,z-10)
        rows=[(-113,3,904,913,925),(-108,15,897,912,925),(-101,23,890,912,925),(-93,29,885,911,925),
             (-70,31,884,911,925),(-45,27,877,909,922),(-29,25,864,904,916),(-18,24,863,902,913),
             (0,24,871,904,916),(18,24,878,906,917),(26,16,886,907,917),(29,5,893,908,918)]
        def sole(y,w,t,m,h):
            return [foot(x*w,y,z) for x,z in [(-1,m),(-1.04,h-3),(-1,h),(1,h),(1.04,h-3),(1,m)]]
        for j in range(len(rows)-1):
            q=[sole(*row) for row in rows[j:j+2]]
            skinmesh(q[0]+q[1],[(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)]+([(5,4,3,2,1,0)] if j==0 else [])+([(6,7,8,9,10,11)] if j==len(rows)-2 else []),soles)
        for j in (-1,1):
            ps=[foot(j*w,y,m+1) for y,w,t,m,h in rows]
            l(ps,2.2,saddle,6,False,2)
            stitch(ps,lace,.73)
        for y,w in [(-4,22),(10,22),(19,20)]:
            box(xyz(foot(0,y,916)),(w*U*2,15*U,20*U),leather,U*2,(0,0,s*.117))
        def upper(u,v):
            j=min(len(rows)-2,int(v*(len(rows)-1)))
            g=v*(len(rows)-1)-j
            y,w,t,m,h=[a+(bp-a)*g for a,bp in zip(rows[j],rows[j+1])]
            a=tau*u
            return foot(w*sin(a),y,m-(m-t)*max(0,cos(a))**.81+min(0,cos(a))*2)
        grid(upper,24,14,leather,True,True)
        for k in (-1,1):
            ps=[foot(x*k,y,z) for x,y,z in [(21,18,899),(23,11,890),(24,-6,878),(22,-22,886),(25,-30,901)]]
            l(ps,1.1,cognac,6,False,3)
        for v in (.35,.46):
            l([upper((i/24-.5)*.49,v) for i in range(25)],1.23,cognac,6)

    section('Leather belt')
    belt=shape([(367,75,61,0,0),(370,78,64,0,0),(384,82,68,0,1),(399,86,70,0,2)],leather)
    for t in (369,398):
        loop(belt,t,1.86,saddle,.9)
        stitch([belt(i*tau/48,t+(3 if t==369 else -3),1.2) for i in range(49)],hemp,.64)
    for s in (-1,1):
        for a in (.39,.71,.96):
            b(belt(s*a,385,1.6),(3.1,2.3,3.1),bronze,8,6)
        for a in (.62,2.42):
            grid(lambda u,v:belt(s*(a+.094*(u-.5)),368+37*v,3.6),5,7,base)
            for k in (-1,1):l([belt(s*(a+.052*k),367+4*i,4.1) for i in range(11)],1.1,hemp)
    section('Palmette buckle')
    b((0,-69,386),(26,8.2,18.3),bronze,26,12)
    l([(24*cos(a),-73,386+16*sin(a)) for a in [tau*i/36 for i in range(36)]],2.18,gold,7,True)
    def chase(x,y,d):return (x,-69-8*sqrt(max(.02,1-(x/26)**2-(y/18)**2))-d,386+y)
    for s in (-1,1):
        for j in range(3):
            leaf(chase,1*s,10-j*3,s*(10+4*j),-9+5*j,2.16,gold,1.86,-s*3)
    leaf(chase,0,9,0,-12,2.55,gold)

    # The short body and the tall standing collar form one double-sided
    # pattern with an open centre front. The folded hem stops above the belt.
    dims=profile([(135,43,43,31),(154,48,48,34),(162,73,55,37),(174,97,61,39),
            (189,109,68,42),(207,111,74,45),(224,109,81,46),(241,105,82,45),
            (260,99,71,43),(278,92,69,41),(293,86,69,40),(311,82,70,41),
            (326,81,69,43),(343,85,69,47),(358,89,68,51)])
    def edge(t):
        w,r,x,*_=dims(t)
        return asin(x/w)
    def coat(a,t,d=0):
        w,r,*_=dims(t)
        ease=exp(-((t-314)/49)**2)
        d+=ease*(2.5*sin(6*a+.044*t)+1.4*cos(11*a-.079*t))
        c=cos(a)
        y=2-(r+d)*c-13*exp(-((t-228)/36)**2)*max(0,c)**2-3*ease*max(0,c)
        z=t-5*max(0,-c)*max(0,(164-t)/29)-16*max(0,(t-332)/26)*exp(-((pi-a)/.064)**2)
        return Vector(((w+d)*sin(a),y,z))
    def jacket(u,t,d=0):
        g=edge(t)
        return coat(g+u*(tau-2*g),t,d)
    section('Cropped jacket')
    n=48; m=38
    row=2*(n+1)
    vv=[]; ff=[]; cc=[]
    for j in range(m+1):
        t=135+223*j/m
        vv.extend(jacket(i/n,t) for i in range(n+1))
        vv.extend(jacket(i/n,t,-3.3) for i in range(n,-1,-1))
    for j in range(m):
        for i in range(row):
            a=row*j+i
            b0=row*j+(i+1)%row
            ff.append((a,b0,b0+row,a+row))
            cc.append((felt if j>3 else lap) if i<n else thread if i in (n,row-1) else under)
    for k in (0,m*row):
        for i in range(n):
            ff.append((k+i,k+i+1,k+row-i-2,k+row-i-1))
            cc.append(thread)
    skinmesh(vv,ff,cc)
    section('Jacket hem and collar')
    for t,col,r in [(135,thread,2.1),(139,sun,.89),(152,thread,1.43),(155,under,1.38),(354,thread,1),(358,sun,2.22)]:
        l([jacket(i/64,t,.51) for i in range(65)],r,col,6)
    for k in (0,1):
        l([jacket(k,t,.7) for t in range(135,359,3)],2.03,sun,6)
        l([jacket(.011+.978*k,t,1.25) for t in range(135,359,3)],1.26,thread,6)
        stitch([jacket(.006+.988*k,t,1.53) for t in range(135,359,6)],thread)
    l([coat(pi,t,1.21) for t in range(156,358,5)],1.04,fold)
    stitch([coat(pi-.04,t,1.53) for t in range(156,355,7)],thread,.59)
    for i in range(13):
        def collar(x,y,d):return jacket((i+.5+x/16)/13,144+y,d+.25)
        leaf(collar,-6,3,5,-4,1.8,sun,1.22,-1.7)
        leaf(collar,-3,1,7,3,1.36,thread,1.23,1.9)
        b(collar(-5,-2,1.56),1.01,thread,6,3)
    def bloom(f,x,y,r,n=6):
        """One backed flower head with curled, individually veined petals."""
        for i in range(n):
            a=tau*i/n+.16
            u,v=cos(a),sin(a)
            def point(q,w,d):
                return f(x+r*(u*q-v*w),y+r*(v*q+u*w),d)
            for k in (-1,1):
                leaf(f,x,y,x+r*(u-k*.12*v),y+r*(v+k*.12*u),r*.218,lily if k<0 else petal,2.41,k*r*.054)
            l([point(q,w,d) for q,w,d in [(.05,0,1.83),(.29,.006,2.22),(.65,-.033,2.99),(.91,0,1.45)]],.95,heart,5)
            l([point(q,w,d) for q,w,d in [(.08,.02,2.03),(.42,.14,2.6),(.88,.16,2.08)]],.75,sun,5)
        b(f(x,y,2.47),(r*.21,3.8,r*.21),heart,11,7)
        for i in range(n):
            b(f(x+.12*r*sin(tau*i/n),y+.12*r*cos(tau*i/n),5.24),max(.78,.053*r),sun,6,4)
    def spray(f,path,leaves):
        l([f(x,z,1.31) for x,z in path],[1.84-i*1.14/(len(path)-1) for i in range(len(path))],thread,6,k=3)
        for x,t,u,v,w,k in leaves:
            leaf(f,x,t,u,v,w,sun,1.89,k)
            l([f(x,t,1.88),f(.46*x+.54*u,.46*t+.54*v,2.16),f(u,v,.91)],[.51,.72,.16],thread,4)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' saddle flower')
        def back(x,z,d=0):
            return coat(pi-s*x/dims(z)[0],z,d+.32)
        spray(back,[(37,350),(32,333),(23,303),(24,281),(34,258),(44,231)],
            [(30,327,68,341,3.3,4),(24,311,63,325,4.1,4),(23,300,30,272,2.54,-4),
             (23,298,54,277,3.74,-6),(25,284,65,261,4.21,-6),(29,275,44,251,2.64,-2),
             (34,265,76,254,3.54,-5),(37,253,66,245,2.4,-5),(23,297,13,258,2.76,-4),
             (23,310,9,282,3.21,-2),(25,315,14,344,2.57,3)])
        spray(back,[(1.8,218),(7,197),(19,183),(42,175),(64,165)],
            [(8,196,26,168,2.63,-3),(14,188,42,166,3.55,-4),(18,184,59,182,2.66,-3),
             (29,178,61,165,3.67,-3)])
        bloom(back,45,226,28,7)
        section(side+' front sprig')
        def front(x,z,d=0):return coat(s*(edge(z)+x/dims(z)[0]),z,d+.41)
        spray(front,[(13,348),(19,316),(15,287),(22,248),(20,216),(28,188),(44,174)],
             [(14,343,39,336,3.2,-4),(17,334,30,315,3.08,-1.82),(18,321,7,299,2.3,-1.9),
              (17,312,29,292,2.79,3.3),(17,292,8,273,2.6,-2.5),(19,273,34,257,2.2,-2.1),
              (20,265,11,243,2.55,-3),(22,251,34,234,3.5,-1.6),(21,229,11,208,2.3,-2),
              (20,221,35,194,3.23,-3),(24,205,11,185,2.67,-2),(28,192,50,189,2.45,-1.89)])
        for z in (231,278):bloom(front,19,z,9,5)
        section(side+' shoulder piping')
        # Continuous raised braid joins both faces of the shoulder at the top.
        for q in (1,2.14):
            def cordedge(z):
                return q+.06*sin(z*.06)+(.14 if q<1.6 else -.14)*max(0,(z-225)/44)
            l([coat(s*cordedge(z),z,2.5) for z in range(172,272,3)],[2.43*min(1,(274-z)/29) for z in range(172,272,3)],thread,7)
            stitch([coat(s*(cordedge(z)+(.048 if q>1.6 else -.048)),z,1.3) for z in range(174,245,6)],sun,.74)
        l([coat(s*(.955+1.14*i/18),172-6*sin(pi*i/18),2.52) for i in range(19)],2.42,thread,7)
        section(side+' sleeve')
        def wrinkle(x,y,z,a,d):
            k=exp(-((z-331)/34)**2)
            v=(4.51*sin(3*a+.16*z)+1.28*cos(7*a-.1*z))*k
            return x+sin(a)*v,y-cos(a)*v,z+k*6*sin(a*2-.092*z)-4*s*sin(a)*max(0,(z-400)/45)
        sleeve=shape([(182,11,14,103*s,0,.4),(190,22,23,105*s,0,.81),(204,29,31,108*s,0,.8),
            (224,32,39,109*s,1,1.01),(244,30,38,110*s,1,1.3),(256,29,35,111*s,1,1.44),
            (278,33,38,116*s,1,1.5),(299,31,34,121*s,2,1.6),(319,27,31,128*s,3,1.65),
            (331,29,32,s*131,1,2.6),(347,29,33,s*134,0,2.7),(368,30,34,139*s,-5,1.6),
            (389,27,31,s*145,-12,1.33),(411,23,27,s*148,-17,.9),(423,21,24,150*s,-21,.6),
            (438,22,25,s*153,-25,.7),(447,21,24,s*154,-27,.6)],felt,28,3,6,wrinkle)
        l([sleeve(s*2.39,t,1.3) for t in range(218,419,4)],1.1,fold)
        section(side+' outer sleeve vine')
        def vine(x,z,d=0):return sleeve(s*(1.18+x/32),z,d+1.01)
        spray(vine,[(-6,413),(3,385),(11,354),(2,319),(-4,287),(4,252),(16,228)],
              [(-3,411,-24,395,3.26,3.1),(-1,401,25,389,3.37,-3.4),(0,392,-16,366,3.7,-3.1),
               (3,384,29,360,3.49,-4.1),(7,369,-9,340,3.24,-3.7),(10,362,20,333,3.35,-4.6),
               (7,342,-10,322,3.12,-4.8),(3,318,-25,292,4.02,6.45),(-1,306,25,280,3.61,-4.9),
               (-4,286,-21,257,4.15,-3.5),(-4,278,18,249,3.4,-3.9),(1,263,-10,232,3.4,-2.3),
               (5,253,17,225,3.8,-1.8)])
        section(side+' vine cuff')
        def cuff(u,v,d=0):return sleeve(u*tau,412+33*v,4+d)
        grid(cuff,32,5,lap,True)
        for v,c,w in [(0,thread,2.1),(.18,sun,1),(.82,thread,1.19),(1,sun,2.13)]:
            l([cuff(i/32,v,.5) for i in range(32)],w,c,6,True)
        for j in range(10):
            def seed(x,y,h):return cuff((j+.5+x/16)/10,.5+y/32,h+.6)
            leaf(seed,-7,7,5,-6,2.32,sun,1.47,-2.6)
            leaf(seed,-3,2,6,6,1.11,thread,1.12,-1.69)
        section(side+' wrist')
        wrist=shape([(423,17,19,s*151,-23),(442,16,19,154*s,-26),(454,16,18,s*155,-29),
                     (466,15,17,156*s,-30),(477,15,17,156*s,-32)],skin,20,2)
        for i in range(19):
            b(wrist(rng.random()*tau,rng.uniform(446,473),.36),rng.uniform(.6,1.37),ochre,6,3)
        section(side+' hand')
        hands(s,156,-32,464,skin,'d78261')
