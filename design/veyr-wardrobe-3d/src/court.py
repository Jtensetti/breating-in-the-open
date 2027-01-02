"""Heads, hands and wire embroidery for the two Merrowen figures."""
from form import *


def grid(fn,u,v,c,closed=False,smooth=True):
    points=[fn(i/u,j/v) for j in range(v+1) for i in range(u if closed else u+1)]
    f=[]; k=u if closed else u+1
    for j in range(v):
        for i in range(u):
            a=j*k+i;b=j*k+((i+1)%k)
            f.append((a,b,b+k,a+k))
    mesh(points,f,c,smooth)


def leaf(a,b,w,col,normal=(0,-1,0)):
    a=Vector(a);b=Vector(b);d=b-a
    cross=d.cross(Vector(normal)).normalized()
    off=cross.cross(d).normalized()
    if not cross.length:return
    pts=[a,a+d*.44+cross*w,a+d*.7+cross*w*.73,b,a+d*.61-cross*w*.84,a+d*.35-cross*w*.87,a+d*.52+off*w*.46]
    mesh(pts,[(i,(i+1)%6,6) for i in range(6)],col,False)


def tendril(fn,leaves,col,width=.0022,spread=.024):
    def stem(t):
        return Vector(fn(.28*spread*sin(t*tau*2.15),t))
    tube([stem(i/24) for i in range(25)],[width*(1-.64*i/24) for i in range(25)],col,6)
    for i in range(leaves):
        t=(.08+.77*i/max(1,leaves-1))
        s=(-1)**i
        start=stem(t); end=Vector(fn(spread*s,t+.10))
        leaf(start,end,spread*.24,col,(Vector(fn(.002,t))-Vector(fn(0,t))).cross(Vector(fn(0,t+.02))-Vector(fn(0,t))))
    leaf(stem(.88),stem(1),spread*.2,col)


def portrait(z,elf,beard=True):
    skin='8f5339' if elf else 'c76c49'
    bronze='723b2a' if elf else 'a44831'
    brows='574038' if elf else '311b1b'
    lip='7d372a' if elf else '9d372b'
    hair='ece0d0' if elf else '251619'
    strand='c0ab92' if elf else '452a25'
    sheen='fff2dd' if elf else '5d3a2a'
    # Anatomical profiles are defined relative to the chin.
    def p(x,y,h):return (x,y,z+h)
    section('Portrait')
    loft([(z-.115,.069,.077,0,.01),(z-.03,.061,.071,0,.012),(z+.026,.062,.072,0,.018),(z+.086,.077,.081,0,.019)],skin)
    profile=[(0,.026,-.087,-.034),(.007,.044,-.1,.005),(.023,.063,-.106,.039),(.047,.079,-.102,.067),(.072,.086,-.101,.093),(.095,.092,-.102,.111),(.115,.094,-.095,.12),(.132,.093,-.095,.123),(.148,.095,-.103,.122),(.164,.096,-.101,.117),(.19,.094,-.093,.108),(.211,.082,-.078,.092),(.231,.057,-.054,.068),(.244,.019,-.017,.041),(.245,.002,.003,.022)]
    vs=[];fs=[];n=56
    for j,(h,rx,yf,yb) in enumerate(profile):
        for i in range(n):
            t=tau*i/n
            x=rx*sin(t);co=cos(t)
            y=(yf+yb)/2-(yb-yf)/2*copysign(abs(co)**(0.65 if co>0 else 1.),co)
            if co>0:
                y-=.006*exp(-((h-.095)/.022)**2-((abs(x)-.049)/.025)**2)
                if elf:y+=.005*exp(-((h-.068)/.024)**2-((abs(x)-.051)/.023)**2)
            vs.append(p(x,y,h))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                fs.append((a,b,b+n,a+n))
    fs.append(tuple(reversed(range(n))))
    mesh(vs,fs,skin)
    # Bridge, tip and nostrils
    tip=-.147 if elf and beard else -.132
    loft([(z+h,w,d,0,y) for h,w,d,y in [(.071,.006,.007,-.103),(.077,.015,.013,-.106),(.085,.019,.016,tip+.016),(.091,.018,.017,tip+.017),(.105,.012,.014,-.106),(.132,.011,.01,-.098),(.153,.016,.009,-.092)]],skin,24)
    for s in [-1,1]:
        ball(p(.012*s,-.113,.081),(.01,.012,.0085),skin,n=12,m=7)
        ball(p(.012*s,-.122,.079),(.0048,.0022,.0027),'522a25',10,6)
        # Eye shaped to follow the plane of the cheek
        def eye(u,v):
            x=.014+.052*u
            y=-.099+.018*u-.0075*sin(pi*u)*sin(pi*v)
            h=.119+.004*u+(.011 if elf else .0128)*sin(pi*u)**.8*(2*v-1)
            return p(s*x,y,h)
        grid(eye,18,6,'f9d8b7')
        centre=Vector(eye(.45,.5))
        for r,dep,color in [(.011,-.0002,'311f19'),(.0084,-.0017,'976132' if elf else '854322'),(.0057,-.0031,'231519')]:
            ball(centre+Vector((0,dep,.0002)),(r,.0033,r),color,16,8,rot=(0,0,.27*s))
        ball(centre+Vector((-.0032,-.006,.003)),.00225,'fff8df',n=10,m=6)
        for side in [0,1]:
            tube([eye(i/20,side) for i in range(21)],[.001+(.0027 if side else .0012)*sin(i*pi/20) for i in range(21)],'321d20' if side else bronze,7)
        curve([p(s*x,y,h) for x,y,h in [(.012,-.103,.142),(.029,-.103,.147),(.051,-.094,.151),(.076,-.073,.143)]],[.003,.0072,.0055,.001],brows)
        # Inlaid cheek markings
        for i in range(2 if elf else 4):
            if elf:
                curve([p(s*.043,-.102,.092-.012*i),p(s*.059,-.091,.097-.011*i),p(s*.074,-.075,.106-.01*i)],[.0005,.0018,.0006],'edc698',6)
            else:
                x=.037+.009*i
                ball(p(s*x,(-.104+.003*(i**1.5)),.098+.003*(i%2)),.0021,'f5ba7a',8,5)
        if elf:
            # Thin ear blade and rim
            def ep(u,v):
                return p(s*(.084+.139*u),-.003+.047*u-.016*sin(pi*v)+.009*sin(tau*v),.062+.057*u+.074*(1-u)**1.43*v+.009*sin(u*pi))
            grid(ep,18,7,skin)
            for t in (0,1,.62):
                tube([ep(j/15,t) for j in range(16)],[.0095*(1-j/16)**.9 for j in range(16)],bronze if t==.62 else skin,8)
            ball(p(s*.095,-.007,.085),(.012,.012,.026),skin)
        else:
            ball(p(s*.093,.002,.092),(.016,.017,.031),skin)
            ball(p(s*.104,-.011,.092),(.007,.008,.018),bronze)
            ball(p(s*.102,-.012,.067),.008,mat('Rose gold','eaa562',.68,.22))
    def lips(u,v):
        x=(u-.5)*.084
        h=.049+(.003 if elf else .009)*(2*u-1)**2+(.009*(2*v-1)+.003*abs(sin(tau*u)))*sin(pi*u)
        return p(x,-.098-.011*sin(pi*u)-.004*sin(pi*v)*sin(pi*u),h)
    grid(lips,20,6,lip)
    tube([lips(i/18,.51) for i in range(19)],.00135,'4a201c',6)
    section('Hair')
    ball(p(0,.04,.166),(.102,.103,.094),strand if elf else hair,26,18)
    ball(p(0,.078,.11),(.092,.077,.091),hair,24,16)
    for s in (-1,1):
        for i in range(8):
            f=(i+.22)/8
            points=[p(s*(.007+.084*f),-.087+.05*f**2,.206-.055*f**3),p(s*(.016+.089*f),-.044+.056*f**2,.241-.089*f**2),p(s*(.012+.085*f),.045,.249-.083*f**2),p(s*(.01+.058*f),.123,.192-.068*f**2),p(s*.012,.127,.097)]
            curve(points,[.013,.018,.021,.022,.009],hair if i%2 else strand if elf else hair,9,4)
            curve([Vector(a)+Vector((.008*s,-.005,.014)) for a in points],[.001,.002,.0028,.002,.001],sheen if i%3==0 else strand,5,4)
        if elf and not beard:
            continue
        if elf:
            curve([p(.09*s,-.022,.114),p(.087*s,-.04,.061),p(.055*s,-.082,.025),p(.015*s,-.095,.006)],[.008,.009,.012,.013],strand)
            curve([p(.002*s,-.113,.067),p(.022*s,-.112,.064),p(.039*s,-.102,.052),p(.051*s,-.092,.039)],[.003,.0074,.005,.0008],hair)
        else:
            for i in range(6):
                f=i/5
                curl=[p(s*(.014+f*.044),-.067,.223),p(s*(.012+f*.066),-.085+.014*f,.204),p(s*(.004+f*.074),-.105+.03*f,.179),p(s*(.014+f*.07),-.095+.03*f,.17+.008*f)]
                curve(curl,[.013,.017,.012,.001],hair,10,5)
                curve([Vector(a)+Vector((0,-.013,.001)) for a in curl],[.001,.002,.001,.0002],strand,5)
            curve([p(.072*s,-.066,.176),p(.087*s,-.051,.146),p(.082*s,-.059,.118),p(.091*s,-.046,.093),p(.083*s,-.041,.064)],[.017,.011,.006,.005,.0008],hair)
    if elf and not beard:return skin
    if elf:
        for i in range(-5,6):
            f=i/5
            curve([p(.041*f,-.098+.01*f*f,.033),p(.038*f,-.105+.015*f*f,.011),p(.024*f,-.092+.015*f*f,-.014+.016*abs(f)),p(.009*f,-.089+.012*f*f,-.042+.023*abs(f))],[.008,.012,.008,.0003],hair if i%2 else strand,8,4)
    else:
        ball(p(0,.14,.08),(.072,.065,.064),hair)
        for i in range(11):
            a=i*tau/11
            curve([p(.052*cos(a),.106,.08+.047*sin(a)),p(.065*cos(a),.165,.08+.048*sin(a)),p(.01*cos(a),.195,.078+.01*sin(a))],[.012,.014,.006],strand if i%3==0 else hair,8,5)
    return skin


def hand(x,y,z,s,skin):
    # Wrist to fingertips, palm facing the outer thigh.
    loft([(z+dz,w,d,x+s*dx,y+dy) for dz,w,d,dx,dy in [(-.096,.016,.028,.002,-.009),(-.081,.022,.037,.005,-.004),(-.049,.025,.041,.004,0),(-.013,.024,.03,0,0),(.022,.028,.031,0,0)]],skin,18)
    for i,h in enumerate([.067,.076,.071,.056]):
        dy=y-.032+i*.018
        curve([(x+s*.008,dy,z-.074),(x+s*.006,dy-.003,z-.096),(x-s*.002,dy-.008,z-.083-.65*h),(x-s*.016,dy-.013,z-.083-h)],[.010,.0096,.008,.006],skin,9,3)
        ball((x-s*.016,dy-.013,z-.083-h),.006,skin,8,5)
    curve([(x,y-.017,z-.028),(x-.013*s,y-.035,z-.051),(x-.023*s,y-.043,z-.079),(x-.03*s,y-.042,z-.099)],[.017,.015,.011,.008],skin,10)
    ball((x-.03*s,y-.042,z-.099),.008,skin,8,5)

