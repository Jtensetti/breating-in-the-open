"""432 · The Coppersmith. Smooth carrying surface and two laced side vents."""
from form import *

# Adapted from the coordinate and drafting helpers of 411 and 412.
U=1.89/915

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

def point(p):
    x,y,z=p
    return (U*x,U*y,U*(927-z))

def bead(p,r,c,n=10,m=6,rot=None):
    if isinstance(r,(float,int)): r=(r,)*3
    ball(point(p),tuple(U*t for t in r),c,n,m,rot)

def cord(path,r,c,n=6,closed=False,steps=1):
    p=[point(q) for q in path]
    r=U*r if isinstance(r,(float,int)) else [t*U for t in r]
    if steps==1:tube(p,r,c,n,closed=closed)
    else:curve(p,r,c,n,steps=steps,closed=closed)

def panel(fn,n,m,c,loop=False,seal=False):
    w=n if loop else n+1
    vs=[point(fn(i/n,j/m)) for j in range(m+1) for i in range(w)]
    faces=[]
    cols=[]
    for j in range(m):
        for i in range(n):
            a=j*w+i
            b=j*w+(i+1)%w
            faces.append((a,b,b+w,a+w))
            if callable(c):cols.append(c((i+.5)/n,(j+.5)/m))
    if seal:
        faces.extend([tuple(range(w-1,-1,-1)),tuple(range(w*m,w*m+w))])
        if cols:cols.extend([c(0,0),c(0,1)])
    mesh(vs,faces,cols or c)

def body(rows,c,n=32,sub=2,fold=None):
    f=profile(rows)
    def surf(a,t,d=0):
        rx,ry,x,y,m=f(t)
        if fold:d+=m*fold(a,t)
        return x+(rx+d)*sin(a),y-(ry+d)*cos(a),t
    def at(u,v):
        j=min(len(rows)-2,int(v*(len(rows)-1)))
        t=rows[j][0]+(rows[j+1][0]-rows[j][0])*(v*(len(rows)-1)-j)
        return surf(tau*u,t)
    panel(at,n,sub*(len(rows)-1),c,True,True)
    return surf

def trim(f,z,r,c,d=0,n=44):
    cord([f(tau*i/n,z,d) for i in range(n)],r,c,6,True)

def build():
    rng=random.Random(432)
    skin=mat('Mulberry','372940',.03,.56)
    star=mat('Faint constellations','ffd796',.22,.37)
    gold=mat('Turned copper','bc733a',.67,.35)
    gilt=mat('Beaten highlights','ecaa5a',.58,.33)
    rim=mat('Horn backing','392426',.02,.52)
    mask=mat('Carved ivory','f5dec0',0,.43)
    eye=mat('Ink','0c0815',0,.22)
    chalk='ffedd0'
    wear='b58657'
    coal=mat('Boiled wool','362d2e',0,.87)
    grey='51403a'
    seam='785943'
    tawny='ac6940'
    rust=mat('Rust damask','97371e',0,.82)
    red=mat('Madder stripe','b6351c',0,.8)
    brown='772518'
    light='b94d25'
    silk='eca447'
    cream=mat('Cream ticking','f2d5a5',0,.82)
    leather=mat('Oiled apron','72412c',0,.54)
    stain='482419'
    cordage=mat('Rawhide lace','b67438',0,.55)
    boot=mat('Burnished boot','4d3128',0,.51)
    sole='38221c'
    def speckle(f,z0,z1,count):
        for j in range(count):
            a=rng.uniform(-pi,pi)
            z=rng.uniform(z0,z1)
            bead(f(a,z,.14),rng.choice((.38,.49,.59,.78,1)),star if j%4 else 'a18cac',5,3)

    section('Nape and speckled head')
    head=body([(18,4,5,0,4),(20,17,17,0,4),(28,31,34,0,3),
       (42,42,45,0,3),(60,44,47,0,1),(76,42,45,0,-1),
       (98,36,39,0,-8),(117,32,28,0,-17),(133,22,18,0,-26),(139,9,10,0,-30)],skin,44,3)
    neck=body([(82,28,30),(95,34,35),(118,36,37),(140,38,38),
       (169,50,45),(185,43,37)],skin)
    speckle(head,20,126,207)
    speckle(neck,92,155,64)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' open ear')
        bead((s*42,-5,83),(6,11,17),skin,14,9,(-.13,-s*.2,0))
        bead((s*46,-6,82),(3,7,10),'1b1424',10,8)
        ear=[(s*41,-9,98),(s*45,-3,94),(s*48,3,83),(s*49,2,70),(s*47,-5,66),
              (s*45,-13,71),(s*46,-14,80),(s*47,-10,82)]
        cord(ear,[3.2,3,2.4,2.3,2.5,2,1.9,1.4],'574054',8,False,4)
        cord([(s*x,y,z) for x,y,z in [(46,-6,91),(48,-3,81),(48,-7,77),(47,-10,77)]],1.7,skin,7,False,3)

    section('Horn mask seat')
    # Leather padding between the concave horn shell and the brow.
    body([(22,6,6,0,-22),(37,26,13,0,-27),(61,39,19,0,-29),
          (77,37,21,0,-32),(102,34,18,0,-37),(122,23,16,0,-42),
          (139,9,10,0,-46)],rim,32)
    outline=profile([(12,1,1,0,-29),(15,15,12,0,-30),(25,29,20,0,-30),
        (41,39,28,0,-31),(61,43,33,0,-34),(80,42,35,0,-37),
        (98,38,34,0,-41),(117,31,29,0,-46),(133,21,21,0,-51),
        (144,9,10,0,-55),(146,.7,1,0,-56)])
    def face(u,z,d=0):
        w,h,_,y,_=outline(z)
        return u*w,y-h*sqrt(max(0,1-u*u))-d,z
    for s in (-1,1):
        section('Horn mask seat')
        panel(lambda u,v:face(s*u,12+134*v,-11),23,45,rim)
        panel(lambda u,v:face(s,12+134*v,-11*u),3,45,rim)
        cord([face(s,12+134*i/72,-2) for i in range(73)],3.3,rim,9)
        cord([face(s,12+134*i/72,-8.4) for i in range(73)],2.8,rim,8)
        def socket(u,v,d=0):
            t=max(0,min(1,(u-.255)/.477))
            return face(s*u,78-1.6*t+(v-.5)*18*sqrt(4*t*(1-t)),d)
        for k in (0,1):
            section('Ivory mask')
            def quadrant(u,v):
                z=socket(u,k)[2]
                return face(s*u,z+((146 if k else 12)-z)*v)
            panel(quadrant,40,20,mask)
            panel(lambda u,v:socket(.255+.477*u,k,-5*v),24,2,wear)
            cord([socket(.255+.477*i/24,k,.25) for i in range(25)],1.35,chalk)
        for j,z in enumerate([34,46,59]):
            def crest(t):
                return face(s*t*.95,z+3.1*cos(1.7*pi*t)+5.5*t**5,1.8)
            cord([crest(i/24) for i in range(25)],[3+.6*j-1.6*(i/24)**4 for i in range(25)],chalk,9)
            cord([Vector(crest(i/24))+Vector((0,.4,3.2+.6*j)) for i in range(25)],1.26,wear)
        for k in range(12):
            z=rng.uniform(91,133)
            x=rng.uniform(.09,.9)
            cord([face(s*(x+.018*sin(j)),z+2*j,.22) for j in range(4)],[.12,.54,.35,.08],'dfba91',5)
        section('Blue pin lights')
        panel(lambda u,v:socket(.255+.477*u,v,-4.8),25,10,eye)
        bead(socket(.48,.52,-4.2),(2.6,2.3,2.55),mat('Blue glass','117e9c',.12,.22),13,8)
        bead(socket(.48,.48,-2.62),1.6,'6be9fa')
        bead(socket(.46,.43,-1.47),.74,'ffffff')

    section('Charcoal work jacket')
    jacket=body([(153,51,43),(157,88,56),(170,111,62),(188,129,67),
           (208,126,72,0,0,.84),(236,114,76,0,-2,1.1),(267,102,76,0,-2,1.3),
           (293,101,75,0,-2,2),(306,103,76,0,-2,2.6),(320,106,82,0,-2,1.8),
           (328,102,79,0,-2,1),(336,94,69)],coal,60,3,
           lambda a,z:sin(12*a+.055*z)+.61*sin(6*a-.08*z)+.54*cos(3*a+.16*z))
    for a in (-.078,pi):
        cord([jacket(a,t,.7) for t in range(178,329,3)],1.72,grey)
        for i in range(17):
            t=180+i*8.6
            cord([jacket(a+.028,t+x,1.1) for x in (0,4.6)],.56,seam,5)
    for t in (198,229,264,299):
        cord([jacket(a,t,1.1) for a in (.013,.08,.15)],1.2,seam)
        bead(jacket(.012,t,2.5),(7.7,3.8,7.7),gold,14,8)
        bead(jacket(.012,t,5.5),(4.5,2.4,4.5),gilt,12,7)
    section('Rust folded hood')
    # Overlapping rolls of a dropped hood. Outer fold ends in a V at the spine.
    def hood(a,v,d=0):
        side=sin(a)
        front=max(0,cos(a))
        back=max(0,-cos(a))
        q=sin(5.5*pi*v+1.4*sin(2*a+.6)+.45*sin(5*a))
        wave=3.5*sin(3*a+v*5)
        r=sin(v*pi)
        rx=53+40*v+10*r
        ry=49+27*v+13*r+14*v*back
        z=133+27*v+front**2*(35-10*v)+back**3*(-14+75*v)-14*(1-front)*(1-v)**.8
        z+=15*back**12*v+4*abs(side)*sin(2*pi*v)+wave
        d+=5.3*q+2*sin(4*a+v*2)
        return ((rx+d)*side,-(ry+d)*cos(a),z-4.1*q)
    panel(lambda u,v:hood(tau*u,v),88,40,lambda u,v:[rust,brown,rust,'ae4722',rust][int(v*5)],True)
    for v in (0,.39,.69,1):
        cord([hood(i*tau/100,v,.35) for i in range(100)],6,rust,9,True)
        cord([hood(i*tau/100,v,6) for i in range(100)],1.22,light,6,True)
    for v in (0,1):
        panel(lambda u,w:hood(tau*u,v,-w*31),76,4,rust,True)
    for s in (-1,1):
        cord([hood(s*(pi/2+1.58*i/48),.82,.8) for i in range(49)],1.3,light)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' jacket sleeve')
        sleeve=body([(186,10,15,s*111),(195,23,32,s*113),
           (214,30,42,s*119,0,.8),(244,35,44,s*125,0,1),
           (276,34,42,s*135,1,2.1),(304,38,40,s*143,4,3.2),
           (319,35,39,s*146,6,2.5),(332,39,43,s*150,7,4.3),
           (349,37,42,s*153,5,2),(372,39,43,s*160,0,2.5),
           (401,39,42,s*165,-5,2.8),(419,34,37,s*170,-9,2.2),
           (434,23,25,s*173,-13,1)],coal,40,3,
           lambda a,z:cos(3*a+.14*z*s)+.58*sin(5*a-.18*z*s)+.34*sin(9*a+.06*z))
        def join(a):
            return (s*(111+20*cos(a)),44*sin(a),225-40*cos(a))
        cord([join(tau*i/52) for i in range(52)],2,grey,7,True)
        for j in range(21):
            cord([join(tau*(j+t)/21) for t in (.05,.57)],.78,seam,5)
        section(side+' button cuff')
        cuff=body([(414,30,34,s*171,-8),(421,35,37,s*172,-9),(447,31,35,s*175,-15),
                   (453,29,33,s*175,-16),(455,23,26,s*176,-16)],coal,36)
        for t in (420,450):trim(cuff,t,1.5,grey,.65)
        bead(cuff(s*1.1,434,2),(4.6,6.1,7.6),gold,12,8)
        bead(cuff(s*1.1,434,5),(2.9,4.4,4.7),gilt,10,7)
        section(side+' crescent hand')
        palm=body([(428,18,21,s*174,-15),(449,20,23,s*175,-17),
            (467,19,21,s*175,-21),(489,23,25,s*175,-25),
            (509,24,27,s*175,-27),(519,21,23,s*176,-27),(525,13,16,s*176,-27)],skin,30)
        speckle(palm,451,516,63)
        def digit(u,w,z):
            return s*(176+u*.68+w*.733),-27+.733*u-.68*w,z
        for j,h in enumerate((554,567,562,553)):
            t=j*11.5-17.25
            p=[digit(t*.89,3,508),digit(t,5,520),digit(t,3,536-j*1.2),
               digit(.98*t,-4,h-6),digit(.93*t,-11,h)]
            cord(p,[7,6.4,6,5.45,4.8],skin,10,False,4)
            bead(p[-1],4.8,skin)
            bead(p[1],(6.52,6,6.6),'44314a')
            bead(digit(t,9.3,535-j*1.2),.9,star,6,4)
        p=[digit(-9,-7,477),digit(-16,-13,490),digit(-21,-18,507),digit(-23,-20,534)]
        cord(p,[13.7,10.6,8.2,6.2],skin,10,False,4)
        bead(p[-1],6.3,skin)
        def moon(u,v):
            x=2*u-1
            arc=sqrt(max(0,1-x*x))
            return palm(s*(.75+.58*x),490+(11+9*v)*arc-6*x-.4*v,1.07)
        panel(moon,24,3,star)

        section(side+' gathered breeches')
        def wrinkles(a,z):
            t=exp(-((z-780)/44)**2)
            return (1-t)*(.87*cos(a*8+.017*z*s)+.47*sin(a*5-.035*z))+t*(
                 .86*sin(4*a-s*z*.105)+.47*sin(2*a+s*z*.167)+.36*cos(6*a-.08*z))
        leg=body([(393,36,49,46*s),(461,49,62,54*s,1,1.8),
             (553,51,59,57*s,1,2.4),(630,54,60,61*s,0,3.8),
             (685,55,61,68*s,-2,4.7),(722,64,76,80*s,0,7),
             (761,57,65,81*s,4,7.2),(790,60,70,80*s,2,7),
             (807,51,58,80*s,1,5),(819,30,34,81*s,1,2.2)],cream,52,4,wrinkles)
        trim(leg,810,1.7,'c48c58')
        section(side+' protective boot')
        def block(p,r,c,k):
            box(point(p),[x*U for x in r],c,k)
        foot=body([(795,31,34,s*82),(812,34,38,s*82),(833,36,41,s*82,0,2),
             (845,31,38,s*82,1,1),(858,34,40,s*83,0,1.9),(867,32,41,s*85,-4),
             (888,34,60,s*93,-28),(904,36,76,s*97,-40),(917,35,77,s*97,-40)],boot,40,3,
             lambda a,z:sin(3*a+z*.13)+.6*cos(a*5-z*.06))
        trim(foot,843,3.1,stain)
        for t in (853,858):
            cord([foot(a,t+9*cos(a),1.6) for a in [tau*i/48 for i in range(48)]],2.1,stain,6,True)
        block((s*83,10,916),(61,63,22),sole,4*U)
        block((s*99,-75,918),(73,93,18),sole,6*U)
        block((s*98,-73,901),(68,86,33),boot,11*U)
        block((s*100,-103,900),(71,35,31),gold,6*U)
        block((s*99,-76,914),(75,94,6),tawny,2*U)
        for x in (-24,24):
            for z in (894,905):
                bead((s*100+x,-121,z),2.42,gilt)
        for a in (-1,1):
            bead((s*100+a*35,-98,900),2.6,gilt)

    section('Seat')
    body([(352,89,61),(399,98,66),(460,102,70),(508,90,54),(537,23,21)],cream,36)
    # Both pieces cut short of the side plane. Leave the gap for a flexible cross lace.
    def hide(a,z,d=0):
        v=(z-380)/320
        d+=2*sin(7*a+.018*z)+.93*cos(13*a-.013*z)
        rx=103+45*v**.72
        ry=79+28*v
        return (rx+d)*sin(a),-(ry+d)*cos(a),z
    limit=pi/2-.103
    for direction,label in [(0,'Carrying face'),(pi,'Rear apron')]:
        section(label)
        def panelpoint(u,v,d=0):
            a=limit*(2*u-1)
            hem=691+17*cos(a)**3+4*sin(5*a+direction)-7*(direction>0)
            return hide(a+direction,380+(hem-380)*v,d)
        panel(panelpoint,52,25,leather)
        for v in (0,1):
            panel(lambda u,w:panelpoint(u,v,-4*w),52,1,stain)
            cord([panelpoint(i/52,v) for i in range(53)],2.3,tawny,6)
        for u in (0,1):
            panel(lambda w,v:panelpoint(u,v,-4*w),1,25,stain)
            cord([panelpoint(u,i/28) for i in range(29)],2.3,stain,7)
        for j in range(36):
            cord([panelpoint((j+t)/36,.984,.68) for t in (.05,.57)],.9,cordage,5)
        for j in range(15):
            x,v=rng.uniform(.19,.81),rng.uniform(.24,.90)
            dx=.32 if j<3 else rng.uniform(.04,.11)
            dv=rng.uniform(-.17,.17)
            for k,c in enumerate([stain,cordage]):
                cord([panelpoint(x+dx*(i/6-.5),v+dv*(i/6-.5)+.004*sin(i*1.1+j)+.007*k,.94)
                      for i in range(7)],[.15,.88,1.31,1.56,1.25,.78,.1],c,5)
            if j<3:
                for q in (-.22,.16):
                    cord([panelpoint(x+dx*q-w*dv,v+dv*q+.004*sin((3+6*q)*1.1+j)+w*dx,1.2)
                          for w in (-.08,.08)],.86,cordage,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' side lacing')
        for j in range(7):
            t=424+j*40
            for k in (-1,1):
                a=s*(pi/2+k*.241)
                bead(hide(a,t,.86),(2.2,5.4,5.4),stain)
                cord([hide(a+.048*cos(b),t+4.8*sin(b),2) for b in [tau*i/14 for i in range(14)]],
                     1.28,gold,6,True)
                if j==6:continue
                cord([hide(s*(pi/2+k*.241*(1-2*u)),t+40*u,.35+(6+2.8*k)*sin(pi*u)**.52)
                    for u in [i/14 for i in range(15)]],2.35,cordage,7)
    section('Striped sash')
    def stripe(u,v):
        return [brown,red,rust,light,silk,light,rust,red,brown][min(8,int(v*9))]
    body([(319,93,69),(329,99,75),(370,102,79),(395,105,82)],rust,44)
    for j in range(4):
        def wrap(u,v,d=0):
            a=tau*u
            z=322+18*j+24*v+6*sin(a*2.0+j*1.8)+3*sin(a*3.0-.65*j)
            r=99+2.6*j+4.6*sin(pi*v)+2*sin(2*a+j)+d
            return r*sin(a),-(r-23)*cos(a),z
        panel(wrap,65,9,stripe,True)
        for v in (0,1):
            cord([wrap(i/65,v) for i in range(65)],2.44,rust,7,True)
    section('Knotted sash ends')
    for j in (0,1):
        def fall(u,v):
            x=59-12*v+30*j*v+37*(u-.5)
            z=360+(141+44*j)*v+5*sin(pi*u)
            zz=max(z,380)
            radius=103+45*((zz-380)/320)**.72
            a=asin(x/radius)
            for _ in range(3):
                a+=.008*(x-hide(a,zz)[0])
            y=hide(a,zz)[1]-17+8.8*j-2.2*cos(4*pi*u+v)
            return x,y,z
        panel(fall,18,20,lambda u,v:stripe(v,u))
        for u in (0,1):
            cord([fall(u,i/24) for i in range(25)],2.4,rust)
        for k in range(12):
            x,y,z=fall((k+.5)/12,1)
            cord([(x,y,z),(x+1,y-1,z+20),(x+rng.uniform(-2,3),y-4,z+rng.uniform(32,43))],
                  [1.71,1.62,1.12],light if k%3==0 else rust,6,False,4)
    bead((60,-79,366),(22,15,16),rust,18,9)
    for j in range(-2,3):
        cord([(39+j*4,-73,350),(54+j*4,-90,359),(67+j*4,-90,372),(68+j*4,-81,383)],
              2.45 if j else 3.2,light if j else silk,7,False,4)
