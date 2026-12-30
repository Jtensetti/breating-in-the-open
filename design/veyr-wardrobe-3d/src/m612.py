"""612 · The Shaft Guard. An owl over a fleece-lined descent vest.
Claw articulation and vane sections follow the Birdfolk study in 611.
"""
from form import *
from m611 import (pt,ball3,cord,sweep,binding,rows3,grid,params,surface,leaf,
                  feather,banded,stitch)


def build():
    rng=random.Random(612)
    shell=mat('Weathered saffron','b77424',0,.66)
    ochre='d99638'
    welt='7f471e'
    gold=mat('Old brass','cf9451',.58,.36)
    gold2=mat('Polished edge','ffd184',.52,.36)
    copper='895334'
    linen='ffe2a8'
    leather=mat('Slate harness','423b42',0,.6)
    iron='71605a'
    ash='625155'
    dove='857976'
    slate='443439'
    seam='49301f'
    ink='232232'
    tip='5a4341'
    ivory=mat('Snow feather','f6e8d4',0,.73)
    chalk='fff5e3'
    buff='dfc5a5'
    smoke='b19a85'
    grey='816f70'
    wheat='eac99b'
    talon,clay,cere='d7bda3','855c40','ffe5bb'
    horn=mat('Graphite horn','2e242a',.07,.28)
    black=mat('Ink black','110d15',.03,.22)
    iris=mat('Honey iris','ffa31c',.06,.22)
    indigo=mat('Indigo canvas','32334f',0,.87)
    navy='252138'
    fleece=mat('Sheepskin','efd6ae',0,.92)

    section('Seat')
    hip=[(240,24,34,0,6),(275,62,52,0,3),(315,94,67,0,2),
         (364,106,76,0,0),(420,98,78,0,0),(467,88,66,0,0)]
    rows3(hip,indigo,42)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' foot and talons')
        # The three forward toes spread under the landing load. The hallux
        # curves behind the foot with a short, strongly hooked claw.
        dx=s*66
        shank=[(14,15,20,dx,4),(23,19,23,dx,5),(32,16,21,dx,7),(48,13,16,dx,7),
               (65,14,15,dx,7),(76,16,17,s*66,8),(90,17,18,s*66,10),(117,23,24,s*66,7),(163,25,29,s*66,5)]
        rows3(shank,talon,20)
        for z in range(33,111,8):
            x,y,c,d=params(shank,z)
            binding((c,d,z),x-1,y-1,2.1,clay,17)
            ball3((c,d-y+1,z+2.35),(x*.73,2.9,3.8),cere,9,5)
        for j,(xx,yy) in enumerate([(15,-95),(40,-54),(-37,-51),(1,61)]):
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

        section(side+' down cuff')
        for k in range(2):
            for i in range(16):
                a=tau*(i+k*.5)/16
                n=Vector((s*sin(a),-cos(a),0))
                p=Vector((66*s,7,153+12*k))+n*(21+6*k)
                q=p+n*6+Vector((0,0,-49+5*cos(6*a)+11*k))
                feather(p,q,7.8,ivory if i%2 else buff,11*n,n,smoke,.43)

        section(side+' wide indigo breeches')
        leg=[(147,31,34,65,6),(159,35,35,65,7),(171,45,46,66,8),
          (189,57,58,68,6),(220,68,71,70,0),(247,72,76,71,-4),
          (281,69,72,69,-4),(313,67,74,68,0),(356,63,74,65,4),
          (404,54,69,58,1),(457,45,56,48,1)]
        leg=[(z,x,y,s*d,e) for z,x,y,d,e in leg]
        def lp(a,z,d=0):
            k=exp(-((z-213)/46)**2)
            v=3.1*sin(10*a+.017*z)+2.17*sin(6*a-.016*z)+k*5.2*sin(4*a+z*.094)
            p=Vector(surface(leg,s*a,z,v+d))
            p.z+=k*(6*sin(2*a+.066*z)+3*cos(6*a-.091*z))
            return p
        grid([[lp(j*tau/44,147+i*10) for j in range(44)] for i in range(32)],indigo)
        for a in (-.46,.46,1.9):
            p=[lp(a,153+j*10,1.1) for j in range(30)]
            cord(p,1.16,navy)
            stitch([lp(a+.039,153+j*10,1.4) for j in range(30)],'bc854f',.73,11)
        stitch([lp(.45+.051*i,306-i*2.35,1.25) for i in range(29)],gold,.85,8)
        grid([[lp(j*tau/40,z,3+1.6*sin(j*2.65)) for j in range(40)] for z in range(146,163,4)],navy)
        for z in (147,161):
            cord([lp(j*tau/40,z,4.2) for j in range(40)],1.26,welt,6,True)
        for i in range(20):
            cord([lp(i*tau/20,z,5) for z in (149,154,159)],1.34,copper,5)

    # A rear fan of nine individually barred vanes. The top sits in the hem slit.
    section('Tail socket')
    ball3((0,72,418),(35,20,28),buff,22,12)
    section('Winter tail fan')
    for j in range(-4,5):
        a=j/4
        banded((23*a,87,410),(88*a,166-25*a*a,210+71*a*a),22-3*a*a,
            ivory,(5*a,-9,0),(.46*a,1,0),buff,grey,ivory)
    for j in range(-4,5):
        a=j/4
        banded((27*a,89,405),(82*a,157-17*a*a,277+40*a*a),19,
            buff if j%2 else ivory,(8*a,-6,0),(.42*a,1,0),smoke,ash,ivory)

    section('Shoulders and down')
    body=[(429,72,66,0,1),(469,81,68,0,0),(533,86,67,0,-2),(576,93,76,0,-3),
          (617,103,78,0,-1),(670,110,73,0,-1),(708,98,63,0,0),(732,64,52,0,-6)]
    rows3(body,buff,44)
    coat=[(350,131,112,0,9),(385,127,111,0,7),(429,119,107,0,3),
          (475,106,91,0,1),(514,100,86,0,0),(548,107,87,0,0),
          (578,116,91,0,-1),(626,124,94,0,-2),(669,131,92,0,0),
          (703,126,82,0,1),(727,112,73,0,0),(744,85,69,0,-1)]
    def opening(z):
        return .811*sqrt(max(0,1-((z-648)/82)**2))
    def vest(a,z,d=0):
        k=exp(-((z-524)/47)**2)
        d+=2.1*cos(9*a+.009*z)+1.4*sin(15*a-.01*z)+k*2.35*sin(5*a+.11*z)
        return Vector(surface(coat,s*a,z,d))
    def slot(t,h=0):
        z=648+82*cos(t)
        a=pi/2+.811*sin(t)
        if h<0:
            z=648+71*cos(t)
            a=pi/2+.681*sin(t)
            return vest(a,z,-2)
        return vest(a,z,h)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' ochre vest')
        for rear in (False,True):
            def sheet(u,z,d=0):
                a=u*(pi/2-opening(z))
                if z<566:
                    k=(566-z)/216
                    z+=k*(15*u+8*u**5+28*rear+62*rear*(1-u)**1.5)
                    a+=k**3*(.097 if not rear else .07)*(1-u)
                return vest(pi-a if rear else a,z,d)
            zs=list(range(350,566,8))+[648-82*cos(pi*i/32) for i in range(33)]+[736,744]
            grid([[sheet(i/22,z) for i in range(23)] for z in zs],
                 lambda j,i:ochre if i==0 or j<2 else shell,False)
            cord([sheet(0,z,.71) for z in zs],1.61,welt)
            cord([sheet(j/44,350,1) for j in range(45)],2.85,welt)
            stitch([sheet(j/55,361,1.35) for j in range(56)],linen,.8,8)
            stitch([sheet(.026,z,1.33) for z in zs],gold,.71,9)
        for d,c,r in [(0,welt,7.1),(2,ochre,4.35)]:
            cord([slot(j*tau/64,d) for j in range(64)],r,c,9,True)
        section(side+' inner fleece edge')
        cord([slot(j*tau/64,-10) for j in range(64)],9.72,fleece,10,True)
        for j in range(57):
            p=slot(j*tau/57,-10.7)
            ball3(p,rng.uniform(8.81,10.86),fleece if j%2 else wheat,8,5)
            ball3(p+Vector((s*4.5,-4,4.3)),5.34,ivory,7,4)

        # One independently editable latch per belt on each side.
        for j,z in enumerate([466,511]):
            section(side+(' upper latch' if j else ' lower latch'))
            def sidebelt(u,v,d=0):
                return vest(1.19+.78*u,z+v*10+4*(u-.5),3.8+d)
            grid([[sidebelt(i/17,v) for i in range(18)] for v in [-1,0,1]],leather,False)
            for k in (-1,1):
                cord([sidebelt(i/17,k) for i in range(18)],1.55,seam)
                stitch([sidebelt(i/17,k*.78,1.2) for i in range(18)],iron,.64,6)
            cord([sidebelt(u,v,3.8) for u,v in [(.25,-1.23),(.52,-1.23),(.52,1.23),(.25,1.23)]],2.96,gold,8,True)
            cord([sidebelt(.35,0,6),sidebelt(.55,0,5)],1.66,gold2)
            for u in (.088,.716,.891):
                ball3(sidebelt(u,0,1.2),2.73,gold,9,5)
                cord([sidebelt(u,0,-6),sidebelt(u,0,1)],2.3,copper,7)

        for rear in [False,True]:
            section('Back Y strap' if rear else 'Front Y strap')
            def harness(u,v,d=0):
                a=.078+v*.65+.099*u
                return vest(pi-a if rear else a,(637 if rear else 565)+(102 if rear else 161)*v-7*u,5+d)
            grid([[harness(u,i/28) for u in [-1,0,1]] for i in range(29)],leather,False)
            for k in (-1,1):
                cord([harness(k,i/32,1) for i in range(33)],1.99,iron)
                stitch([harness(.72*k,i/32,1.63) for i in range(33)],smoke,.71,7)
    s=1
    for rear in (True,False):
        section('Back Y strap' if rear else 'Front Y strap')
        def tab(u,v,d=0):
            a=u*.123
            z=(477+156*v) if rear else (446+116*v)
            return vest(pi-a if rear else a,z,5+d)
        grid([[tab(u,j/24) for u in (-1,0,1)] for j in range(25)],leather,False)
        for k in (-1,1):
            cord([tab(k,i/24) for i in range(25)],1.8,iron)
            cord([tab(k,.03,2),tab(-k,.15,2)],1.1,gold)
        cord([tab(u,v,4) for u,v in [(-1.3,1),(-1.3,.91),(1.3,.91),(1.3,1)]],2.76,gold,8,True)
        for v in (.01,.18,.83):
            cord([tab(u,v,2) for u in (-1,0,1)],2.35,iron)
    section('Standing rain collar')
    def collar(a,v,d=0):
        z=701+v*(68-53*max(0,cos(a))**4)+4*sin(4*a+.71*v)
        x=88-9*sin(pi*v)+3*sin(7*a+.3*v)
        y=82-9*sin(pi*v)
        return ((x+d)*sin(a),-(y+d)*cos(a)-8,z)
    grid([[collar(j*tau/56,i/13) for j in range(56)] for i in range(14)],shell,True,False)
    for v in (0,1):
        cord([collar(j*tau/56,v) for j in range(56)],2.76,welt,7,True)
        stitch([collar(j*tau/72,.05+.85*v,1.8) for j in range(73)],linen,.91,8)
    section('Offset throat buckle')
    def throat(u,v,d=0):
        return vest(.178+.71*u,692+10*v-6*u,10+d)
    grid([[throat(i/21,j) for i in range(22)] for j in (-1,0,1)],seam,False)
    for u in (.1,.86):ball3(throat(u,0,2.1),3.7,gold,10,6)
    cord([throat(u,v,4) for u,v in [(.29,-1.23),(.58,-1.23),(.58,1.23),(.29,1.23)]],2.66,gold2,8,True)
    cord([throat(.45,0,5),throat(.63,0,5)],1.72,gold)


    # Pale forewings grow in five overlapping rows around a folded elbow.
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' folded joint')
        wing=[(459,12,17,164,20),(521,26,42,161,9),(578,29,42,156,4),
            (627,33,41,136,0),(678,27,36,119,-3),(701,18,24,117,0),(713,8,11,113,0)]
        rows3([(z,x,y,d*s,e) for z,x,y,d,e in wing],buff,24)
        ball3((s*110,-1,650),(23,40,58),smoke,22,12)
        def mirror(v):return (s*v[0],v[1],v[2])
        def flight(p,q,w,bend,n,k):
            # Curved dark bars and a light tip follow each vane.
            c=chalk if k%3 else ivory
            banded(mirror(p),mirror(q),w,c,mirror(bend),mirror(n),smoke,
                   grey if k%4 else ash,c)
        section(side+' barred primaries')
        for j in range(10):
            a=j/9
            y=-27+92*a
            flight((161-6*a,y*.6,542+16*a),(175+23*cos(a*pi),21+y,260+65*abs(2*a-1)+23*sin(a*8.46)),
                   17.4,(26,9,0),(1,.42*a-.21,0),j)
        for d in (-1,1):
            for j in range(5):
                a=j/4
                flight((152+9*a,23*d,542-22*a),(145+38*a,15+d*(37-19*a),304+87*a+20*cos(a*7)),
                    15.3,(17,14*d,0),(.7*a,d,0),j)
        section(side+' spotted coverts')
        for j,(x,z,length,w) in enumerate([(148,601,200,17),(133,647,161,16),
                                            (127,673,130,15),(121,692,95,13),(118,703,65,11)]):
            for i in range(12):
                a=i*pi/11
                d=-cos(a)
                m=sin(a)
                p=(x+22*m,17*d,z-23*m)
                q=(x+18+32*m,42*d+6+9*m,z-length-17*m+9*sin(i*3.1+j))
                n=Vector((m,d,0))
                bend=n*(14 if j<3 else 11)
                c=ivory if (i+j)%3 else chalk
                feather(mirror(p),mirror(q),w,c,mirror(bend),mirror(n),smoke,.51)
                for k in (0,1):
                    start=Vector(p).lerp(Vector(q),.58-.18*k)+n*(w*.42)+bend*(1-.09*k)
                    end=Vector(p).lerp(Vector(q),.73-.19*k)+n*(w*.41)+bend*(.78+.21*k)
                    leaf(mirror(start),mirror(end),w*.48,grey if k==0 else smoke,mirror(n*1.1),mirror(n),.35)

    section('Owl throat and skull')
    neck=[(657,43,52,0,-10),(701,54,58,0,-12),(741,58,58,0,-10),(773,61,64,0,-11),
          (801,65,70,0,-12),(827,67,71,0,-11),(851,65,68,0,-9),(872,54,55,0,-4),
          (883,41,43,0,-1),(890,22,30,0,0),(893,4,9,0,0)]
    rows3(neck,ivory,40)
    for i in range(6):
        z=758+22*i
        for j in range(19):
            a=j*tau/19+.13*(i%2)
            if cos(a)>.42 and 794<z<870:continue
            n=Vector((sin(a),-cos(a),.25))
            p=Vector(surface(neck,a,z,-1))
            q=Vector(surface(neck,a+.05,z-45,7))
            feather(p,q,12.7,ivory if j%2 else chalk,n*9,n,buff,.52)
            if j%4 or z>810:
                leaf(p.lerp(q,.32)+n*13,p.lerp(q,.73)+n*12,6,ash if z>815 else smoke,n*2,n,.4)

    # The crown carries little paired bars all the way to the nape.
    section('Swept ear tufts')
    for s in (-1,1):
        for j in range(4):
            q=j/3
            p=(s*(26+13*q),-41+18*q,864-14*q)
            end=(s*(82+20*q),9+26*q,901-20*q+8*sin(j*4))
            banded(p,end,10.4,ivory,(5*s,0,-9),(s*.31,-.34,1),ash,grey,tip)
        for k in range(4):
            for j in range(6):
                a=k/3
                p=(s*(5+10*k),-68+17*j,866-2*k+9*sin(j*.76))
                q=(s*(7+18*k),-42+22*j,882-10*k+6*sin(2.4*j+k))
                feather(p,q,10,ivory,(5*s,0,6),(.2*s,-.21,1),buff,.4)
                leaf(Vector(p).lerp(Vector(q),.3)+Vector((0,-1,7)),Vector(q)+Vector((0,0,2)),
                     5.2,grey,(0,0,1),(.2*s,-.21,1),.47)

        section(('Left' if s>0 else 'Right')+' facial disc')
        for i in range(20):
            a=-1.24+i*.22
            p=(s*(27+18*cos(a)),-76+6*cos(a),835+16*sin(a))
            q=(s*(28+41*cos(a)),-70+31*cos(a),828+39*sin(a))
            feather(p,q,10.9,ivory if i%2 else chalk,(4*s,-5,2),(s*.56,-.92,0),buff,.51)
        for k in range(4):
            feather((s*5,-79,842+3*k),(s*(47+6*k),-59+2*k,862+4*k),6.4,
                    ivory if k%2 else chalk,(4*s,-8,3),(s*.26,-.98,0),smoke,.63)
        for j in range(6):
            a=j/5
            feather((s*(6+28*a),-75+3*a,802+8*a),(s*(11+24*a),-74+10*a,765+21*a),
                8.91,ivory,(s*4,-4,-1),(s*.6,-.88,0),buff,.56)

    section('Hooked upper bill and cere')
    bill=[(-71,14,809,10),(-77,13,809,11),(-83,12,812,12),(-89,11,813,12),
         (-98,10,811,11),(-105,9,810,10.4),(-110,7.8,804,9),
         (-114,5.4,798,7.3),(-115,3.4,792,4.7),(-113,1.9,787,3),(-111,.61,784,1)]
    def billpoint(row,t):
        y,w,z,h=row
        return Vector((w*sin(t),y,z+h*(1.17 if cos(t)>0 else .7)*cos(t)))
    grid([[billpoint(row,tau*j/28) for j in range(28)] for row in bill],
         lambda i,j: grey if i<2 else horn)
    for s in (-1,1):
        cord([billpoint(row,s*pi/2) for row in bill[:7]],[2.5,2.5,2.3,1.7,1.1,.78,.2],black,7)
        cord([billpoint(row,s*.69) for row in bill[2:9]],[.78,1.1,1.12,.96,.68,.44,.17],dove,5)
        ball3((s*9.4,-87,816),(2.5,5,4.8),talon,14,9,(-.2,.09,s*.31))
        ball3((s*10.7,-88,817),(1.6,3.1,2.49),horn,12,8,(-.2,.14,s*.31))
        sweep([(s*25,-63,810),(s*23,-75,810),(s*17,-86,811),(s*12,-92,810)],
              [2.4,2.7,2.4,1.2],cere,8)
    cord([billpoint(row,0) for row in bill[3:9]],[1.24,1.1,1,.8,.54,.27],dove,6)
    section('Lower mandible')
    lower=[(-69,16,805,6),(-74,15,804,6),(-81,14,804,6),(-92,10,802,5),
           (-103,7,799,4),(-108,3,796,2)]
    grid([[billpoint(row,tau*j/20) for j in range(20)] for row in lower],horn)
    for s in (-1,1):
        section(('Right' if s<0 else 'Left')+' amber eye')
        def eye(x,d,z):
            return Vector((s*(28+.93*x+.36*d),-83+.36*x-.93*d,841+z+.31*x))
        for d,r,c in [(-2,(22,10,19),ash),(1,(16,8,14),black),(4,(12.5,6.51,11.87),black),
                      (5.9,(13.3,6.78,12.41),iris),(8.2,(7.5,5,7.93),black)]:
            ball3(eye(-1 if d>6 else 0,d,0),r,c,21,12,(0,-s*.19,s*.38))
        ball3(eye(-2.4*s-1.2,13.06,3.8),1.81,chalk,11,6)
        ball3(eye(2.6,12.78,-3.3),.87,cere,7,5)
        sweep([eye(-11,3,1),eye(-4,7.4,9),eye(5,6,9),eye(15,2,7)],
               [1.32,2.46,2.16,.52],black)
        sweep([eye(-13,.4,-1),eye(-7,6,-9),eye(4,5,-11),eye(16,0,-7)],
              [.66,1.81,2.07,.27],black)
        for i in range(3):
            p=eye(-17,5+i,3+3*i)
            q=eye(23,1-i,10+4*i)
            leaf(p,q,4+i,chalk if i!=1 else smoke,
                 (3*s,-4,4),(s*.6,-.8,0),.62)
        feather((s*4,-70,834),(s*11,-43,871),6,grey,(0,-4,3),(s*.18,-1,0),dove,.45)
