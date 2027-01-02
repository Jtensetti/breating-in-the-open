"""The Green Guest. Open riding hat with a hollow rounded welt and a long bow."""
from horn_garden import *


def sunflower(p,out,r,n=13):
    p=V(p)
    normal=V(out).normalized()
    x=normal.cross(V((0,0,1))).normalized()
    z=x.cross(normal)
    for i in range(n):
        a=tau*i/n
        d=x*sin(a)+z*cos(a)
        leaf(p+d*.24*r,p+d*r-normal*r*.14,r*.15,'ffba31' if i%2 else 'ec8e1c',normal)
    orb(p+normal,(.38*r,)*3,'77351b',7,4)


def hat():
    # The upper row forms the inner rolled lip. No face spans the aperture.
    section('Open green crown')
    def edge(a):
        return 851-31*(1-cos(a))-3*sin(2*a)
    def ring(a,t):
        w,d,y,z=[(77,84,8,0),(76,82,8,10),(74,81,8,17),
                 (72,80,8,22),(69,78,8,22),(67,75,8,19)][t]
        return w*sin(a),y-d*cos(a),edge(a)+z
    rings=[[ring(tau*j/36,i) for j in range(36)] for i in range(6)]
    skin(rings,lambda i,j:RUST if i==0 else WHEAT if i==3 else '676025',cap=False)
    section('Curved green brim')
    def brim(a,t):
        x,y,z=ring(a,0)
        return x+45*t*sin(a),y-44*t*cos(a),z+t*(19*cos(2*a+.13)-24*cos(a))+22*t*t
    skin([[brim(tau*j/40,i/5) for j in range(40)] for i in range(6)],
         lambda i,j:'857332' if i==4 else '525524',cap=False)
    section('Wheat hat piping')
    pipe([brim(tau*j/40,1) for j in range(40)],2.3,WHEAT,5,True)
    section('Red hat knot')
    orb((0,95,811),(18,14,16),RUST,9,5)
    for s,side in SIDES:
        pipe([(0,95,808),(s*20,94,824),(s*28,90,817),(s*19,95,806),(0,95,811)],
             [7,9,8,7,6],'b83320',7)
        section(side+' ribbon')
        def ribbon(t,u):
            u=2*u-1
            q=10*t+.8*s
            return (s*(4+16*t+12*sin(q))+u*(12+6*sin(3*t)),
                    99+38*sin(pi*t*.68)+7*cos(q+.7)+u*7*cos(q),
                    813-(323+41*s)*t-31*u*t**3)
        sheet(ribbon,17,5,lambda i,j:'d4452d' if j==2 else 'af2c1f' if j==0 else RUST)
        section('Red hat knot')


def build():
    k=1
    portrait(k)
    hat()
    ochre='c1772c'
    chocolate='573026'
    def dye(i,j):
        n=min(j,31-j)
        if i<5:return ochre
        if n<max(0,(i-8)*.5):return SKIN[k]
        return '86452d' if n<1 else chocolate
    rows=body(k,dye,chocolate)
    section('Fringed lapels')
    for s,side in SIDES:
        for lift,shade in ((0,RUST),(4,WHEAT)):
            facing(rows,s,[(9+lift,558,3),(6+lift,583,2),(4+lift,639,3),
                           (21+lift,679,3),(38+lift,705,3),(28+lift,721,3)],3.8 if not lift else 2,shade)
        pipe([on(rows,s*x,z,3) for x,z in [(8,558),(26,572),(42,578),(55,572)]],3,WHEAT)
        for t in (596,629,670):
            x=29 if t<661 else 45
            sunflower(on(rows,s*x,t,6),(s*.49,-1,0),15,9)
            for direction in (1,-1):
                leaf(on(rows,s*x,t-18,3),on(rows,s*(x+direction*14),t+3,4),5,'9fa56d')
    for s,side in SIDES:
        arm=arms(k,s,side,lambda i,j:WHEAT if i in (0,3) else chocolate,
                 [1.32,1.19,1.05,1,1.63,1.7,1.6,1.38,1.2,1.18,1.13,1.1,1.13,1.11,1,1])
        leg=legs(k,s,side,ochre,'683e2d')
        section(side+' shoulder flower')
        sunflower((s*108,-21,680),(s*.81,-.74,.22),36,17)
        section(side+' sleeve garden')
        for z in (492,540,601,637):
            w,d,x,y=b.sample(arm,z)
            sunflower((x+s*.65*w,y-.86*d,z),(s*.65,-.84,.04),11,7)
            for j in (-1,1):
                x0=x+s*.65*w
                y0=y-.86*d
                leaf((x0,y0,z-11),(x0+j*14,y0+s*j*7,z+5),4.6,'a2a568',(s*.5,-1,0))
            leaf((x,y+d,z-7),(x-11*s,y+d,z+10),5,WHEAT,(0,1,0))
            leaf((x,y+d,z-9),(x+11*s,y+d,z+12),5,'889151',(0,1,0))
        section(side+' floral stripe')
        def point(z,a):
            w,d,x,y=b.sample(leg,z)
            return x+s*(w+1)*sin(a),y-(d+1)*cos(a),z
        for a in (.73,1.43):
            pipe([point(239+15*j,a) for j in range(18)],1.8,WHEAT,4)
        for j in range(8):
            z=250+31*j
            if j in (2,6):sunflower(point(z,1.04),(s*.87,-.57,.1),15,10)
            else:
                leaf(point(z-9,.93),point(z+13,1.38),5,WHEAT,(s*.8,-.4,0))
                leaf(point(z-9,1.22),point(z+8,.75),4,'829658',(s*.8,-.4,0))
        section(side+' boot vine')
        x=s*64
        pipe([(x,-26,92),(x+s*7,-31,131),(x,-35,178),(x,-37,210)],1.65,WHEAT,4)
        for j in range(4):
            leaf((x,-32-2*j,117+19*j),(x+(-1)**j*14,-30-2*j,134+19*j),3.7,WHEAT)
