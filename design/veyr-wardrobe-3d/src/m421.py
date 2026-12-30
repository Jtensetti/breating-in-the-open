"""421 · The Relay Courier. Tavara. Pattern coordinates follow the painted elevation."""
from form import *

U = 1.76 / 906
def xyz(p):
    return (p[0]*U,p[1]*U,(916-p[2])*U)
def b(p,r,c,n=12,m=7,rot=None):
    if isinstance(r,(int,float)): r=(r,)*3
    ball(xyz(p),tuple(U*t for t in r),c,n,m,rot)
def l(pts,r,c,n=5,cl=False,k=1):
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
            d+=m*(1.53 if t>410 else 1)*(cos(a*folds+.006*t)+.43*sin(a*(folds-2)-.009*t)+.23*sin(a*2*folds-.02*t))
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
def hands(sign,x,y,t,skin,moon=None):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.72*u-.69*w+3*sin(v*.05)),y+.69*u+.72*w-.11*v,t+v)
    b(hand(0,22), (17,10.5,26),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[13,13.7,14,13],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-12+i*8.15
        h=34+i*.6
        w=(4.8,4.7,4.4,4.0)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.75,skin,8,5)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-22,45,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)
    if moon:
        l([hand(10*sin(i*.27),18+9*cos(i*.27),-11.45+2*abs(sin(i*.27))) for i in range(-7,8)],
          [3.05*cos(i*pi/15) for i in range(-7,8)],moon,7)
        b(hand(0,13,-11.2),1.65,moon,8,5)


def build():
    rng=random.Random(421)
    spruce=mat('Green loden','284336',0,.78)
    under=mat('Shadow green','172c24',0,.85)
    pine=mat('Coat edging','41583d',0,.69)
    sage=mat('Scarf','766845',0,.72)
    earth=mat('Scarf shadows','544331',0,.79)
    ochre=mat('Ochre thread','c58b3b',.18,.51)
    gold=mat('Burnished fastenings','d59c45',.68,.31)
    amber=mat('Polished amber','e58b1f',.37,.19)
    silk=mat('Gilt silk','ffcc68',.29,.43)
    ivory=mat('Carved ivory','f5dec0',0,.41)
    edge=mat('Pale ridge','ffefd5',0,.36)
    groove=mat('Etched bone','b38a64',0,.58)
    night=mat('Night violet','372842',0,.6)
    plum=mat('Palm and ears','534065',0,.55)
    star=mat('Stardust','bbbde1',.14,.36)
    ice=mat('Moonstone','40def3',.13,.23)
    black=mat('Pupil recess','0b0913',0,.37)
    tar=mat('Piping','2c2120',.1,.55)
    chestnut=mat('Oiled hide','633b28',0,.59)
    brandy=mat('Saddle tan','885032',0,.55)
    thread=mat('Saddle stitch','b88657',0,.72)
    linen=mat('Breeches','dfc398',0,.77)
    flax=mat('Linen seams','b78d5a',0,.76)
    section('Nape and crown')
    neck=shape([(78,22,25,0,6),(107,24,24,0,5),(132,23,26),
                (151,32,31),(162,37,35),(174,35,37)],night,32,2)
    head=shape([(15,4,5,0,6),(16,12,16,0,6),(21,22,29,0,5),
                (31,32,40,0,6),(44,37,44,0,6),(57,38,45,0,6),
                (71,36,43,0,5),(86,32,38,0,2),(98,29,33,0,-2),
                (110,22,28,0,-6),(117,13,16,0,-14)],night,40,2)
    for s in (-1,1):
        section(('Right' if s<0 else 'Left')+' uncovered ear')
        b((s*33,4,75),(7.7,10,14),night,14,10,(-.23,0,.2*s))
        b((s*39,4,74),(2.2,6.6,10),tar,12,8,(-.27,0,s*.23))
        p=[(s*(39+1.5*sin(a)),4+7.5*sin(a)+2*cos(a),74-11*cos(a)) for a in [i*.31-.8 for i in range(19)]]
        l(p,[.7+1.33*sin(i*pi/19) for i in range(19)],plum,7)
        l([(s*40,1,79),(s*41,6,74),(s*41,4,70),(s*40,1,71)],[1,1.34,1.48,.5],plum,6,False,3)
    section('Stardust')
    for i in range(315):
        a=rng.uniform(0,tau)
        t=rng.uniform(16,112)
        if cos(a)>.59:continue
        p=head(a,t,.07)
        b(p,rng.uniform(.36,1.07) if i%7 else 1.33,rng.choice([star,star,plum,edge,groove]),5,3)
        if i%31==0:
            l([head(a,t+j,.25) for j in [-2.7,0,2.7]],[.16,.85,.16],ivory,5)
            l([head(a+j,t,.25) for j in [-.067,0,.067]],[.13,.87,.13],ivory,5)
    for i in range(67):
        b(neck(rng.uniform(0,tau),rng.uniform(103,159),.1),rng.uniform(.4,.99),star,5,3)

    section('Violet mask seat')
    # The upper and lower parts of the shell share a lip around each almond opening.
    backing=shape([(11,4,4,0,-21),(14,18,14,0,-22),(24,31,20,0,-23),
       (41,41,27,0,-25),(63,43,30,0,-26),(81,39,30,0,-29),(97,32,25,0,-32),
       (114,22,19,0,-37),(126,12,11,0,-43),(131,3,4,0,-46)],tar,36,2)
    for a in (-1,1):l([backing(a*1.52,t,.65) for t in range(16,126,3)],1.8,night)
    section('Ivory mask with open eye slits')
    sculpt=profile([(16,1,-28,3),(18,11,-29,11),(24,21,-30,18),(37,31,-32,26),
             (52,36,-33,30),(66,37,-34,32),(77,35,-35,32),(94,29,-37,27),
             (107,22,-40,22),(120,13,-43,15),(127,6,-47,9),(129,1,-50,3)])
    def face(x,t,d=0):
        w,y,h,*_=sculpt(t)
        u=max(-1,min(1,x/w))
        return x,y-h*sqrt(max(0,1-u*u))-.063*(1-u*u)*h*exp(-(x/7)**2)-d,t
    def rim(q,t,h=0):
        return face(q*sculpt(t)[0],t,h)
    def gap(u):
        v=max(0,min(1,(u-.255)/.553))
        w=sin(pi*v)**.83
        t=85-18*v-2.55*w
        return t-9.9*w,t+7.8*w
    for s in (-1,1):
        for k in (0,1):
            def shell(u,v):
                t=gap(u)[k]
                return rim(u*s,t+(129-t)*v if k else 16+(t-16)*v)
            grid(shell,36,21,ivory)
        def iris(u,v,d=0):
            w=.255+.553*u
            a,z=gap(w)
            return rim(w*s,a+(z-a)*v,d)
        grid(lambda u,v:iris(u,v,-2),26,8,black)
        for k in (0,1):
            grid(lambda u,v:iris(u,k,-2.4*v),26,2,groove)
            l([iris(i/24,k,.25) for i in range(25)],[.48+.65*sin(pi*i/24) for i in range(25)],edge,6)
        b(iris(.45,.55,-1.45),(2.8,2.55,3.8),ice,14,8,(0,0,s*.27))
        b(iris(.437,.46,.49),.79,edge,8,5)
        l([rim(s,j,.1) for j in range(16,130,2)],1.03,groove)
        for i in range(3):
            leaf(lambda x,y,h:face(s*x,y,h*.65),3+i*2,113-i*7,11+i*5,103-i*8,1.4,edge,.85,1.8)
    for j in (0,1):
        w=28-4*j
        for dt,c,r in [(0,groove,1.04),(-1.6,edge,1.53)]:
            l([face(w*i/28,63-16*j+dt-12*sin(pi*abs(i)/40)**.89,1) for i in range(-28,29)],
              [r*(1-abs(i/29)**6) for i in range(-28,29)],c)
    l([face(0,t,d) for t,d in [(61,.6),(70,1.6),(83,2),(95,1.7),(109,.4),(118,.22)]],
      [1.1,2.7,3.8,2.9,1.1,.21],edge,9,False,4)

    section('Travel scarf')
    # Bias folds overlap at the throat and rise above the nape, leaving the ears exposed.
    def scarf(a,v,d=0):
        front=cos(a)
        top=115+28*front+5*front**2+4*sin(3*a)
        bottom=159+13*front+3*sin(a*5)
        z=top+(bottom-top)*v
        rr=3.1*cos(4*pi*v+.68*sin(a*5))+2*sin(a*3+v*5)
        return (51+14*v+2*sin(v*pi)+rr+d)*sin(a),-(52+13*v+rr+d)*front,z
    grid(lambda u,v:scarf(u*tau,v),64,16,sage,True)
    for h,c,r in [(0,earth,3),(.04,ochre,1.54),(.37,earth,2.13),(.67,earth,1.44),(.94,ochre,2),(.99,earth,3)]:
        l([scarf(tau*i/72,h,1) for i in range(72)],r,c,7,True)
    for i in range(24):
        a=tau*i/24
        l([scarf(a+j*.015,.16+.15*sin(j*pi/8),1) for j in range(0,17,2)],1.23,ochre)
        l([scarf(a+j*.015,.8-.10*sin(j*pi/8),1.2) for j in range(0,17,2)],1.44,ochre)
        leaf(lambda x,y,d:scarf(a+.016*x,.49+.018*y,d+1),1,-7,11,5,2.15,ochre,1)
    for s in (-1,1):
        p=[(s*x,y,t) for x,y,t in [(48,42,98),(55,12,114),(53,-29,132),(31,-55,151),(11,-64,164),(-7,-64,169+s*3)]]
        l(p,[6,9,9,9,9,6],sage,12,False,4)
        l([(x+s*3,y-6,t-5) for x,y,t in p],[.5,2,2,2,2,1.4],ochre,6,False,4)


    section('Riding coat')
    def form(x,y,t,a,d):
        # The front panels skim the chest and taper into an offset placket.
        y+=cos(a)**2*max(0,cos(a))*exp(-((t-222)/32)**2)*(3*exp(-(x/13)**2)-3*exp(-((abs(x)-33)/18)**2))
        return x,y,t
    bod=shape([(149,25,29),(155,55,43),(162,82,50),(178,82,52),(195,72,63,0,-6),
             (219,68,69,0,-8),(234,66,68,0,-8),(247,62,63,0,-6),(266,56,52,0,-2),
             (288,51,45),(297,51,46),(306,49,44),(315,52,45),(336,56,50)],spruce,52,2,mod=form)
    for s in (-1,1):
        for a in (.58,2.52):
            def seam(t):return s*(a+(.22 if a<1 else -.16)*((t-301)/147)**2)
            l([bod(seam(t),t,1) for t in range(153,335,4)],1.42,pine)
            l([bod(seam(t)+.019*s,t,1.3) for t in range(153,335,4)],.68,ochre,5)
        l([bod(s*(pi-.785*(1-i/21)),154+2.7*i,.95) for i in range(22)],1.65,pine)
        l([bod(s*(pi-.785*(1-i/21)),157+2.7*i,1) for i in range(22)],.65,ochre)
    l([bod(pi,z,.9) for z in range(154,335,5)],1.32,pine)
    section('Five slanting clasps')
    buttons=profile([(159,.68),(181,.455),(198,.183),(220,-.06),(255,-.27),(290,-.42),(325,-.62)])
    def buttonrow(t,h=0):return bod(buttons(t)[0],t,h)
    l([buttonrow(t,1.4) for t in range(161,329,4)],2.3,under)
    l([buttonrow(t,2.7) for t in range(161,329,4)],.76,ochre)
    for i,t in enumerate([181,198,222,255,290]):
        a=buttons(t)[0]
        def bead(x,z,d=0):
            k=.34+.17*i
            return bod(a+(x*cos(k)+z*sin(k))/(66 if i<3 else 53),t+z*cos(k)-x*sin(k),4+d)
        l([bead(j,0) for j in [-18,-14,0,14,18]],[1.5,3.8,4,3.8,1.5],brandy)
        for u in (-1,1):b(bead(u*14,0,1.6),2.1,silk,9,6)
        for w,h,d,r,c in [(12,7,1.1,2.6,tar),(11,6.6,2.9,1.9,gold),(9.2,5.1,3.6,.9,silk)]:
            l([bead(w*sin(j*tau/26),h*cos(j*tau/26),d) for j in range(26)],r,c,6,True)
        grid(lambda u,v:bead(sin(tau*u)*v*10,cos(tau*u)*v*5.7,3.6+4.3*(1-v*v)),20,6,amber,True)
        b(bead(-3,-2,7.19),(2.3,1,.87),silk,8,5)

    section('Belt and keeper loops')
    def belt(a,t,d=0):
        r=55+.31*(t-313)+d
        return r*sin(a),-(r-6)*cos(a),t+6*cos(a)
    grid(lambda u,v:belt(u*tau,312+22*v),64,4,chestnut,True)
    for z,col,r in [(312,tar,1.85),(315,thread,.78),(331,thread,.78),(334,tar,1.87)]:
        l([belt(i*tau/64,z,1.1) for i in range(64)],r,col,6,True)
    for s in (-1,1):
        grid(lambda u,v:belt(s*(.55+.12*u),309+28*v,3.6),6,4,brandy)
        for u in (.55,.67):
            l([belt(s*u,t,4) for t in [309,318,328,336]],1.2,tar)
        b(belt(s*.46,323,2),1.9,gold,9,6)
    section('Chased belt buckle')
    b((0,-57,329),(24,6,16),brandy,24,12)
    l([(22*cos(tau*j/36),-61,329+15*sin(tau*j/36)) for j in range(36)],2,gold,7,True)
    b((0,-62,329),(20,4,13),ochre,22,10)
    def plate(x,t,h=0):return x,-66+.009*x*x-h,t
    for s in (-1,1):
        leaf(plate,0,335,14*s,324,2.6,silk,2,2*s)
        leaf(plate,1*s,334,12*s,332,1.8,silk,1.5,.4)
        l([plate(0,336),plate(s*3,327),plate(s*7,322)],[.8,1.5,.14],chestnut)
    leaf(plate,0,334,0,320,2.8,silk,1.9)

    section('Cream saddle breeches')
    seat=shape([(318,51,44),(337,57,51),(361,70,60,0,2),(385,76,62,0,5),(406,69,60,0,4),(422,49,48),(433,20,37)],linen,40,2)
    l([seat(0,t,1) for t in range(332,434,2)],1.13,flax)
    for i in range(3):
        l([seat(.55-i*.14-j*.06,355+i*17+j*.94,1) for j in range(14)],.86,flax)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' breeches')
        def wrinkle(x,y,t,a,d):
            k=exp(-((t-631)/37)**2)
            r=k*(2.2*sin(3*a+.26*t)+1.4*cos(2*a-.37*t))
            return x+r*sin(a),y-r*cos(a),t+k*3.1*cos(2*a+.13*t)
        leg=shape([(345,20,29,s*30,2),(380,36,49,s*35,4),(405,40,58,s*39,5),
                  (439,39,57,s*41,4),(480,36,52,s*42,-1),(527,33,45,s*43,-6),
                  (571,29,39,s*44,-8),(594,27,34,s*45,-9),(606,27,33,s*45,-7),
                  (618,26,30,s*45,-6),(626,26,32,s*46,-2),(634,25,30,s*46,-1),
                  (643,27,31,s*47,0),(652,25,32,s*48,1),(668,27,32,s*49,3),
                  (684,28,32,s*50,4),(720,26,29,s*51,6)],linen,30,2,mod=wrinkle)
        l([leg(s*1.53,t,1) for t in range(424,702,5)],1,flax)
        for i in range(3):
            a=s*(.75+i*.15)
            l([leg(a-s*.14*j,606+16*i+j*.8,1) for j in range(11)],
              [.28+.9*sin(pi*j/10) for j in range(11)],flax,5)
        section(side+' boot shaft')
        def crease(x,y,t,a,d):
            w=exp(-((t-820)/39)**2)
            z=t+max(0,(727-t)/45)*13*max(0,-cos(a))**4
            r=w*(2.3*sin(3*a+.27*t)+1.7*cos(2*a-.31*t))
            return x+r*sin(a),y-r*cos(a),z+w*4.4*cos(2*a+.137*t)
        boot=shape([(681,33,37,51*s,4),(687,32,36,51*s,5),(713,32,36,51*s,6),
             (743,30,36,51*s,7),(773,26,30,52*s,5),(787,23,26,52*s,4),
             (796,21,24,52*s,2),(805,23,24,52*s,2),(813,19,21,52*s,1),
             (820,21,22,52*s,0),(827,20,21,52*s,0),(833,21,23,52*s,0),
             (844,21,23,52*s,0),(851,20,21,52*s,0),(859,22,24,52*s,0),(872,20,24,52*s,0),
             (887,20,24,52*s,3)],chestnut,28,2,mod=crease)
        for z,r,c in [(681,2.3,brandy),(683,.8,thread),(687,1.13,tar)]:
            loop(boot,z,r,c,.43)
        for a in (.84,pi):l([boot(s*a,z,.78) for z in range(682,883,5)],.86,brandy)
        l([boot(s*a,706+11*cos(a),.78) for a in [tau*i/48 for i in range(48)]],1.29,brandy,6,True)
        section(side+' riding shoe')
        def foot(x,y,z):return (s*(52+x-y*.114),y+x*.114,z)
        shoe=profile([(-103,3,903,912),(-99,16,898,914),(-90,24,892,916),
                 (-73,27,889,916),(-55,26,881,916),(-37,24,866,910),(-23,22,853,902),
                 (-5,21,846,899),(10,22,853,898),(21,21,865,898),(29,13,879,898),(31,5,893,898)])
        def upper(u,v):
            y=-103+134*v
            w,high,z,*_=shoe(y)
            a=u*tau
            return foot(w*sin(a),y,z-5+(high+5-z)*max(0,cos(a))**.61)
        grid(upper,24,26,chestnut,True,True)
        def welt(u,v):
            y=-103+134*v
            w,high,z,*_=shoe(y)
            a=u*tau
            return foot((w+1.6)*sin(a),y,z-3-3*cos(a))
        grid(welt,20,26,tar,True,True)
        for j in (-1,1):
            l([welt(.25*j,i/36) for i in range(37)],1.42,thread)
            l([foot(j*x,y,z) for x,y,z in [(22,-3,895),(22,0,877),(21,12,866),(17,24,872)]],1.54,brandy,6,False,3)
        grid(lambda u,v:foot(19*sin(tau*u),10-19*cos(tau*u),894+22*v),24,2,tar,True,True)
        l([upper(i/48,.259) for i in range(-12,13)],1.29,brandy)


    # Each skirt is traced from the offset placket to the centre rear seam.
    spread=profile([(323,56,51,1),(342,65,57,3),(364,75,67,4),
                    (386,83,74,5),(414,90,81,6),(451,95,84,7),
                    (505,103,88,9),(561,110,93,13),(624,118,98,15),(693,124,101,17)])
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' split coat skirt')
        def panel_point(a,t,d=0):
            w,q,k,*_=spread(t)
            v=(t-323)/364
            h=d+(1.6*v+.33)*sin(9*a+2.6*v)+1.4*v*cos(5*a+2.7*v)
            return s*(w+h)*sin(a),k-(q+h)*cos(a),t
        def panel(u,v,d=0):
            t=324+v*(291+71*u**1.54+2*sin(3*pi*u))
            n=max(0,(t-339)/276)
            start=.255*s*(1-min(1,n))+.63*n+1.03*n**2.5
            back=pi-.004-.17*max(0,(t-388)/301)
            return panel_point(start+(back-start)*u,t,d)
        grid(panel,38,36,spruce)
        grid(lambda u,v:panel(u,v,-2),28,24,under)
        for u in (0,1):
            grid(lambda x,y:panel(u,y,-2*x),1,50,pine)
            l([panel(u,i/56,0) for i in range(57)],1.9,ochre)
            l([panel(abs(u-.023),i/56,.7) for i in range(57)],.94,pine)
        l([panel(i/52,1,0) for i in range(53)],2,ochre)
        l([panel(i/52,.971,.2) for i in range(53)],1.36,pine)
        for i in range(32):
            l([panel((i+j*.56)/32,.986,.9) for j in (0,1)],.83,silk,5)
        for a,end in [(.57,443),(1.2,545),(2.58,643)]:
            p=[panel_point(a+(.15 if a<2 else -.05)*(t-324)/310,t,1.3) for t in range(324,end,6)]
            l(p,[1.55-j/len(p) for j in range(len(p))],pine)
        section(side+' embroidered swallow')
        # Map both swallows onto their own moving cloth surfaces.
        def bird(x,t,h=0):
            r=spread(t)[0]
            a=pi-asin(x/r)
            return panel_point(a,t,h+1.78)
        def line(path,width,c=gold):
            l([bird(x,z,1.2) for x,z in path],width,c,6,False,3)
        leaf(bird,29,451,56,489,6.6,ochre,1.5,-4)
        line([(30,451),(32,470),(42,481),(55,487)],[1.7,2.1,1.77,.5],silk)
        b(bird(31,451,2.4),(5.4,4.2,5.3),gold,12,8)
        b(bird(30,450,6.6),1.25,black,8,5)
        line([(29,450),(23,451)],[2.5,.25],silk)
        for j in range(5):
            line([(40,461-j*2),(48,442+3*j),(64-2*j,436+2*j),(75-j*4,423+7*j)],
                 [1.32,1.93,1.26,.19],silk if j==0 else ochre)
        for j in range(4):
            leaf(bird,34,457+j,86-j*7,466+j*4,2.04,gold if j else silk,1.76,j*.8+2)
        line([(36,458),(53,465),(69,470),(83,479)],[1.3,1.5,1.1,.19],silk)
        for j in (0,1):
            line([(46,480),(56,490),(66+8*j,508),(64+16*j,523-6*j)],[1.86,1.62,1.06,.22],silk)
        section(side+' riding sleeve')
        def bend(x,y,t,a,h):
            k=exp(-((t-302)/22)**2)
            v=k*(1.9*sin(a*3+.4*t)+.72*sin(a*4-.22*t))
            return x+sin(a)*v,y-cos(a)*v,t+k*3.1*cos(2*a+.21*t)
        sleeve=shape([(162,6,10,s*77,0),(166,13,22,s*78,0),(182,20,29,s*79,-1),
                (202,21,29,s*80,-1),(232,18,26,s*81,0),(266,18,23,s*85,3),
                (286,18,21,s*88,4),(294,19,21,s*89,4),(302,18,20,s*90,4),
                (308,21,22,s*91,3),(321,21,24,s*95,0),(335,21,23,s*100,-2),
                (361,18,21,s*107,-7),(380,17,19,s*113,-10),(398,15,16,s*118,-13),
                (419,14,15,s*122,-16)],spruce,28,2,mod=bend)
        for a in (.96,2.74):
            l([sleeve(s*a,t,.8) for t in range(170,404,5)],1.1,pine)
        section(side+' sprig cuff')
        def cuff(a,v,d=0):
            t=383-19*max(0,cos(a-.41))**5*(1-v)+v*36+4*sin(a)
            x=114+.25*(t-381);y=-11-.11*(t-381)
            r=19.5+3*v+d
            return s*(x+r*sin(a)),y-r*cos(a),t
        grid(lambda u,v:cuff(u*tau,v),36,10,pine,True)
        for v,r,c in [(0,1.65,ochre),(.12,.77,gold),(.85,1.36,gold),(1,2.2,ochre)]:
            l([cuff(i*tau/36,v,.51) for i in range(36)],r,c,6,True)
        for q in (.41,2.02,-1.47):
            def embroidery(x,y,d):return cuff(q+x/21,y/45,d+1)
            l([embroidery(i/12,37-28*i/12,1) for i in range(13)],.92,ochre)
            for d in (-1,1):
                leaf(embroidery,0,33,d*14,22,2.4,gold,1.15,d*1.7)
                leaf(embroidery,0,24,d*9,13,2.15,silk,.92,d*1.5)
            leaf(embroidery,0,15,0,5,2.2,gold,1.55)
        section(side+' forearm and moon hand')
        shape([(405,12,14,s*120,-14),(422,11,13,s*124,-16),
              (435,11,13,s*127,-18),(447,12,14,s*129,-19),(456,11,14,s*130,-21)],night,22)
        hands(s,129,-19,443,night,edge)
        for i in range(52):
            u=rng.uniform(-12,12)
            v=rng.uniform(-12,37)
            d=sqrt(max(.01,1-(u/17)**2-((v-20)/27)**2))*10.5 if v>4 else sqrt(14**2-u*u)
            b((s*(129+.72*u+.69*d+3*sin(v*.05)), -19+.69*u-.72*d-.11*v,443+v),
               rng.uniform(.45,.88),star,5,3)

