"""241 · The Ferry Bailiff. Bare scaled crown, reed-scroll court coat and tail vent."""
from court import *
from v110 import pipe,sph,xyz,at,skin,shape,circle,spow
import form


def build():
    # Adapt the mechanic's Knytling skull to a shorter snout and a fine jaw.
    reed='829333'; lime='b1b637'; fern='556632'; bay='446d55'; speck='c8bd45'
    jaw='e6c690'; throat='cfa96f'
    rng=random.Random(241)
    section('Head and throat')
    shape([(592,55,49),(636,48,46),(660,54,49),(683,80,74)],throat)
    for i in range(3): circle((0,-2,632+i*10),49+i*1.6,45+i,2.4,jaw)
    # Continuous sculpt from throat to crown. A wave around the jaw raises the corners of the grin.
    skull=[(647,24,-51,9),(651,54,-87,38),(658,79,-111,69),(669,98,-129,84),
           (685,113,-146,97),(696,119,-150,101),(701,119,-151,104),(707,118,-150,106),
           (717,115,-141,108),(731,109,-124,109),(745,105,-112,108),(762,101,-103,105),
           (781,96,-95,99),(801,90,-84,90),(817,79,-69,76),(833,62,-55,59),
           (843,42,-36,38),(848,21,-18,20),(850,4,-3,4)]
    def head(j,a):
        i=min(int(j),len(skull)-2)
        z,w,lo,hi=[x+(j-i)*(y-x) for x,y in zip(skull[i],skull[i+1])]
        d=cos(a)
        y=lo*spow(d,.86) if d>0 else hi*(-d)
        z+=11*exp(-((j-6)/3.3)**2)*exp(-((acos(cos(a))-.85)/.32)**2)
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
        count=int(skull[round(j)][1]*tau/(13 if j<6 else 14))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if (y<0 and 31<abs(x)<98 and 718<z<782) or (z<700 and y>25): continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 else rng.choice([reed,lime,'98ac5b',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['808636','959333','7a883a','799544','657733'])
            tile(v,t*rng.uniform(6,7.8),b*rng.uniform(5.5,8),normal,c,1.3 if j<6 else 2.4)
    for x,y,z,r in [(0,2,849,13),(-38,6,842,11),(38,6,842,11),(-65,8,826,9),(65,8,826,9),(0,40,842,12),(0,67,822,11),(0,86,805,10),(0,100,784,9)]:
        shape([(-r*.76,r*1.3,r*1.3),(0,r,r),(r*.7,r*.78,r*.78),(r*1.12,r*.48,r*.48),(r*1.22,r*.15,r*.15)],
              lambda j,i: (reed,lime,'d2b752','f0c668')[j],12,p=(x,y,z),e=(-.009*y,x*.009,0))
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.25*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.89*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(18*s,-135,728)
        sph(p,(9,6,8),'b2b65a',12,7,(-.3,0,s*.14))
        sph((s*18,-140,728),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*62,-93,750); e=(0,0,s*.56)
        def eye(x,y,z): return at(p,e,(s*x,y,z))
        sph(p,(33,16,30),'6f803b',24,14,e)
        sph(eye(0,-8,0),(30,16,27),'4b2a1c',24,14,e)
        sph(eye(0,-11,0),(26,16,23),mat('Amber iris','dc7f10',.1,.22),28,16,e)
        sph(eye(-2,-18,-2),(20,10,18.3),mat('Honey iris','ffb813',.16,.22),24,14,e)
        sph(eye(-6,-25,0),(10.2,5.6,15.4),mat('Reptile pupil','301712',.1,.13),20,14,e)
        sph(eye(-8,-28,7),2.6,'fff5d8',10,7)
        sph(eye(-1,-27,4),1.25,'ffe697',8,6)
        for k in range(9):
            u=pi*(1+k/8); x=cos(u)*19; z=sin(u)*16-1
            sph(eye(x,-20,z),(1.2,1.2,1.7),'ffd766',7,4)
        pipe([eye(*v) for v in [(-36,-9,-5),(-29,-14,9),(-18,-11,23),(-3,-8,31),(14,-6,28),(28,-5,15),(35,-1,-1)]],[2,6,8,8,7,5,.5],lime,9,3)
        pipe([eye(*v) for v in [(-30,-10,-3),(-24,-13,11),(-13,-15,21),(3,-14,24),(18,-13,19),(25,-11,8),(29,-6,-2)]],[1,3,3.8,3.8,3.5,2,.8],'d3bd58',7,3)
        pipe([eye(*v) for v in [(-33,-21,-4),(-16,-19,-16),(1,-17,-21),(21,-12,-20),(29,-8,-10),(40,1,-14)]],[1,4,5,5,3,.8],'baca67',8,3)
        for k in range(6):
            q=pi*(.15+.13*k); sph(eye(cos(q)*30,-13,30*sin(q)+1),(3.8,2.5,3.8),speck,9,5,e)

    for label in ('Head and throat','Facial scales and crest','Smile and eyes'):
        points=form._parts[label][0]
        for i,(x,y,z) in enumerate(points):
            points[i]=(x*.865,y*.855,.968+(z-.866)*.808)
    navy=mat('Midnight damask','222742',.04,.64)
    ink=mat('Reed brocade','47415a',.1,.52)
    ecru=mat('Sand linen','e4c594',0,.86)
    silk=mat('Royal silk','1d3e84',.12,.41)
    edge=mat('Gilt braid','d4a669',.5,.36)
    gold=mat('Chased pale gold','f6d69d',.72,.27)
    belt=mat('Ash silk belt','706052',.12,.52)
    boot=mat('Polished oiled hide','372729',.08,.38)
    section('Ferry breeches')
    for s in (-1,1):
        x=s*.071
        loft([(z,r,r*1.11,x,y) for z,r,y in [(.068,.035,.002),(.083,.041,.002),(.091,.045,0),(.098,.041,0),(.116,.05,0),(.129,.046,0),(.17,.061,.003),(.19,.064,.005),(.207,.06,.003),(.25,.068,.001),(.42,.061,0),(.55,.051,0),(.65,.037,0)]],ecru,30,7,.056)
        section('Right buckle shoe' if s<0 else 'Left buckle shoe')
        loft([(z,r,d,x,y) for z,r,d,y in [(.001,.043,.082,-.035),(.009,.051,.096,-.038),(.018,.051,.095,-.038),(.023,.048,.091,-.036),(.038,.046,.09,-.036),(.048,.043,.064,-.018),(.064,.037,.048,0),(.098,.04,.05,.004)]],boot,22)
        ring((x,-.037,.018),.05,.095,.003,edge,24)
        ring((x,.004,.083),.041,.051,.003,edge,22)
        tube([(x+j,-.067+.012*k,.057+.01*k) for j,k in [(-.022,-1),(.022,-1),(.022,1),(-.022,1)]],.0035,gold,7,True)
        box((x,-.07,.056),(.005,.033,.004),edge,.001,(.69,0,0))
        section('Ferry breeches')
    # A full-length split at centre back carries the tail without cutting the braid.
    for s in [-1,1]:
        section(('Right' if s<0 else 'Left')+' front and back coat panels')
        def panel(u,v):
            cut=.305*(1-v)**1.5+.027
            tailcut=.032+.193*exp(-((v-.323)/.21)**2)
            a=cut+(pi-tailcut-cut)*u
            r=1+.031*sin(6*a+.4*v)
            return (s*(.212-.101*v+.022*sin(v*pi))*sin(a)*r,-(.163-.067*v+.016*sin(v*pi))*cos(a)*r,.212+.448*v+.018*sin(pi*u)*(1-v))
        grid(panel,54,24,navy)
        for u in [0,1]:tube([panel(u,j/36) for j in range(37)],.0038,edge,7)
        tube([panel(i/52,0) for i in range(53)],.0038,edge,7)
        for k in range(6):
            def damask(t,v):
                p=Vector(panel((.088+k/6)+t*1.45,.039+v*.897))
                return (p.x*1.011,p.y*1.011,p.z)
            tendril(damask,12,ink,.0021,.036)
        section(('Right' if s<0 else 'Left')+' sleeve')
        loft([(h,r,d,s*x,y) for h,r,d,x,y in [(.578,.035,.042,.201,-.033),(.608,.037,.043,.198,-.029),(.656,.043,.047,.184,-.018),(.682,.039,.043,.175,-.012),(.699,.046,.045,.171,-.009),(.725,.041,.046,.163,0),(.803,.054,.056,.146,0),(.862,.053,.055,.129,0),(.887,.031,.042,.109,0)]],navy,26,6,.037)
        for h in [.577,.585,.638,.646]:
            ring((s*(.2-(h-.58)*.205),-.033+(h-.58)*.17,h),.037+.111*(h-.58),.043+.1*(h-.58),.0025,edge,26)
        tendril(lambda dx,t:(s*(.2-.013*t)+dx,-.077+.004*t,.585+.052*t),5,edge,.0016,.017)
        section(('Right' if s<0 else 'Left')+' scaled hand')
        x=s*.205
        ball((x,-.038,.539),(.026,.037,.056),'819233',18,12)
        for j in range(4):
            y=-.067+.018*j
            z=.445+.011*abs(j-1)
            curve([(x,y,.536),(x+s*.011,y-.004,.504),(x+s*.006,y-.011,.47),(x-s*.007,y-.011,z)],[.011,.011,.009,.0065],'99a332',8)
            ball((x-s*.007,y-.011,z),.0067,'bdb94d',9,6)
            for k in range(2):ball((x+s*.02,y-.008,.512-k*.024),.004,'bec550',7,5)
        curve([(x-s*.011,-.051,.555),(x-s*.022,-.072,.526),(x-s*.024,-.081,.491)],[.014,.011,.006],'94a331',9)
    section('Standing court collar and coat')
    loft([(.62,.119,.1),(.675,.108,.089),(.715,.107,.095),(.785,.127,.11),(.83,.132,.107),(.872,.128,.09),(.9,.083,.073),(.911,.073,.065),(.945,.084,.076),(.964,.097,.083)],navy,48)
    ring((0,0,.963),.096,.083,.004,edge,40)
    for s in (-1,1):
        curve([(s*.011,-.105,.62),(s*.007,-.091,.684),(s*.006,-.113,.805),(s*.007,-.095,.864),(s*.015,-.069,.914),(s*.055,-.069,.964)],.003,edge,6)
        for j in range(3):
            a=.52+.83*j
            tendril(lambda dx,t:(s*(.109+.025*sin(pi*t))*sin(a+dx*4),-(.101+.011*sin(pi*t))*cos(a+dx*4),.713+.158*t),6,ink,.002,.033)
    section('Five looped frogs')
    for h,y in [(.644,-.106),(.716,-.099),(.764,-.111),(.813,-.113),(.86,-.102)]:
        for i in [-1,1]:
            link((-.041,y+.005,h+i*.004),(.041,y+.005,h+i*.004),.0024,.0024,gold,7)
            for j in [-1,1]:
                ellipse((j*.042,y+.005,h+i*.007),.008,.006,.0025,gold,14)
            ball((0,y-.003,h),(.009,.007,.01),edge,12,8)
    section('Silk waist knot')
    for k in range(3):
        def sash(u,v):
            a=u*tau
            q=.114+.007*sin(pi*v)+.002*cos(9*a)
            return (q*sin(a),-.85*q*cos(a),.652+k*.017+.022*v+.007*sin(a+k))
        grid(sash,48,5,belt,True)
        tube([sash(i/48,.92) for i in range(48)],.002,edge,6,True)
    ball((.059,-.091,.672),(.027,.024,.024),belt)
    for j in range(2):
        def end(u,v):
            return (.063+.029*j+.045*(u-.5)+.013*sin(v*4),-.10-.064*v-.008*sin(pi*u*4)+.003*j,.673-v*(.289-.046*j)-.014*u)
        grid(end,12,10,belt)
        tendril(lambda dx,t:end(.5+dx*13,t),10,edge,.0017,.024)
        for i in range(9):link(end(i/9,1),end(i/9,1.076),.0023,.0012,edge,6)
    section('Curled tail')
    def spiral(t):
        # The curl twists its plane slightly towards the stern.
        a=t*2.35*pi
        r=.098*(1-.879*t)
        return (.058+.059*t+.51*r*sin(a),.258+.858*r*sin(a),.395-r*cos(a))
    curve([(0,.084,.397),(.006,.137,.355),(.032,.184,.314),spiral(0),spiral(.045)],[.044,.042,.037,.03,.029],'819533',14,5)
    tube([spiral(j/90) for j in range(91)],[.03-.025*i/90 for i in range(91)],'809433',14)
    for k in range(25):
        t=k/28
        for sign in (-1,1):
            p=Vector(spiral(t))+Vector((sign*.94*(.03-.025*t),0,0))
            ball(p,.004*(1-.65*t),'c2bf50' if k%2 else 'b2ac31',8,5)
    section('Royal half cape')
    def cape(u,v):
        rows=[(-.089,-.096,.891,-.205,-.068,.749),(-.082,-.028,.914,-.209,-.046,.822),(-.073,.058,.911,-.193,.001,.806),(-.049,.097,.875,-.206,.024,.725),(-.024,.111,.735,-.224,.04,.606),(-.028,.145,.565,-.248,.021,.457),(-.05,.172,.364,-.252,.019,.271),(-.079,.191,.211,-.257,.005,.163),(-.104,.167,.139,-.255,.035,.109)]
        q=v*(len(rows)-1)
        i=min(len(rows)-2,int(q));t=q-i
        a,b,c,d,e,g=[n+(m-n)*t for n,m in zip(rows[i],rows[i+1])]
        fl=.019*sin(14*u+4*v)*(.4+.6*v)
        return (a+(d-a)*u+fl*u-.024*sin(pi*u),b+(e-b)*u*u+.043*sin(u*pi)*v+fl*(1-u),c+(g-c)*u+.036*sin(pi*u)*sin(v*5)+.013*sin(9*u)*v)
    grid(cape,48,48,silk)
    for u in [0,1]:
        tube([cape(u,i/60) for i in range(61)],.004,edge,7)
        for j in range(3):
            def ornament(dx,t):
                k=.106 if not u else .899
                p=Vector(cape(k+dx*3.1,.19+.255*(j+t)))
                return (p.x-.0035,p.y+.003,p.z)
            tendril(ornament,8,gold,.0022,.03)
    for v in [0,1]:tube([cape(i/40,v) for i in range(41)],.0036,edge,7)
    section('Ferry brooch')
    x=-.09
    ball((x,-.097,.89),(.027,.013,.027),edge)
    ellipse((x,-.106,.89),.024,.024,.003,gold,26)
    for k in range(9):ball((x+.017*cos(k*tau/9),-.11,.89+.017*sin(k*tau/9)),.005,gold,8,6)
    ball((x,-.111,.89),.01,'d8edee',14,8)

