"""632 · The Bell Founder. A corvid in a split foundry apron.
Toe articulation from 612 with a wider stance and a longer hallux.
The 611 vane primitives use a shared Rookery Stair scale.
"""
from form import *
from m611 import (pt,ball3,cord,sweep,binding,rows3,grid,params,surface,leaf,
                  feather,stitch)


def build():
    rng=random.Random(632)
    talon,clay,cere='484051','302931','8e7873'
    black=mat('Obsidian','100d18',.02,.23)
    horn=mat('Bill keratin','504752',.07,.42)
    dove='a49690'
    amber=mat('Luminous amber','f7a830',.12,.25)
    chalk='fff3e1'
    ink=mat('Rook mantle','1f1f30',.03,.64)
    navy=mat('Blue black primaries','28283b',.07,.58)
    cobalt=mat('Slate blue coverts','3a4163',.09,.52)
    sheen='50587b'
    shaft='756f78'
    throat='c3b4a9'
    cream=mat('Sand linen','c7a670',0,.82)
    straw='a9774a'
    brown='533122'
    leather=mat('Sooted apron leather','4b3631',0,.54)
    warm=mat('Auburn gaiter hide','5f4031',0,.52)
    lap='9d643e'
    seam='ca8651'
    rust=mat('Cinnabar waistcoat','742c1d',0,.88)
    fold='622516'
    oak='b05428'
    gold=mat('Bell bronze','d6954b',.66,.35)
    gilt=mat('Bright rivets','edbb75',.61,.3)
    thread='eab577'
    section('Seat')
    hip=[(285,36,41,0,3),(335,97,72,0,3),(393,106,77,0,0),
         (460,95,71,0,0),(510,87,68,0,0),(539,77,64,0,0)]
    rows3(hip,cream,42)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' foot and talons')
        # The three forward toes spread under the landing load. The hallux
        # curves behind the foot with a short, strongly hooked claw.
        dx=s*76
        shank=[(14,15,20,dx,4),(23,19,23,dx,5),(32,16,21,dx,7),(48,13,16,dx,7),
               (65,14,15,dx,7),(76,16,17,s*76,8),(90,17,18,s*76,10),(117,23,24,s*76,7),(163,25,29,s*76,5)]
        rows3(shank,talon,20)
        for z in range(33,85,7):
            x,y,c,d=params(shank,z)
            binding((c,d,z),x-1,y-1,2.1,clay,17)
            ball3((c,d-y+1,z+2.35),(x*.73,2.9,3.8),cere,9,5)
        for j,(xx,yy) in enumerate([(14,-101),(41,-55),(-40,-54),(2,65)]):
            v=Vector((xx*s,yy,0));w=v.normalized()
            lateral=w.cross(Vector((0,0,1)))
            def toe(t,z):
                return Vector((dx,6,z))+v*t+lateral*(sin(t*pi)*(-4 if j==2 else 4))
            base=[toe(t,z) for t,z in [(0,28),(.2,22),(.44,14),(.68,10),(.82,10),(1,12)]]
            sweep(base,[14,13,10.8,9,10,8.5],talon,10)
            count=12 if not j else 9
            for i in range(1,count):
                t=i/count
                centre=toe(t,10+17*(1-t)**2.4+1.4*t)
                r=12-3.1*t
                pts=[centre+r*(lateral*cos(pi*k/7)+Vector((0,0,sin(pi*k/7)))) for k in range(8)]
                cord(pts,1.51,clay,5)
                cord([v+w*2.15 for v in pts[1:-1]],1.11,cere,4)
            p=base[-1]
            sweep([p-w*3,p+w*4+Vector((0,0,1)),p+w*13+Vector((0,0,-1)),
                  p+w*19+Vector((0,0,-6)),p+w*24+Vector((0,0,-11.5))],[6.5,7.3,5.3,3.1,.42],horn,10)
            sweep([p+Vector((0,0,7)),p+w*9+Vector((0,0,6)),p+w*17+Vector((0,0,1))],[1,1.08,.22],dove,5)

        section(side+' buckled gaiter')
        boot=[(79,24,27,76*s,8),(89,24,26,76*s,8),(107,23,26,76*s,6),
              (136,30,34,76*s,6),(169,38,41,74*s,4),(179,39,42,73*s,4),
              (185,37,41,73*s,4)]
        rows3(boot,leather,32)
        def gaiter(a,z,d=0):
            return surface(boot,s*a,z,d)
        for t in (81,175,182):
            cord([gaiter(i*tau/32,t,1.3) for i in range(32)],2.3,lap,7,True)
        cord([gaiter(.25,t,1.7) for t,*_ in boot],1.88,warm)
        for j,z in enumerate([99,145]):
            def strap(a,h,d=0):
                return gaiter(a,z+7*h+2*cos(a),3.7+d)
            grid([[strap(i*tau/36,k) for i in range(36)] for k in (-1,0,1)],warm,True,False)
            for k in (-1,1):
                cord([strap(i*tau/36,k) for i in range(36)],1.26,seam,6,True)
            cord([strap(a,h,3.8) for a,h in [(.65,-1.23),(1.28,-1.23),(1.28,1.23),(.65,1.23)]],2.04,gold,7,True)
            cord([strap(.82,0,5),strap(1.37,0,4)],1.54,gilt)
            for a in (.28,1.65):
                ball3(strap(a,0,1.8),2.52,gold,9,5)

        section(side+' sand breeches')
        leg=[(166,28,33,73,4),(180,42,48,74,3),(190,54,57,79,4),
          (207,49,56,81,4),(220,58,66,82,2),(238,68,72,82,-1),
          (268,65,68,80,-1),(305,59,65,76,0),(359,56,66,68,2),
          (404,53,60,58,1),(457,46,54,50,1),(501,40,47,45,2)]
        leg=[(z,x,y,s*d,e) for z,x,y,d,e in leg]
        def lp(a,z,d=0):
            k=exp(-((z-224)/50)**2)
            v=3.1*sin(10*a+.017*z)+2.17*sin(6*a-.016*z)+k*5.2*sin(4*a+z*.094)
            p=Vector(surface(leg,s*a,z,v+d))
            p.z+=k*(6*sin(2*a+.066*z)+3*cos(6*a-.091*z))
            return p
        grid([[lp(j*tau/44,166+i*9) for j in range(44)] for i in range(38)],cream)
        cord([lp(1.55,175+j*9,1.5) for j in range(34)],1.51,straw)
        stitch([lp(1.59,175+j*9,1.9) for j in range(34)],thread,.83,9)
        for k in (0,1):
            t=179+5*k
            cord([lp(i*tau/46,t,1) for i in range(46)],1.8,straw,6,True)

    section('Split foundry apron')
    def apron(a,v,d=0,back=False):
        z=523-(176+13*sin(a)**2 if back else 297-23*sin(a)**2)*v
        x=101+54*v**.78
        y=89+28*v
        d+=2*cos(7*a+4*v)+1.62*sin(13*a-2*v)+5*cos(2*a+13*v)*sin(pi*v)
        return (x+d)*sin(a),(y+d)*cos(a)*(1 if back else -1),z
    def edging(fn):
        for k in (0,1):
            paths=[fn(k,i/32,0) for i in range(33)]
            cord(paths,2.52,warm)
            stitch([fn(.016+.968*k,i/32,1.55) for i in range(33)],thread,.91,9)
        cord([fn(i/54,1,0) for i in range(55)],2.71,warm)
        stitch([fn(i/54,.973,1.71) for i in range(55)],thread,1.12,9)
    def front(u,v,d=0):
        return apron((2*u-1)*(.975+.035*v),v,d)
    grid([[front(i/54,j/29) for i in range(55)] for j in range(30)],leather,False)
    edging(front)
    for j in range(27):
        x=rng.uniform(.15,.83)
        y=rng.uniform(.19,.89)
        dx,dy=(.35,-.18) if j==0 else (rng.uniform(.02,.17),rng.uniform(-.13,.14))
        if not j:x,y=.68,.71
        for k,c in enumerate([brown,lap]):
            cord([front(x+dx*(i/6-.5),y+dy*(i/6-.5)+.003*sin(i*1.1+j)+.005*k,.92)
              for i in range(7)],[.15,.88,1.11,1.36,1.05,.78,.08],c,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' apron skirt')
        def rear(u,v,d=0):
            return apron(s*(.29+1.23*u+.13*v*(1-u)),v,d,True)
        grid([[rear(i/31,j/23) for i in range(32)] for j in range(24)],leather,False)
        edging(rear)
        section(side+' apron ties')
        edge=1 if s==1 else 0
        for v in (.092,.243):
            p=front(edge,v,1.4)
            q=rear(.96,(.335-v)*1.7,1.4)
            for anchor in (p,q):ball3(anchor,4,gold,9,5)
            z,z1=p[2],q[2]
            sweep([p,(s*111,-34,z*.65+z1*.35),(s*118,-17,z*.34+z1*.66),q],
                  [2.5,2.4,2.4,2.2],seam,7)
    section('Striped furnace sash')
    rows3([(511,104,89,0,0),(530,101,87,0,0),(564,98,82,0,0),(583,91,78,0,0)],fold,44)
    colours=[fold,oak,'c07640',thread,'c07640',rust,fold]
    for j in range(4):
        def wrap(u,v,d=0):
            a=u*tau
            z=502+18*j+26*v+6*sin(2*a+j*.9)+3*cos(3*a-.7*j)
            r=104-2*j+5*sin(pi*v)+2.5*sin(3*a+j)+d
            return r*sin(a),-(r-12)*cos(a),z
        grid([[wrap(i/73,k/7) for i in range(73)] for k in range(8)],lambda i,j:colours[i],True,False)
        for k in (0,1):
            cord([wrap(i/73,k) for i in range(73)],2.12,rust,6,True)
    section('Fringed sash knot')
    for j in range(2):
        def fall(u,v):
            x=-.41-(.28 if j else -.07)*v+.35*(u-.5)
            z=530-(176-47*j)*v
            return apron(x,max(0,(523-z)/289),24-8*j+2.6*sin(u*4*pi))[:2]+(z,)
        grid([[fall(i/14,k/20) for i in range(15)] for k in range(21)],
              lambda i,j:colours[i%7] if i>15 else colours[j%7],False)
        for k in (0,1):
            cord([fall(k,i/26) for i in range(27)],1.8,rust)
        for k in range(13):
            x,y,z=fall((k+.5)/13,1)
            sweep([(x,y,z),(x-1,y-2,z-20),(x-2,y-5,z-rng.uniform(32,47))],
                  [1.71,1.62,1.12],oak if k%3==0 else rust,6)
    ball3((-45,-95,536),(20,17,18),rust,18,9)
    for j in range(-2,3):
        sweep([(-61+j*4,-97,553),(-51+j*4,-109,544),(-38+j*4,-109,529),(-37+j*4,-96,521)],
              3.65,colours[j],7)

    section('Breast and shoulders')
    body=[(509,74,63,0,1),(555,84,66,0,-1),(589,89,69,0,-2),(622,89,75,0,-3),
          (667,99,79,0,-2),(698,111,72,0,-2),(718,99,68,0,0),(747,76,58,0,-1),
          (764,60,55,0,0)]
    rows3(body,ink,46)
    coat=[(578,105,82,0,0),(598,103,84,0,0),(620,99,84,0,-1),
          (661,113,91,0,-2),(706,122,84,0,-2),(733,118,78,0,0),
          (749,105,72,0,0),(767,73,71,0,0),(783,74,72,0,-1)]
    def opening(z):
        return .817*sqrt(max(0,1-((z-683)/58)**2))
    def vest(a,z,d=0):
        d+=1.62*cos(9*a+.009*z)+1.15*sin(15*a-.01*z)+1.32*sin(5*a+.11*z)
        return Vector(surface(coat,s*a,z,d))
    def slot(t,h=0):
        z=683+58*cos(t)
        a=pi/2+.817*sin(t)
        return vest(a,z,h)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' split waistcoat')
        for rear in (False,True):
            def sheet(u,z,d=0):
                a=u*(pi/2-opening(z))
                if not rear:a+=(1-u)*(.033+.62*max(0,(z-647)/136)**1.39)
                else:a+=(1-u)*.005
                if z<625:
                    k=(625-z)/47
                    a-=.15*u*k**.5
                    z+=k*(20*(1-u)**1.35)
                return vest(pi-a if rear else a,z,d)
            zs=list(range(578,625,6))+[683-58*cos(pi*i/28) for i in range(29)]+[746,752,758,765,771,777,783]
            grid([[sheet(i/22,z) for i in range(23)] for z in zs],rust,False)
            cord([sheet(0,z,.71) for z in zs],2.65,oak)
            stitch([sheet(.033,z,1.8) for z in zs],thread,1.09,9)
            for z in (578,783):
                cord([sheet(j/44,z,1) for j in range(45)],2.85,fold)
                stitch([sheet(j/55,z+(5 if z==578 else -5),1.35) for j in range(56)],thread,.86,8)
            cord([sheet(1,z,.8) for z in zs if z<=626],2.48,oak)
        cord([slot(j*tau/64,1) for j in range(64)],4.7,oak,8,True)
        stitch([slot(j*tau/96,5.51) for j in range(97)],thread,1.2,9)
        section(side+' bronze side lacing')
        for k in (-1,1):
            for z in (586,603,620):
                a=pi/2+k*.22-.08
                p=vest(a,z,1.3)
                ball3(p,4.6,brown,10,6)
                cord([vest(a+.055*cos(t),z+4.9*sin(t),4) for t in (tau*i/14 for i in range(14))],
                     1.14,gold,6,True)
                if z<620:
                    cord([vest(pi/2-.08+k*.22*(1-2*u),z+17*u,4+(2.6+2.2*k)*sin(pi*u))
                         for u in (i/12 for i in range(13))],1.99,seam,7)
    section('Tail socket')
    ball3((0,76,490),(30,24,27),ink,18,10)
    section('Blue black tail fan')
    for j in range(-4,5):
        a=j/4
        feather((18*a,99,489),(92*a,169-26*a*a,211+82*abs(a)),23-3*a*a,
            navy if j%2 else ink,(6*a,11,0),(.46*a,1,0),shaft,.42)
        feather((22*a,97,494),(80*a,178-24*a*a,280+67*a*a),19,
            navy if j%2 else cobalt,(6*a,12,0),(.42*a,1,0),sheen,.39)
    section('Short tail coverts')
    for j in range(-4,5):
        a=j/4
        feather((18*a,98,489),(51*a,153-11*a*a,380+33*a*a),13,
            cobalt if j%2 else navy,(6*a,12,0),(.42*a,1,0),sheen,.51)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' folded shoulder')
        wing=[(471,11,15,155,28),(524,18,34,152,17),(568,20,37,149,9),
            (627,24,36,139,1),(678,27,36,117,-2),(704,18,24,115,0),(722,8,11,108,0)]
        rows3([(z,x,y,d*s,e) for z,x,y,d,e in wing],ink,24)
        ball3((s*108,-1,678),(22,38,53),ink,22,12)
        def mirror(v):return (s*v[0],v[1],v[2])
        def flight(p,q,w,bend,n,k):
            feather(mirror(p),mirror(q),w,[ink,navy,navy,cobalt][k%4],mirror(bend),mirror(n),shaft,.45)
        section(side+' long primaries')
        for j in range(10):
            a=j/9
            y=-27+92*a
            flight((161-6*a,y*.6,541+16*a),(161+7*cos(a*pi),42+y,294+89*abs(2*a-1)+19*cos(a*8.46)),
                   19.4,(35,9,0),(1,.42*a-.21,0),j)
        section(side+' secondaries')
        for d in (-1,1):
            for j in range(6):
                a=j/5
                flight((152+9*a,24*d+11,566-22*a),(133+66*a,17+d*(40-18*a),378+72*a+39*cos(a*7)),
                    17.3,(14,14*d,0),(.7*a,d,0),j)
        section(side+' layered coverts')
        for j,(x,z,length,w) in enumerate([(145,605,196,17),(131,650,164,16),
                                            (122,680,130,15),(116,707,93,13),(113,722,61,11)]):
            for i in range(11):
                a=i*pi/10
                d=-cos(a)
                m=sin(a)
                p=(x+27*m,25*d,z-23*m)
                q=(x+13+46*m,46*d+5+9*m,z-length-17*m+9*sin(i*3.1+j))
                n=Vector((m,d,0))
                bend=n*(17 if j<3 else 14)
                c=[ink,cobalt,navy,cobalt][(i+j)%4]
                feather(mirror(p),mirror(q),w,c,mirror(bend),mirror(n),sheen,.51)

        # Shorter rows lie over the elbow, with the tips turned out to
        # form a stepped edge against the longer hanging flight feathers.
        for j in range(9):
            a=pi*(j+.5)/9
            m,d=sin(a),-cos(a)
            p=(118+10*m,18*d,726-9*m)
            q=(133+28*m,43*d+8,642-11*m+9*sin(2.1*j))
            n=Vector((m,d,0))
            feather(mirror(p),mirror(q),13,cobalt if j%2 else navy,mirror(n*14),mirror(n),sheen,.42)
        for j in range(10):
            a=pi*(j+.5)/10
            m,d=sin(a),-cos(a)
            p=(137+32*m,42*d+2,634-30*m+4*sin(4*a))
            q=(149+57*m,51*d+24,522-41*m+13*cos(3*a))
            n=Vector((m,d,0))
            feather(mirror(p),mirror(q),16,navy if j%2 else cobalt,mirror(n*14),mirror(n),shaft,.36)

    section('Raven skull and neck')
    neck=[(668,41,50,0,-11),(706,51,60,0,-10),(758,56,60,0,-8),(784,59,61,0,-9),
          (807,51,58,0,-13),(825,49,60,0,-14),(852,48,59,0,-12),(866,41,49,0,-9),
          (878,31,37,0,-4),(884,23,29,0,0),(888,4,9,0,0)]
    rows3(neck,ink,40)
    section('Ash throat')
    for i in range(4):
        for j in range(-4,5):
            a=j*.18
            p=Vector(surface(neck,a,764+15*i))
            q=Vector((j*(7.5+1.2*i),-91+2.21*j*j+1.8*i,703+20*i+8*abs(j)))
            feather(p,q,10.7,[throat,dove,'bbaea4'][abs(j+i)%3],(0,-11,0),(.6*a,-1,0),chalk,.52)
    section('Ruffled nape')
    for i in range(5):
        z=827+10*i
        for j in range(13):
            a=1.07+j*(tau-2.14)/12+.07*(i%2)
            n=Vector((sin(a),-cos(a),.25))
            p=Vector(surface(neck,a,z,-1))
            q=Vector(surface(neck,a+.05,z-34,8))+Vector((0,12,0))
            feather(p,q,15,navy if j%2 else cobalt,n*10,n,sheen,.52)
    section('Swept iron crest')
    for s in (-1,1):
        for k in range(8):
            q=k/7
            p=(s*(4+22*q),-64+4*k,857-19*q)
            end=(s*(3+70*q)-34*(1-q),36+48*q,901-69*q+10*sin(41*q))
            feather(p,end,11,cobalt if k%2 else navy,(8*s-6,-2,12),(s*.31,-.34,1),sheen,.53)
        for k in range(4):
            q=k/3
            feather((s*(6+19*q),-57+4*k,852-19*q),
               (s*(14+52*q)-24*(1-q),68+17*q,890-57*q+6*cos(k*4)),17,navy if k%2 else ink,
               (9*s,0,4),(s*.42,-.45,1),shaft,.42)
        for j in range(8):
            q=j/7
            feather((s*(21+9*q),-64+3*j,834-32*q),(s*(62+12*q),9+7*q,826-27*q),
                 10.1,navy if j%2 else cobalt,(s*14,-8,2),(s*.64,-.88,0),sheen,.64)

    section('Hooked upper bill')
    bill=[(-58,24,827,14),(-67,23,830,17),(-79,21,831,18),(-93,18,831,15),
         (-107,15,828,13),(-121,12,824,11),(-133,9,818,9),
         (-141,7,811,9.3),(-144,4.8,801,7.1),(-145,2.4,792,4.4),(-142,.61,786,1)]
    def billpoint(row,t):
        y,w,z,h=row
        return Vector((w*sin(t),y,z+h*(1.17 if cos(t)>0 else .7)*cos(t)))
    grid([[billpoint(row,tau*j/28) for j in range(28)] for row in bill],
         lambda i,j: talon if i<2 else horn)
    for s in (-1,1):
        cord([billpoint(row,s*1.89) for row in bill[:9]],[3.1,2.8,2.6,2.2,1.9,1.5,1.1,.64,.19],black,7)
        cord([billpoint(row,s*.69) for row in bill[2:9]],[1.3,1.2,1.1,.9,.8,.41,.13],dove,5)
        ball3((s*16,-88,841),(3.8,9.3,4.9),clay,14,9,(-.2,.09,s*.31))
        ball3((s*17,-89,842),(2.6,6.1,2.71),black,12,8,(-.2,.14,s*.31))
        sweep([(s*29,-59,824),(s*26,-68,826),(s*23,-76,827),(s*18,-95,825)],
              [2.4,2.7,2.4,1.2],seam,8)
    cord([billpoint(row,0) for row in bill[1:9]],[1.14,1.1,1,.95,.8,.68,.44,.27],dove,6)
    section('Lower mandible')
    lower=[(-58,24,815,9),(-68,22,813,9),(-85,19,813,8),(-105,14,812,6),
           (-124,9,811,4),(-136,3,808,2)]
    grid([[billpoint(row,tau*j/20) for j in range(20)] for row in lower],clay)
    for s in (-1,1):
        section(('Right' if s<0 else 'Left')+' amber eye')
        def eye(x,d,z):
            return Vector((s*(27+.61*x+.38*d),-62+.38*x-.61*d,849+.72*z+.21*x))
        for d,r,c in [(-2,(22,10,19),ink),(1,(16,8,14),black),(4,(12.5,6.51,11.87),black),
                      (5.9,(13.3,6.78,12.41),amber),(8.2,(7.5,5,7.93),black)]:
            ball3(eye(-1 if d>6 else 0,d,0),tuple(v*.72 for v in r),c,19,11,(0,-s*.19,s*.56))
        ball3(eye(-2.4*s-1.2,13.06,3.8),1.29,chalk,11,6)
        ball3(eye(2.6,12.78,-3.3),.87,cere,7,5)
        sweep([eye(-11,3,1),eye(-4,7.4,9),eye(5,6,9),eye(15,2,7)],
               [1.32,2.46,2.16,.52],black)
        sweep([eye(-13,.4,-1),eye(-7,6,-9),eye(4,5,-11),eye(16,0,-7)],
              [.66,1.81,2.07,.27],black)
        for i in range(3):
            p=eye(-17,5+i,3+3*i)
            q=eye(23,1-i,10+4*i)
            leaf(p,q,4+i,navy if i!=1 else cobalt,
                 (3*s,-4,4),(s*.6,-.8,0),.62)
        feather((s*4,-70,834),(s*11,-43,871),6,cobalt,(0,-4,3),(s*.18,-1,0),dove,.45)
