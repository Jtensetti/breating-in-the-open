"""911 · The Northern Fire Lookout. Antlered woman of the Cinderweald."""
from form import *

U = 1.86/913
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
def hands(sign,x,y,t,skin,moon=None):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.72*u-.69*w+3*sin(v*.05)),y+.69*u+.72*w-.11*v,t+v)
    b(hand(0,22), (18.6,12.4,28),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[14.6,15.2,16,14],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-12+i*8.15
        h=34+i*.6
        w=(5.3,5.2,4.9,4.5)[i]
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
    rng=random.Random(911)
    freckle=mat('Oxide flecks','874227',.01,.67)
    skin=mat('Burnished copper skin','945332',.0,.56)
    copper='be721f'; orange='e79c35'; braid='8f4317'; silk='ffbc68'; seam='a75d21'
    base='493a35'; stone='473936'; charcoal='453932'; knee='5c4235'; dark='362422'
    leather='493329'; cognac='674733'; saddle='865c3a'; soles='33251e'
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
    def strap(ps,w,h,c,edge=None,sew=None,out=(0,-1,0)):
        rows=[]
        for i,p in enumerate(ps):
            d=(Vector(ps[min(i+1,len(ps)-1)])-Vector(ps[max(0,i-1)])).normalized()
            v=d.cross(Vector(out)).normalized(); normal=v.cross(d)
            rows.append([Vector(p)+w*x*v*.5+h*y*normal*.5 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        f=[]; k=len(rows)-1
        for i in range(k):
            for j in range(4):
                a=4*i+j; m=4*i+(j+1)%4; f.append((a,m,m+4,a+4))
        f.extend([(0,1,2,3),tuple(range(4*k,4*k+4))])
        mesh([xyz(v) for row in rows for v in row],f,c,False)
        for t in (0,1):
            if edge: l([row[t+2] for row in rows],1.2,edge,5)
            if sew: stitch([row[t+2].lerp(row[3-t],.14) for row in rows],sew,.74)
    def pin(p,r,c=gold): b(p,(r,.45*r,r),c,10,6)
    def portrait():
        def off(p): return (p[0]*.947,p[1]*.986,p[2]*.94+7)
        def b0(p,r,*args): b(off(p),r,*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r,*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # The high brow carries two painted forks above deep-set amber eyes.
        section('Neck and face')
        shape([(98,27,25,0,4),(125,25,26,0,2),(138,24,24,0,1),(154,25,23,0,0),(176,30,31,0,0),(187,39,33,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(30,18,27,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,35,43,0,-7),(130,31,37,0,-12),(136,23.5,30,0,-18),
             (140,16,22,0,-23),(142,9,10,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(4*hill(19,80,14,5)-2.9*hill(17,89,10,6)+
                    6.1*hill(24,100,11,8)+2.7*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+8.84*hill(0,103,6.5,5.3)+
                    9*hill(7,104,4.4,3.4)+1.45*hill(0,106,2,4)+
                    2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                    2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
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
        lip=mat('Vermilion','5c2d23',0,.47)
        lower=mat('Soft coral','8e4835',0,.43)
        cocoa=mat('Coffee','321c18',0,.53)
        iris=mat('Hazel','a75c21',0,.42)
        pupil=mat('Darkest brown','1e1411',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        freckle=mat('Oxide flecks','874227',.01,.67)
        for s in (-1,1):
            b0((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
            b0((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
            l0([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
            b0((42*s,-7,109),2.4,skin,9,6)
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Amber eyes and painted cheek branches')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(6.5,81.6),(10,79.7),(16,76.8),(21.5,76.4),(26.5,78.5),(30,81)]],
              [1.25,2.65,3,2.5,1.25,.25],cocoa,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+21*u
                z=91.6-2.6*u+(v-.57)*7.4*w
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
            for j in range(3):
                l0([lens(.75+.08*j,0,.7),brow(25.5+2.35*j,82.9+j*.56,.74)],[.94,.04],pupil,6)
            for path in [[(16,100),(24,104),(31,101),(38,98)],[(24,105),(28,108),(29,111)],
                         [(29,102),(34,104),(36,106)],[(7,79),(10,71),(15,68),(19,58)],
                         [(11,70),(11,67),(9,64)],[(30,112),(34,110),(36,110)]]:
                l0([brow(x,z,1.05) for x,z in path],[.49]+[.86]*(len(path)-2)+[.23],flax,5,False,2)
            for x,z in [(17,105),(21,108),(33,99),(9,73),(18,65)]:
                b0(brow(x,z,.92),.88,straw,7,4)
        section('Mouth')
        def lips(u,v,top):
            x=(u-.5)*30
            n=abs(x/15)
            z=118+.3*n**2
            w=(sin(pi*u))**.76
            dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    portrait()
    red=mat('Russet wool','a44225',0,.82)
    hem,lining,clay,stalk='86331e','5e271d','bf5531','64261b'
    ecru,cream,beige='d5ae80','f3cf9d','ae855d'
    silver,hair,shade,light='d5bda2','ab9178','705643','f2ddba'
    bark,branch,shoot='583722','835232','9f6840'
    mustard=mat('Saffron harness','d99330',0,.61)
    def block(p,r,c,d=0):
        box(xyz(p),[x*U for x in r],c,d*U)
    def buckle(x,y,t,w,h,c=bronze):
        l([(x+i*w,y,t+j*h) for i,j in [(-.39,-.5),(.39,-.5),(.5,-.4),(.5,.4),(.39,.5),(-.39,.5),(-.5,.4),(-.5,-.4)]],2,c,6,True)
        l([(x-w*.5,y-1,t),(x,y-1,t)],1.43,c)
    def leaf(p,q,w,c,n=(0,-1,0)):
        p,q=Vector(p),Vector(q)
        d=(q-p).normalized()
        u=d.cross(Vector(n)).normalized()
        v=u.cross(d)
        def vane(a,t):
            f=sin(pi*t)**.66+.017
            return p.lerp(q,t)+u*(w*f*sin(a*tau))+v*w*(.37*f*cos(a*tau)+.34*sin(pi*t))
        grid(vane,6,5,c,True,True)
        l([vane(0,i/5) for i in range(6)],.55,straw,4)
    section('Centre parted hair')
    shape([(45,8,13,0,1),(50,27,42,0,8),(63,44,55,0,8),(77,48,46,0,19),
           (99,47,38,0,28),(118,44,33,0,32),(144,52,36,0,33),
           (164,61,42,0,35),(186,65,41,0,33)],hair,36,2,11)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Centre parted hair')
        for j in range(6):
            k=j/5
            path=[(s*2,-49+8*k,64-12*k),(s*16,-48+10*k,57-11*k),
                 (s*(29+2*k),-39+7*k,60-11*k),(s*(36+7*k),-31,76-11*k),
                 (s*(39+6*k),-15,86-13*k),(s*(42+4*k),6,94-15*k),
                 (s*42,41,88-13*k),(s*28,62,92-11*k),(s*3,67,118-3*k)]
            l(path,[2.8,4.1,4.4,4.3,4,4.7,5.1,4.1,3.8],rng.choice([hair,shade,silver]),7,k=3)
            l([(x+s*1.6,y-2 if y<0 else y+2,z-2.8) for x,y,z in path],1.22,light,5,k=3)
        for j in range(6):
            k=j/5
            l([(s*(7+24*k),14,49+5*k),(s*(22+14*k),42,53+7*k),(s*(21+9*k),63,71+6*k),
               (s*(9+11*k),70,91+6*k),(0,68,124)], [5,7,6,5,4],silver if j%2 else hair,7,k=3)
            l([(s*(33+j),-39+j,73),(s*(39+j),-32+j,101),(s*(46+j),-21,121),
                (s*(43+j),-26-j,136),(s*(50+j),-38,168)],[2.5,2.4,2.5,2.1,.24],silver if j%2 else shade,6,k=3)
            l([(s*35,12,83+6*j),(s*(43+j),16,103+6*j),(s*(48+j),27,137+5*j),
               (s*(55+j),0,146+4*j),(s*(49+j),-21,162+2*j)],[4,6,8,8,3],hair if j%2 else silver,6,k=3)
        section(side+' living antler')
        # The crown grows away from each temple. Short front prongs fork
        # independently of the long swept rear tines seen in profile.
        def twig(pts,r):
            l([(s*x,y,t) for x,y,t in pts],r,bark,9,k=3)
            l([(s*(x+.48*w),y-.71*w,t-.15*w) for (x,y,t),w in zip(pts,r)],
              [w*.21 for w in r],branch,5,k=3)
        twig([(23,-35,72),(34,-40,64),(44,-29,51),(47,-11,44),(58,13,35),(69,41,30),(81,67,32)],
              [5.9,5.3,4.8,3.9,3.1,2.2,.53])
        twig([(33,-40,64),(43,-47,53),(48,-47,42),(47,-41,32),(49,-38,26)],[4.5,3.4,2.8,1.7,.26])
        twig([(46,-29,51),(58,-18,46),(69,-8,47),(77,5,44)],[3.3,2.63,1.81,.61])
        twig([(31,-38,66),(45,-29,64),(54,-18,62),(61,-15,56)],[3.71,2.94,1.9,.45])
        twig([(54,5,38),(46,15,34),(40,22,25)],[2.72,1.8,.47])
        twig([(66,33,31),(65,36,23),(66,47,18)],[2.3,1.52,.47])
        twig([(47,-46,42),(39,-48,32),(35,-43,26)],[2.4,1.41,.4])
        section(side+' autumn foliage')
        for i,(p,q) in enumerate([((79,63,32),(89,86,20)),((74,56,31),(79,73,50)),
             ((67,-10,46),(83,-12,37)),((69,-9,46),(78,-15,62)),
             ((47,-42,33),(52,-48,14)),((48,-40,32),(37,-45,10)),
             ((35,-43,27),(22,-44,17)),((66,44,20),(76,55,11)),((42,20,27),(29,21,17))]):
            leaf((s*p[0],p[1],p[2]),(s*q[0],q[1],q[2]+s*1.6),4.8 if i<6 else 3.2,
                 ['e2721c','cb4c11','ef8b2f'][i%3],(s*.57,-1,.42))
    def plait(table,w,turns,back=False):
        z0,z1=table[0][0],table[-1][0]
        get=profile(table)
        for j in range(3):
            pts=[]
            for i in range(53):
                t=i/52
                z=z0+(z1-z0)*t
                x,y=get(z)[:2]
                a=tau*(t*turns+j/3)
                pts.append((x+w*cos(a),y+w*.56*sin(2*a),z))
            l(pts,[w*(.57+.18*sin(pi*i/52)) for i in range(53)],[silver,hair,light][j],7)
            l([(x,y+w*.65*(1 if back else -1),z) for x,y,z in pts],w*.17,light if j==1 else hair,5)
    section('Silver front plaits')
    for s in (-1,1):
        end=301-s*7
        plait([(111,s*40,-10),(141,s*45,-38),(170,s*46,-63),(202,s*47,-94),
          (238,s*48,-106),(264,s*49,-109),(end,s*51,-97)],8.4,2.35)
        for j in (-1,0,1):
            ring(xyz((s*51,-97,end+j*4.4)),9*U,9*U,2.22*U,bronze if j else gold,18)
        for i in range(10):
            a=tau*i/10
            l([(s*51,-97,end),(s*51+6*sin(a),-97+5*cos(a),end+23),
               (s*53+10*sin(a),-93+10*cos(a),end+51),
               (s*55+6*sin(a),-95+5*cos(a),end+72+12*sin(a))],
               [2.4,4,2.5,.23],[silver,hair,light][i%3],6,k=3)
    section('Silver nape plait')
    plait([(100,0,69),(133,0,76),(160,1,93),(195,1,112),(221,0,104),(234,0,97)],10.7,1.91,True)
    section('Work trousers and fly')
    hips=shape([(337,77,62,0,2),(351,82,65,0,3),(373,91,73,0,5),(399,98,78,0,8),
        (431,106,82,0,11),(461,107,84,0,12),(484,95,78,0,10),(508,67,61,0,7),
        (523,30,31,0,4),(527,18,19,0,4)],base,36,2,
        mod=lambda x,y,t,a,d:(x,y,t+(28*max(0,cos(a))**3+6*max(0,sin(a)**2))*max(0,(411-t)/74)))
    for a in (0,-.16,.16,pi):
        l([hips(a,t,1.21) for t in range(354,501,6)],1.82,charcoal)
    stitch([hips(-.1,t,1.61) for t in range(369,499,9)],lace)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' voluminous trouser leg')
        pantrows=[(393,35,49,s*45,3,1),(427,47,63,46*s,8,2.1),(460,52,70,48*s,9,3.8),
            (490,54,71,s*51,6,3.5),(528,56,71,s*54,4,3.7),(560,59,68,s*59,2,3.2),
            (591,58,66,s*60,0,2.8),(612,56,64,s*60,-1,3.2),(633,54,61,s*59,-3,4.7),
            (657,62,66,s*60,-3,4.2),(673,53,56,s*60,-2,4.5),(683,56,61,s*60,2,5),
            (696,52,50,s*60,2,4.8),(707,49,49,s*60,1,6.1),(719,40,44,s*60,1,5.1),
            (732,28,30,s*60,1,3),(752,21,24,s*60,1,1.1)]
        def fold(x,y,t,a,d):
            k=exp(-((t-687)/96)**2)
            v=(4.5*sin(3*a-.073*t)+3.6*sin(5*a+.061*t)+2*cos(9*a-.13*t))*k
            return x+sin(a)*v,y-cos(a)*v,t+k*(6*cos(3*a+t*.064)+7*sin(2*a-t*.078))
        leg=shape(pantrows,stone,28,2,7,fold)
        ps=[leg(s*1.52,t,1.6) for t in range(415,728,8)]
        l(ps,1.23,charcoal,6)
        stitch(ps,cognac,.67)
        for a in (.73,2.11):
            l([leg(s*a,t,1.5) for t in range(433,621,9)],1.2,base,6)
        section(side+' cross stitched kneepad')
        def panel(u,v,d=0):
            return (s*(59+u*24+4*v),-76+7*u*u+6*v*v-d,627+v*24-4*u)
        grid(lambda u,v:panel(u*2-1,v*2-1),8,8,knee)
        for k in (-1,1):
            grid(lambda u,v:panel(k,2*u-1,-21*v),8,1,cognac)
            grid(lambda u,v:panel(2*u-1,k,-21*v),8,1,cognac)
            l([panel(k,j/5) for j in range(-5,6)],2.1,dark)
            l([panel(j/5,k) for j in range(-5,6)],2.1,dark)
            stitch([panel(j/5,k*j/5,1) for j in range(-5,6)],lace,.99,5)
        section(side+' crossed puttees')
        shin=shape([(700,34,32,s*60,1),(728,36,37,s*60,2),(759,32,33,s*60,3),
              (806,24,26,s*60,3),(844,24,24,s*60,1)],leather,24)
        for k in range(7):
            def turn(u,v):
                a=tau*u
                return shin(a,714+16*k+17*v+5*sin(a+.88*k),1.6*sin(pi*v)+1)
            grid(turn,24,4,charcoal if k%2 else leather,True)
            l([turn(i/26,.87) for i in range(26)],1.08,dark,5,True)
        for k in (-1,1):
            l([shin(k*j*tau/15,727+2.35*j,4.3) for j in range(45)],1.89,twine,5)
        section(side+' laced boot')
        bootrows=[(817,27,29,s*60,1,.65),(832,28,30,s*60,0,.9),(849,24,27,s*60,0,1.3),
                 (861,26,27,s*60,-2,1.4),(876,25,27,s*60,-4,1.4),(889,27,33,s*60,-3,1)]
        boot=shape(bootrows,leather,28,2,6)
        for z,r,c in [(817,2.5,cognac),(824,1.4,dark),(864,1.3,cognac)]:loop(boot,z,r,c,1,30)
        def foot(x,y,z):return (s*(60+x-.137*y),y+.137*x,z)
        rows=[(-103,3,904,913,925),(-100,15,897,912,925),(-94,23,890,912,925),(-84,27,885,911,925),
             (-62,29,884,911,925),(-45,27,877,909,922),(-29,25,864,904,916),(-18,24,863,902,913),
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
        grid(upper,26,22,leather,True,True)
        for k in (-1,1):
            ps=[foot(x*k,y,z) for x,y,z in [(21,18,899),(23,11,890),(24,-6,878),(22,-22,886),(25,-30,901)]]
            l(ps,1.1,cognac,6,False,3)
        for v in (.35,.46):
            l([upper((i/24-.5)*.49,v) for i in range(25)],1.23,cognac,6)
        def holes(i,d):
            return foot(12*d,-66+8*i,885-i*7)
        for i in range(6):
            for d in (-1,1):
                b(holes(i,d),3.7,bronze,9,5)
                if i<5:l([holes(i,d),foot(d*4,-65+8*i,877-i*7),holes(i+1,-d)],1.49,lace)
        for d in (-1,1):
            l([holes(5,d),foot(4*d,-33,847),foot(1*d,-35,860),foot(12*d,-37,867),foot(15*d,-37,855),holes(5,d)],
                 1.48,saddle,6,False,3)
        for y in (-40,-56,-72,-88):
            box(xyz(foot(0,y,925)),(46*U,9*U,4*U),soles,U*1.1,(0,0,s*.14))

    section('Quilted undercoat')
    torso=shape([(158,19,19),(178,49,39),(188,68,48),(202,83,56),(221,83,59),
                 (244,75,71,0,-8),(266,78,73,0,-9),(293,74,67,0,-6),
                 (318,67,57,0,-3),(342,71,62),(358,73,64),(383,86,67)],leather,36,2)
    for a in range(-3,4):
        path=[torso(a*.36,z,1.2) for z in range(186,345,8)]
        l(path,1.43,cognac)
        stitch(path,twine,.7,12)
    def tree(point,c,r):
        # The same tapered branching motif is couched at three scales.
        def twig(ps,rr):
            path=[]
            for (x,z),(xx,zz) in zip(ps,ps[1:]):
                for i in range(3):path.append(point(x+(xx-x)*i/3,z+(zz-z)*i/3))
            path.append(point(*ps[-1]))
            l(path,[rr*(1-.83*i/(len(path)-1)) for i in range(len(path))],c,5)
        twig([(0,1),(.025,.69),(-.012,.38),(0,.03)],r*1.14)
        for k in (-1,1):
            for i,(h,w) in enumerate([(.88,.52),(.68,.87),(.46,.79),(.255,.39)]):
                twig([(0,h),(.37*w*k,h-.114),(w*k,h-.214)],r*(1-.13*i))
                twig([(.53*w*k,h-.145),(.61*w*k,h-.215),(.67*w*k,h-.276)],r*.64)
                twig([(.73*w*k,h-.181),(.93*w*k,h-.155)],r*.53)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' long tabard')
        def tab(u,v,h=0):
            return Vector((s*(6+10*v+(36+22*v)*u),-62-23*sin(v*pi*.66)+26*u*u-h,
                           353+(128+(55 if s==1 else 0)-17*u*s)*v))
        grid(tab,14,14,ecru)
        for t in (0,1):l([tab(t,i/14) for i in range(15)],1.85,beige)
        for i in range(18):
            p=tab(i/18,1)
            l([p,p+Vector((.4,-1,4)),p+Vector((1.6,-1,rng.uniform(6,14)))],[1.3,1,.46],cream,4)
        if s==1:tree(lambda u,v:tab(.41+.235*u,.63+.31*v,1.3),cognac,1.37)
        section(side+' sleeve and glove')
        sleeve=shape([(203,16,19,s*63,1),(238,25,32,s*84,4,1.4),(302,27,34,s*100,-7,2),
            (344,28,31,s*112,-18,2.6),(361,24,28,s*118,-31,2.6),(376,27,28,s*124,-41,2.7),
            (393,29,28,s*130,-51,3.1),(404,23,27,s*133,-56,3.4),(416,26,31,s*135,-59,2.7),
            (430,23,28,s*136,-61,2.2),(437,20,20,s*136,-61,1)],
            lambda u,v:hem if v<.4 else beige,24,2,6)
        glove=shape([(423,19,22,s*136,-61),(441,21,22,s*136,-61),(452,18,19,s*136,-63),
                     (466,19,21,s*136,-64),(482,18,18,s*136,-64)],saddle,20)
        for z in (442,450,457):loop(glove,z,1.74,lace,2,25)
        hands(s,135,-66,459,saddle)
        tree(lambda x,z:(s*(143+9*x),-79+6*x,466+29*z),lace,.89)
    section('Cinched belt and gold ties')
    waist=shape([(344,76,69),(348,81,73),(365,83,74),(371,81,72)],cognac,36)
    for z in (347,367):loop(waist,z,2.3,leather,1)
    buckle(0,-79,358,29,20,rim)
    for i,(x,h) in enumerate([(-2,564),(14,487),(28,446),(-64,396),(67,394)]):
        path=[(x,-78+.008*x*x,363),(.94*x,-94+.007*x*x,380),(x+3,-106+.008*x*x,h)]
        strap(path,14 if i!=2 else 17,5,mustard if i<3 else saddle,twine,flax)

    # The long lower cape is open in front. A folded wing on each flank
    # falls behind the gloves, while the central point covers the seat.
    section('Split russet cloak with side points')
    for s,side in [(-1,'Right'),(1,'Left')]:
        seams=[[(16,-72,365),(42,-113,440),(83,-105,563),(117,-81,657),(143,-26,693)],
               [(46,-55,364),(87,-81,452),(123,-53,556),(143,-32,678),(141,11,746)],
               [(69,-31,363),(119,-21,446),(139,10,528),(153,29,598),(162,47,640)],
               [(77,2,364),(126,18,430),(149,32,517),(174,42,567),(145,68,617)],
               [(71,30,364),(105,76,425),(134,78,496),(130,69,564),(115,77,590)],
               [(50,54,364),(86,97,419),(116,95,478),(108,94,510),(107,95,502)],
               [(29,68,364),(49,105,436),(67,106,492),(60,110,547),(50,119,585)],
               [(0,75,364),(0,106,417),(0,118,490),(0,123,562),(0,122,652)]]
        guide=[profile([(i/4,*p) for i,p in enumerate(path)]) for path in seams]
        def lower(u,v,d=0):
            x,y,z=profile([(j/7,*g(v)[:3]) for j,g in enumerate(guide)])(u)[:3]
            a=.25+u*2.89
            r=d+v*(4.6*sin(pi*u*13+.008*z)+1.2*cos(pi*u*22-.016*z))
            return Vector((s*(x+sin(a)*r*(1-u**14)),y-cos(a)*r,z))
        grid(lower,42,22,red)
        grid(lambda u,v:lower(u,v,-4),28,16,lining)
        for f in [lambda u,h:lower(u,1,h),lambda u,h:lower(0,u,h)]:
            grid(lambda u,v:f(u,-4*v),36,1,hem)
            edge=[f(i/42,0) for i in range(43)]
            l(edge,3.8,hem,6)
            stitch([f(i/42,3.8) for i in range(43)],flax,1,8)
        for i in range(43):
            u=(i+.45)/43
            l([lower(u,1,3),lower(u+.004,.981,1.8),lower(u+.009,.956,1.3)],[1.22,1.1,.65],cream,4)
        section(side+' lower mantle')
        def mantlecut(u,v,h=0):
            a=.424+2.35*u
            w=77+96*v**.73+8*sin(v*pi)+8*exp(-((v-.855)/.17)**2)
            z=186+v*(169+125*max(0,sin(a-.21))**8+49*max(0,-cos(a))**4)
            radius=67+50*v**.76
            r=h+v*(4.4*sin(11*a+.45*v)+2.6*cos(18*a-.81*v))
            x=(w+r)*sin(a)**.74
            y=-(radius+r)*copysign(abs(cos(a))**.61,cos(a))-max(0,-cos(a))**3*37*v
            return Vector((s*x,y,z))
        grid(mantlecut,32,14,'913922')
        grid(lambda u,v:mantlecut(u,v,-5),24,12,lining)
        for f in [lambda t,h:mantlecut(t,1,h),lambda t,h:mantlecut(0,t,h)]:
            edge=[f(j/32,0) for j in range(33)]
            grid(lambda u,v:f(u,-4*v),32,1,hem)
            l(edge,3.45,hem)
            stitch([f(j/32,3.44) for j in range(33)],flax,1.02,8)
        section(side+' embroidered shoulder cape')
        def yoke(u,v,d=0):
            a=.607+v*.025+(pi-.607-.025*v)*u
            w=88+76*v**.64
            h=75+39*v
            wr=d+v*(2.45*sin(10*a+.8*v)+1.14*sin(16*a-.96*v))
            return Vector((s*(w+wr)*sin(a),-(h+wr)*cos(a)+29*min(0,cos(a))**3,
               180+v*(74+81*sin(a)**6+18*max(0,-cos(a))**4)))
        grid(yoke,32,14,'ae4826')
        grid(lambda u,v:yoke(u,v,-4),24,10,hem)
        for f in [lambda t,h:yoke(t,1,h),lambda t,h:yoke(0,t,h)]:
            grid(lambda u,v:f(u,-4*v),32,1,hem)
            l([f(i/32,0) for i in range(33)],2.94,hem)
            stitch([f(i/32,3) for i in range(33)],cream,1,8)
        for i in range(33):
            u=(i+.37)/33
            l([yoke(u,1,2),yoke(u+.006,.949,1.3)],1.03,cream,4)
        for a,w in [(.153,.125),(.49,.117)]:
            tree(lambda x,z:yoke(a+w*x,.21+.736*z,2.7),cream,2.04)
        section('Split russet cloak with side points')
    section('Pale ash tree on centre back')
    def ash(x,z):
        return lower(1-.125*abs(x),.31+.64*z-.06*abs(x),2.6)*Vector((1 if x>=0 else -1,1,1))
    tree(ash,cream,2.61)
    section('Folded front opening hood')
    def hood(u,v,d=0):
        a=.1+.39*v+(tau-.2-.78*v)*u
        r=76+17*sin(v*pi)+8*v+4*sin(11*a+3*v)+d
        return Vector((r*sin(a),8-r*cos(a),218-52*v+18*cos(a)+17*sin(v*9+a*2)*.28))
    grid(hood,54,12,hem)
    grid(lambda u,v:hood(u,v,-7),38,8,lining)
    for v in (0,1):
        l([hood(i/54,v,-2.5) for i in range(55)],5.3,clay,6)
    for u in (0,1):
        l([hood(u,i/12) for i in range(13)],3.3,hem,6)
    for k in (-1,1):
        for j in range(3):
            l([(36*k,-8,164+j*6),(23*k,-36,178+j*6),(-3*k,-52,189+j*6),(-25*k,-35,178+j*6)],
              [8,8,6,4],beige if j%2 else ecru,7,k=3)
    section('Gold rescue harness')
    for s in (-1,1):
        path=[(s*x,y,t) for x,y,t in [(4,-92,256),(20,-91,237),(37,-87,215),(52,-78,198),
            (66,-59,187),(72,-32,177),(74,-5,174),(73,24,177),(67,49,188),
            (62,71,205),(59,85,231),(57,119,266)]]
        strap(path[:5],16,6,mustard,twine,straw)
        strap(path[4:9],16,6,mustard,twine,None,(0,0,-1))
        strap(path[8:],16,6,mustard,twine,None,(0,1,0))
        strap([(s*x,y,t) for x,y,t in [(65,-65,191),(74,-57,209),(79,-48,235),
             (78,-43,262),(76,-25,292),(71,-22,329)]],14,6,mustard,twine,None,(s,0,0))
        buckle(s*77,-54,255,16,12)
    strap([(0,-93,249),(0,-94,272),(0,-82,303),(0,-75,337)],23,7,mustard,twine,flax)
    block((0,-99,256),(24,6,14),mustard,2.3)
    buckle(0,-80,332,25,14)
    for z in [317,332]:loop(torso,z,3.4,twine,3)

    # The frame stands clear of the mantle. The berry spray is a separate
    # flexing candidate, held inside the pack's left side return.
    section('Canvas pack')
    pack=shape([(241,54,21,0,121,1),(251,69,32,0,131,1.5),(277,70,37,0,134,1.4),
          (314,72,37,0,134,2),(353,76,38,0,134,2),(382,78,40,0,135,2.7),
          (399,73,34,0,135,1.7),(408,59,25,0,130,1),(412,24,15,0,123)],ecru,36,2,9)
    for a in (1.36,-1.36,2.1,-2.1):
        l([pack(a,t,1.2) for t in range(252,396,8)],1.9,beige,5)
    for z in (273,348):loop(pack,z,3.8,cognac,2)
    for s in (-1,1):
        path=[pack(pi+s*.64,t,4) for t in range(255,399,12)]
        strap(path,14,6,saddle,cognac,None,(0,1,0))
        end=path[-1]
        strap([end,(end[0],end[1]-1,421),(end[0]+s*4,end[1]-10,449)],12,4,saddle,cognac,None,(0,1,0))
        buckle(-s*43,171,343,15,17,bronze)
        for z in (255,268,355):
            b(pack(pi+s*.64,z,7),3.1,bronze,9,5)
    section('Pack flap with tree')
    def flap(u,v,d=0):
        return Vector((u*(54+4*v),145+40*min(1,v*3)**.5-12*u*u+d,239+v*(79-12*abs(u))))
    grid(lambda u,v:flap(2*u-1,v),24,12,cream)
    for k in (0,1):
        l([flap(i/12,k) for i in range(-12,13)],3,beige)
    for k in (-1,1):
        l([flap(k,j/12) for j in range(13)],3,beige)
        b(flap(.74*k,.84,1),3.5,bronze)
    tree(lambda x,z:flap(.61*x,.26+.68*z,2),cognac,2.12)
    section('Berry stems')
    def sprig(points,r):
        l(points,r,bark,8,k=3)
        l([(x-1.6,y-1.2,z) for x,y,z in points],[v*.26 for v in r],branch,5,k=3)
    sprig([(-48,126,287),(-57,132,235),(-68,142,201),(-77,153,161),(-90,161,134)],[5,4.6,4.1,3.1,.91])
    sprig([(-65,139,213),(-79,157,189),(-97,178,160),(-112,186,147)],[3.6,2.5,1.9,.61])
    sprig([(-79,156,159),(-74,161,143),(-75,163,130)],[2.65,2.1,.56])
    sprig([(-66,139,204),(-61,139,173),(-64,138,152)],[2.71,2.27,.8])
    sprig([(-59,136,188),(-52,131,175),(-51,130,158)],[2.37,1.43,.57])
    for p in [(-93,174,166),(-103,181,155),(-61,137,171)]:
        for i in range(5):
            q=Vector(p)+Vector((12*cos(i*tau/5),4*sin(2*i),11*sin(i*tau/5)))
            l([p,q],[1.2,.7],branch,5)
            b(q,3.93,'b94221' if i%2 else '8b2b18',9,6)
