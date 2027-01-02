"""841 · Envoy of the Bellfounders. A foundry bell hangs from the right shoulder.
The head and paw studies adapt the cold-store bear to an older grey coat.
"""
from form import *
from v108 import xyz,rot,at,sph,blk,seg,pipe,circle,disc,surround,skin,shape
from v214 import surface,params

wine,plum,madder,violet='742b42','58273d','8c3d4c','33273f'
oldgold,flax,ivory,honey='b77b45','e4c28a','ffe6ba','ce9355'
fur,amber,cinnamon,shade,brown='967868','b49681','c6a792','5e4639','765a4d'
wheat,sand,gold,lip='b79a83','dbc0a0','ccb299','342324'

def anatomy():
    rng=random.Random(841)
    eye=mat('Dark glass','261513',.08,.14)
    claw=mat('Horn','2f201e',.05,.32)
    def lock(p,axis,width,length,c,depth=.68,normal=None):
        d=Vector(axis).normalized()
        u=d.cross(Vector(normal) if normal else Vector((p[0],p[1],0)).normalized()).normalized()
        v=d.cross(u)
        p=Vector(p)
        rows=[]
        for t,k,q in [(0,.25,0),(.28,1,-.28),(.65,.72,-.34),(1,.05,-.86)]:
            a=p+t*length*d+width*q*v
            rows.append([a+width*k*(cos(j*tau/6)*u+sin(j*tau/6)*depth*v) for j in range(6)])
        skin(rows,c,6)
    section('Bear head and ruff')
    shape([(701,56,63,0,3),(735,78,74,0,0),(774,80,74,0,-1),(791,77,77,0,-2),
           (804,77,78,0,-2),(822,72,75,0,-4),(839,65,68,0,-7),(856,59,61,0,-5),
           (867,54,55,0,-2),(878,45,46,0,0),(886,28,30),(889,8,11)],fur,40,wr=.022,f=13)
    for z,rx,ry,count,l in [(766,78,73,36,37),(790,75,71,39,42),(807,74,74,42,37),(821,71,73,37,35),(834,65,69,34,32),(846,58,64,33,24),(859,55,57,32,24),(873,42,45,24,17),(882,29,30,18,14)]:
        for i in range(count):
            a=tau*(i+rng.random()*.54)/count+.03*z
            x=rx*sin(a); y=-ry*cos(a)-4
            if y<-33 and abs(x)<(28 if z<838 else 36): continue
            c=rng.choice([brown,fur,'ae9687','927465',amber if z>813 else fur])
            w=rng.uniform(5.3,8.5)
            lock((x,y,z+rng.uniform(-2,3)),(.19*sin(a)+rng.uniform(.055,.31)*copysign(1,x),.33-.22*cos(a),-1),w,l*rng.uniform(.8,1.3),c)
    for i in range(30):
        x=rng.uniform(-28,28); y=-76-6*cos(x*.055); z=rng.uniform(786,804)
        lock((x,y,z),(x*.018,-.22,-1),rng.uniform(4.5,8),rng.uniform(17,29),rng.choice([brown,shade,fur,amber]))
    section('Muzzle and nose')
    # Elliptical sections running along the snout, with narrower bridge and jowls.
    def snout(rows,c,n=28):
        skin([[Vector((sin(a*tau/n)*w,y,z-d*cos(a*tau/n))) for a in range(n)] for y,z,w,d in rows],c,n)
    snout([(-50,818,35,31),(-70,820,34,28),(-88,816,31,24),(-107,816,25,19),(-117,814,17,14),(-120,815,7,9)],wheat)
    snout([(-48,832,31,34),(-65,832,26,25),(-87,831,23,22),(-104,830,24,20),(-119,830,21,15),(-126,831,14,9),(-129,832,6,6)],gold)
    for s in (-1,1):
        sph((s*11,-111,818),(14,16,11),sand,18,10,(0,.12*s,0))
        pipe([(0,-126,813),(s*9,-126,809),(s*19,-119,808),(s*26,-108,812),(s*31,-91,817)],[1.6,1.9,1.7,1.4,.4],lip,7,3)
        for k in range(6):
            x=s*(9+k%3*3.1); z=822-4*(k//3)-k%3*.65
            sph((x,-126.5+(k%3)*.65,z),.87,amber,7,4)
        for k in range(12):
            q=rng.uniform(0,1)
            lock((s*(22+q*7),-108+q*28,814+rng.random()*14),(s*.45,.68,-.65),3,13,rng.choice([wheat,gold,'bd997b']))
    shape([(819,3,4,0,-126),(824,10,7,0,-127),(833,15,10,0,-127),(840,15,9,0,-126),
           (843,11,7,0,-125),(844,6,5,0,-124)],mat('Satin nose','392929',0,.32),22,.86)
    for s in (-1,1):
        sph((s*8,-135,833),(4.5,2.4,5.1),'1a1011',14,8,(.1,s*.57,0))
        pipe([(s*3,-135,842),(s*9,-135,840),(s*14,-132,838)],[.4,1.1,.2],'694c41',6,3)
    pipe([(0,-131,828),(0,-129,820),(0,-126,812)],1.2,lip,6)
    section('Eyes and brows')
    for s in [-1,1]:
        p=(s*23,-65,847); e=(0,0,s*.35)
        def face(x,y,z): return at(p,e,(s*x,y,z))
        sph(face(1,1,-.5),(19,10,15),brown,19,12,e)
        sph(face(.5,-3,1),(12,9.5,9),shade,18,10,e)
        sph(face(0,-6,0),(8.2,7.3,7.9),eye,18,11,e)
        sph(face(-1,-11,0),(5,3.8,5.7),mat('Chestnut iris','986548',0,.2),15,9,e)
        sph(face(-2,-13,0),(3.8,2.3,4.7),'1c1010',13,9,e)
        sph(face(-3,-15,2.5),1.25,'ffeacf',9,6)
        pipe([face(*v) for v in [(-11,-9,-1),(-7,-12,4),(-1,-11,7),(7,-11,5),(12,-9,0),(17,-7,0)]],[.5,1.7,2.4,2.4,1,.2],shade,7,3)
        pipe([face(*v) for v in [(-11,-9,-1),(-5,-11,-5),(2,-11,-6),(8,-10,-4),(12,-8,-1)]],[.4,1.5,2,1.7,.3],cinnamon,7,3)
        pipe([face(*v) for v in [(-14,-4,4),(-8,-5,10),(0,-4,13),(11,-3,10),(21,0,5),(27,6,1)]],[1,4,5,6,4,.2],amber,8,3)
        for j in range(9):
            lock(face(3+j*1.35,-6-j*.2,-10+j*2),(s,.75,-.55),2.5,14,rng.choice([fur,amber,cinnamon]),normal=(s*.45,-1,.1))
    section('Rounded ears')
    for s in [-1,1]:
        p=(s*49,-13,877); e=(0,s*.32,s*.49)
        def ear(x,y,z): return at(p,e,(x,y,z))
        sph(p,(20,15,22),fur,18,11,e)
        sph(ear(0,-10,0),(15,6,17),shade,14,9,e)
        sph(ear(0,-15,0),(9,2,12),'50372d',14,9,e)
        surround(ear(0,-8,0),15,17,4,amber,e)
        for j in range(24):
            a=tau*j/24
            lock(ear(14*sin(a),-8,16*cos(a)),rot(e)@Vector((sin(a),.34,cos(a))),3.4,rng.uniform(6,10),rng.choice([fur,amber,'a48875',cinnamon]),normal=(.1,-1,.1))

    section('Grey crown')
    for j in range(34):
        a=j*tau/34
        lock((14*sin(a),15*cos(a),885),(sin(a),cos(a),-.18),5.4,rng.uniform(18,26),
             rng.choice((amber,fur,cinnamon)),normal=(0,0,1))
    for j in range(28):
        a=j*tau/28
        lock((32*sin(a),33*cos(a),880),(sin(a),cos(a),-.44),6.8,rng.uniform(15,27),
             rng.choice((amber,fur,cinnamon)),normal=(0,0,1))
    section('Short tail')
    sph((0,117,421),(21,24,31),fur)
    for i in range(34):
        a=i*tau/34
        lock((18*sin(a),117+19*cos(a),439),(.08*sin(a),.12*cos(a),-1),
             5.2,rng.uniform(34,52),rng.choice((cinnamon,amber,fur)),normal=(sin(a),cos(a),0))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' paw')
        shape([(403,19,17,s*186,-28),(417,28,25,s*187,-30),(433,30,27,s*191,-31),
               (451,24,24,s*189,-31),(465,23,22,s*188,-26)],brown,20,wr=.03)
        for j in range(4):
            x=s*(177+j*8.6); y=-49+j*10; z=[381,371,375,385][j]
            pts=[(x,y,424),(x+s*4,y-2,408),(x+s*2,y,z+10),(x-s*2,y+3,z+3)]
            pipe(pts,[10,9.45,8.5,7.6],fur,10,3)
            pipe([pts[-1],(x-s*6,y+3,z-3),(x-s*15,y+5,z-8)],[5.3,4,.45],claw,8,3)
            for i in range(3):
                lock((x+s*(i-1)*3,y-6,426+i*4),(s*.15,-.32,-1),3.4,23,rng.choice([amber,fur,brown]),normal=(0,-1,.1))
        pipe([(s*176,-31,436),(s*166,-45,422),(s*163,-48,411),(s*164,-48,406)],[13,11,8,6],fur,9,3)
        pipe([(s*164,-48,407),(s*163,-48,400),(s*165,-48,395)],[5,4,.4],claw,8,2)
        for j in range(19):
            a=j*tau/19
            lock((s*190+21*sin(a),-30-21*cos(a),455),(.4*sin(a),-.4*cos(a),-1),5.5,rng.uniform(26,38),rng.choice([brown,fur,'997764']),normal=(sin(a),-cos(a),.02))

        shape([(441,26,24,190*s,-30),(463,27,28,187*s,-30),(491,24,27,183*s,-25),
               (515,26,25,181*s,-20)],amber,22,wr=.033)
        for k in range(18):
            a=k*tau/18
            lock((187*s+23*sin(a),-28-25*cos(a),479),(.26*sin(a),-.29*cos(a),-1),
                 6.4,rng.uniform(25,41),rng.choice((amber,fur,cinnamon)),normal=(sin(a),-cos(a),0))

def line(f,c,r=1.35,n=44,closed=False):
    pipe([f(j/n) for j in range(n if closed else n+1)],r,c,5,cl=closed)

def panel(f,c,n=48,m=15):
    verts=[xyz(f(i/n,j/m)) for j in range(m+1) for i in range(n+1)]
    mesh(verts,[(a,a+1,a+n+2,a+n+1) for j in range(m) for i in range(n) for a in [j*(n+1)+i]],c)

def petal(p,q,w,c,n=(0,-1,0),d=.36):
    p,q=Vector(p),Vector(q)
    v=(q-p).normalized()
    u=v.cross(Vector(n)).normalized()
    if u.length<.05:return
    k=u.cross(v)
    skin([[p.lerp(q,t)+w*(u*sin(i*tau/6)*a+k*d*(cos(i*tau/6)*a+.64*sin(t*pi)))
           for i in range(6)] for t,a in [(0,.14),(.38,.93),(.62,1),(.89,.7),(1,.05)]],c,6)

def boots():
    hide=mat('Oiled walnut','623829',.05,.43)
    sole='301f20'
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' stacked heel')
        dx=98*s
        shape([(0,33,32,dx,15),(4,35,34,dx,15),(20,35,33,dx,15),(26,35,35,dx,15)],sole,24,.75)
        shape([(0,38,41,108*s,-64),(6,40,44,108*s,-63),(13,42,45,108*s,-63),
               (18,44,69,105*s,-40),(22,43,82,104*s,-30),(25,43,82,104*s,-30)],sole,32,.81)
        section(side+' wrinkled dress boot')
        row=[(23,43,81,104,-30),(33,42,80,104,-30),(42,41,76,103,-28),(48,38,65,103,-18),
             (60,34,49,100,-6),(71,31,43,99,1),(82,35,47,98,1),(89,31,40,99,0),
             (98,37,43,99,3),(105,35,43,98,2),(117,34,40,99,1),(134,38,45,97,5),
             (152,39,45,97,4),(191,42,48,96,7),(320,47,52,87,9)]
        row=[(z,w,d,x*s,y) for z,w,d,x,y in row]
        shape(row,hide,32,.9,.026,5)
        for z,r,c in [(24,3,'382220'),(28,1.3,'ac7347'),(66,2,'976044')]:
            line(lambda t:surface(row,t*tau,z,2.1),c,r,42,True)
        for sign in (-1,1):
            line(lambda t:surface(row,sign*1.72,24+135*t,2),'3b221e',2)
        line(lambda t:surface(row,-1.45+2.9*t,37+9*sin(t*pi),2.3),'b37744',1)
        for j in range(2):
            line(lambda t:surface(row,t*tau,81+j*18+5*sin(t*tau*2+j),1.2),'734834',3,36,True)

def braid(fn,count):
    # Small repeating rhombi continue around the hem and across both cuffs.
    for t,col,r in [(0,oldgold,1.7),(.1,honey,1),(.88,honey,.88),(1,oldgold,1.5)]:
        line(lambda a:fn(a,t),col,r,3*count,True)
    for i in range(count):
        def at(u,v):return Vector(fn((u+i)/count,v))
        pipe([at(0,.49),at(.25,.78),at(.5,.52),at(.75,.23),at(1,.49)],1.36,honey,5)
        for a,b in [(0,.27),(.51,.76)]:
            p,q=at(a+.1,.49),at(a+.4,b)
            D=(at(a+.45,.45)-at(a,.45)).cross(Vector((0,0,1))).normalized()
            petal(p,q,3.8,oldgold if not i%2 else flax,D)

def robes():
    brocade=mat('Damson brocade','632438',.055,.61)
    silk=mat('Figured silk','80374b',.06,.53)
    linen=mat('Pale silk collar','f5dec0',.04,.47)
    pearl=mat('Pale cast brass','efd294',.38,.36)
    section('Full length pleated coat')
    skirt=[(113,190,144,0,1),(129,191,143,0,1),(183,183,141,0,3),
           (285,163,131,0,5),(370,146,118,0,6),(428,134,109,0,6),
           (480,121,96,0,7),(522,102,84,0,8),(565,99,79,0,5)]
    def fold(a,z,h=0):
        k=max(0,(560-z)/442)
        return surface(skirt,a,z,h+k*(7*sin(13*a+.5)+3*cos(6*a)))
    panel(lambda t,u:fold(t*tau,114+441*u),brocade,104,22)
    for a in [.15,-.103,-.78,.78,pi,pi-.74,pi+.74]:
        line(lambda t:fold(a,114+410*t,1.35),'3e1a2c',2.4)
        line(lambda t:fold(a+.018,114+410*t,2.1),madder,1.18)
    section('Interlaced hem')
    braid(lambda a,v:fold(a*tau,125+37*v,2.6),28)
    line(lambda a:fold(a*tau,114,1.8),'40222d',3,92,True)
    section('Offset front and chest')
    chest=[(508,112,92,0,5),(546,98,84,0,4),(577,100,86,0,1),(608,107,93,0,-6),
           (638,116,102,0,-11),(666,121,104,0,-12),(697,119,96,0,-9),
           (725,122,89,0,-1),(741,112,81,0,0),(756,87,71,0,0),(768,61,57,0,2)]
    shape(chest,brocade,52)
    # The cream underlap fills the space between the collar and the ruff.
    def bib(t,v,h=0):
        z=681+82*v
        a=.21*(1-v)+(2*t-1)*(.09+v*1.06)
        return surface(chest,a,z,2.4+h)
    panel(bib,linen,36,22)
    for k in range(3):
        line(lambda t:bib(.14+.72*t,.54-.26*t+k*.144,1.3),flax,1.62)
    
    line(lambda t:surface(chest,.252,505+181*t,2.5),plum,3)
    line(lambda t:surface(chest,.276,505+181*t,3),honey,.9)
    for s in (-1,1):
        for a in [s*.92,pi+s*.82,pi]:
            if a==pi and s<0:continue
            line(lambda t:surface(chest,a,561+174*t,2),madder,1.9)
        section(('Right' if s<0 else 'Left')+' inset collar')
        def lapel(t,v,h=0):
            a=.21*(1-t)+s*(t*.97+v*.35)
            return surface(chest,a,681+t*79+14*v,4+h+3*sin(v*pi)+(3 if s<0 else 0))
        panel(lapel,linen,24,8)
        line(lambda a:lapel(a,.18,2),flax,2)
        line(lambda a:lapel(a,.55,2),ivory,2)
        def band(t,v,h=0):
            return surface(chest,.21*(1-t)+s*(t*1.24+v*.27),680+t*80-8*v,10+h+4*sin(v*pi)+(2 if s<0 else 0))
        panel(band,plum,28,8)
        for v in [.07,.85]:line(lambda t:band(t,v,1.8),oldgold,1.26)
    section('Five paw-wide clasps')
    for n,z in enumerate([657,621,588,519,473]):
        def face(x,h=0,dz=0):
            R=chest if z>548 else skirt
            return Vector(surface(R,asin(x/params(R,z+dz)[0]),z+dz,(7 if n!=3 else 28)+h))
        for j in (-1,1):
            x=29+j*26
            seg(face(x,-18 if n==3 else -10),face(x,0),3.6,4.2,oldgold)
            for k in [-1,0,1]:
                p=face(x,0,k*5)
                sph(p,(6 if k else 8,4,5.1),pearl,12,6)
            sph(face(x,3),(4,3.4,4),honey)
            line(lambda t:face(6+46*t,1,1.6*j),pearl,2.8,14)
        for x in [9,14,44,49]:
            pipe([face(x,4,-3.3),face(x,5,0),face(x,4,3.3)],1.2,oldgold,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' underarm silk')
        shape([(584,14,46,99*s,-4),(624,21,49,102*s,-5),(665,23,55,108*s,-3),
               (702,16,49,113*s,-5),(719,8,36,115*s,-3)],linen,28,wr=.056)
        section(side+' flared sleeve')
        r=[(466,47,52,187,-24),(484,47,51,185,-23),(512,44,49,180,-20),
           (540,41,48,176,-17),(566,43,51,170,-13),(584,40,46,165,-9),
           (597,40,48,162,-7),(623,42,49,156,-4),(644,48,58,150,-1),
           (676,48,59,142,0),(706,45,57,130,0),(727,37,49,118,-1),
           (739,26,32,107,-1),(745,12,21,99,-2)]
        r=[(z,w,d,x*s,y) for z,w,d,x,y in r]
        shape(r,brocade,36,wr=.023)
        line(lambda t:surface(r,s*1.53,467+249*t,1.6),madder,2.32)
        section(side+' cuff embroidery')
        braid(lambda a,v:surface(r,a*tau,476+32*v,2),10)
        line(lambda a:surface(r,a*tau,467,1),plum,3.4,48,True)


def sash():
    section('Turned brocade waist wrap')
    r=[(508,112,92,0,6),(523,110,92,0,5),(546,99,86,0,3),(573,100,86,0,1)]
    shape([(z,w+5,d+6,x,y) for z,w,d,x,y in r],plum,48)
    for k in range(4):
        def layer(u,v,h=0):
            a=u*tau
            z=512+14*k+v*22+9.5*cos(1.3*k+a)
            return surface(r,a,z,7+2.9*sin(v*pi)+h+.59*k)
        panel(layer,[madder,'474154',wine,'904054'][k],64,7)
        line(lambda t:layer(t,.9,1.4),honey,.91,68,True)
        if k%2:
            line(lambda t:layer(t,.42+.18*sin(t*tau*18),1.2),oldgold,1.13,112,True)
    section('Woven sash falls')
    silk=['54475c','873d52','9f5364']
    for i in [0,1,2]:
        def strip(u,v,h=0):
            t=2*v-1
            a=-.42+(.023+t*.032)*sin(pi*u*1.25)+(.099+.086*u)*t+(i-1)*(.083+.121*u)
            z=541-(264-i*33)*u+t*(13 if i%2 else -17)*u
            rr=[(261,169,137,0,4),(375,146,118,0,6),(496,127,104,0,5),(543,108,93,0,4)]
            return surface(rr,a,z,9+i*6+5*cos(5.8*t)+h)
        panel(strip,silk[(i+1)%3],24,18)
        for v in [.04,.96]:
            line(lambda t:strip(t,v,1.8),oldgold,1.3)
        for u in [.8,.84,.945,.97]:
            line(lambda t:strip(u,t,1.5),flax,1.35,20)
        for j in range(4):
            t=.11+.253*j
            pipe([strip(.893+.037*sin(k*pi/2),t+.084*cos(k*pi/2),1.9) for k in range(4)],1.2,flax,6,cl=True)
        for j in range(14):
            p=Vector(strip(1,j/13))
            pipe([p,p+Vector((1,-1,-10-j%2*4))],[1.81,.94],honey,5)
    section('Sash knot')
    for j in range(3):
        sph((-53+j*8,-106-j*3,547-4*j),(13,15,18),silk[j],16,8,(.2,.72-j*.69,.2))

def flowers():
    section('Asymmetric aubergine mantle')
    top=[(-55,-106,739),(-78,-83,767),(-100,-48,779),(-103,0,788),(-85,67,783),(-51,96,775),(-5,106,766)]
    hem=[(-57,-112,728),(-122,-103,630),(-207,-82,577),(-239,0,565),(-209,77,601),(-118,102,631),(-33,117,662)]
    def rail(r,t):
        i=min(5,max(0,int(t*6)))
        f=t*6-i
        a,b,c,d=[Vector(r[max(0,min(i+j,6))]) for j in [-1,0,1,2]]
        return .5*(2*b+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)
    def norm(t):
        return Vector((-sin(t*pi),-cos(t*pi),.25)).normalized()
    def cape(t,v,h=0):
        v=max(0,min(1,v))
        return (rail(top,t).lerp(rail(hem,t),v)+norm(t)*(h+sin(v*pi)*sin(t*pi)**.56*43)
              +Vector((0,0,(sin(5*pi*t)+.34*sin(9*pi*t))*6*v)))
    panel(cape,violet,68,24)
    line(lambda t:cape(t,0),plum,5)
    line(lambda t:cape(t,1),flax,3.8,72)
    line(lambda t:cape(t,.957,1.2),honey,1.56,72)
    line(lambda t:cape(1,t),flax,2.38)
    section('Cream magnolias in relief')
    for s in [-1,1]:
        def sprig(t):
            return .5+s*(.035+.395*t),.91-.58*t+.057*sin(t*4*pi)
        line(lambda t:cape(*sprig(t),3),honey,2.55)
        for j in range(9):
            u,v=sprig(.03+j*.1)
            q=cape(u+.041*s,v+(.1 if j%2 else -.147),6)
            petal(cape(u,v,3),q,8.2,flax if j%2 else oldgold,norm(u))
        for t,v,size in [(.5+.13*s,.62,34),(.5+.28*s,.399,33),(.5+.346*s,.72,18)]:
            p=cape(t,v,6)
            n=norm(t)
            for i in range(7):
                a=tau*i/7
                q=cape(t+cos(a)*size/535,v+sin(a)*size/(135 if s<0 else 158),7)
                petal(p,q,size*.242,ivory if i%2 else flax,n,.56)
            sph(p+n*1.5,size*.155,honey,10,7)

def foundry():
    bronze=mat('Bell bronze','d09746',.67,.31)
    alloy=mat('Chased rim','f5cb70',.63,.24)
    shadow=mat('Bell interior','714322',.39,.51)
    section('Cast shoulder pin')
    # A short bracket throws the suspension ring out beyond the winter coat.
    seg((-55,-75,739),(-55,-116,739),12,11,bronze)
    disc((-55,-115,739),18,18,8,bronze)
    surround((-55,-120,739),15,15,1.95,alloy)
    for i in range(10):
        a=tau*i/10
        petal((-55,-121,739),(-55+14*sin(a),-121,739+14*cos(a)),3.3,alloy)
    sph((-55,-124,739),4.4,bronze)
    section('Suspension ring')
    surround((-55,-125,719),6.5,9,2.3,bronze,(.47,0,0))
    seg((-55,-129,714),(-55,-141,714),2.6,2.6,bronze)
    surround((-55,-141,708),5.5,7.1,1.8,alloy,(0,0,pi/2))
    section('Hollow presentation bell')
    # Outer wall, lip and returning inner wall leave the bottom open.
    profile=[(704,.8),(704,7),(700,11),(694,13),(678,15),(672,18),(669,21),
             (666,21),(665,18),(669,16),(677,12),(695,10),(700,5),(700,.8)]
    skin([[(-55+r*sin(tau*i/36),-141-r*cos(tau*i/36),z) for i in range(36)] for z,r in profile],
         lambda j,i:alloy if j in [5,6,7] else (shadow if j>7 else bronze),36,closed=True)
    for z,r in [(669,21),(675,16),(696,13)]:
        circle((-55,-141,z),r,r,1.24,alloy,n=32)
    for i in range(12):
        a=tau*i/12
        sph((-55+14*sin(a),-141-14*cos(a),686),2,alloy,9,5)
    section('Hanging clapper')
    seg((-55,-141,700.5),(-55,-141,663),2.2,2.25,shadow,12)
    sph((-55,-141,662),5.4,bronze,16,10)

def build():
    anatomy()
    boots()
    robes()
    sash()
    flowers()
    foundry()
