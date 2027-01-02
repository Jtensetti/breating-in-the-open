"""341 · At the Turn of the Tide. Warm skin, close pale curls, two pairs of amber wings.
Coordinates use the same vertical datum as V303. X points to the wearer's left.
"""
from v303 import *


def build():
    rng=random.Random(341)
    skin=mat('Sun-warmed umber','995333',0,.53)
    jade=mat('Salt-washed silk','265650',.1,.48)
    deep=mat('Blue-green lining','163e43',.07,.54)
    teal=mat('Outer folds','306561',.1,.45)
    silver=mat('Pale sea silk','c6c79c',.09,.4)
    gold=mat('Chased gold','efbb5e',.69,.32)
    light=mat('Silk embroidery','ffdd91',.26,.42)
    copper=mat('Aged bronze','a36732',.61,.38)
    section('Clavicles and back')
    skinbase=shape([(126,22,22,0,-1),(145,23,23),(152,33,30),(164,67,40),
          (175,88,46),(194,89,50),(225,74,56,0,-1),(246,72,61,0,-4),
          (271,68,57,0,-5),(295,60,48),(323,57,46),(354,64,54)],skin,56,2)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' arm')
        shape([(164,6,6,s*72,1),(168,17,20,s*75,1),(181,24,29,s*80,2),
             (196,26,32,s*84,3),(216,26,30,s*88,3),(248,22,24,s*92,2),
             (282,19,23,s*99,4),(306,17,19,s*104,5),(318,17,20,s*106,4),
             (337,20,22,s*111,0),(365,19,20,s*117,-3),(404,14.2,15,s*124,-7),
             (434,10,13,s*131,-13),(450,11,13,s*133,-14),(459,12,13,s*135,-15)],skin,32,2)
        section(side+' hand')
        hands(s,135,-14,447,skin)
        section(side+' leg')
        x=s*35
        leg=shape([(361,30,44,s*35,4),(394,41,57,s*37,2),(434,43,59,s*39,1),
          (473,41,55,s*39,0),(525,36,47,s*37,-7),(569,32,36,s*36,-11),
          (594,29,33,s*35,-16),(610,28,34,s*35,-16),(635,26,29,s*34,-6),
          (671,30,33,s*34,3),(706,31,34,s*34,7),(743,26,31,s*34,9),
          (779,21,24,s*34,8),(822,15,19,x,4),(847,14,18,x,2),
          (865,15,20,x,1),(879,16,22,x,1),(897,16,21,x,0)],skin,36,2)
        b((x,-41,609),(19,10,21),skin,16,10)
        section(side+' strapped sandal')
        def foot(u,v,t):return (s*(35+u-.137*v),v+.137*u,t)
        sole=[(-96,9,-7,911),(-92,21,-4,909),(-80,25,-2,904),(-63,25,0,897),
              (-45,22,0,889),(-29,19,0,873),(-10,18,0,866),(7,18,0,867),(19,17,0,881),(25,12,0,899)]
        def footshape(a,v):
            w,dx,z,_,_=sp(v)
            return foot(dx+w*.91*sin(a),v,915-(915-z)*max(0,cos(a))**.81+1.5*min(0,cos(a)))
        sp=profile(sole)
        grid(lambda u,v:footshape(u*tau,-81+106*v),26,28,skin,True,True)
        def bottom(u,v):
            w,dx,*_=sp(-96+v*121)
            return foot(dx+w*[1,.99,.97,.94][int(4*u)%4]*sin(u*tau),-96+v*121,918+5*cos(u*tau))
        grid(bottom,26,28,'734627',True,True)
        for d in (-1,1):
            l([foot(dx+d*w,v,916) for v,w,dx,z in sole],1.67,gold,6,False,3)
        for i in range(5):
            p=foot(-15+7.86*i,-86+i*2.9,910)
            b(p,(5.8-i*.44,9-1.08*i,5.4-i*.38),skin,11,6,(0,0,.137*s))
            b((p[0],p[1]-3,p[2]-4+i*.29),(3.1-i*.28,3,.84),'c88360',8,5)
        for d in (-1,1):
            l([foot(d*u,v,t) for u,v,t in [(23,-73,917),(18,-71,907),(8,-68,900),(0,-66,896),(11,-46,887),(18,-26,900),(17,-3,888),(15,19,881)]],2.35,gold,7,False,3)
        l([foot(x,y,t) for x,y,t in [(0,-66,897),(0,-52,891),(0,-37,881),(0,-20,866),(0,-18,857)]],2.4,gold,7,False,3)
        loop(leg,855,3,gold,2)
        loop(leg,862,1.3,copper,1.2)
        b(foot(0,-54,886),(5,5,4),gold)
    # A continuous shell supports the two crossing front panels. Keep the centre
    # of the back free above the waist, leaving four openings for the wings.
    section('Lapped sea silk')
    torso=profile([(143,28,28),(157,55,36),(172,82,47),(193,86,57),(218,81,72),
         (238,82,78),(258,77,75),(279,70,68),(301,64,55),(319,62,54),(345,67,58),(357,72,61)])
    def wrap(a,t,d=0):
        w,r,*_=torso(t)
        stage=max(0,min(1,(t-145)/92))
        inward=exp(-((t-239)/40)**2)*max(0,cos(a))**1.4
        k=d+stage*(1.15*sin(11*a+.071*t)+.85*sin(22*a-.05*t)+.6*sin(8*a))
        x=(w+k)*sin(a)
        y=-(r+k)*cos(a)+inward*(15*exp(-(x/16)**2)-6*exp(-((abs(x)-35)/24)**2))
        return (x,y,t)
    for s in (-1,1):
        def panel(u,v):
            t=153+v*202
            a0=.94*(1-min(1,v*1.95))-.82*max(0,(v-.48)*2.1)
            a1=2.19+.966*min(1,v*1.76)
            a=a0+(a1-a0)*u
            d=(2.5 if s==-1 else 0)+2.6*sin(9*pi*u+v*2)*sin(v*pi)
            return wrap(s*a,t,d)
        grid(panel,46,41,jade if s<0 else teal)
        for u in (0,.033,.98,1):
            end=41 if u<.1 else 23
            l([panel(u,j/41) for j in range(end+1)],1.9 if u in (0,1) else 1.1,gold if u in (0,1) else deep)
        for i in range(3):
            l([panel(.055+.055*i+.015*sin(k*.2),k/40) for k in range(2,40)],.86,teal if s==-1 else jade)
        # Bridge the shoulder between the front and back edges.
        def strap(u,v):
            a=.89+.36*u
            return (s*(35+u*25+sin(v*pi)*7),-32+65*v,169-16*sin(v*pi)+6*u)
        grid(strap,10,12,jade)
        l([strap(0,k/16) for k in range(17)],1.85,gold)
    section('Trailing wrap and high step opening')
    skirt=profile([(319,63,55),(342,71,64),(380,85,75),(410,90,81),(455,93,82),
           (521,93,78),(591,92,77),(670,92,80),(728,94,83),(786,90,78),(844,87,72)])
    def hem(a):return 827-170*abs(sin((a-pi)/2))**.87+9*sin(a*7)
    def drape(u,v,h=0):
        waist=.71
        slit=min(1,max(0,(v-.205)*1.33))
        left=waist+.31*slit+.092*sin(slit*pi)
        right=waist+tau-1.14*slit**1.62
        a=left+(right-left)*u
        t=322+v*(hem(a)-322)
        w,r,*_=skirt(t)
        q=h+3.4*sin(11*a+8*v)+1.85*sin(23*a+5*v)+2.7*sin(6*a-19*v)
        q+=3.65*sin(49*v-10*cos(a))*(1-v)
        return ((w+q)*sin(a),4-(r+q)*cos(a),t)
    grid(drape,116,48,jade)
    for u in (0,.01,.99,1):l([drape(u,k/60,1) for k in range(61)],1.87 if u in (0,1) else .99,gold if u in (0,1) else deep)
    l([drape(i/120,1,1) for i in range(121)],2,gold,6)
    # A shorter curved underlap sits behind the crossing panel of the wrap.
    def lining(u,v):
        a=1.23+.16*v+u*(tau-1.10-.51*v)
        t=443+v*(hem(a)+29-443)
        r=2.2*sin(12*a+4*v)+1.4*cos(16*a-5*v)
        return ((82+r)*sin(a),4-(70+r)*cos(a),t)
    grid(lining,89,28,deep)
    l([lining(i/90,1) for i in range(91)],1.9,gold)
    l([lining(0,i/35) for i in range(36)],1.6,gold)
    for i in range(6):
        l([drape(.96-.4*j/25,.046+i*.033+j/25*.135,1) for j in range(26)],[.55+1.55*sin(pi*j/25) for j in range(26)],teal,6)
    section('Crossed pale sash')
    for j in range(3):
        def band(u,v):
            a=u*tau;t=299+j*12+v*18+(-1)**j*(11+3*j)*sin(a)
            x,y,*_=torso(t)
            q=8+2*sin(v*pi)+1.2*sin(v*4*pi+4*a)
            return ((x+q)*sin(a),-(y+q)*cos(a),t)
        grid(band,62,8,silver,True)
        for v in (.04,.96):l([band(k/64,v) for k in range(64)],1.1,light,6,True)
    b((-38,-64,349),(15,11,12),silver,18,12,(0,-.7,0))
    for j in (0,1):
        def stream(u,v):
            return (-40+(u-.5)*(20+9*v)-v*14+7*j+5*sin(v*7),
                    -67-6*j-20*sin(pi*v*.79)+3*sin(10*u+3*v)-6*v,347+v*(199-52*j)+28*v*(u-.5))
        grid(stream,14,23,silver)
        for a in (0,1):
            l([stream(a,k/29) for k in range(30)],1.5,light)
        l([stream(k/12,1) for k in range(13)],1.45,gold)
    section('Adjustable gold lacing')
    for s in (-1,1):
        def lac(t,d):
            a=s*(1.19+d)
            if t<346:return wrap(a,t,9)
            x,y,*_=skirt(t)
            return ((x+6)*sin(a),4-(y+6)*cos(a),t)
        for j in (-1,1):
            l([lac(249+i*7,.123*j) for i in range(18)],1.7,copper)
        for i in range(8):
            for j in (-1,1):b(lac(250+i*17,.123*j),3.7,gold,10,7)
            if i<7:
                for j in (-1,1):
                    l([lac(250+i*17+k*4.25,.126*j*(1-.5*k)) for k in range(5)],1.3,gold)


    section('Clasped shoulder fall')
    # A short gold-embroidered mantle is confined to the right arm.
    def cape(a,t,h=0):
        edge=272+31*sin(a)+7*sin(6*a)
        r=27+32*t+3.1*sin(7*a+.7*t)+2*cos(4*a+4*t)
        return (-72-27*t-(r+h)*sin(a),-(r+11+h)*cos(a),
                157+(edge-157)*t-9*sin(pi*t)+sin(a)*6)
    def shawl(u,v):return cape(-.91+u*4.74,v)
    grid(shawl,54,24,teal)
    for u in (0,1):
        l([shawl(u,k/30) for k in range(31)],2.3,gold)
    for v in (0,1):
        l([shawl(k/55,v) for k in range(56)],2.2,gold)
    for u in (.24,.65):
        def embroidery(x,y,d):return cape(-.91+4.74*u+x/54,y/129,d+1)
        sprig(embroidery,0,108,22,gold,light,gold)
    def vine(t):return cape(-.91+4.74*t,.87+.025*sin(5*pi*t),1.6)
    l([vine(k/64) for k in range(65)],1.2,light)
    for k in range(15):
        a=-.91+4.74*k/16
        leaf(lambda x,y,d:cape(a+x/56,y/145,d+1),0,126,13,126-(-1)**k*8,2.7,gold,1.3,1)
    b((-33,-46,166),(13,6,13),gold,18,10)
    b((-33,-51,166),(9,3,9),deep,14,9)
    b((-33,-54,166),(6,2,6),gold,14,9)
    for i in range(8):b((-33+9*sin(i*pi/4),-54,166+9*cos(i*pi/4)),1.6,light,8,5)

    glass=mat('Honey membrane','e1b572',.06,.38,.20)
    pearl=mat('Apricot forewing','e0aa63',.08,.32,.25)
    vein=mat('Fine amber veins','d59346',.18,.39)
    for s,side in [(-1,'Right'),(1,'Left')]:
        for short in (False,True):
            section(side+(' forewing' if short else ' hindwing'))
            root=26 if short else 33
            z0=195 if short else 183
            y0=55 if short else 46
            b((s*root,y0-7,z0),(7,8,10),deep)
            l([(s*(root+7*cos(i*tau/20)),y0-1,z0+10*sin(i*tau/20)) for i in range(20)],1.55,gold,6,True)
            def wing(u,v):
                cam=sin(v*pi)
                w=(24 if short else 35)*cam**.7*(.4+v)+3.6*(1-v)+.65
                x=root+(4 if short else 25)*v+(.2 if short else 2)*cam
                y=y0+(114 if short else 126)*v+(18 if short else 21)*cam
                z=z0+(226 if short else 410)*v
                return (s*(x+w*u),y+w*(.18*(1-u*u)-.19*u),z-5*u*cam)
            grid(lambda u,v:wing(2*u-1,v),10,34,pearl if short else glass)
            for u in (-1,1):
                l([wing(u,j/40) for j in range(41)],[1.94-.99*j/40 for j in range(41)],gold)
            tracks=[-1,-.58,-.12,.33,.68,1]
            def nerve(u,v):return u+.11*sin(v*6+u*2)*(1-abs(u))
            for u in tracks[1:-1]:
                l([wing(nerve(u,t/28),t/28) for t in range(29)],[1.23-.63*t/28 for t in range(29)],vein,5)
            for q,(u,v) in enumerate(zip(tracks,tracks[1:])):
                for t in range(3,14,2):
                    a=(t+.5*(q%2)+rng.uniform(-.17,.17))/15
                    d=(.065 if q<2 else -.05)
                    l([wing(nerve(u,a),a),wing(nerve((u+v)*.5,a+d*.6),a+d*.6),wing(nerve(v,a+d),a+d)],.72,light,5)
    # This portrait uses the same eye construction as the basket dancer.

    section('Neck and face')
    shape([(98,29,27,0,4),(125,26,25,0,0),(138,24,24,0,0),(154,25,23,0,0),(166,28,28)],skin,26)
    face_rows=[(30,15,28,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
         (78,41,50,0,-1),(86,40.5,50,0,-1),(94,41,50,0,-1),
         (101,40.5,49,0,-2),(108,39,48,0,-3),(115,35.5,47,0,-4),
         (122,32,43,0,-7),(130,28.5,37,0,-12),(136,21,30,0,-18),
         (140,13,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(2.8*hill(19,80,14,5)-3.4*hill(17,89,10,6)+
                4.7*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                7*hill(0,95,5.9,14)+7.5*hill(0,103,6.5,5.3)+
                7.7*hill(6.6,104,4,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x,y-relief*max(0,cos(a))**.35,z
    head=shape(face_rows,skin,88,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','773521')
    lid=mat('Rose shadow','5e2a1e')
    lip=mat('Vermilion','813225',0,.47)
    lower=mat('Soft coral','b2543c',0,.43)
    cocoa=mat('Coffee','4c231b',0,.53)
    iris=mat('Hazel','7d4a20',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    pollen=mat('Pollen','ffe4b2',.09,.45)
    for s in (-1,1):
        b((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
        b((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
        l([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
        b((42*s,-7,109),2.65,gold,9,6)
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Eyes and pollen dots')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,81),(10,79.7),(16,78),(21.5,77.4),(26.5,78.5),(30,81)]],
          [.45,2,2.32,1.95,1.11,.14],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=7+20*u
            z=91.6-2.8*u+(v-.57)*7.69*w
            return brow(x,z,.85+(1.42+1.24*sin(pi*v))*w+d)
        grid(lens,16,6,white)
        def disc(t,r,d):
            # The iris follows the curvature of the sculpted eye.
            u=.47+r*sin(t)*.198
            v=.485+r*cos(t)*.488
            return lens(u,v,d)
        grid(lambda u,v:disc(u*tau,.01+v,.2),17,3,iris,True)
        l([disc(i*tau/20,.98,.3) for i in range(20)],.44,cocoa,5,True)
        grid(lambda u,v:disc(u*tau,.01+v*.63,.49),15,3,pupil,True)
        b(lens(.47-.078*s,.28,.8),.97,white,8,5)
        b(lens(.47+.09*s,.65,.7),.46,white,6,4)
        l([lens(i/14,0,.45) for i in range(15)]+[brow(29.5,86.6,.68),brow(31,84.6,.41)],
            [.28+1.15*sin(i*pi/18) for i in range(15)]+[.83,.08],pupil,7)
        l([lens(i/14,1,.28) for i in range(15)], [.25+.65*sin(i*pi/15) for i in range(15)],lid,6)
        l([brow(x,z,.45) for x,z in ((9,85.8),(15,83),(20,82.5),(25,83.5),(29,85))],
           [.09,.77,.71,.55,.09],ear,6,False,3)
        for j in range(3):
            l([lens(.75+.08*j,0,.7),brow(25.5+2.35*j,82.9+j*.56,.74)],[.94,.04],pupil,6)
        for i in range(19):
            x=rng.uniform(18,36)
            z=rng.uniform(96,102.2)-.024*(x-24)**2
            if i>=13: x,z=rng.uniform(25,34),rng.uniform(62,77)
            b(brow(x,z,.58),rng.uniform(.43,1.17),pollen,6,3)
    section('Smile')
    def lips(u,v,top):
        x=(u-.5)*31
        n=abs(x/15.5)
        z=118-2.5*n**2
        w=(sin(pi*u))**.76
        dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    section('Gathered curls')

    sand,flax,ivory,wheat='bf9165','e1bd89','fbe7bb','d3a66e'
    b((0,20,63),(48,46,54),sand,25,16)
    b((0,-7,42),(43,38,24),flax,23,13)
    # Close coils taper towards the nape, staying clear of both wing roots.
    for j in range(6):
        count=9+2*j
        for i in range(count):
            a=(i+.45*(j%2))*tau/count
            if j>=2 and cos(a)>.58-(j-2)*.26:continue
            u=.32+j*.42
            x=44*sin(u)*sin(a)
            y=10-48*sin(u)*cos(a)+j*2
            z=66-48*cos(u)+rng.uniform(-3,3)
            if j==1:z-=4
            c=rng.choice([wheat,flax,flax,sand])
            r=rng.uniform(8.7,12.4)
            b((x,y,z),(r,r*1.1,r),c,12,8)
            normal=Vector((sin(u)*sin(a),-sin(u)*cos(a),-cos(u))).normalized()
            tangent=Vector((cos(a),sin(a),0))
            bdir=normal.cross(tangent)
            path=[]
            for k in range(14):
                q=k*.68+.71*i
                p=Vector((x,y,z))+normal*r*(.6+.47*k/13)+r*(1-.062*k)*(tangent*cos(q)+bdir*sin(q))
                path.append(p)
            l(path,[3.2-.15*k for k in range(14)],ivory if i%3 else flax,6)
    for s in (-1,1):
        for j in range(3):
            l([(s*x,y+j*6,z+3*j) for x,y,z in [(6,-37,38),(19,-41,42),(26,-38,37),(36,-26,45),(40,-23,54),(42,-18,61),(37,-19,66)]],[4,6,6,5,4,3.8,.4],(ivory,flax,wheat)[j],7,False,3)
        section('Paired drop earrings')
        l([(s*43,-7,105),(s*45,-9,118),(s*45,-9,135)],1.45,gold)
        b((s*45,-9,127),(3.8,2.45,11),gold,12,7)
        b((s*45,-11,126),(1.4,1.3,6),light,8,5)
        section(('Right' if s<0 else 'Left')+' feelers')
        for j in range(3):
            p=[(s*x,y,z) for x,y,z in [(29,-27,48+j*2),(42,-38,29+j*7),(61,-43,18+j*10),(76+6*j,-41,27+j*15),(78+j*9,-37,32+j*18)]]
            l(p,[1.45,1.18,1,.75,.63],copper,7,False,4)
            b(p[-1],(1.7,1.7,3.6),gold,9,6)

