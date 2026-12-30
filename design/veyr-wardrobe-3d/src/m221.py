"""221 · The Saddler. A Knytling in embroidered Tavaran riding dress."""
from form import *
from v110 import U, xyz, at, sph, seg, pipe, circle, surround, shape, skin, stitch, spow

def panel(rows,col):
    n=len(rows[0])
    faces=[]
    for i in range(len(rows)-1):
        for j in range(n-1):
            t=i*n+j
            faces.append((t,t+1,t+n+1,t+n))
    mesh([xyz(p) for row in rows for p in row],faces,col)

def leaf(a,b,r,c,normal=(0,-1,0),h=.48):
    a,b=Vector(a),Vector(b)
    v=(b-a).normalized()
    x=v.cross(Vector(normal)).normalized()
    y=x.cross(v)
    rows=[]
    for t,w in [(0,.05),(.39,.92),(.62,1),(.89,.43),(1,.028)]:
        m=a.lerp(b,t)+y*h*r*sin(pi*t)
        rows.append([m+w*r*(x*cos(tau*i/6)+y*h*sin(tau*i/6)) for i in range(6)])
    skin(rows,c,6)

def surf(rows,a,z,h=0):
    for p,q in zip(rows,rows[1:]):
        if z<=q[0]: break
    t=max(0,min(1,(z-p[0])/(q[0]-p[0])))
    x,y,u,v=[p[i]*(1-t)+q[i]*t for i in range(1,5)]
    return Vector((u+(x+h)*sin(a),v-(y+h)*cos(a),z))

def build():
    teal='233f3e'
    dark='162f30'
    ocean='305251'
    flax,straw,honey='f0c693','d9a660','e3b764'
    hide,walnut,worn,boot='784529','4b2b20','a4683d','6b4030'
    cloth,shadow,linen='f5e1be','c8a479','e7c89b'
    gold=mat('Saddle brass','e3a442',.6,.24)
    bronze=mat('Toasted bronze','ab702c',.48,.33)
    vermilion,amber,rust='ce4118','ee6112','932f1f'
    reed,lime,fern,bay,speck='84923d','a8ad4c','677c44','45634a','c4bf61'
    jaw,throat='f1d4a0','e1b976'
    rng=random.Random(221)
    section('Throat and chin')
    shape([(575,42,49),(593,52,55),(621,54,49),(651,48,46),(673,53,55),(696,69,67)],throat)
    for j in range(7):
        z=605+j*10
        for i in range(13):
            a=(i-6)*.193+.085*(j%2)
            sph((51*sin(a),-49*cos(a),z),(5.5,3.8,5.5),rng.choice([throat,'e8c58a',jaw]),7,4,(0,0,a))
    section('Saddler portrait')
    skull=[(660,25,-49,12),(665,48,-76,39),(675,69,-97,63),(687,83,-110,74),
           (702,96,-122,85),(715,103,-129,91),(722,104,-133,95),(731,104,-132,98),
           (743,101,-125,100),(754,96,-111,101),(764,90,-102,100),(779,87,-90,95),
           (796,82,-83,90),(809,77,-75,84),(821,68,-62,77),(831,57,-50,60),
           (838,38,-30,37),(842,17,-16,20),(844,4,-3,4)]
    def head(j,a):
        i=min(int(j),len(skull)-2)
        z,w,lo,hi=[x+(j-i)*(y-x) for x,y in zip(skull[i],skull[i+1])]
        d=cos(a)
        y=lo*spow(d,.86) if d>0 else hi*(-d)
        z+=10*exp(-((j-6)/3.3)**2)*exp(-((acos(cos(a))-.85)/.32)**2)
        return Vector((w*spow(sin(a),.92),y,z))
    def facecolour(j,i):
        if j<6: return jaw if j>1 else throat
        if j<9 and cos(i*tau/48)>.05: return ('d7c579','b6be63','96af56')[j-6]
        return fern
    skin([[head(j,i*tau/48) for i in range(48)] for j in range(len(skull))],facecolour,48)
    # Each scute is a shallow faceted domed hexagon fitted to the head.
    def tile(p,t,b,n,c,r=1):
        vv=[p+t*(q*cos(a))+b*(q*sin(a))+n*e for q,e in ((1,-.8),(.68,r*.75)) for a in [tau*i/6 for i in range(6)]]
        vv.append(p+r*n)
        fs=[(0,1,2,3,4,5)]
        for i in range(6):
            k=(i+1)%6; fs+=[(i,k,k+6,i+6),(6+i,6+k,12)]
        mesh([xyz(v) for v in vv],fs,c)
    section('Facial scales and crest')
    for j in [3.1,4,4.87,6.83,7.63,8.33,9.1,9.98,10.8,11.65,12.41,13.2,14.04,14.82,15.63,16.4]:
        count=int(skull[round(j)][1]*tau/(13 if j<6 else 13))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if (y<0 and 29<abs(x)<84 and 748<z<810) or (z<717 and y>25): continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 else rng.choice([reed,lime,'98ac5b',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['77934c','8c9a50','7c934f','99a454','628968'])
            tile(v,t*rng.uniform(6,7.8),b*rng.uniform(5.5,8),normal,c,1.3 if j<6 else 2.4)
    for x,y,z,r in [(0,-63,824,11),(-29,-56,820,9),(29,-56,820,9),(0,-79,812,7),(-53,-45,815,7),(53,-45,815,7)]:
        shape([(-r*.76,r*1.3,r*1.3),(0,r,r),(r*.7,r*.78,r*.78),(r*1.12,r*.48,r*.48),(r*1.22,r*.15,r*.15)],
              lambda j,i: (reed,lime,'c9bd61',speck)[j],10,p=(x,y,z),e=(.62,x*.009,0))
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.25*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.89*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(16*s,-124,749)
        sph(p,(9,6,8),'b2b65a',12,7,(-.3,0,s*.14))
        sph((s*16,-129,749),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*52,-80,773); e=(0,0,s*.58)
        def eye(x,y,z): return at(p,e,(s*x,y,z))
        sph(p,(31,17,31),'6f803b',24,14,e)
        sph(eye(0,-8,0),(26,15,25),'4b2a1c',24,14,e)
        sph(eye(0,-11,0),(22,15,21),mat('Amber iris','e59413',.1,.22),28,16,e)
        sph(eye(-2,-18,-2),(18.5,9,16.7),mat('Honey iris','ffd02f',.16,.22),24,14,e)
        sph(eye(-7,-25,0),(10.2,4.8,13.3),mat('Reptile pupil','301712',.1,.13),20,14,e)
        sph(eye(-8,-29,7),3.24,'fff5d8',10,7)
        sph(eye(-1,-27,4),1.25,'ffe697',8,6)
        for k in range(9):
            u=pi*(1+k/8); x=cos(u)*19; z=sin(u)*16-1
            sph(eye(x,-20,z),(1.2,1.2,1.7),'ffd766',7,4)
        pipe([eye(*v) for v in [(-36,-9,-5),(-29,-14,9),(-18,-11,23),(-3,-8,31),(14,-6,28),(28,-5,15),(35,-1,-1)]],[2,6,8,8,7,5,.5],lime,9,3)
        pipe([eye(*v) for v in [(-30,-10,-3),(-24,-13,11),(-13,-15,21),(3,-14,24),(18,-13,19),(25,-11,8),(29,-6,-2)]],[1,3,3.8,3.8,3.5,2,.8],'d3bd58',7,3)
        pipe([eye(*v) for v in [(-33,-21,-4),(-16,-19,-16),(1,-17,-21),(21,-12,-20),(29,-8,-10),(40,1,-14)]],[1,4,5,5,3,.8],'baca67',8,3)
        for k in range(6):
            q=pi*(.15+.13*k); sph(eye(cos(q)*30,-13,30*sin(q)+1),(3.8,2.5,3.8),speck,9,5,e)

    section('Turned straw brim')
    # The rear falls behind the nape, the temples curl up out of the way of the eyes.
    def brim(a,t,h=0):
        rise=79*t*cos(a)+55*t**3*sin(a)**8
        return Vector((171*t*sin(a),12-160*t*cos(a),832-59*t*t+rise+h))
    skin([[brim(i*tau/56,t,h) for i in range(56)] for t,h in [
        (.36,-3),(.48,-3),(.57,-3),(.68,-3),(.78,-3),(.89,-3),(.96,-3),(1,-2),
        (1,2),(.96,3),(.89,3),(.78,3),(.68,3),(.57,3),(.48,3),(.36,3)]],
        lambda j,i: 'b17c42' if j<7 else straw,56,True,True)
    for t in [.54,.63,.72,.81,.9,1]:
        for d in (-1,1):
            pipe([brim(a*tau/56,t,d*3.1) for a in range(56)],1.2 if t<1 else 2.4,
                'ae7239' if t<1 else honey,5,cl=True)
    for i in range(26):
        a=i*tau/26
        for d in (-1,1):
            pipe([brim(a-.07*k/7,.4+.595*k/7,d*3.1) for k in range(8)],
                1.04,'c78b4b' if d<0 else flax,5)
    section('Woven crown and band')
    def cap(a,r,z,h=0):
        return Vector(((r+h)*sin(a),9-(r+h)*1.055*cos(a),z+.41*r*cos(a)))
    crown=[(91,805),(87,836),(81,853),(69,868),(58,878),(43,885),(25,889),(7,890)]
    skin([[cap(i*tau/48,r,z) for i in range(48)] for r,z in crown],straw,48)
    for r,z in crown[2:-1]:
        pipe([cap(i*tau/42,r,z,.74) for i in range(42)],1.42,'b57c42',6,cl=True)
    for i in range(18):
        pipe([cap(tau*i/18+.005*z,r,z,1.3) for r,z in crown[1:-1]],1.08,flax,5)
    def hatband(a,t,h=0):
        return cap(a,92-11*t,811+44*t,h)
    skin([[hatband(i*tau/60,t,h) for i in range(60)] for t,h in [(0,-2),(0,3),(.18,5),(.54,4),(.85,5),(1,3),(1,-2)]],
         rust,60,True,True)
    for t,r,c in [(0,3.2,walnut),(.095,1.4,honey),(.904,1.4,honey),(1,3.1,walnut)]:
        pipe([hatband(i*tau/56,t,4) for i in range(56)],r,c,6,cl=True)
    pipe([hatband(tau*j/144,.49+.18*sin(9*tau*j/144),5.8) for j in range(144)],1.34,honey,5,cl=True)
    for i in range(27):
        a=tau*i/27
        leaf(hatband(a,.49+.18*sin(9*a),5.8),
                 hatband(a+.146,.77 if i%2 else .21,6),3.7,honey,(sin(a),-cos(a),.25))

    section('Deerskin breeches')
    shape([(340,42,50),(366,103,84),(401,116,91),(439,96,81),(468,87,73)],hide,36,wr=.027)
    for s in (-1,1):
        side='Left' if s>0 else 'Right'
        section('Deerskin breeches')
        leg=[(91,28,30,70,2),(114,34,37,69,4),(136,42,46,68,4),(158,45,48,69,3),
             (169,43,47,69,1),(182,48,51,70,0),(194,44,53,70,-3),(208,49,56,70,-6),
             (220,59,61,72,-6),(244,69,66,74,-4),(268,72,74,75,1),(285,78,79,75,3),
             (316,75,80,74,4),(354,72,79,69,5),(385,63,70,62,5),(413,53,61,57,4),(436,44,51,48,3)]
        leg=[(z,w,d,x*s,y) for z,w,d,x,y in leg]
        def lp(a,z,h=0):
            p=surf(leg,a*s,z,h+1.4*sin(7*a+.061*z)+1.4*cos(3*a-.047*z))
            p.z+=exp(-((z-201)/51)**2)*6*sin(3*a+.16*z)
            return p
        skin([[lp(j*tau/32,z) for j in range(32)] for z,*_ in leg],hide,32)
        for a in [.36,.58]:
            path=[lp(a+.1*sin(.026*z),z,1.4) for z,*_ in leg[1:]]
            pipe(path,1.62,walnut,6)
            stitch([lp(a+.1*sin(.026*z)+.039,z,1.8) for z,*_ in leg[1:]],'cc905a',.91,10)
        section(side+' ankle boot')
        centre=(s*72,1,0)
        e=(0,0,s*.18)
        def foot(x,y,z): return at(centre,e,(x,y,z))
        shape([(0,23,20,0,17),(5,24,20,0,17),(18,22,19,0,17),(23,23,20,0,17)],walnut,20,.61,p=centre,e=e)
        shoe=[(-115,6,0,12),(-110,25,0,27),(-96,34,0,37),(-78,35,0,40),(-62,33,1,42),
              (-42,30,4,50),(-21,29,12,60),(0,30,17,68),(19,29,17,56),(34,22,17,43),(38,9,17,38)]
        skin([[foot(w*x,y,z+q) for x,q in [(1,3),(.92,0),(-.92,0),(-1,3),(-1,9),(-.91,12),(.91,12),(1,9)]]
             for y,w,z,t in shoe],lambda j,i: walnut if i in (0,1,2,3,7) else worn,8)
        skin([[foot(.97*w*sin(tau*i/20),y,z+9+(top-z-9)*max(0,cos(tau*i/20))**.75+min(0,cos(tau*i/20))*4)
              for i in range(20)] for y,w,z,top in shoe],lambda j,i: '89502e' if j<3 else boot,20)
        for w in (-1,1):
            pipe([foot(x*w*.99,y,z+9) for y,x,z,t in shoe],1.38,'c58a50',6)
        for y,w,z,t in [shoe[3],shoe[5]]:
            pipe([foot(w*sin(a),y-6*cos(a),z+9+(t-z-9)*max(0,cos(a))**.74) for a in
                 [-pi/2+pi*j/16 for j in range(17)]],2.42,walnut,7)
        shape([(42,28,35),(57,30,34),(67,32,34),(76,29,32),(93,32,34),(105,35,38),(112,36,39)],
              boot,26,wr=.035,p=centre,e=e)
        for z,r,c in [(103,2,walnut),(109,4,boot),(112,1.55,worn)]:
            circle(foot(0,0,z),35,38,r,c,e)
        pipe([foot(0,-35,55),foot(0,-32,76),foot(0,-37,106)],1.8,worn)
        pipe([foot(0,35,24),foot(0,35,55),foot(0,32,76),foot(0,37,106)],1.8,worn)

    section('Cream blouse')
    blouse=[(503,74,67,0,1),(530,81,76,0,-6),(547,94,92,0,-9),(566,96,94,0,-10),
            (583,98,88,0,-8),(610,100,74,0,1),(633,85,59,0,4),(647,61,53,0,5),(657,54,50,0,5)]
    shape(blouse,cloth,56,wr=.021,f=15)
    for s in (-1,1):
        pts=[(0,-99,586),(s*52,-86,624),(s*55,-47,640),(s*21,-81,611)]
        mesh([xyz(p) for p in pts],[(0,1,3),(1,2,3)],cloth)
        pipe(pts,1.54,linen,5,cl=True)
    for s in [-1,1]:
        for a in [.086,.27,.54]:
            pipe([surf(blouse,s*a,z,1.42) for z,*_ in blouse[:6]],1.46,linen,5)
        pipe([(0,-98,587),(s*22,-84,611),(s*55,-47,640),(s*54,-15,655),(s*43,31,662)],
             [1.4,3.4,5.2,5.4,3.6],flax,7,3)
    for z in [531,552,579]:
        sph(surf(blouse,0,z,2.4),4.65,gold,10,6)
    section('Laced saddle waistpiece')
    bod=[(396,128,112,0,6),(421,113,102,0,4),(448,98,88,0,2),
         (472,89,79,0,1),(501,85,75,0,-1),(526,89,80,0,-4),(544,94,87,0,-8)]
    def waist(a,z,h=0): return surf(bod,a,z,h-27*(1-min(1,max(0,cos(a)*1.30))))
    shape(bod[2:],hide,40)
    for s in (-1,1):
        panels=[]
        for i in range(9):
            f=i/8
            row=[]
            for j in range(24):
                t=j/23
                a=s*(.192*(1-f)+(pi-.192*(1-f))*t)
                z=(398+57*t)*(1-f)+(540-22*t)*f
                row.append(waist(a,z,4))
            panels.append(row)
        panel(panels,hide)
        for edge in [panels[0],panels[-1],[r[0] for r in panels]]:
            pipe(edge,3.58,walnut)
            pipe([(x*1.017,y*1.025,z+1) for x,y,z in edge],1.55,worn,5)
        for a,z in [(.51,431),(.47,507)]:
            pipe([waist(s*(a+.19*t*cos(8*t)),z+15*t*sin(8*t),6.2) for t in [i/20 for i in range(21)]],1.84,worn,6)
        for z in [492,509,526]:
            sph(waist(.12*s,z,6),4,bronze,9,5)
        for z in [492,509]:
            pipe([waist(s*.12,z,9),waist(0,z+8,11),waist(-s*.12,z+17,9)],1.48,honey,6)
    section('Round saddle buckle')
    skin([[waist(tau*j/44,z,r) for j in range(44)] for z,r in [(455,4),(457,10),(481,10),(483,4)]],
         boot,44)
    for z in [456,482]:
        pipe([waist(tau*j/44,z,10.4) for j in range(44)],1.72,worn,6,cl=True)
    for i in [-2,-1,1,2]:
        sph(waist(.16*i+.24*(1 if i>0 else -1),470,10.5),2.52,walnut,8,5)
    sph((3,-93,469),(23,6,20),boot,16,8)
    surround((3,-100,469),23,21,4.21,gold,n=32)
    pipe([(-20,-100,469),(1,-105,469)],2.8,gold,7)

    section('Teal swallowtail coat')
    coat=[(252,155,148,0,16),(300,161,142,0,16),(351,157,126,0,12),(389,149,116,0,9),
          (432,121,99,0,5),(469,99,87,0,4),(492,98,85,0,2),(519,108,90,0,-1),
          (552,111,96,0,-5),(577,112,101,0,-6),(601,115,91,0,0),(621,123,80,0,4),
          (636,117,72,0,7),(648,89,65,0,9),(660,77,62,0,10),(672,76,61,0,11)]
    def cp(a,z,h=0): return surf(coat,a,z,h)
    for s in (-1,1):
        section('Teal swallowtail coat')
        def panel_p(t,v,h=0):
            a=.81*(1-v)+v*.756
            a=a+(pi-.222*(1-v)-a)*t
            z0=354-93*t+26*sin(pi*t)
            z=z0+(494-z0)*v
            return cp(s*a,z,h+2.25*sin(a*11+v*.78))
        tails=[[panel_p(j/35,i/14) for j in range(36)] for i in range(15)]
        panel(tails,teal)
        for edge in [tails[0],[r[0] for r in tails],[r[-1] for r in tails]]:
            panel([edge,[(x*.93,y*.91,z+4) for x,y,z in edge]],dark)
            pipe(edge,4.52,dark,7)
            pipe([(1.021*x,1.022*y,z+1) for x,y,z in edge],1.53,honey,6)
        upper=[]
        for z,start in [(486,.77),(506,.66),(533,.62),(556,.61),(578,.6),(601,.55),
                        (621,.52),(636,.52),(648,.64),(660,.84),(672,.94)]:
            upper.append([cp(s*(start+(pi-start)*i/36),z,1.2*sin(i*.88+.019*z)) for i in range(37)])
        panel(upper,teal)
        edge=upper[0][::-1]+[r[0] for r in upper[1:]]+upper[-1][1:]
        panel([edge,[(x*.9,y*.88,z-2) for x,y,z in edge]],dark)
        pipe(edge,3.8,dark)
        pipe([(x*1.019,y*1.023,z) for x,y,z in edge],1.5,honey,5)
        for a in [1.01,2.52,pi-.01]:
            pipe([cp(s*a,z,1.7) for z,*_ in coat[5:-2]],1.83,dark)
        for z in [511,542,573]:
            p=cp(s*.791,z,2.4)
            sph(p,7.6,walnut,10,6)
            sph(p+Vector((s*2.15,-3,0)),6.54,gold,12,7)
        # Double point on the lapel, faced with a gold cord.
        lapel=[Vector((s*x,y,z)) for x,y,z in [(56,-95,588),(67,-86,609),(47,-72,643),
            (58,-42,671),(100,-36,650),(77,-66,626),(100,-63,601),(79,-81,596)]]
        mesh([xyz(p) for p in lapel+[(s*75,-84,617)]],[(i,(i+1)%8,8) for i in range(8)],ocean)
        pipe(lapel,3.33,dark,7,cl=True)
        pipe([p+Vector((0,-2.36,0)) for p in lapel],1.45,honey,6,cl=True)
        section('Embroidered poppies')
        def silk(t,v,h=3): return Vector(panel_p(1-t,v,h))
        def blossom(t,v,r):
            p=silk(t,v,5)
            n=Vector((s*.58,1,.26)).normalized()
            w=Vector((.85,-s*.51,0))
            for j in range(10):
                a=tau*j/10
                d=w*cos(a)+Vector((0,0,sin(a)))
                leaf(p,p+d*r+n*(3+3*sin(j)),r*.33,vermilion if j%2 else amber,n)
            sph(p+n*6,r*.245,'55291f',12,7)
            for i in range(9):
                a=tau*i/9
                sph(p+n*12+r*.18*(w*sin(a)+Vector((0,0,cos(a)))),r*.056,honey,7,4)
        pipe([silk(t,v) for t,v in [(.03,.078),(.092,.24),(.161,.42),(.18,.585)]],1.95,honey,6,3)
        for j in range(7):
            a=.053+j*.016
            v=.12+j*.051
            b=a+.12*(-1)**j
            leaf(silk(a,v),silk(b,v+.17),5.14,honey,(.43*s,1,.2))
        for t,v,b,k in [(.09,.22,.346,.34),(.21,.656,.077,.82),(.126,.74,.19,.872)]:
            pipe([silk(t,v),silk((t+b)/2,k-.035),silk(b,k)],1.74,straw,6,3)
            leaf(silk(b,k-.03),silk(b+.044,k+.052),7.42,vermilion,(.38*s,1,.24),.83)
            sph(silk(b,k-.024),6.2,reed,10,6)
        blossom(.182,.571,42)
        side='Right' if s<0 else 'Left'
        section(side+' tailored sleeve')
        sleeve=[(394,27,30,181,-25),(419,30,35,177,-20),(444,32,36,170,-14),
                (461,31,34,165,-9),(481,34,36,157,-3),(493,39,42,154,1),
                (503,33,40,151,3),(517,37,44,145,5),(539,31,42,140,5),
                (565,34,44,131,5),(589,38,47,120,4),(606,36,44,114,4),
                (621,27,35,110,4),(632,13,16,107,3)]
        sleeve=[(z,w,d,x*s,y) for z,w,d,x,y in sleeve]
        def sp(a,z,h=0): return surf(sleeve,a*s,z,h)
        shape(sleeve,teal,28,wr=.059,f=7)
        for z in [486,501,519]:
            pipe([sp(a,z+6*sin(3*a+z*.21),1) for a in [-1.4,-.92,-.22,.47,1.12,1.54]],[.44,2.1,3.54,4.1,2.8,.51],ocean,7,2)
        pipe([sp(1.42,z,1.9) for z,*_ in sleeve[1:]],1.88,dark,6)
        cuff=[[sp(j*tau/32,z,h) for j in range(32)] for z,h in [(391,2),(395,6),(437,6),(443,3),(444,1)]]
        skin(cuff,lambda j,i: ocean if j==1 else dark,32)
        for z in (396,438):
            pipe([sp(j*tau/32,z,6) for j in range(32)],2.25,walnut,6,cl=True)
            pipe([sp(j*tau/32,z+1,7) for j in range(32)],1.01,honey,5,cl=True)
        for z in (406,426):
            sph(sp(.73,z,7),6.51,gold,10,6)
        section(side+' scaled hand')
        wrist=[(330,18,24,189,-47),(342,23,26,188,-43),(360,22,25,186,-40),
               (381,18,20,183,-33),(400,19,21,181,-26),(418,22,24,177,-20)]
        wrist=[(z,w,d,x*s,y) for z,w,d,x,y in wrist]
        shape(wrist,reed,22)
        for j in range(3):
            y=-63+18*j
            z=[292,284,297][j]
            x=[193,203,198][j]
            ps=[(s*(x-6),y,349),(s*x,y-1,326),(s*(x-2),y-3,z+16),(s*(x-10),y-5,z)]
            pipe(ps,[10.6,9,7.9,6.84],lime,10,3)
            sph(ps[-1],7.1,lime,10,6)
            for a in [1,2]: sph(ps[a],(9,8,8.5),reed,9,5)
        thumb=[(s*176,-56,361),(s*170,-64,345),(s*162,-68,333),(s*155,-65,329)]
        pipe(thumb,[12,10,9,8],lime,10,3)
        sph(thumb[-1],8.23,lime,10,6)
        for j in range(7):
            z=342+8*j
            for i in range(7):
                a=(i-2)*.433+.19*(j%2)
                sph(surf(wrist,s*a,z,0),(4.33,2.73,4.47),rng.choice([reed,lime,speck]),7,4,(0,0,s*a))
    section('Spiral tail')
    # The curve turns under the vent, then coils in an oblique plane.
    ps=[Vector(p) for p in [(0,72,375),(0,107,357),(0,135,334),(-4,146,304),(-5,152,275)]]
    radii=[25,24,22,19,17]
    for j in range(82):
        a=pi+.111*j
        r=58*exp(-.027*j)
        ps.append(Vector((37+.74*r*cos(a),207+.90*r*cos(a),247+1.01*r*sin(a))))
        radii.append(15.4*exp(-j*.019))
    pipe(ps,radii,reed,14)
    for i in range(1,len(ps)-1,2):
        u=(ps[i+1]-ps[i-1]).normalized()
        v=u.cross(Vector((.57,-.82,0))).normalized()
        w=u.cross(v)
        r=radii[i]
        for j in range(8):
            a=(j+i*.27)*tau/8
            d=v*cos(a)+w*sin(a)
            tile(ps[i]+d*(r*.986),u*r*.39,u.cross(d)*r*.35,d,rng.choice([lime,fern,speck,reed]),r*.107)
    sph(ps[-1],radii[-1],lime)
