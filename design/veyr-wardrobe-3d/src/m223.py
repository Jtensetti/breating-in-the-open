"""223 · At the Well. A sun brim, scarlet diagonal closure and twin fern scrolls."""
from knyt_child import *


def build():
    head(223)
    earth,shale,coffee,leather,welt='805438','544f43','41261e','693823','a16333'
    brass=mat('Hand beaten brass','c2872e',.64,.36)
    gold=mat('Button highlights','ffd776',.54,.34)
    scarlet=mat('Felted scarlet','aa2418',rough=.79)
    binding,garnet,buff,wheat,flax='c04326','681b17','c18a51','ecb949','f6cf84'
    sage,pea,scale='868a2d','9ba83a','bec24f'

    def field(rows,c):
        n=len(rows[0])
        mesh([xyz(p) for row in rows for p in row],
             [(a,a+1,a+n+1,a+n) for a in range((len(rows)-1)*n) if (a+1)%n],c)
    def loop(f,r,c,n=36):
        pipe([f(tau*i/n) for i in range(n)],r,c,6,cl=True)
    def fit(prof,z):
        for a,b in zip(prof,prof[1:]):
            if z<=b[0]:
                t=max(0,(z-a[0])/(b[0]-a[0]))
                return [p+(q-p)*t for p,q in zip(a[1:],b[1:])]
        return prof[-1][1:]

    section('Seat')
    shape([(265,33,45),(294,89,61),(316,101,64),(372,96,63),(396,88,60)],earth,28,wr=.032)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' turnback boot')
        p=(s*68,0,0)
        e=(0,0,s*.14)
        def boot(x,y,z):return at(p,e,(x,y,z))
        shape([(0,41,49,0,-53),(7,44,55,0,-54),(14,43,54,0,-54)],coffee,24,.66,p=p,e=e)
        shape([(0,30,30,0,12),(10,32,31,0,12),(19,31,32,0,12)],coffee,20,.62,p=p,e=e)
        shape([(7,42,76,0,-31),(16,44,77,0,-31),(21,42,75,0,-31)],welt,28,.7,p=p,e=e)
        shape([(15,41,75,0,-31),(26,42,74,0,-31),(38,41,68,0,-26),(50,38,53,0,-14),
               (65,36,39,0,-3),(77,33,36),(83,34,38),(91,30,32),(111,33,35),
               (127,35,36),(157,36,40),(173,35,37)],leather,28,.8,.025,p=p,e=e)
        shape([(119,39,41),(123,45,46),(131,43,44),(155,42,45),(164,45,46),
               (170,43,45)],'75402a',28,.86,.037,p=p,e=e)
        for z,r,col in [(121,45,welt),(166,46,coffee)]:
            loop(lambda a:boot(r*sin(a),r*cos(a),z+5*sin(2*a+.2)),2.2,col)
        for t in (-1,1):
            pipe([boot(x*t,y,z) for x,y,z in [(36,0,124),(32,0,94),(35,-4,71),
                  (37,-13,50),(41,-29,36),(43,-43,18)]],1.7,welt,6,2)
            pipe([boot(t*x,y,z) for x,y,z in [(35,-80,36),(40,-65,30),(43,-45,22)]],1.5,coffee,5)
        pipe([boot(39*sin(i*pi/20),-61,20+21*cos(i*pi/20)) for i in range(-10,11)],1.8,coffee)
        section(side+' quilted trousers')
        prof=[(149,29,30,68,3),(173,37,43,68,4),(184,43,47,69,2),
              (194,55,58,66,-2),(211,61,60,63,-5),(233,62,64,61,-5),
              (260,63,69,60,-4),(297,61,69,58,-1),(323,60,66,54,2),(352,52,61,49,3),(383,42,55,46,2)]
        def leg(a,z,h=0):
            w,d,x,y=fit(prof,z)
            amp=1.6*sin(8*a+z*.04)+1.2*sin(4*a-z*.047)+3.3*exp(-((z-203)/34)**2)*cos(3*a+z*.116)
            return Vector((s*(x+(w+h+amp)*sin(a)),y-(d+h+amp)*cos(a),z+amp*.8))
        skin([[leg(tau*i/36,z) for i in range(36)] for z,*_ in prof],earth,36)
        for j in range(10):
            for d in (-1,1):
                pipe([leg(tau*j/10+d*(z-185)*.013,z,.35) for z in range(185,348,9)],.81,'6c462e',4)
        section(side+' patched knee')
        def patch(u,v,h=0):
            return leg(.93+.49*u+.054*v,252+28*v-4*u,4+h)
        field([[patch(i/7,j/5) for i in range(-7,8)] for j in range(-5,6)],shale)
        for t in (-1,1):
            for f in (lambda k:patch(k,t),lambda k:patch(t,k)):
                path=[f(i/8) for i in range(-8,9)]
                pipe(path,2.4,'524037',6)
                field([path,[q+Vector((-s*7,8,0)) for q in path]],coffee)
            for i in range(-4,5,2):
                pipe([patch(i/5,t*v,1.9) for v in (.87,1.12)],.9,'e4b46c',5)
                pipe([patch(t*v,i/5,1.9) for v in (.88,1.11)],.9,'e4b46c',5)
    section('Tail socket')
    pipe([(0,37,313),(0,79,314),(0,121,312)],[21,20,19],sage,16,3)
    section('Spiral tail')
    # A skew plane lets the coil read both in profile and from behind.
    path=[Vector((0,106,313)),Vector((-1,117,308)),Vector((-3,128,301))]
    rr=[19,18.3,18]
    for i in range(78):
        a=pi*.95+i*.126
        r=59-i*.704
        path.append(Vector((-51-r*cos(a)*.808,167+r*cos(a)*.59,279+r*sin(a))))
        rr.append(16-i*.144)
    pipe(path,rr,pea,13)
    for i in range(1,len(path)-2,2):
        sph(path[i]+Vector((-.59,.808,0))*rr[i]*.91,rr[i]*.255,scale if i%4==1 else pea,7,5)
    sph(path[-1],5,pea)


    section('Split linen shirt')
    shape([(341,113,84,0,-6),(387,101,77,0,-4),(473,87,68),
           (574,87,67),(611,77,58),(624,50,48),(651,49,47)],'d6ac7d',40,wr=.025)
    circle((0,0,649),50,47,2.4,buff)
    for s in (-1,1):
        def hem(a,t):
            z=380-t*(67-12*abs(sin(a))-42*max(0,-cos(a))**4)
            return Vector((s*(103+15*t)*sin(a),(73+19*t)*-cos(a)-8,z))
        field([[hem(.022+(pi-.044)*j/40,v/6) for j in range(41)] for v in range(7)],'ca9e6d')
        pipe([hem(.022+(pi-.044)*j/40,1) for j in range(41)],2.2,buff)
    section('Shirt facing')
    for s in (-1,1):
        for i in range(3):
            pipe([(s*(4+i*17),-101+2*i+6*i*i,315+3*i),(s*(4+i*16),-98+i+5*i*i,340+3*i),(s*(5+i*15),-90+4*i*i,357+8*i)],1.9,buff,6)
    section('Scarlet wrap jacket')
    coat=[(328,132,100),(382,122,98),(464,100,86),(518,89,80),
          (569,96,79),(603,99,70),(615,88,63),(638,57,51),(657,54,50)]
    def cut(a,z,h=0):
        w,d=fit(coat,z)
        h+=1.2*sin(12*a+z*.017)
        return Vector(((w+h)*sin(a),-(d+h)*cos(a),z))
    def bottom(a):
        return 333+15*abs(cos(a))**2+48*exp(-((a+.5)/.43)**2)+20*exp(-((abs(a)-pi)/.41)**2)
    def row(a,z):return cut(a,z+(bottom(a)-328)*max(0,(464-z)/136))
    # True raised rear hem and a cut-back front over the lower shirt.
    ring=[-pi+j*tau/72 for j in range(72)]
    skin([[row(a,z) for a in ring] for z in [328,347,370,392,422,451,464,510,544,570,603,615,638,657]],scarlet,72)
    loop(lambda a:cut(a,656,1),3.7,garnet,48)
    section('V collar')
    for s in (-1,1):
        grid=[[cut(s*t*.9*j/10,603+53*t,3.8) for j in range(11)] for t in (0.02,.16,.3,.44,.58,.72,.86,1)]
        field(grid,'c49463')
        pipe([r[-1] for r in grid],2.96,binding)
        pipe([r[0] for r in grid],1.7,buff)
    section('Scarlet wrap jacket')
    edging=[cut(a,bottom(a),1) for a in ring]
    pipe(edging,3.8,garnet,7,cl=True)
    stitch([cut(a,bottom(a)+5,1.9) for a in ring],wheat,1.25,8)
    pipe([cut(pi,z,1.6) for z in range(368,650,8)],1.9,binding)
    for t in (-1,1):
        stitch([cut(pi+t*.045,z,2) for z in range(368,651,10)],wheat,.89,9)
    section('Sloping placket')
    slope=[(383,-.647),(408,-.71),(451,-.74),(499,-.65),(544,-.48),(574,-.01),(605,.35),(639,.94),(656,1.32)]
    def rail(z,h,a=0):
        return cut(fit(slope,z)[0]+a,z,h)
    field([[rail(z,3.8,t*.046) for t in range(-2,3)] for z in range(383,656,4)],binding)
    for t in (-1,1):
        pipe([rail(z,4,t*.096) for z in range(383,656,5)],1.8,garnet)
    stitch([rail(z,5.6,-.044) for z in range(383,656,8)],wheat,1.1)
    for label,z in [('Low',420),('Lower middle',470),('Upper middle',521),('High',580)]:
        section(label+' brass button')
        a=fit(slope,z)[0]+(.336 if z>560 else .274)
        p=cut(a,z,6.1)
        e=(0,0,a)
        disc(p,8.7,8.7,16,brass,e,14)
        sph(p,(13,7.8,13),brass,16,8,e)
        surround(at(p,e,(0,-5,0)),10.3,10.3,1.5,gold,e,16)
        for i in range(5):
            phi=tau*i/5
            seg(at(p,e,(0,-8,0)),at(p,e,(7*sin(phi),-7,7*cos(phi))),1.8,1.15,gold,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' fern scroll')
        def back(a,z,h=2):return cut(pi-s*a,z,h)
        def stem(z):return .399+.105*cos((z-432)/38)
        pipe([back(stem(z),z) for z in range(435,610,4)],1.95,wheat,6)
        pipe([back(.297+.137*(1-i/49)*cos(i*.18),448-16*(1-i/49)*sin(i*.18))
              for i in range(49)],1.5,wheat,5)
        for t in (-1,1):
            for i in range(8):
                z=445+i*19+(t+1)*3.2
                a=stem(z)
                extent=.272-i*.013
                pipe([back(a+extent*t*u,z+23*u+4*sin(u*pi)) for u in (0,.25,.5,.75,1)],
                     [1.7,3.5,4,3.5,.4],wheat,7)
                pipe([back(a+extent*t*u,z+23*u+4*sin(u*pi),5.4) for u in (.19,.42,.69)],.86,flax,5)
        section(side+' gathered sleeve')
        sleeve=[(411,39,42,156,-8),(427,41,43,150,-7),(462,37,42,135,-6),
                (473,42,45,128,-5),(496,35,38,122,-1),(514,35,35,114,0),
                (552,37,38,100,0),(580,35,35,85,0),(596,28,30,78,0),(604,18,21,75,0)]
        def cuff(a,z,h=0):
            w,d,x,y=fit(sleeve,z)
            h+=1.56*sin(8*a+.043*z)
            return Vector((s*(x+(w+h)*sin(a)),y-(d+h)*cos(a),z+13*sin(a)))
        skin([[cuff(i*tau/36,z) for i in range(36)] for z,*_ in sleeve],scarlet,36)
        for z,r,c in [(412,3.8,garnet),(418,1.5,wheat),(428,1.7,wheat)]:
            loop(lambda a:cuff(a,z,1),r,c)
        for i in range(23):
            a=i*tau/23
            pipe([cuff(a,428,1.6),cuff(a+.093,437,2),cuff(a+.22,444,2)],[1.2,2.7,.4],wheat,6)
        pipe([cuff(1.63,z,1.1) for z,*_ in sleeve],1.6,binding,5)
        for i in (-1,1):
            guide=[cuff(i*.6,z,1.9) for z in [516,538,552,563,580,588,596]]
            pipe(guide,1.74,binding,5)
            stitch(guide,buff,.92)
        section(side+' forearm')
        pipe([(s*163,-10,391),(s*154,-8,415),(s*146,-5,438)],[21,20,20],sage,14)
        hand(s,side,164,-10,392)


    section('Crushed felt')
    felt=mat('Sun bleached umber','72491e',rough=.84)
    def hat(a,j,h=0):
        c=cos(a)
        fold=.87*sin(a*3+.6)+.55*cos(2*a-.7)
        wave=6*sin(3*a)+8*sin(2*a+.44)
        z,r,d,dx,dy,fx=[
            (764+57*c+wave,146,153,0,0,4),
            (777+47*c+wave*.72,136,135,0,1,3),
            (792+41*c,121,119,0,2,2),
            (807+34*c,113,113,-2,3,2),
            (825+27*c,106,108,-3,6,3),
            (846+18*c,101,103,-4,9,5),
            (854+11*c,96,98,-2,13,7),
            (868+9*c,91,93,4,10,9),
            (880+8*fold,81,76,6,8,14),
            (899+7*fold,61,55,7,5,11),
            (897+5*fold,45,34,8,3,8),
            (885+6*fold,26,17,7,0,5),
            (882,6,5,6,0,1)][j]
        z+=min(j,6)*(1.7*sin(a+.7)+.77*sin(3*a+1))
        z-=max(0,j-6)*2.5
        dx-=max(0,j-5)*2.1
        z+=11*sin(a-.7)*max(0,min(1,(j-6)/3))*min(1,(12-j)/2)
        return Vector((dx+(r+h+fx*fold)*sin(a),dy-(d+h+fx*fold)*c,z))
    ring=[tau*i/64 for i in range(64)]
    field([[hat(a,j) for a in ring+[tau]] for j in range(13)],felt)
    sph((-9,0,869),(11,11,7),felt)
    section('Hidden hat lining')
    shape([(804,87,87,0,7),(811,96,98,0,7),(825,88,89,0,7),(835,75,74,0,10),
           (849,60,55,0,9),(861,48,38,0,8)],coffee,32)
    section('Crushed felt')
    loop(lambda a:hat(a,0),3.8,welt,64)
    stitch([hat(a,0,1).lerp(hat(a,1,1),.43) for a in ring],buff,.86,8)
    section('Sun faded hatband')
    field([[hat(a,j,4.4) for a in ring+[tau]] for j in range(2,5)],'923825')
    loop(lambda a:hat(a,2,3),3.1,garnet,64)
    loop(lambda a:hat(a,4,3),3.1,garnet,64)
    loop(lambda a:hat(a,3,4),1.2,binding,64)

