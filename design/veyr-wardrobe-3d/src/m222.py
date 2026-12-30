"""222 · The Herd Counter. Stormkin in Tavara. Knytling lineage derived from 211 and 212."""
from m211 import U, xyz, at, sph, seg, pipe, circle, surround, shape, skin, spow
from form import *

def leaf(f,x,y,xx,yy,r,c,h=1.6,sway=0):
    """A domed stitch with a raised central vein, tapering at both ends."""
    dx=xx-x
    dy=yy-y
    a=max(.001,hypot(dx,dy))
    vx,vy=-dy/a,dx/a
    pp=[f(x,y,.4), f(xx,yy,.35)]
    ff=[]
    for j in range(1,5):
        t=j/5
        w=sin(pi*t)**.86
        X,Y=x+dx*t+vx*sway*w,y+dy*t+vy*sway*w
        for sign,d in [(-1,0),(0,h),(1,0),(0,-.8)]:
            pp.append(f(X+sign*r*w*vx,Y+sign*r*w*vy,.55+d*w))
        for i in range(4):
            i0=2+4*(j-1)+i
            i1=i0+1 if i<3 else i0-3
            ff.append((0,i1,i0) if j==1 else (i0-4,i1-4,i1,i0))
            if j==4: ff.append((i0,i1,1))
    mesh([xyz(p) for p in pp],ff,c)

def build():
    rng=random.Random(222)
    reed,lime,fern,speck='757e21','a6a637','596432','b5b452'
    jaw,throat='e5c084','cca66e'
    felt=mat('Aubergine felt','342d49',0,.91)
    weave=mat('Sun faded wool','453752',0,.87)
    navy,ink='28233d','191724'
    ivory,oat,honey='fff0cf','efcc9d','bd864d'
    blue,flame,gold,sage='555879','bc4b32','dca566','9b9f82'
    bronze=mat('Blackened brass','9a592e',.6,.38)
    light=mat('Relief brass','ffd58a',.43,.34)
    walnut,boot,worn='3b221d','633b2d','ab6a3c'
    scarlet,rust,madder='cd3921','79221f','9f2920'
    def shell(rows,folds=0):
        def at_z(a,z,h=0):
            for u,v in zip(rows,rows[1:]):
                if z<=v[0]:break
            t=max(0,min(1,(z-u[0])/(v[0]-u[0])))
            w,r,x,y=[p+(q-p)*t for p,q in zip(u[1:],v[1:])]
            h+=folds*(.7*sin(a*7+.06*z)+.27*sin(a*3-.19*z))
            return Vector((x+(w+h)*sin(a),y-(r+h)*cos(a),z))
        return at_z
    def grid(fn,n,m,c):
        gridverts=[xyz(fn(i/n,j/m)) for j in range(m+1) for i in range(n+1)]
        faces=[(q,q+1,q+n+2,q+n+1) for j in range(m) for i in range(n) for q in [j*(n+1)+i]]
        mesh(gridverts,faces,c)
    def scales(fn,start,end,size,cols,span=pi):
        for j,z in enumerate(range(start,end,size)):
            rx=(fn(.5*pi,z)-fn(-.5*pi,z)).length*.5
            n=max(3,round(rx*2*span/size))
            for i in range(n):
                a=(i+.5*(j%2)+rng.uniform(-.13,.13))*span*2/n-span
                p=fn(a,z+rng.uniform(-.14,.14)*size)
                tang=(fn(a+.03,z)-fn(a-.03,z)).normalized()
                up=(fn(a,z+1)-fn(a,z-1)).normalized()
                normal=tang.cross(up).normalized()
                c=rng.choice(cols) if not callable(cols) else cols(a,z)
                tile(p,tang*size*.48,up*size*.52,normal,c,size*.155)

    section('Muzzle and throat')
    shape([(545,46,54),(580,54,60),(610,55,61),(631,62,69)],throat)
    for i in range(5): circle((0,-2,580+i*9),54+i,59+i*.75,1.8,'b1834a')
    skull=[(683,22,-45,10),(688,45,-71,34),(699,64,-91,53),(710,78,-108,72),
           (723,89,-120,82),(732,94,-125,88),(737,97,-126,91),(744,98,-125,94),
           (754,97,-118,95),(767,94,-105,97),(780,90,-94,95),(798,88,-83,90),
           (814,84,-76,87),(832,78,-69,80),(846,71,-61,71),(858,55,-48,60),
           (867,34,-32,37),(871,15,-18,20),(873,3,-3,4)]
    def head(j,a):
        i=min(int(j),len(skull)-2)
        z,w,lo,hi=[x+(j-i)*(y-x) for x,y in zip(skull[i],skull[i+1])]
        d=cos(a)
        y=lo*spow(d,.86) if d>0 else hi*(-d)
        z+=10*exp(-((j-6)/3.3)**2)*exp(-((acos(cos(a))-.85)/.32)**2)
        return Vector((1.022*w*spow(sin(a),.92),y,z-73))
    def facecolour(j,i):
        if j<6: return (jaw if j>1 else throat) if cos(i*tau/48)>.05 else fern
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
    section('Olive scales')
    for j in [3.1,4,4.87,6.83,7.63,8.33,9.1,9.98,10.8,11.65,12.41,13.2,14.04,14.82,15.63,16.4]:
        count=int(skull[round(j)][1]*tau/(11 if j<6 else 12))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if j<6 and y>1:continue
            if (y<0 and 25<abs(x)<82 and 692<z<747) or (z<667 and y>25): continue
            if z>775: continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 and y<-20 else rng.choice([reed,lime,'b5b550',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['697428','62752c','899633','555f22','75872a'])
            tile(v,t*rng.uniform(5.5,7.1),b*rng.uniform(5.6,7.6),normal,c,1.4 if j<6 else 2.45)
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.1*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.89*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(16*s,-113,689)
        sph(p,(9,6,8),'b2b65a',12,7,(-.3,0,s*.14))
        sph((s*16,-118,689),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*55,-77,712); e=(0,0,s*.56)
        def eye(x,y,z): return at(p,e,(s*x*.89,y,z))
        sph(p,(30,16,28),'77762a',20,12,e)
        sph(eye(0,-8,0),(25,15,25),'492a13',20,12,e)
        sph(eye(0,-11,0),(21.5,15,21),mat('Amber iris','dc7f10',.1,.22),21,13,e)
        sph(eye(-2,-18,-2),(17.5,9,17.4),mat('Honey iris','ffb813',.16,.22),20,12,e)
        sph(eye(-6,-25,0),(11.7,4.5,13.3),mat('Reptile pupil','301712',.1,.13),18,12,e)
        sph(eye(-8,-28,7),2.6,'fff5d8',10,7)
        sph(eye(-1,-27,4),1.25,'ffe697',8,6)
        for k in range(9):
            u=pi*(1+k/8); x=cos(u)*19; z=sin(u)*16-1
            sph(eye(x,-20,z),(1.2,1.2,1.7),'ffd766',7,4)
        pipe([eye(*v) for v in [(-36,-9,-5),(-29,-14,9),(-18,-11,23),(-3,-8,31),(14,-6,28),(28,-5,15),(35,-1,-1)]],[2,6,8,8,7,5,.5],lime,9,3)
        pipe([eye(*v) for v in [(-30,-10,-3),(-24,-13,11),(-13,-15,21),(3,-14,24),(18,-13,19),(25,-11,8),(29,-6,-2)]],[1,3,3.8,3.8,3.5,2,.8],'d3bd58',7,3)
        pipe([eye(*v) for v in [(-33,-21,-4),(-16,-19,-16),(1,-17,-21),(21,-12,-20),(29,-8,-10),(40,1,-14)]],[1,4,5,5,3,.8],'c3c35b',8,3)
        for k in range(6):
            q=pi*(.15+.13*k); sph(eye(cos(q)*30,-13,30*sin(q)+1),(3.8,2.5,3.8),speck,9,5,e)

    section('Brow crowns')
    for i in range(-2,3):
        v=head(12.37-abs(i)*.27,i*.275)
        pipe([v+Vector((0,3,-2)),v+Vector((3*i,-5,7)),v+Vector((4*i,-8,14)),v+Vector((5*i,-9,17))],[9,8,5,1.2],lime,9,2)
    pipe([(0,-85,729),(0,-89,740),(0,-89,748)],[7,6,1],speck,9,2)
    # Twisted sheepskin rolls with irregular locks along the arris.
    def fleece(ps,r,cl=False):
        pipe(ps,r*.95,oat,9,cl=cl)
        for i,v in enumerate(ps):
            h=r*rng.uniform(.85,1.13)
            sph(v,(h*1.1,h*1.14,h*1.21),rng.choice([oat,'f2d3a7','e6bc8b','f9e1b5']),7,4,(.26,rng.uniform(-1,1),.3))
            if i%2:continue
            sph(v+Vector((rng.uniform(-1,1),rng.choice([-1,1]),rng.uniform(-.7,.7)))*h*.86,h*.52,ivory,5,3)
    # Pair of curving, branched motifs on the local tangent plane.
    def tree(f,w,h,accents=(sage,gold,flame),stalk=gold):
        def p(x,y,d):return f(x*w,y*h,d)
        pipe([p(x,y,1.1) for x,y in [(0,0),(.14,.32),(.03,.61),(.06,.89)]],[1.9,1.7,1.4,.75],stalk,6,3)
        leaf(p,.06,.85,.07,1,.12,accents[-1],1.6,.03)
        for j,c in enumerate(accents):
            y=.04+.238*j
            for sign in (-1,1):
                k=1-.164*j
                b=.11 if j<2 else .06
                def tip(x,t):return p(b+sign*k*x,y+t,1.2)
                pipe([tip(x,t) for x,t in [(0,0),(.18,.1),(.49,.164),(.84,.152),(.94,.103),(.81,.08),(.75,.11)]],[1.3,1.6,2.1,2.45,2,1.6,.7],c,6,2)
                leaf(p,b+sign*k*.25,y+.11,b+sign*k*.70,y+.23,.097,c,1.65,.03*sign)
                leaf(p,b+sign*k*.35,y+.14,b+sign*k*.69,y+.102,.075,accents[(j+1)%len(accents)],1.45,.025*sign)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leg')
        shape([(87,28,33,84*s),(165,37,44,80*s),(207,45,48,68*s),(264,53,60,55*s),(325,49,60,50*s)],navy,22,wr=.023)
        section(side+' ankle boot')
        centre=(s*84,1,0)
        e=(0,0,s*.21)
        def foot(x,y,z): return at(centre,e,(1.19*x,1.065*y,z))
        shape([(0,27,21,0,17),(5,29,21,0,17),(18,22,19,0,17),(23,27,21,0,17)],walnut,20,.61,p=centre,e=e)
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

        shaft=shell([(29,36,37,s*84,0),(59,35,39,s*84,0),(66,41,43,s*84,0),(74,38,38,s*84,0),
                     (86,40,41,s*81,0),(96,38,37,s*81,0),(116,45,47,s*79,0),(133,47,51,s*79,0),(172,48,55,s*77,0)],2.5)
        skin([[shaft(i*tau/32,z) for i in range(32)] for z in [29,57,65,68,74,86,96,116,133,172]],boot,32)
        for z in (63,68,132,138):
            pipe([shaft(i*tau/32,z+3*cos(i*tau/16),.6) for i in range(32)],2.1,walnut if z in (63,132) else worn,6,cl=True)
        tree(lambda x,z,d:shaft(s*.21+x/42,65+z,d),28,61,(worn,gold),worn)
        section(side+' palm')
        palm=shell([(317,11,26,188*s,-20),(332,21,32,188*s,-18),(351,25,32,186*s,-16),(376,19,25,182*s,-13),(402,21,26,182*s,-10)])
        skin([[palm(tau*i/20,z) for i in range(20)] for z in [317,332,351,376,402]],reed,20)
        scales(palm,330,377,9,[reed,lime,speck,fern])
        section(side+' grip')
        for j in range(3):
            y=-44+j*19
            x=(182+5*sin(j*pi/2))*s
            z=[281,268,274][j]
            ps=[(x,y,337),(x+s*7,y-3,316),(x+s*7,y-3,z+20),(x-s*2,y-6,z+5),(x-s*9,y-9,z)]
            pipe(ps,[11,11.2,9.2,8.7,6.6],reed,10,3)
            for k in range(1,3):sph(ps[k],(10,9,11),lime,10,6)
            sph(ps[-1],(7.5,7.2,9),lime,10,6,(0,s*.65,0))
            sph(at(ps[-1],None,(s*4,-3,-3)),(4.5,5.1,6),throat,9,6,(0,s*.69,0))
        pipe([(s*178,-37,354),(s*171,-55,336),(s*159,-60,318),(s*153,-63,304)],[13,10,9,7],reed,10,3)
        sph((s*153,-63,304),(7,7,9),lime,11,6)

        section(side+' sleeve')
        sleeve=shell([(380,44,46,s*179,-12),(396,39,46,s*176,-10),(419,41,47,s*172,-6),
                      (462,39,48,s*164,-3),(505,40,44,s*140,0),(549,42,44,s*108,0),(565,32,34,s*92,0)],1.9)
        skin([[sleeve(i*tau/28,z) for i in range(28)] for z in range(380,566,8)],felt,28)
        for z,c in [(402,navy),(407,gold),(414,flame)]:
            pipe([sleeve(i*tau/32,z+4*sin(i*tau/16),1) for i in range(32)],2,c,6,cl=True)
        tree(lambda x,z,d:sleeve(s*1.11+x/48,414+z,d),51,114,(gold,flame,sage),gold)
        tree(lambda x,z,d:sleeve(s*2.85+x/48,420+z,d),30,90,(gold,flame),gold)
        section(side+' fleece cuff')
        fleece([sleeve(i*tau/28,382+4*sin(i*tau/28),1) for i in range(28)],13,cl=True)
        section(side+' shoulder cap')
        def cap(a,v,h=0):
            return Vector((s*(117*(1-v)+69*v)+(53-v*20+h)*sin(a),-(57-v*18+h)*cos(a),518+27*s*sin(a)+v*(59-20*s*sin(a))))
        grid(lambda u,v:cap(u*tau,v),28,5,weave)
        for v,c in [(0,navy),(.09,gold),(.17,flame)]:
            pipe([cap(i*tau/32,v,1) for i in range(32)],2 if v else 4,c,7,cl=True)
    section('Seat and tail root')
    shape([(207,86,76),(236,96,85),(256,98,96,0,9),(292,94,83),(399,75,72)],ink,32)
    section('Curl')
    ps=[Vector(v) for v in [(0,71,265),(0,100,260),(0,128,255),(3,149,252),(10,169,252)]]
    radii=[25,23,20,17,15]
    for i in range(75):
        a=-pi/2+i*.118; r=52*exp(-i*.023)
        ps.append(Vector((15+.41*r*cos(a),182+r*cos(a),305+r*sin(a))))
        radii.append(14.4*exp(-i*.019))
    pipe(ps,radii,reed,16)
    for i in range(2,len(ps)-1,4):
        u=(ps[i+1]-ps[i-1]).normalized()
        v=u.cross(Vector((.82,-.67,0))).normalized(); w=u.cross(v)
        r=radii[i]
        for j in range(7):
            a=(j+i*.27)*tau/7; d=v*cos(a)+w*sin(a)
            tile(ps[i]+d*(r*.986),u*r*.39,u.cross(d)*r*.35,d,rng.choice([lime,fern,speck,reed]),r*.107)
    sph(ps[-1],radii[-1],lime)

    body=shell([(150,156,132,0,4),(184,151,131,0,4),(256,136,120,0,5),(354,117,103,0,2),
                (412,101,96,0,0),(433,99,93,0,0),(454,108,98,0,0),(507,109,102,0,0),
                (555,122,98,0,0),(573,118,92,0,0),(593,89,80,0,0),(609,67,65,0,0)],1.6)
    section('Quilted shoulders')
    def neck(a,z):
        v=body(a,z,-6*min(1,max(0,(433-z)/18)))
        v.z-=37*max(0,cos(a))**3*max(0,(z-542)/67)
        return v
    skin([[neck(i*tau/48,z) for i in range(48)] for z in [398,412,433,448,454,480,507,528,555,573,593,609]],felt,48)
    # A true opening divides the back seam. The two halves meet again below.
    def gap(z):return .003+.242*sqrt(max(0,1-((z-256)/32)**2))
    def wrap(z):return -.775+.0000138*(z-355)**2 if z<420 else -.717+.000039*(z-420)**2
    def hem(a):return 157+11*sin(a-.73)+4*sin(3*a)
    def panel(s,u,v,h=0):
        z=150+280*v
        a=(wrap(z)+s*.005)*(1-u)+u*s*(pi-gap(z))
        return body(a,z+(hem(a)-150)*max(0,1-(z-150)/65),h)
    for s in (-1,1):
        section('Right skirt' if s<0 else 'Left skirt')
        # Continuous cross-section. Through the outer cloth, facing, lining
        # and placket. The lining ends at the waist, where the cord binds it.
        def half(z):
            return ([panel(s,i/29,z) for i in range(30)] +
                    [panel(s,i/29,z,-5) for i in range(29,-1,-1)])
        gird=[half(i/40) for i in range(41)]
        verts=[xyz(v) for row in gird for v in row]
        faces=[]
        cols=[]
        for j in range(40):
            for i in range(60):
                a=j*60+i
                b=j*60+(i+1)%60
                faces.append((a,b,b+60,a+60))
                cols.append((weave if s<0 else felt) if i<29 else navy if i in (29,59) else oat)
        for t in (0,2400):
            for i in range(29):
                faces.append((t+i,t+i+1,t+58-i,t+59-i))
                cols.append(oat)
        mesh(verts,faces,cols)
        section('Bound hem')
        fleece([panel(s,i/44,0) for i in range(45)],16)
        pipe([panel(s,i/64,.11,2) for i in range(65)],2.25,gold,6)
        for j in range(11 if s<0 else 17):
            n=11 if s<0 else 17
            p=lambda x,z,d:panel(s,(j+.5+x)/n,.11+z,d)
            leaf(p,-.47,0,.03,.048,.048,flame,1.8,.012)
            leaf(p,-.01,0,.48,.032,.048,sage,1.8,-.012)
        section('Rear piping')
        for d,c in [(0,navy),(.063,gold)]:
            pipe([body(s*(pi-gap(z)-d),z,1.6) for z in range(166,601,5)],3 if d==0 else 1.65,c,7)
        section('Mirror sprays')
        tree(lambda x,z,d:body(s*(pi-.585+x/129),206+z,d),58,192,(gold,flame,gold),worn)
        tree(lambda x,z,d:body(s*(pi-.47+x/115),455+z,d),44,134,(sage,gold,flame),worn)
        tree(lambda x,z,d:body(s*(1.55+x/130),205+z,d),40,113,(sage,gold,flame),gold)
    section('Facing')
    fleece([body(wrap(z),z,4) for z in range(148,481,12)],12)
    fleece([body(wrap(z),z,4) for z in range(474,561,5)],12)
    for s in (-1,1):
        fleece([body(.025+s*i*.069,554+44*sin(i*pi/42),6) for i in range(22)],15)
    fleece([body(a,598+16*(-cos(a)),3) for a in [1.46+(tau-2.92)*i/34 for i in range(35)]],16)
    pipe([body(wrap(z)+.28,z,3) for z in range(167,567,4)],2.2,gold,7)
    tree(lambda x,z,d:body(-.68+x/106,519+z,d),34,43,(flame,gold),gold)
    tree(lambda x,z,d:body(wrap(213+z)+.66+x/132,213+z,d),45,120,(sage,gold,flame),worn)
    tree(lambda x,z,d:body(.18+x/106+z*.004,452+z,d),39,85,(gold,flame),gold)
    section('Stamped round clasps')
    for z in [228,296,365,421,475,525]:
        a=wrap(z)+.237; p=body(a,z,6+(15 if z==421 else 0))
        e=(0,0,a)
        sph(p,(15,8,15),bronze,16,8,e)
        surround(at(p,e,(0,-5,0)),12,12,1.6,light,e)
        sph(at(p,e,(0,-6,0)),(7,4,7),light,12,7,e)
        for i in range(9):sph(at(p,e,(9*cos(i*tau/9),-6,9*sin(i*tau/9))),1.65,light,5,3)
    # Two independent turns of rope leave the coat visible between the strands.
    section('Rope girdle')
    for j in (-1,1):
        for k,c in enumerate((rust,scarlet,madder)):
            ps=[]
            for i in range(128):
                a=tau*i/128
                u=17*a+tau*k/3
                z=422+8.9*j+5*sin(a-.23)+3.9*sin(u)
                ps.append(body(a,z,11+3.9*cos(u)))
            pipe(ps,5.78,c,6,cl=True)
    section('Knot and weights')
    knot=body(.64,425,29)
    for k in (-1,1):
        pipe([knot+Vector((k*(12*sin(a)+7),8*sin(a),17*cos(a))) for a in [tau*i/20 for i in range(20)]],8.3,madder if k<0 else scarlet,7,cl=True)
    pipe([knot+Vector((x,y,z)) for x,y,z in [(-18,-5,-11),(-11,-17,-8),(3,-20,3),(10,-13,15),(15,0,9)]],7.9,rust,8,3)
    for s in (-1,1):
        h=77 if s<0 else 116
        def pull(t):return knot+Vector((s*16*t+sin(t*3)*s*5,-3-26*t+4*s*t,-h*t))
        for k,c in enumerate((rust,scarlet,madder)):
            pipe([pull(i/32)+Vector((4*sin(u),4*cos(u),0)) for i in range(33) for u in [tau*k/3+i*.82]],5,c,6)
        tip=pull(1)
        for z,r,c in [(4,9,bronze),(0,10,navy),(-4,10,light),(-7,10,blue)]:
            circle(tip+Vector((0,0,z)),r,r,2.4,c,n=14)
        sph(tip+Vector((0,-5,-30)),(16,16,27),madder)
        for i in range(11):
            a=tau*i/11
            pipe([tip+Vector((r*sin(a+b),-r*cos(a+b)-.22*z,-z)) for r,z,b in [(8,6,0),(13,15,.1),(15,28,.2),(18,48,.22),(17,rng.uniform(53,66),.12)]],[3,4,5,5,3],rng.choice([rust,madder,scarlet]),6)
    # The crown leans over the nape, the rolled opening rises steeply above the eyes.
    def hood(a,t,d=0):
        w=102*(1-t**1.95)+2+d
        r=103*(1-t**2)+2+d
        y=5+49*t**1.56
        return Vector((w*sin(a),y-r*cos(a),724+171*t+(1-t)*(50*cos(a)+6*max(0,cos(a)))))
    section('Hood')
    def hoodcut(a,j,d):
        v=.77-.20*(1-2*acos(abs(cos(a)))/pi)
        t=(j/13)*v if j<13 else v+(j-13)*(1-v)/6
        return hood(a,t,d)
    skin([[hoodcut(i*tau/56,j,0) for i in range(56)] for j in range(20)]+
         [[hoodcut(i*tau/56,j,-1.7) for i in range(56)] for j in range(19,-1,-1)],
         lambda j,i:(navy if j>=13 else oat) if j<19 else honey,56,closed=True)
    sph((0,54,894),4,navy)
    for a in [0,pi]:
        pipe([hood(a,i/24,1) for i in range(25)],1.74,boot,6)
        for i in range(14):
            pipe([hood(a-.019,i/14,1.9),hood(a+.022,(i+.37)/14,2)],1.23,light,5)
    section('Crown embroidery')
    for s in (-1,1):
        tree(lambda x,z,d:hood(s*.39+x/98,.103+z/141,d),31,56,(blue,flame),flame)
        tree(lambda x,z,d:hood(s*(pi-.38)+x/102,.12+z/213,d),35,105,(blue,flame,blue),flame)
        tree(lambda x,z,d:hood(s*1.93+x/97,.10+z/178,d),40,102,(flame,blue,flame),blue)
    section('Crown fleece')
    fleece([hood(i*tau/66,0) for i in range(66)],9,cl=True)
    for j in range(1,9):
        n=37-j
        for i in range(n):
            a=(i+.45*(j%2))*tau/n
            if (abs(cos(a))>.75 or .9<acos(cos(a))<2.51) and j<6:continue
            t=j*.081+rng.uniform(-.02,.02)
            if t>.5 and abs(cos(a))>.81:continue
            sph(hood(a,t,-2),(7,5,9),rng.choice([oat,'eccea3','f8dcb8']),7,4,(.36*t,.61,a))
