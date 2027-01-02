"""V405 · Merrowen court coat, cut as two banks of wire-supported flounces."""
from court import *


def stitch(fn,c):
    def stem(t):
        return Vector(fn(.008*sin(t*tau),t))
    tube([stem(i/9) for i in range(10)],.0019,c,5)
    for k in range(4):
        t=.19*k+.03
        a=stem(t);b=Vector(fn(.022*(-1)**k,t+.28))
        x=(Vector(fn(.013,t))-Vector(fn(-.013,t))).normalized()
        y=(stem(t+.015)-a).normalized()
        n=x.cross(y).normalized()
        leaf(a,b,.0067,c,n)
    leaf(stem(.67),stem(1.),.0045,c,n)


def build():
    skin=portrait(1.55,False)
    gold=mat('Drawn copper wire','f2af61',.74,.26)
    light=mat('Gold highlights','ffcf80',.68,.22)
    copper=mat('Copper brocade','ab411d',.25,.48)
    brocade=mat('Brocade in shade','85301b',.15,.52)
    red=mat('Garnet velvet','722515',.05,.74)
    crimson=mat('Crimson velvet','9c3216',.08,.64)
    russet=mat('Raised damask','ce6031',.22,.51)
    umber=mat('Burnished calf','392221',.05,.4)
    sole='221719'
    trim='94532e'
    gem=mat('Spessartine','e6591d',.24,.19)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' horn')
        # Horn keratin coils outwards, around the ear and in towards the nape.
        def horn(t):
            a=1.97-4.45*t
            return Vector((s*(.109+.081*cos(a)),.01-.047*sin(t*pi)+.072*t*t,1.694+.078*sin(a)-.018*t))
        def width(t):return .044*(1-max(0,t)**1.8)**.65+.001
        tube([horn(i/78) for i in range(79)],[width(i/78)*(1+.045*cos(tau*13*i/78)) for i in range(79)],mat('Horn','75422d',.07,.42),20)
        for k in range(13):
            t=(k+.02)/13
            d=(horn(t+.008)-horn(t-.008)).normalized()
            a=d.orthogonal().normalized();b=d.cross(a)
            def bead(r,u):return horn(r)+(a*cos(u)+b*sin(u))*width(r)
            tube([bead(t+.009*sin(u*3),u) for u in (i*tau/24 for i in range(24))],.0037*(1-.66*t),gold if k in [1,11,12] else 'b07b50',6,True)
        section(side+' riding boot')
        x=s*.087
        box((x,.025,.035),(.078,.08,.07),sole,.009)
        loft([(h,w,d,x,y) for h,w,d,y in [(.001,.046,.069,-.142),(.016,.054,.083,-.13),(.029,.053,.088,-.126),(.054,.055,.119,-.081),(.068,.053,.128,-.072),(.083,.052,.113,-.054),(.116,.05,.083,-.021),(.15,.047,.061,0),(.188,.054,.057,.006),(.289,.068,.071,.008),(.344,.07,.07,.006),(.38,.071,.073,0),(.394,.07,.072,0)]],umber,28)
        ring((x,-.13,.019),.054,.083,.0026,trim,28)
        for h in [.352,.381,.394]:ring((x,.005,h),.071,.074,.0033,gold if h!=.381 else trim,32)
        for j in [-1,1]:
            curve([(x,-.204,.037),(x+.028*j,-.153,.076),(x+.019*j,-.136,.09),(x,-.117,.102)],.0024,gold,6)
            def lace(k,sign):
                return (x+sign*(.019+.0008*k),-.054-.002*k-.012*exp(-(k/1.82)**2),.135+.024*k)
            curve([lace(i,j) for i in range(10)],.0035,trim,6)
            for i in range(9):
                a=lace(i,j);b=lace(i+1,-j)
                ball(a,.0045,gold,7,5)
                curve([a,((a[0]+b[0])/2,(a[1]+b[1])/2-.005,(a[2]+b[2])/2),b],.0023,'bb8650',5,2)
        section('Breeches')
        loft([(h,w,d,s*cx,y) for h,w,d,cx,y in [(.342,.061,.064,.087,.002),(.401,.074,.076,.087,.005),(.43,.079,.084,.085,.003),(.458,.071,.074,.083,.002),(.5,.073,.08,.085,0),(.543,.078,.084,.087,-.01),(.558,.075,.08,.087,-.005),(.605,.077,.089,.086,.005),(.731,.089,.102,.084,.012),(.85,.104,.124,.08,.016),(.93,.103,.119,.078,.014),(1.043,.08,.095,.07,0)]],'372729',28,6,.026)
        section(side+' hand')
        hand(.374*s,-.085,.946,s,skin)
        ring((s*.377,-.081,.943),.033,.036,.005,gold,24)
        section(side+' sleeve')
        loft([(h,w,w*1.11,x*s,y) for h,w,x,y in [(.941,.04,.374,-.082),(1.016,.046,.341,-.05),(1.092,.054,.313,-.038),(1.131,.059,.303,-.022),(1.155,.054,.295,-.018),(1.185,.063,.286,-.01),(1.204,.058,.282,-.004),(1.27,.064,.26,.004),(1.34,.067,.245,0)]],brocade,36,7,.055)
        def cuff(u,v):
            angle=tau*u
            r=.043+.009*v
            return (s*(.374-.043*v)+r*sin(angle),-.084+.04*v-r*1.15*cos(angle),.946+.106*v)
        grid(cuff,32,5,red,True)
        for j in [0,.08,.91,1]:tube([cuff(i/32,j) for i in range(32)],.0026,gold,6,True)
        for i in range(5):tendril(lambda a,v:cuff(i/5+a*3.4,.11+.77*v),5,gold,.0017,.019)
        # Spiral raglan gathers, narrowing sharply into the lower sleeve.
        def puff(u,v):
            t=u*tau
            q=sin(pi*v)**.64
            r=(.049*(1-v)+.034*v+.074*q)*(1+.156*sin(8*t+2.9*v+.5*sin(v*tau)))
            return (s*(.269-.057*v+r*sin(t)),.006-r*1.11*cos(t),1.25+.283*v+.021*q*sin(4*t+v*2))
        grid(puff,80,22,crimson,True)
        for i in range(8):
            def ridge(t):return puff((tau*i+pi/2-2.9*t-.5*sin(t*tau))/(8*tau),t)
            tube([ridge(j/30) for j in range(31)],[.0014+.0038*sin(pi*j/30) for j in range(31)],russet,6)
        for j in [0,1]:tube([puff(i/64,j) for i in range(64)],.0055,gold,7,True)
        ball((s*.212,.006,1.517),(.058,.048,.03),crimson,18,8)
        # Tier edges step away from the boot. Front cutaway widens below the knee.
        section(side+' train lining')
        def flounce(u,v,k,lining=False):
            drop=(k+1)/6
            f=(k-1.42+2.42*v)/6 if k>=2 else drop*v
            if lining:f=v
            start=.244+.223*sin(f*pi*.8)+.065*f
            a=start+u*(pi-start-.018)
            w=sin(u*9*pi+.36*k+.49*v)
            r=(.137+.220*f**.68+.037*sin(pi*f))*(1+(.033+.031*f+.047*v)*w)
            r+=(-.03 if lining else .087*v*v*(1-.32*f))
            return (s*r*sin(a),.017+.074*f-r*(.82+.082*f)*cos(a),1.119-1.067*f+(.038*w+.053*sin(4*pi*u+.61*k))*(v**2)*(.29 if k==5 or lining else .84)-.015*f*u)
        grid(lambda u,v:flounce(u,v,5,True),72,21,red)
        section(side+' wired flounces')
        for k in range(5,-1,-1):
            def frill(u,v):return flounce(u,v,k)
            grid(frill,72,10,[copper,crimson,brocade,crimson,brocade,copper][k])
            tube([frill(i/108,1) for i in range(109)],.0046,gold,5)

            for u in (0,1):tube([frill(u,j/24) for j in range(25)],.0036,gold,6)
            for i in range(7):
                # Alternating copper stitches echo the ridges of the horn.
                def sprig(dx,t):
                    x,y,z=frill((i+.5)/7+dx,.927-.235*t)
                    return (1.016*x,1.016*y,z-.0028)
                stitch(sprig,'f3aa5b' if i%2 else 'e28636')
    section('Fitted coat')
    rows=[(.936,.152,.124,.01,.095),(.979,.168,.132,.007,.155),(1.063,.162,.126,.008,.221),(1.109,.139,.109,.002,.246),(1.156,.128,.105,0,.259),(1.192,.134,.116,-.005,.311),(1.213,.147,.129,-.014,.38),(1.256,.171,.149,-.022,.476),(1.306,.194,.161,-.029,.54),(1.355,.191,.157,-.025,.525),(1.409,.17,.139,-.016,.422),(1.46,.19,.107,-.003,.338),(1.48,.166,.094,0,.33),(1.501,.097,.083,0,.372),(1.516,.085,.081,0,.33),(1.565,.095,.086,.005,.304),(1.58,.103,.093,.009,.29)]
    def suit(a,v,offset=0):
        vv=v*(len(rows)-1)
        j=min(len(rows)-2,int(vv));t=vv-j
        h,w,d,y,q=[r*(1-t)+r2*t for r,r2 in zip(rows[j],rows[j+1])]
        r=1-.089*exp(-((h-1.312)/.069)**2)*exp(-(a/.255)**2)
        return ((w+offset)*sin(a),y-(d+offset)*cos(a)*r,h)
    def panel(u,v):
        vv=v*(len(rows)-1);j=min(len(rows)-2,int(vv));t=vv-j
        return suit((2*u-1)*(rows[j][-1]*(1-t)+rows[j+1][-1]*t),v,.004)
    grid(lambda u,v:suit((u-.5)*tau,v),72,32,brocade,True)
    grid(panel,22,32,umber)
    for i in [0,.5,1]:
        tube([panel(i,j/64) for j in range(65)],.003,gold,7)
    for i in [0,1]:
        tube([suit((u/60-.5)*tau,i) for u in range(60)],.0046,gold,7,True)
    for s in (-1,1):
        for start,end in [(.10,.31),(.37,.69),(.713,.973)]:
            tendril(lambda dx,t:Vector(panel(.5+s*(.225+dx*4.4),start+(end-start)*t))+Vector((0,-.002,0)),7,gold,.0017,.039)
        for a in [.64,1.14,2.4,2.94]:
            tube([suit(s*(a-.173*cos(j/41*pi*2)),j/52,.003) for j in range(5,42)],.003,red if a>2 else russet,6)
    section('Pair of chased clasps')
    for h,y in [(1.112,-.115),(1.188,-.127)]:
        box((0,y,h),(.108,.015,.022),gold,.004)
        for s in (-1,1):
            x=s*.05
            ellipse((x,y-.003,h),.019,.025,.005,gold,24)
            ball((x,y-.009,h),(.014,.007,.019),red,16,8)
            ball((x,y-.013,h),(.008,.006,.012),gem,14,7)
            for u in [-1,1]:
                curve([(s*.005,y-.011,h),(s*.024,y-.014,h+u*.012),(s*.034,y-.012,h+u*.005),(s*.044,y-.012,h+u*.017)],.0032,light,6)
        ball((0,y-.012,h),(.011,.009,.013),light,16,9)

