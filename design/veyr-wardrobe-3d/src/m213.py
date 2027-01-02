"""213 · First Snow. Hood, cross-belts, weather cape and knee guards for sledging."""
from knyt_child import *


def build():
    head(213)
    rng=random.Random(213)
    gold=mat('Flax oil and turmeric','bf7520',0,.61)
    green,bark,sole='777538','563325','382523'
    yarn,light,rib='752217','a12d18','581714'
    earth,grain,leather='936035','db9a52','714632'
    linen,hemp,thread='edd8a3','ab885c','ffe0a2'
    bronze=mat('Rubbed buckle','be9255',.61,.39)
    sides=[(-1,'Right'),(1,'Left')]

    def panel(rows,c):
        n=len(rows[0])
        mesh([xyz(x) for r in rows for x in r],
             [(a,a+1,a+n+1,a+n) for a in range((len(rows)-1)*n) if (a+1)%n],c)

    section('Seat')
    shape([(240,25,30),(258,70,44),(283,99,66),(315,112,84),(350,105,82),
           (402,95,78)],earth,28,wr=.025)
    for s,side in sides:
        section(side+' snow breeches')
        rows=[(134,30,31,68,1),(148,35,38,68,1),(155,54,49,69,0),(164,58,56,69,-4),
              (175,56,49,69,-4),(185,65,58,69,-6),(196,67,61,69,-7),(214,62,63,69,-7),
              (236,61,65,68,-7),(254,62,63,66,-6),(282,60,67,61,0),
              (302,59,68,58,2),(337,56,66,55,2),(373,48,57,51,3)]
        def cloth(a,i):
            z,x,y,m,n=rows[i]
            w=(1.8+3.1*exp(-((z-175)/28)**2))
            r=w*(sin(7*a+.04*z+s)+.52*cos(4*a-.08*z))
            return Vector((s*(m+(x+r)*sin(a)),n-(y+r)*cos(a),z+w*sin(3*a+.081*z)))
        skin([[cloth(tau*j/28,i) for j in range(28)] for i in range(len(rows))],earth,28)
        seam=[cloth(1.47,i) for i in range(len(rows))]
        pipe(seam,1.8,leather,5)
        stitch([p+Vector((s*2,0,0)) for p in seam],grain,1.1,10)
        section(side+' round knee guard')
        def patch(a,t,b=0):
            x=39*spow(cos(a),.84)*t
            z=45*spow(sin(a),.84)*t
            return Vector((s*(68+x),-79+x*x*.012+z*z*.0025-b,218+z))
        skin([[patch(tau*j/32,k) for j in range(32)] for k in (.04,.46,.74,1)]+
             [[patch(tau*j/32,1,-17) for j in range(32)]],sole,32)
        pipe([patch(tau*j/32,.97,.72) for j in range(32)],1.9,bark,6,cl=True)
        for i in range(20):
            pipe([patch(tau*(i+k)/20,.87,1.35) for k in (0,.48)],1.16,hemp,5)
        section(side+' wool sock')
        shape([(99,30,30),(109,36,37),(121,35,34),(134,38,37),(151,34,32),(158,31,30)],
              hemp,28,p=(s*68,1,0))
        for i in range(18):
            a=tau*i/18
            pipe([(s*68+x*sin(a),1-x*cos(a),z) for x,z in [(32,103),(36,119),(38,134),(32,151)]],
                 3.65,linen,5)
        section(side+' laced boot')
        centre=(s*68,0,0)
        rotz=(0,0,s*.164)
        def boot(x,y,z):
            return at(centre,rotz,(x,y,z))
        def pieces(rows,c):
            shape(rows,c,24,.75,p=centre,e=rotz)
        pieces([(0,41,71,0,-28),(8,46,74,0,-28),(17,45,73,0,-28)],sole)
        pieces([(14,46,74,0,-28),(17,47,75,0,-28),(20,46,73,0,-28)],hemp)
        pieces([(18,45,73,0,-28),(30,45,71,0,-28),(39,43,66,0,-24),(50,37,53,0,-14),
                (61,33,43,0,-3),(76,34,36),(96,35,35),(108,35,35),(114,33,33)],leather)
        pieces([(106,36,36),(109,39,39),(117,39,38),(121,34,34)],bark)
        for d in (-1,1):
            pipe([boot(x*d,y,z) for x,y,z in [(39,-67,22),(43,-43,32),(38,-11,50),(34,22,47),(29,36,26)]],2.2,bark,6,2)
        laces=[[boot(13*d,y,z) for d in (-1,1)] for y,z in [(-66,49),(-52,58),(-42,68),(-36,82),(-36,95),(-36,107)]]
        for pair in laces:
            for p in pair:pin(p,4.7,bronze,rotz)
        for a,b in zip(laces,laces[1:]):
            for k in (0,1):
                pipe([a[k],(a[k]+b[1-k])*.5+Vector((0,-5,2.4*k)),b[1-k]],2.04,grain,6)
        for k in (-1,1):
            pipe([boot(k*x,y,z) for x,y,z in [(0,-39,105),(17,-47,114),(30,-42,104),(18,-44,101),
                  (0,-39,105),(9,-50,84)]],2.4,grain,6,k=3)
        for j in range(21):
            x=rng.uniform(-30,30)
            sph(boot(x,-95+.011*x*x,29+6*cos(x*.11)+rng.uniform(-4,4)),rng.uniform(1,3.8),linen,6,4)
        section(side+' under sleeve')
        shape([(406,26,29,s*151,-13),(419,33,34,s*148,-13),(442,28,30,s*144,-10),
               (478,27,29,s*132,-8),(505,29,30,s*118,-4),(546,32,34,s*102,-3),
               (579,32,35,s*91,-4),(606,22,26,s*77,-3)],green,24,wr=.034)
        section(side+' mitt cuff')
        shape([(380,25,28,s*157,-18),(390,28,29,s*155,-17),
               (415,27,29,s*149,-16),(430,25,27,s*147,-16)],yarn,24)
        for j in range(15):
            a=tau*j/15
            pipe([(s*x+26*sin(a),-17+28*cos(a),z) for z,x in [(382,157),(395,154),(416,149)]],
                 3.6,light,5)
        hand(s,side,157,-18,387)


    section('Olive smock')
    shape([(313,126,104),(326,122,104),(394,110,93),(463,104,89),(550,105,82),
           (590,108,76),(621,77,64),(644,48,42)],green,56,wr=.032,f=14)
    circle((0,0,316),125,104,3.8,'98824a',n=42)
    section('Tail socket')
    pipe([(55,54,324),(60,79,302),(70,114,277)],[22,20,18],'80873c',14,3)
    section('Spiral tail')
    tail=[Vector((64,101,288)),Vector((70,117,272)),Vector((81,131,256))]
    widths=[19,18.3,17.92]
    for j in range(56):
        t=j/55
        a=-2.56+tau*1.52*t
        r=46-41*t
        tail.append(Vector((108+.82*r*cos(a),177+.72*r*cos(a),282+r*sin(a))))
        widths.append(16.8-14.5*t)
    pipe(tail,widths,'939437',14)
    for i,p in enumerate(tail[3:-3:2]):
        t=(i*2)/55
        a=-2.56+tau*1.52*t
        v=Vector((.82*cos(a),.72*cos(a),sin(a))).normalized()
        sph(p+v*widths[i*2+3]*.89,widths[i*2+3]*.24,'b9b348',7,5)
    section('Mustard snow cape')
    def cover(a,t,b=0):
        v=abs((a+pi)%tau-pi)
        keys=[(0,346),(.45,398),(.87,385),(1.205,446),(1.58,468),(1.89,432),
              (2.18,397),(2.55,387),(pi,304)]
        h=next((x+(y-x)*(v-u)/(w-u) for (u,x),(w,y) in zip(keys,keys[1:]) if u<=v<=w),304)
        ridges=t*(5.2*sin(12*a+t*.73)+2.4*sin(19*a-t))
        radius=85+(60+62*sin(a)**4)*t**.64+b+ridges
        return Vector((radius*sin(a),-(73+69*t**.65+ridges+b)*cos(a),635+(h-635)*t))
    panel([[cover(j*tau/112,t/15) for j in range(113)] for t in range(16)],gold)
    edge=[cover(j*tau/112,1) for j in range(113)]
    panel([edge,[cover(j*tau/112,1,-5) for j in range(113)]],earth)
    pipe(edge[:-1],2.96,grain,6,cl=True)
    for j in range(84):
        a=tau*j/84
        pipe([cover(a+i*tau/84,1-.013*i,2.4) for i in (.08,.68)],1.32,thread,5)
        pipe([cover(a,1,1.9),cover(a,.954,1.5)],1.14,thread,5)
    section('Cross belts')
    # The diagonal follows the wrinkles. The tops disappear under the separate mantle.
    for d in (-1,1):
        for s in (-1,1):
            def route(t):
                a=s*(-.69+1.37*t)
                a=a if d<0 else pi-a
                z=621-194*t
                u=(635-z)/(635-cover(a,1).z)
                return cover(a,u,6.1+2.3*s-72*max(0,t-.9))
            path=[route(i/26) for i in range(27)]
            band(path,23,7,bark,leather,hemp,(0,d,.12))
            end=path[0]
            sph(end,(9,9,10),bark)
            q=route(.942)
            sph(q+Vector((s*4,d*4,0)),5.6,bronze,9,6)
            pipe(path[-2:],5.3,bark,6)
    section('Diamond slides')
    for d in (-1,1):
        p=cover(0 if d<0 else pi,.385 if d<0 else .337,14.4)
        e=(-d*.26,.785,0)
        buckle(p,31,31,3.55,bronze,e,False)
        if d>0:
            for k in (-1,1):pipe([at(p,e,(-14,1,k*14)),at(p,e,(14,1,-k*14))],2.2,grain)
    section('Storm yoke')
    # A shallow front V extends around the sides to shield the tops of the straps.
    def yoke(a,t,b=0):
        h=598-99*abs(sin(a))**1.47+11*(1-cos(a))
        return Vector(((67+137*t**.61+b)*sin(a),-(72+48*t+b+5*sin(pi*t))*cos(a),632+(h-632)*t+18*sin(pi*t)))
    panel([[yoke(j*tau/80,i/10) for j in range(81)] for i in range(11)],gold)
    pipe([yoke(j*tau/80,1) for j in range(80)],4,earth,6,cl=True)
    stitch([yoke(j*tau/80,.974,2) for j in range(81)],thread,1.6,9)
    section('Hood welt')
    for j in range(3):
        path=[]
        for i in range(56):
            a=i*tau/56
            path.append(Vector(((96-j*4)*sin(a),-(94-j*3)*cos(a),637+j*12-16*cos(a)-9*cos(2*a))))
        pipe(path,14 if j<2 else 11,[yarn,rib,yarn][j],10,cl=True)
        for i,p in enumerate(path):
            q=path[(i+1)%56]
            v=Vector((p.x,p.y,0)).normalized()
            pipe([p+v*11+Vector((0,0,-6)),q+v*10+Vector((0,0,6))],3.7,light if j!=1 else yarn,5)


    section('Drooping knit hood')
    # The opening is intentionally hollow, with an inward rolled rib.
    hoops=[(-63,745,124,111),(-46,744,128,119),(-26,747,129,122),
           (0,750,128,122),(31,752,126,118),(62,753,116,112),(84,762,102,97),
           (105,776,82,72),(133,788,53,46),(153,786,36,32),(173,771,24,20),
           (184,753,16,11),(187,743,4,3)]
    def hood(a,i,b=0):
        y,z,w,h=hoops[i]
        x=sin(a)
        v=cos(a)
        n=1+.027*sin(13*a+.57*i)+.013*sin(23*a-.48*i)
        return Vector((x*(w*n+b),y-13*v*(1-min(i/5,1.)),z+(n*h+b)*v))
    panel([[hood(a*tau/66,i) for a in range(67)] for i in range(len(hoops))],yarn)
    sph((0,187,744),5,yarn,8,6)
    for k in range(24):
        a=tau*k/24
        pipe([hood(a,i,.6) for i in range(11)], [2.4]*8+[2,1.8,1.1],rib if k%2 else light,5)
    section('Face ribbing')
    pipe([hood(tau*i/64,0) for i in range(64)],11.4,rib,8,cl=True)
    for j in range(51):
        a=j*tau/51
        path=[hood(a,1,1.9),hood(a+.022,0,9),hood(a+.041,0)+Vector((0,-11,0)),
              hood(a+.07,0,-9),hood(a+.08,1,-7)]
        pipe(path,5.6,light if j%3 else yarn,6)
    for k in range(24):
        a=tau*k/24
        for i in range(1,8):
            p=hood(a,i,1.9)
            pipe([hood(a-.08,i,1.5),p+Vector((0,11,0)),hood(a+.081,i,1.6)],2.3,
                 yarn if (i+k)%2 else light,5)
    for i in [-2,-1,0,1,2]:
        a=i*.19
        sph(hood(a,1,4),(9,9,10 if i else 15),'c0aa3c',10,7)
    section('Four hole fastener')
    p=(0,-121,606)
    disc(p,21,21,11,'805124')
    disc((0,-130,606),18,18,8,grain)
    surround((0,-134,606),18,18,2.4,bronze)
    for s in (-1,1):
        for d in (-1,1):
            pin((s*6,-135,606+d*6),3.7,sole)
        pipe([(-6,-137,606+s*6),(6,-137,606-s*6)],1.8,bark)

