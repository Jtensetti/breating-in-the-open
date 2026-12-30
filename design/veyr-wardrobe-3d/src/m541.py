"""541 · Pilot on the Shoal. Curled horns, a free knee and a pinned shoulder fall."""
from court import *


def build():
    rng=random.Random(541)
    skin=portrait(1.603,False,beard=False)
    dark=mat('Chestnut curls','3c241d',0,.52)
    sheen=mat('Ochre hair sheen','744527',0,.54)
    honey=mat('Pale horn','dfb783',.02,.52)
    ringcol=mat('Horn ridges','a47750',.04,.55)
    hornlight=mat('Keratin glint','f2d5a5',.06,.44)
    gold=mat('Sea-worn gold','d3a75d',.58,.33)
    trim=mat('Silk couching','ffe0a6',.21,.46)
    flax=mat('Undyed silk','efd6ae',.06,.56)
    weft=mat('Bronze warp','b38054',.24,.55)
    green=mat('Verdigris crepe','26564e',.035,.63)
    sea=mat('Warped teal','316963',.085,.47)
    depth=mat('Deep malachite','193f3c',0,.62)
    blue=mat('Indigo velvet','252e4d',.02,.78)
    rim=mat('Indigo edge','374664',.035,.68)
    leather=mat('Buff leather','95663c',0,.61)
    oak=mat('Sandal sole','4c2b21',0,.71)
    section('Nape and loose hair')
    for s in (-1,1):
        for j in range(5):
            a=s*(.38+.278*j)
            x=.097*sin(a);y=.04+.098*cos(a)
            strand=[(x*.49,.081,1.83),(x*.95,y,1.765),(x*1.14,y+.005,1.713),
                    (x*.89,y-.006,1.677),(x*1.02,y+.008,1.632-.009*j),(x*1.15,y-.017,1.602-.007*j),
                    (x*.91,y-.026,1.593-.008*j)]
            curve(strand,[.007,.019,.016,.018,.012,.007,.0008],dark if j%2 else '2b1816',9)
            curve([Vector(p)+Vector((s*.005,.011,0)) for p in strand],[.001,.002,.003,.003,.002,.001,.0002],sheen,5)
        for k in range(2):
            curve([(s*x,y-.008*k,z-.013*k) for x,y,z in [(.065,-.059,1.814),(.093,-.055,1.759),
               (.077,-.064,1.732),(.089,-.052,1.685),(.072,-.056,1.643),(.083,-.042,1.617),
               (.072,-.029,1.586)]],[.008,.009,.006,.007,.005,.003,.0006],dark,7)
        section(('Right' if s<0 else 'Left')+' ridged horn')
        # The horn turns in all three axes and tapers back towards the ear.
        def axis(t):
            a=2.19-4.92*t
            return Vector((s*(.113+.038*cos(a)-.018*sin(t*3.1)),.012+.068*cos(a)-.016*(1-t),1.726+.077*sin(a)+.002*t))
        def radius(t):return .035*(1-max(0,t)**1.73)**.82+.0015
        def shell(t,a,d=0):
            p=axis(t)
            v=(axis(t+.002)-axis(t-.002)).normalized()
            n=v.cross(Vector((1,0,0))).normalized()
            w=n.cross(v)
            corr=1+.046*cos(31*pi*t+.67*sin(a*3))+.026*cos(6*a+4*t)
            return p+(n*cos(a)+w*sin(a))*(radius(t)*corr+d)
        grid(lambda u,v:shell(v,u*tau),18,64,honey,True)
        for j in range(16):
            t=.025+.0615*j
            tube([shell(t+.005*sin(3*a),a,.0001) for a in (i*tau/19 for i in range(19))],
                 .0019-.00116*t,ringcol,6,True)
            tube([shell(t+.014+.005*sin(3*a),a,.0006) for a in (i*tau/15 for i in range(15))],
                 .00131-.00086*t,hornlight,5,True)
        for j in range(8):
            tube([shell(i/28,j*tau/8+.08*sin(i*.27+j),.00047) for i in range(28)],.00052,hornlight,4)
        ball(axis(0),.035,honey,16,10)
        ball(axis(1),.00156,ringcol,10,6)
    section('Torso and clavicles')
    loft([(1.13,.124,.11),(1.22,.136,.111),(1.311,.152,.118),(1.363,.171,.128,0,-.013),
          (1.439,.187,.121,0,-.004),(1.481,.19,.102),(1.504,.166,.089),(1.521,.115,.076),
          (1.545,.072,.077),(1.601,.062,.069),(1.633,.062,.07)],skin,54)
    for s,side in [(-1,'Right'),(1,'Left')]:
        ball((.066*s,-.085,1.355),(.067,.063,.078),skin,25,15,(.07,.037*s,0))
        curve([(.009*s,-.088,1.488),(.047*s,-.088,1.494),(.108*s,-.066,1.501),(.169*s,-.025,1.491)],
            [.002,.006,.005,.001],skin,8,4)
        section(side+' arm')
        arm=[(.928,.028,.034,.271,-.054),(.958,.027,.035,.272,-.05),(1.026,.036,.042,.261,-.037),
             (1.09,.046,.054,.25,-.016),(1.14,.047,.056,.241,.001),(1.176,.041,.045,.237,.005),
             (1.197,.042,.047,.235,.011),(1.226,.044,.054,.232,.009),(1.274,.053,.063,.224,.002),
             (1.331,.054,.067,.219,-.001),(1.373,.056,.064,.213,.002),
             (1.403,.064,.071,.203,.002),(1.441,.067,.074,.193,.001),
             (1.476,.058,.066,.18,0),(1.495,.042,.048,.171,0),(1.505,.022,.029,.167,0)]
        loft([(z,w,r,s*x,y) for z,w,r,x,y in arm],skin,32)
        def dots(rows):
            for i in range(73):
                j=rng.randrange(1,len(rows)-1)
                a=rng.uniform(-.58,2.4)
                t=rng.random()
                z,w,r,x,y=[p+(q-p)*t for p,q in zip(rows[j-1],rows[j])]
                ball((s*(x+(w-.00023)*sin(a)),y-(r-.00023)*cos(a),z),
                     rng.uniform(.00055,.0017),('b15d39','e19a68','94522f')[i%3],5,4)
        dots(arm)
        section(side+' hand')
        hand(.272*s,-.054,.94,s,skin)
        section(side+' leg')
        leg=[(.055,.036,.045,.15,.003),(.092,.04,.048,.149,.001),(.142,.036,.044,.146,.002),
             (.216,.042,.05,.14,.006),(.305,.059,.071,.132,.013),(.377,.071,.082,.126,.012),
             (.434,.062,.072,.122,.001),(.488,.058,.062,.121,-.011),(.528,.061,.071,.119,-.02),
             (.568,.064,.073,.118,-.022),(.616,.071,.082,.116,-.014),(.674,.083,.101,.112,-.004),
             (.734,.089,.111,.103,.002),(.804,.099,.12,.096,.003),(.882,.102,.127,.089,.009),
             (.955,.088,.096,.083,.011),(1.017,.06,.073,.073,.006)]
        loft([(z,w,r,s*x,y) for z,w,r,x,y in leg],skin,36)
        ball((s*.119,-.077,.535),(.043,.024,.048),skin,18,11)
        dots(leg)
        section(side+' sandal')
        def foot(x,y,z):
            return Vector((s*(.148+x-.168*y),y+.168*x,z))
        rows=[(-.215,.026,.008,.036),(-.203,.05,.006,.04),(-.175,.06,.003,.053),
              (-.143,.061,0,.061),(-.102,.053,-.003,.077),(-.06,.047,-.004,.095),
              (-.02,.043,-.004,.106),(.017,.041,0,.097),(.052,.031,0,.067),(.059,.015,-.004,.055)]
        def profile(v):
            u=v*(len(rows)-1);i=min(int(u),len(rows)-2)
            return [x+(y-x)*(u-i) for x,y in zip(rows[i],rows[i+1])]
        def sole(u,v):
            y,w,dx,h=profile(v)
            a=tau*u
            return foot(dx+w*copysign(abs(sin(a))**.35,sin(a)),y,.009-.009*copysign(abs(cos(a))**.22,cos(a)))
        def arch(u,v):
            y,w,dx,h=profile(.2+.8*v)
            a=tau*u
            return foot(dx+.95*w*sin(a),y,.017+(h-.017)*max(0,cos(a))**.69+.004*min(0,cos(a)))
        grid(sole,24,24,oak,True)
        grid(arch,28,21,skin,True)
        for sign in (-1,1):
            curve([foot(x+sign*w,y,.014) for y,w,x,h in rows],.003,leather,6,3)
        for i in range(5):
            pos=foot(-.034+.021*i,-.192+i*.005,.03)
            ball(pos,(.014-.0012*i,.026-.001*i,.015-.0013*i),skin,12,8,(0,0,.168*s))
            ball(pos+Vector((.002*s,-.013,.011-.001*i)),(.008-.0008*i,.007,.0022),'e49a6c',9,5)
        for sign in (-1,1):
            def strap(v,u):
                a=(u-.5)*pi
                if sign<0:return foot(.004+.059*sin(a),-.154+(v-.5)*.021,.017+.046*max(0,cos(a))**.65)
                return foot(.047*sin(a),-.043+(v-.5)*.019+.061*sin(a),.019+.088*max(0,cos(a))**.74)
            grid(strap,5,27,leather)
            for k in [0,1]:tube([strap(k,j/28) for j in range(29)],.0024,trim,6)
        for j in (0,1,2,3):
            ring((s*.148,.002,.136+.005*j),.04,.05,.0046,trim if j in (0,3) else leather,34)


    section('Crossover bodice')
    def dims(z,rows):
        for a,b in zip(rows,rows[1:]):
            if z<=b[0]:
                v=max(0,(z-a[0])/(b[0]-a[0]))
                return [p+(q-p)*v for p,q in zip(a[1:],b[1:])]
        return rows[-1][1:]
    upper=[(1.09,.164,.142),(1.17,.145,.131),(1.224,.149,.136),(1.28,.157,.164),
           (1.328,.167,.177),(1.37,.174,.179),(1.405,.177,.165),(1.446,.177,.138),
           (1.485,.17,.107),(1.514,.124,.088),(1.546,.115,.079)]
    def wrap(s,u,v,d=0):
        z=1.531-.415*v
        w,r=dims(z,upper)
        a0=1.028*(1-v**1.23*1.65)-.019
        a1=2.16+1.005*min(1,v*3.65)
        a=a0+(a1-a0)*u
        x=w*sin(a)
        q=(.0036*sin(39*u+v*6)+.0018*sin(95*u-5*v)+.0025*cos(25*u+v*12))*min(1,v*5)
        q+=.009 if s<0 else .002
        relief=exp(-((z-1.355)/.074)**2)*(.026*exp(-((abs(x)-.098)/.057)**2)-.024*exp(-(x/.04)**2))
        front=cos(a)
        y=-(r+d+q+relief*max(0,front))*front
        if front>0:
            y-=.016*exp(-((z-1.355)/.080)**2)*exp(-((abs(x)-.11)/.064)**2)
        return Vector((s*(w+d+q)*sin(a),y,z))
    for s in (-1,1):
        grid(lambda u,v:wrap(s,u,v),42,32,green if s>0 else sea)
        for u in (0,.021,.994):
            tube([wrap(s,u,j/52,.001) for j in range(53)],.0026 if u==0 else .0016,gold if u==0 else depth,6)
        for j in range(24):
            tube([wrap(s,.016,(j+k*.62)/26,.0032) for k in (0,1)],.00127,trim,5)
        def strap(u,v):
            return Vector((s*(.074+.059*u+.016*sin(v*pi)),(v-.5)*.11,1.506+.038*sin(v*pi)-.011*u))
        grid(strap,10,16,green)
        tube([strap(0,j/24) for j in range(25)],.0027,gold,6)
    section('Stepped skirt')
    skirt=[(.108,.233,.197),(.196,.23,.197),(.396,.22,.187),(.504,.217,.181),(.617,.217,.18),
           (.772,.226,.183),(.853,.221,.177),(.953,.203,.165),(1.037,.185,.155),(1.105,.171,.143),(1.17,.154,.139)]
    def fall(u,v,d=0):
        # The opening drops from the right thigh and sweeps towards the opposite foot.
        p=min(1,max(0,(v-.21)/.79))
        left=-.576+.96*p**.82
        right=tau-.576-.74*p**.79
        a=left+(right-left)*u
        h=.122+.054*max(0,cos(a))+.024*sin(a*3+1.6)+.011*sin(9*a)
        z=1.17-(1.17-h)*v
        w,r=dims(z,skirt)
        q=(.003+.009*v)*sin(15*a-2.04*v)+.004*cos(9*a+3*v)+.0023*sin(30*a+v*7)
        q+=d+.007*(1-v)*cos(10*a+9*v)
        return Vector(((w+q)*sin(a),.011-(r+q)*cos(a),z))
    grid(fall,98,36,green)
    for u in (0,.009,.991,1):
        tube([fall(u,k/54,.0007) for k in range(55)],.00245 if u in (0,1) else .002,gold if u in (0,1) else depth,6)
    for v in (.989,1):
        tube([fall(k/132,v,.001) for k in range(133)],.0022,trim if v==1 else weft,6)
    for k in range(32):
        for u in (.006,.994):
            tube([fall(u,(k+t)/32,.0034) for t in (0,.52)],.00116,trim,5)
    section('Overlapping hip pleats')
    def corners(u,v):
        a=.72-2.56*u
        z=1.158-v*(.03+.266*u**1.31)
        w,r=dims(z,skirt)
        q=.017+.0036*sin(v*19+u*5)+.003*cos(a*14+v*6)
        return Vector(((w+q)*sin(a),.011-(r+q)*cos(a),z))
    grid(corners,58,18,sea)
    tube([corners(i/54,1) for i in range(55)],.0028,gold,6)
    for j in range(3):tube([corners(i/33,.38+.22*j) for i in range(34)],.0014,green,5)
    section('Ivory sash')
    for k in range(4):
        def sash(u,v):
            a=u*tau
            z=1.097+.02*k+.033*v+(-1)**k*.02*sin(a+.45)+.007*cos(a*2)
            w=.194-.014*(z-1.10)/.087+.007*sin(pi*v)+.0023*sin(a*6)
            return Vector((w*sin(a),-(w-.017)*cos(a),z))
        grid(sash,56,6,flax,True)
        for v in (.02,.98):
            tube([sash(j/72,v) for j in range(72)],.0016,weft if v<.4 else trim,6,True)
    section('Fringed sash ends')
    ball((.105,-.158,1.109),(.037,.029,.035),flax,20,12,(0,.47,0))
    for j in range(-2,3):
        curve([(.079+.007*j,-.168,1.124),(.099+.008*j,-.19,1.108),(.124+.007*j,-.17,1.085)],
             [.002,.003,.0015],weft if j%2 else trim,7,5)
    for k,length in enumerate((.67,.532,.253)):
        def scarf(u,v,d=0):
            return Vector((.1+.042*v-.026*k*v+(.048+.035*v)*(u-.5)+.007*sin(6*v),
                           -.167-.043*sin(pi*v*.77)-.013*k+.007*sin(9*u+3*v)-d,
                           1.098-v*length+.059*(u-.5)*v*(-1)**k))
        grid(scarf,14,24,flax)
        for u in (0,.97):tube([scarf(u,i/32,.0008) for i in range(33)],.00154,trim,5)
        for v in (.89,.96,.98):
            tube([scarf(j/21,v,.001) for j in range(22)],.0014,weft,5)
        tube([scarf(j/12,.898+.054*(j%2),.0014) for j in range(13)],.0011,weft,5)
        for i in range(16):
            p=scarf(i/15,1)
            tube([p,p+Vector((.003*sin(i),-.003,-.017-.011*rng.random()))],.0018,flax,5)
    section('Double shoulder mantle')
    # Both hems pass outside the pilot's right arm. Their high edge crosses
    # the spine diagonally to avoid a band directly below the horn tips.
    guides=[(0,-.11,-.107,1.462),(.13,-.17,-.152,1.345),(.22,-.244,-.103,1.315),
            (.35,-.32,-.062,1.229),(.46,-.339,.029,1.175),(.55,-.303,.117,1.132),
            (.7,-.231,.172,1.064),(.84,-.093,.213,1.014),(1,.117,.205,1.022)]
    def mantle(u,v,k=0,d=0):
        p=Vector(dims(u,guides))
        a=-.04+pi*1.102*u
        n=Vector((-sin(a),-cos(a),0))
        start=Vector(dims(u,[(0,-.11,-.11,1.472),(.16,-.116,-.098,1.509),(.39,-.126,-.035,1.554),
                     (.5,-.127,.038,1.55),(.65,-.102,.117,1.498),(.79,-.024,.159,1.413),(1,.134,.161,1.263)]))
        v=v*(.765 if k else 1)
        puff=.065*sin(pi*v)+(.008+v*.01)*sin(u*31+1.7*v)*sin(pi*v*.88)+k*.014+d
        puff+=.050*exp(-((u-.437)/.161)**2-((v-.236)/.21)**2)
        puff-=.055*exp(-(u/.104)**2)*sin(pi*v)
        return start.lerp(p,v)+n*puff+Vector((0,0,.018*sin(u*15)*v))
    for k in [0,1]:
        grid(lambda u,v:mantle(u,v,k),62,24,blue if not k else rim)
        for u in (0,1):
            tube([mantle(u,i/30,k,.001) for i in range(31)],.003,gold,7)
        for v in (1,.967):tube([mantle(j/90,v,k,.001) for j in range(91)],.0023,trim if v==1 else weft,6)
        if not k:continue
        def stem(u,h=0):return mantle(u,.905+.028*sin(44*u)+h,k,.004)
        tube([stem(i/140) for i in range(141)],.00224,trim,6)
        for j in range(21):
            t=.025+.045*j
            tip=stem(t+.036,(-1)**j*.084-.026)
            leaf(stem(t),tip,.0069,trim,(-sin(pi*t),-cos(pi*t),0))
            if j%3==1:
                ball(stem(t+.018,-.102),.0042,gold,9,6)
    section('Pilot clasp')
    centre=Vector((-.112,-.127,1.482))
    ball(centre,(.039,.016,.033),gold,24,12)
    ellipse(centre+Vector((0,-.016,0)),.033,.027,.003,trim,36)
    ball(centre+Vector((0,-.016,0)),(.027,.005,.021),weft)
    for j in range(8):
        a=j*tau/8
        leaf(centre+Vector((0,-.024,0)),centre+Vector((.024*sin(a),-.023,.02*cos(a))),.0038,trim)
    ball(centre+Vector((0,-.026,0)),.005,gold,12,7)

