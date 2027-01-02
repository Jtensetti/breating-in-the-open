"""743 · The Wet Gangway. Cut the hood crown and the two coat skirts separately."""
from form import *

U=1.32/790
def pt(p):return Vector(p)*U
def sz(r):return [U*a for a in r] if isinstance(r,(tuple,list)) else r*U
def bead(p,r,c,n=14,m=8,rot=None):ball(pt(p),sz(r),c,n,m,rot)
def edge(path,r,c,n=6,loop=False):tube(list(map(pt,path)),sz(r),c,n,closed=loop)
def sweep(path,r,c,n=7,k=3):curve(list(map(pt,path)),sz(r),c,n,steps=k)
def surface(rows,c,closed=True,cap=True):
    n=len(rows[0]);f=[];cols=[]
    for i in range(len(rows)-1):
        for j in range(n if closed else n-1):
            a=n*i+j;b=n*i+(j+1)%n
            f.append((a,b,b+n,a+n));cols.append(c(i,j) if callable(c) else c)
    if closed and cap:
        f.extend([tuple(reversed(range(n))),tuple(range(n*(len(rows)-1),n*len(rows)))])
        cols.extend((cols[0],cols[-1]))
    mesh([pt(p) for row in rows for p in row],f,cols)
def rings(rows,c,n=32,fold=0,amp=0):
    loft([tuple(x*U for x in row) for row in rows],c,n,fold,amp)
def angles(n):return [tau*j/n for j in range(n)]
def lerp(rows,z):
    for p,q in zip(rows,rows[1:]):
        if z<=q[0]:
            t=max(0,(z-p[0])/(q[0]-p[0]))
            return [x+(y-x)*t for x,y in zip(p[1:],q[1:])]
    return rows[-1][1:]
def tip(p,q,w,c,bend=(0,0,0),flat=.5,axis=(0,-1,0)):
    p,q=Vector(p),Vector(q);d=(q-p).normalized()
    u=d.cross(Vector(axis)).normalized()
    if u.length<.05:u=d.orthogonal().normalized()
    v=d.cross(u)
    surface([[p.lerp(q,f)+Vector(bend)*sin(pi*f)+w*r*(u*sin(a)+flat*v*cos(a))
              for a in angles(6)] for f,r in [(0,.25),(.28,.92),(.5,1),(.78,.6),(1,.05)]],c)
def stitch(seq,col,w=1.3,span=12):
    pts=list(map(Vector,seq))
    lengths=[0]
    for a,b in zip(pts,pts[1:]):lengths.append(lengths[-1]+(b-a).length)
    count=max(1,int(lengths[-1]/span))
    def pick(t):
        k=next((i for i in range(1,len(lengths)) if lengths[i]>=t),len(pts)-1)
        return pts[k-1].lerp(pts[k],(t-lengths[k-1])/max(.001,lengths[k]-lengths[k-1]))
    for j in range(count):
        edge([pick((j+v)*lengths[-1]/count) for v in (.04,.37,.71)],[w*.67,w,w*.69],col,5)

def build():
    olive=mat('Waxed lichen','716b37',rough=.79)
    moss,light,ochre,lemon='504727','989353','c79241','f6cf73'
    blue=mat('Merrowen indigo','33466d',rough=.77)
    navy,cloud='252c43','5a7193'
    linen,cream,shadow='e8c99e','fff0d6','c19b72'
    wrap,amber,straw='d48b1f','99541a','ffbc39'
    gold=mat('Gilt clasp','edb85b',.62,.29)
    leather,suede,oak,sole='67452e','8d6140','523323','30201f'
    russet,fox,butter,fur='a34522','d36a2c','ea9b52','ffe4be'
    ink=mat('Nose and lids','291820',.05,.26)
    rng=random.Random(743)
    section('Gathered seat')
    rings([(307,41,37,0,7),(339,81,69,0,7),(397,73,65,0,3),(449,53,45,0,0)],navy)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' storm boot')
        def foot(x,y,z):
            return Vector((s*(45+x-.12*y),y+.12*x,z))
        shoe=[(-80,5,21),(-77,18,26),(-69,27,30),(-55,30,34),(-37,29,39),
              (-26,27,50),(-11,24,63),(4,24,66),(18,25,61),(27,20,47),(30,8,36)]
        surface([[foot(x*w,y,z+(3 if -31<y<0 and z<6 else 0)) for x,z in
                 [(-1,4),(-.92,1),(.92,1),(1,4),(1,11),(.96,14),(-.96,14),(-1,11)]] for y,w,h in shoe],
                 lambda i,j:sole if j in [0,1,2,3,7] else suede)
        surface([[foot(.97*w*sin(t),y,13+(h-13)*max(0,cos(t))**.61+min(0,cos(t))*3)
                  for t in angles(24)] for y,w,h in shoe],lambda i,j:suede if i<3 else leather)
        for y in (-69,-53,-37,10,24):
            for d in (-1,1):
                box(pt(foot(d*13,y,3.8)),pt((21,10,7.6)),sole,1.3*U,(0,0,s*.12+d*.19))
        for y,w,h in shoe[3:7]:
            edge([foot(w*.99*sin(t),y-1.6*cos(t),14+(h-12)*max(0,cos(t))**.61) for t in [-pi/2+pi*j/18 for j in range(19)]],1.65,suede)
        boot=[(26,23,25),(43,25,26),(56,22,22),(69,23,23),(74,22,23),(102,28,28),(118,30,29),(127,29,29)]
        rings([(z,x,y,s*45,4) for z,x,y in boot],leather)
        for d in (-1,1):
            sweep([foot(d*x,y,z) for x,y,z in [(29,1,124),(23,3,75),(24,2,58),(26,-10,38),(29,-26,14)]],1.75,suede)
        rings([(z,r,r-1,45*s,4) for z,r in [(111,30),(114,33),(128,34),(132,32),(133,29)]],suede)
        for z,r,c in [(113,31,oak),(129,33,ochre)]:
            ring(pt((45*s,4,z)),U*r,U*(r-1),1.45*U,c)
        stitch([(45*s+34*sin(a),4-33*cos(a),123) for a in angles(38)+[tau]],ochre,1,9)
        section(side+' gathered trouser leg')
        leg=[(120,24,24,46,3),(130,26,26,46,4),(144,32,31,45,3),(152,31,30,45,2),(161,40,36,45,2),
             (170,39,39,47,0),(183,48,46,49,-2),(194,48,47,49,-4),(215,44,47,48,-5),
             (244,42,49,47,-7),(275,44,52,46,-4),(320,45,55,43,0),(354,42,48,41,3),(391,36,39,39,5)]
        def fold(a,i):
            z,x,y,d,e=leg[i];k=1+.06*sin(9*a+.37*i)+.052*sin(5*a+.82*i)
            return (s*(d+k*x*sin(a)),e-y*k*cos(a),z+(5*sin(2*a+.94*i)+1.2*sin(7*a) if 1<=i<=8 else 0))
        surface([[fold(a,i) for a in angles(48)] for i in range(len(leg))],'3b4056')
        for a in (1.45,1.57):
            edge([fold(a,i) for i in range(len(leg))],1.05,cloud)

    section('Brush through the centre vent')
    tail=[(98,1,1,1,140),(126,18,17,1,145),(160,32,31,1,148),(190,39,38,0,149),
          (224,44,42,0,146),(263,47,44,0,138),(296,45,43,0,128),(333,37,39,0,111),
          (367,25,31,0,89),(381,22,23,0,61)]
    def tp(a,z,k=0):
        w,d,x,y=lerp(tail,z)
        return Vector((x+(w+k)*sin(a),y-(d+k)*cos(a),z))
    surface([[tp(a,z) for a in angles(36)] for z,*_ in tail],lambda i,j:fur if i<3 else fox)
    for row in range(8):
        for j in range(17):
            t=tau*(j+.45*(row%2))/17
            z=157+row*27+rng.uniform(-7,7)
            c=rng.choice([cream,fur,linen]) if row<3 else rng.choice([fox,fox,russet,'c85b29',butter])
            tip(tp(t,z,-5),tp(t+.09,max(99,z-rng.uniform(42,65)),5),5+row*.53,c,
                (sin(t)*6,-cos(t)*6,-4),.6,(sin(t),-cos(t),0))
    section('Layered linen tunic')
    bod=[(256,96,70),(269,95,71),(306,90,73),(368,76,68),(429,60,55),(471,53,51),
         (495,57,51),(540,69,51),(572,78,49),(593,66,46),(606,40,37),(624,29,29)]
    def torso(a,z,h=0):
        x,y=lerp(bod,z);k=(1+(.033 if z<432 else .015)*sin(14*a+.012*z))
        return Vector(((x+h)*k*sin(a),-(y+h)*k*cos(a),z+sin(7*a)*2))
    surface([[torso(a,z) for a in angles(70)] for z,*_ in bod],linen)
    def hem(a,z,h=0):return torso(a,z,h+(440-z)*.042+1.6)
    surface([[hem(a,z) for a in angles(70)] for z in [302,310,352,397,436]],'f1d7b3')
    edge([hem(a,304,1) for a in angles(70)],2,shadow,6,True)
    edge([hem(a,319,2) for a in angles(70)],1.2,russet,6,True)
    for j in range(-5,6):
        a=j*.14
        tip(hem(a,319,2.1),hem(a+.12,319+(-1)**j*8,2.5),2.6,russet,(0,-2,0))
    for j in (-1,1):
        edge([torso(.14*j,z,2) for z in (468,493,514,535,564,586)],1.7,shadow)
    for z in (486,509,532,555):
        bead(torso(0,z,2),3.2,ochre,10,6)
    section('Storm coat with open back skirts')
    coat=[(242,117,99,.63,.48),(267,116,97,.62,.44),(307,109,96,.58,.35),(359,96,90,.54,.24),
          (399,82,79,.49,.11),(435,66,62,.44,.02),(458,60,57,.39,.005),
          (490,66,60,.46,.005),(538,76,59,.54,.005),(576,81,57,.42,.005),(590,69,52,.21,.005),(613,40,40,.15,.005)]
    def outer(t,z,s,h=0):
        x,y,front,back=lerp(coat,z)
        a=front+(pi-front-back)*t
        k=(1+.024*sin(7*a+.013*z)+.011*cos(14*a+.02*z))
        return Vector((s*(x+h)*k*sin(a),-(y+h)*k*cos(a),z+max(0,(361-z)/115)*(-2+13*sin(a)**6-4*cos(4*a))))
    for s in (-1,1):
        rows=[[outer(j/48,z,s) for j in range(49)] for z,*_ in coat]
        surface(rows,olive,False)
        for f in [0,1]:
            edge([outer(f,z,s) for z,*_ in coat],2.7,moss)
            stitch([outer(.036+.93*f,z,s,1.6) for z,*_ in coat],lemon,1.55,16)
        edge(rows[0],2.6,moss)
        stitch([outer(j/48,249,s,1.8) for j in range(49)],lemon,1.6)
        edge([outer(.485,z,s,.5) for z,*_ in coat[:-3]],1.3,light)

    section('Saffron waist wraps')
    for i in range(3):
        def sash(a,t):
            z=439+15*i+t*11+sin(2*a+i*.5)*3+sin(a+.3)*(-6 if i==2 else 4)
            r=72+.003*(z-470)**2+1.6*i+1.8*cos(t*pi*.8)
            return Vector((r*sin(a),-(r-6)*cos(a),z))
        surface([[sash(a,t) for a in angles(48)] for t in [-1,-.82,-.4,.15,.65,.95,1]],lambda j,k:amber if j==0 else wrap,True,False)
        edge([sash(a,.81) for a in angles(48)],1.25,straw,6,True)
    bead((54,-55,454),(17,14,14),wrap,18,12,(0,.65,0))
    for j in (-1,0,1):
        sweep([(44+j*5,-57,463),(49+j*5,-69,459),(56+j*5,-68,448),(62+j*5,-58,444)],2.3,straw)
    for i in (0,1):
        def tie(u,t):
            return Vector((54+(15 if i else -13)*t+(8+6*t)*u,-62-t*19-i*4+sin(u*6)*2,448-(104 if i else 79)*t+4*u))
        surface([[tie(j/6-1,k/10) for j in range(13)] for k in range(11)],wrap,False)
        for j in [-1,1]:edge([tie(j,k/10) for k in range(11)],1.8,straw)
        for j in range(11):edge([tie(j/5-1,1),tie(j/5-1,1.08+rng.random()*.05)],1.35,straw)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' bell sleeve')
        sleeve=[(410,37,35,102,-7),(420,37,36,101,-6),(453,32,31,95,-3),(474,30,30,89,1),
                (491,31,30,86,1),(504,30,30,84,0),(548,32,32,76,0),(570,30,31,70,0),(587,18,20,62,0)]
        def arm(a,z,k=0):
            x,y,d,e=lerp(sleeve,z)
            f=1+.031*sin(8*a+.016*z)
            return Vector((s*(d+(x+k)*f*sin(a)),e-(y+k)*f*cos(a),z+sin(a)*(9 if z<465 else 1)))
        surface([[arm(a,z) for a in angles(40)] for z,*_ in sleeve],olive)
        edge([arm(a,411) for a in angles(40)],2.7,moss,6,True)
        stitch([arm(a,420,1.5) for a in angles(40)+[tau]],lemon,1.5)
        rings([(z,x,x,s*d,-6) for z,x,d in [(380,18,109),(385,21,109),(397,20,107),(413,23,105),(440,24,97)]],linen,36,10,.041)
        for z,r,c in [(384,21,shadow),(393,21,russet)]:
            ring(pt((108*s,-6,z)),r*U,r*U,1.55*U,c)
        section(side+' dark paw')
        rings([(z,x,y,s*d,e) for z,x,y,d,e in [(331,8,11,117,-13),(341,13,16,116,-12),(356,12,16,114,-10),(374,11,12,111,-6),(399,14,14,109,-6)]],oak,22)
        for i in range(4):
            y=-26+i*8.6
            sweep([(s*116,y+3,346),(s*(119+.8*i),y,329),(s*117,y-4,318+abs(i-1)*3),(s*109,y-7,313+abs(i-1)*3)],
                  [5.1,4.75,4.25,2.1],oak,9)
        sweep([(s*110,-17,364),(s*103,-25,352),(s*100,-28,338),(s*102,-30,333)],[7,6,5,3],oak,10)
    section('Single shoulder mantle')
    # The outer edge drops on the wearer's right. The vine runs along that lower arc.
    def cape(a,t,h=0):
        k=max(0,-sin(a-.32))**.72
        r=45+78*t+30*sin(pi*t)
        d=45+35*t+15*sin(pi*t)
        return Vector(((r+h)*sin(a),-(d+h)*cos(a),609-t*(69+51*k)+11*sin(t*pi)+4*t*sin(9*a)))
    for l,r,c in [(-pi-1.08,.16,blue),(.16,pi-1.08,olive)]:
        def flap(t):return [cape(l+(r-l)*j/64,t) for j in range(65)]
        surface([flap(j/16) for j in range(17)],c,False)
        edge(flap(1),2.5,gold if c==blue else moss)
        if c==blue:
            edge([cape(l+(r-l)*j/90,.86,2) for j in range(91)],1.5,linen)
            for i in range(23):
                a=l+i*(r-l)/24
                tip(cape(a,.86,2),cape(a+.125,.86+.084*(-1)**i,2.7),3.7,cream,
                    (2*sin(a),-2*cos(a),0),.44,(sin(a),-cos(a),0))
        else:stitch([cape(l+(r-l)*j/64,.91,1.8) for j in range(65)],lemon)
    section('Throat and pale bib')
    rings([(576,33,32,0,-12),(601,36,36,0,-11),(628,35,35,0,-7),(656,43,41,0,-6)],fur,40,9,.032)
    for i in range(13):
        x=i*4-24
        tip((x,-39,642),(x*.72,-53,589+abs(x)*.68+rng.random()*10),6,fur if i%2 else cream,(0,-8,0))
    section('Clasp and short cords')
    bead((-9,-79,575),(13,6,13),gold,18,9)
    bead((-9,-84,575),(8,3,8),amber)
    bead((-9,-87,575),4.6,gold)
    for s in (-1,1):
        sweep([(-9,-85,575),(s*6,-89,569),(s*10,-86,547),(s*10,-82,528)],[3.1,2.4,2.4,2.8],ochre)
        bead((s*10,-82,527),4.2,gold)
        for t in angles(6):
            edge([(s*10,-82,526),(s*10+4*cos(t),-82+4*sin(t),511)],1.6,lemon)
    section('Cub mask')
    skull=[(626,15,20,0,-20),(636,35,36,0,-15),(649,55,49,0,-9),(664,63,54,0,-7),
           (681,61,55,0,-6),(699,56,52,0,-4),(719,48,44,0,-1),(734,33,31,0,0),(740,17,17,0,0)]
    surface([[(x*sin(a),e-y*cos(a),z) for a in angles(52)] for z,x,y,d,e in skull],
            lambda i,j:fur if i<2 else fox if i<5 else russet)
    bead((0,-66,641),(23,34,11),fur,22,10)
    snout=[(-40,33,21,664),(-60,25,17,661),(-77,19,14,655),(-94,17,11,652),(-103,8,6,654)]
    surface([[(w*sin(a),y,z+h*cos(a)) for a in angles(32)] for y,w,h,z in snout],
            lambda i,j:butter if min(j,31-j)<6-i else cream)
    for s in [-1,1]:
        bead((s*13,-78,649),(15,24,10),cream,20,10,(.01,0,s*.35))
        bead((s*31,-48,655),(24,17,13),fur,20,10,(0,-s*.2,s*.47))
        for i in range(12):
            z=640+2*i
            tip((s*19,-61,z),(s*(46+i*1.6+rng.random()*5),-32,z+9+rng.uniform(-7,7)),5.8,cream if i%3 else fur,(s*4,-7,4))
        sweep([(0,-102,646),(s*10,-97,643),(s*17,-86,643),(s*24,-73,646),(s*28,-63,651)],[1.3,1.1,1.2,.9,.3],oak)
        for i in range(3):
            bead((s*(13+3*i),-97+5*i,651+2*(i%2)),1.12,suede,7,5)
    bead((0,-104,655),(10,7,6.6),ink,20,10)
    edge([(0,-108,656),(0,-102,646)],1.45,ink)
    for s in [-1,1]:
        bead((s*5,-109,656),(2.6,1.2,1.7),'150f13',10,6)
        section('Amber eyes')
        def eye(x,d,z):return Vector((s*(26+.88*x+.48*d),-55+.48*x-.88*d,678+z+.085*x))
        for d,r,c in [(-1,(15,6,12),russet),(1,(12,6,10),ink),(3,(10,5,9),cream),(5,(8,4,8),'ac5417'),(7,(5.5,3,7),ink)]:
            bead(eye(0,d,0),r,c,20,12,(0,-s*.11,s*.49))
        bead(eye(-2*s,10,3),2.05,'fffcee')
        bead(eye(3,9,-2),.9,lemon,8,6)
        sweep([eye(-12,2,-1),eye(-7,5,8),eye(1,6,10),eye(9,4,8),eye(15,1,3)],[.4,2,2.3,2,.4],ink)
        sweep([eye(-12,1,15),eye(-5,3,19),eye(6,1,19),eye(14,-2,14)],[1.1,3.8,3.6,.5],butter)
        section(('Right' if s<0 else 'Left')+' upright ear')
        ear=[(696,20,17,41,1),(710,26,17,45,2),(731,27,17,48,3),(752,21,14,55,5),
             (773,12,10,65,6),(786,5,5,70,6),(790,1,1,71,6)]
        def ep(a,z,h=0):
            w,d,x,y=lerp(ear,z)
            return Vector((s*(x+w*sin(a)),y-d*cos(a)+6*sin(a)-h,z))
        surface([[ep(a,z) for a in angles(30)] for z,*_ in ear],lambda i,j:oak if i>=3 else russet)
        inner=[(716,.59),(733,1.14),(750,1.03),(771,.74),(784,.14)]
        surface([[ep((j/8-1)*w,z,1.3) for j in range(17)] for z,w in inner],'98492e',False)
        for d in (-1,1):
            sweep([ep(d*w,z,2) for z,w in inner],[3,4,3.8,2.5,1],oak)
        for j in range(10):
            a=(j-4.5)/6
            tip(ep(a,722,2),ep(a,774-29*abs(a),2.5),4.5,fur if j%2 else linen,(0,-4,0))

    section('Peaked rain hood')
    # Symmetric crown with two oval openings where the ears emerge.
    def hood(a,t,h=0):
        c=cos(a);s=sin(a)
        y=-67+147*t+14*(1-t)*s*s
        r=1+.09*sin(pi*t)-.22*t*t-.65*t**8
        w=79-23*c+11*max(0,-c)-24*max(0,-c)**2
        z=658+9*t+6*t*sin(a*7)
        return Vector(((w*r+h)*s,y,z+(r*(73+16*sin(pi*t))+h)*c+6*c**9
                       -13*s*s*(1-t)**3-13*abs(s)*(1-t)**2))
    n,m=88,27
    meshrows=[[hood(tau*i/n,j/m) for i in range(n)] for j in range(m+1)]
    faces=[]
    for j in range(m):
        for i in range(n):
            pos=hood(tau*(i+.5)/n,(j+.5)/m)
            if pos.z>698 and ((abs(pos.x)-49)/22)**2+((pos.y-2)/17)**2<1:continue
            u=j*n+i;v=j*n+(i+1)%n
            faces.append((u,v,v+n,u+n))
    faces.append(tuple(range(m*n,(m+1)*n)))
    mesh([pt(p) for row in meshrows for p in row],faces,olive)
    edge(meshrows[0],4,moss,8,True)
    stitch([hood(a,.042,2) for a in angles(100)+[tau]],lemon,1.8,14)
    for a in (0,pi):
        edge([hood(a,j/m) for j in range(m+1)],1.9,moss)
        stitch([hood(a,j/m,1.8) for j in range(m+1)],lemon,1.5,13)
    for s in (-1,1):
        edge([(s*(48+25*sin(t)),2-16*cos(t)+6*sin(t),715-23*sin(t)) for t in angles(32)],3.3,light,8,True)
        sweep([(s*75,-45,635),(s*61,-49,620),(s*34,-62,609),(s*14,-73,587),(-9,-81,575)],[4,10,9,7,3],olive,12)
        sweep([(s*68,-49,623),(s*50,-61,617),(s*31,-70,605),(s*13,-80,586),(-9,-83,575)],2.3,ochre)
    rings([(578,49,44,0,9),(591,62,54,0,10),(603,64,59,0,9),(611,54,49,0,8)],olive,42,6,.06)
