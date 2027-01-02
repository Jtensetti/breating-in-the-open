"""941 · Guardian at the Water’s Edge. The Cinderweald on the Merrowen bank."""
from court import *
import form


def build():
    rng=random.Random(941)
    dark=mat('Pepper locks','392e28',0,.66)
    sheen=mat('Salt through the hair','968273',0,.62)
    skin=mat('Warm umber','8f4931',0,.54)
    bone=mat('Birch marks','f5d6b7',0,.63)
    bark=mat('Ash antler','633a21',0,.61)
    amber=mat('Polished wood','ad6a30',0,.51)
    gold=mat('Hammered coin','dfa84c',.62,.29)
    trim=mat('Ivory thread','ffe0a6',.21,.46)
    flax=mat('Apricot silk','e3b574',.065,.51)
    weft=mat('Bronze warp','b38054',.24,.55)
    green=mat('Water silk','17423f',.045,.56)
    sea=mat('Green selvedge','20504c',.095,.48)
    depth=mat('Shaded fold','102f32',0,.62)
    blue=mat('Deep navy wool','242139',.02,.77)
    rim=mat('Mantle rim','444359',.035,.68)
    leather=mat('Thongs','804329',0,.61)
    oak=mat('Sandal sole','4c2b21',0,.71)
    rust=mat('Lining flowers','b44722',0,.55)
    red=mat('Pressed maple','922415',.01,.71)
    fire=mat('Living amber','f57819',0,.51)

    # Refit the court portrait to a broad jaw, fuller mouth and high cheeks.
    base=portrait(1.603,False,beard=False)
    for name in ['Portrait','Hair']:
        vs,_,ms,_=form._parts[name]
        for j,(x,y,z) in enumerate(vs):
            jaw=exp(-((z-1.649)/.04)**2)
            centre=exp(-(x/.032)**2-((z-1.682)/.022)**2)
            if name=='Portrait':
                x*=1+.065*jaw+.165*centre
                if y<-.10:
                    z+=(z-1.654)*.21*jaw
                    y-=.004*jaw
            else:
                y+=.021*max(0,min(1,(-y-.058)/.02))
            vs[j]=(x,y,z)
        repl={base:skin,'a44831':'653725','9d372b':'813527','251619':dark,
              '452a25':'55483b','5d3a2a':sheen,'854322':'b48136'}
        ms[:]=[repl.get(c,c) for c in ms]

    section('Cheek and temple filaments')
    for s in (-1,1):
        for points in [
            [(.044,-.102,1.676),(.057,-.094,1.688),(.072,-.081,1.692),(.084,-.064,1.707),(.092,-.041,1.712)],
            [(.057,-.094,1.688),(.058,-.095,1.698),(.052,-.097,1.706)],
            [(.072,-.081,1.692),(.075,-.075,1.681),(.081,-.064,1.672)],
            [(.084,-.064,1.707),(.076,-.073,1.718),(.079,-.067,1.734)],
            [(.044,-.091,1.767),(.053,-.085,1.752),(.069,-.08,1.746),(.079,-.067,1.734)]]:
            curve([(s*x,y,z) for x,y,z in points],[.0019*(1-.83*i/len(points)) for i in range(len(points))],bone,5,3)

    # The leading leg sits forward in the opening. The covered hand rests a
    # little farther back, below the mantle. Adapted from the Merrowen pilot.
    section('Torso and clavicles')
    loft([(1.13,.132,.11),(1.22,.136,.111),(1.311,.152,.118),(1.363,.171,.128,0,-.013),
          (1.439,.181,.121,0,-.004),(1.481,.19,.102),(1.504,.166,.089),(1.521,.115,.076),
          (1.545,.072,.077),(1.601,.062,.069),(1.633,.062,.07)],skin,54)
    for s,side in [(-1,'Right'),(1,'Left')]:
        ball((.066*s,-.085,1.355),(.068,.070,.080),skin,25,15,(.07,.037*s,0))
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
                     rng.uniform(.00055,.0017),('a65534','c88351','74391f')[i%3],5,4)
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


        for part in ('arm','hand','leg','sandal'):
            verts=form._parts[side+' '+part][0]
            for j,(x,y,z) in enumerate(verts):
                if part in ('leg','sandal'):
                    stride=max(0,min(1,(.96-z)/.41))
                    y-=stride*(.039 if s==1 else -.028)
                    x-=s*.021*stride
                    if part=='leg' and z>.66:
                        # Keep the inner thigh surfaces distinct under the wrap.
                        width=max(0,min(1,(z-.66)/.06))
                        x+=s*.036*width*max(0,min(1,(.098-s*x)/.08))
                else:
                    y-=(.024*s+.011)*max(0,min(1,(1.39-z)/.38))
                    x+=s*(.035 if s<0 else .004)*max(0,min(1,(1.39-z)/.38))
                verts[j]=(x,y,z)
    section('Crossover bodice')
    def dims(z,rows):
        for a,b in zip(rows,rows[1:]):
            if z<=b[0]:
                v=max(0,(z-a[0])/(b[0]-a[0]))
                return [p+(q-p)*v for p,q in zip(a[1:],b[1:])]
        return rows[-1][1:]
    upper=[(1.09,.164,.142),(1.17,.145,.131),(1.224,.149,.136),(1.28,.157,.164),
           (1.328,.167,.174),(1.37,.174,.175),(1.405,.177,.165),(1.446,.177,.138),
           (1.485,.17,.107),(1.514,.124,.088),(1.546,.115,.079)]
    def wrap(s,u,v,d=0):
        z=1.531-.415*v
        w,r=dims(z,upper)
        a0=1.022*(1-v**1.28*1.79)-.019
        a1=2.16+1.005*min(1,v*3.65)
        a=a0+(a1-a0)*u
        x=w*sin(a)
        q=(.0036*sin(39*u+v*6)+.0018*sin(95*u-5*v)+.0025*cos(25*u+v*12))*min(1,v*5)
        q+=.009 if s>0 else .002
        relief=exp(-((z-1.355)/.074)**2)*(.026*exp(-((abs(x)-.098)/.057)**2)-.024*exp(-(x/.04)**2))
        front=cos(a)
        y=-(r+d+q+relief*max(0,front))*front
        if front>0:
            y-=.016*exp(-((z-1.355)/.080)**2)*exp(-((abs(x)-.11)/.064)**2)
        return Vector((s*(w+d+q)*sin(a),y,z))
    for s in (-1,1):
        grid(lambda u,v:wrap(s,u,v),42,32,green if s<0 else sea)
        for u in (0,.021,.994):
            tube([wrap(s,u,j/52,.001) for j in range(53)],.0026 if u==0 else .0016,gold if u==0 else depth,6)
        for j in range(24):
            tube([wrap(s,.016,(j+k*.62)/26,.0032) for k in (0,1)],.00127,trim,5)
        def strap(u,v):
            return Vector((s*(.074+.059*u+.016*sin(v*pi)),(v-.5)*.11,1.506+.038*sin(v*pi)-.011*u))
        grid(strap,10,16,green)
        tube([strap(0,j/24) for j in range(25)],.0027,gold,6)

    # Separate seasonal growth, pinned red leaves and hanging jewellery.
    for sign,side in [(-1,'Right'),(1,'Left')]:
        section(side+' alder antler')
        def wood(path,radii):
            points=[(sign*x,y+(sign==1)*.025*t,z+(sign<0)*.014*t)
                    for x,y,z in path for t in [min(1,max(0,(z-1.785)/.12))]]
            curve(points,radii,bark,11,5)
            for k in (-1,1):
                curve([(x+k*r*.45,y-r*.87,z) for (x,y,z),r in zip(points,radii)],
                     [r*.105 for r in radii],amber if k<0 else '815334',5,4)
            return list(map(Vector,points))
        main=wood([(.052,-.066,1.773),(.078,-.075,1.802),(.107,-.064,1.825),
                   (.124,-.031,1.855),(.129,.008,1.883),(.108,.025,1.916),(.113,.042,1.943),(.146,.047,1.958)],
                  [.020,.017,.013,.012,.0095,.007,.0048,.0006])
        arm=wood([(.107,-.064,1.825),(.147,-.06,1.835),(.159,-.075,1.861),(.182,-.081,1.872),(.201,-.067,1.871)],
                 [.012,.009,.006,.0035,.0006])
        twig=wood([(.129,.008,1.883),(.155,.024,1.904),(.155,.04,1.928)],[.008,.004,.00045])
        wood([(.108,.025,1.916),(.084,.014,1.926),(.072,.009,1.948)],[.005,.0027,.00045])
        wood([(.078,-.075,1.802),(.076,-.084,1.824),(.059,-.091,1.84)],[.007,.003,.0004])
        section(side+' autumn shoots')
        for tip,dx,dy,dz in [(arm[-1],18,-7,14),(arm[-1],27,2,-14),(arm[3],-8,-10,-32),
                            (arm[2],6,0,34),(arm[2],-23,-6,25),(twig[1],32,12,16),
                            (twig[2],-9,3,22),(main[6],-23,-3,19)]:
            p=tip+Vector((.001*dx*sign,.001*dy,.001*dz))
            leaf(tip,p,.010,fire if dy else rust)
            tube([tip,tip.lerp(p,.89)],[.0014,.0002],gold,5)
        section(side+' pendant')
        p=Vector((.102*sign,-.015,1.67))
        curve([p,p+Vector((.004*sign,-.008,-.019)),p+Vector((.007*sign,-.013,-.031))],.0023,gold,6)
        for k in (-1,0,1):
            a=p+Vector((.007*sign,-.013,-.031))
            b=a+Vector((k*.013,-.006,-.062+abs(k)*.017))
            leaf(a,b,.011,gold)
            tube([a,b],.0012,trim,5)

    section('Rope fall')
    for j in range(13):
        f=j/6-1
        L=.61-.198*f*f+.055*sin(18*f)
        # Bow out behind the mantle, then return to the small of the back.
        def lock(v):
            x=f*(.103+.06*sin(pi*v*.83))+.012*sin(13*v+18*f)+.008*sin(v*25+j*.85)
            y=.093+.178*(1-exp(-v*3.85))+.032*v-.042*f*f+.008*sin(14*v+11*f)
            return Vector((x,y,1.817-L*v))
        def rr(v):return (.0183+.006*(1-v))*(1-.89*v**8)
        tube([lock(i/36) for i in range(37)],[rr(i/36) for i in range(37)],dark if j%3 else '54463d',10)
        for h in range(3):
            def twine(v):
                a=h*tau/3+v*27+j
                return lock(v)+Vector((sin(a),cos(a),0))*rr(v)*.885
            tube([twine(i/50) for i in range(51)],[rr(i/50)*.208 for i in range(51)],sheen if (h+j)%4==0 else '726256',5)
        if j%3!=0:
            t=.41+.32*rng.random()
            tube([lock(t+.042*i/35)+rr(t)*(Vector((sin(i*.55),cos(i*.55),0))*1.09)
                  for i in range(36)],.0026,gold if j%4 else trim,6)
    section('Pressed maple wreath')
    for j in range(21):
        a=-1.52+j*.152
        b=Vector((.104*sin(a),.04+.117*cos(a),1.793+.022*cos(4*a)))
        n=Vector((sin(a),cos(a),.33)).normalized()
        t=Vector((cos(a),-sin(a),0))
        up=Vector((0,0,1))
        for k in range(3):
            end=b+.036*n+(.06+.01*sin(4*j))*(up*cos(2.15*k+4*j)+t*sin(2.15*k+4*j))
            leaf(b,end,.019+(k==0)*.009,[red,rust,'ae2d15'][(k+j)%3],n)
            tube([b,b.lerp(end,.53)+n*.008,end],[.001,.0011,.00014],amber,5)
    section('Nape ropes')
    for j in range(9):
        x=(j-4)*.019
        p=[(x,.077,1.793),(1.15*x,.102,1.707),(1.21*x,.128,1.633),
           (x+.011*sin(4*j),.137,1.591),(x,.16,1.556)]
        curve(p,[.022,.03,.029,.018,.002],dark if j%2 else '4a3e34',9,4)
        curve([(x,y+.023,z) for x,y,z in p],[.002,.003,.003,.002,.0005],sheen,5,4)
    for j in range(8):
        x=(j-3.5)*.021
        p=[(x,.097,1.749),(x+.008,.142,1.68),(x,.174,1.607),
           (x+.011*sin(4*j),.195,1.559),(x,.217,1.491)]
        curve(p,[.026,.028,.028,.024,.002],dark if j%2 else '4a3e34',9,4)
        curve([(x,y+.023,z) for x,y,z in p],[.002,.003,.003,.002,.0005],sheen,5,4)
    section('Shoulder ropes')
    for s in (-1,1):
        for j in range(3):
            a=[(.069,.025,1.79),(.105,.014,1.751),(.104,.033,1.69),(.113,.049,1.625),
               (.12,.111,1.569),(.108,.165,1.517),(.113,.205,1.468)]
            cord=[(s*(x+.013*j+.005*sin(2*i+4*j)),y+.015*j,z-.039*j*i/6) for i,(x,y,z) in enumerate(a)]
            curve(cord,[.017,.014,.013,.016,.013,.01,.001],dark,9,5)
            curve([(x+.011*s,y-.005,z) for x,y,z in cord],[.002,.003,.003,.002,.003,.002,.0005],sheen,5,4)


    # A panel wrapped to the left leg. Its opposite edges diverge at the thigh.
    section('Reed skirt')
    skirt=[(.072,.299,.207),(.188,.278,.199),(.38,.244,.191),(.511,.224,.186),
           (.615,.221,.191),(.783,.231,.187),(.854,.225,.178),(.95,.205,.168),
           (1.04,.185,.151),(1.105,.171,.143),(1.18,.158,.146)]
    def cut(u,v,d=0):
        q=max(0,(v-.21)/.79)**.69
        a=.655+.541*q+u*(tau-1.104*q)
        z=1.179-v*(1.076+.018*sin(a*4+.93)+.022*cos(a*2.7)+.008*sin(12*a))
        w,r=dims(z,skirt)
        f=.0044*sin(8*a+v*5)+(.002+.009*v)*sin(20*a-v*2.2)+.003*cos(33*a+5*v)
        f+=.009*cos(a*11+19*v)*exp(-((v-.14)/.221)**2)
        return Vector(((w+f+d)*sin(a),-(r+f+d)*cos(a),z))
    grid(cut,138,52,green)
    for u in (0,.007,.993,1):
        tube([cut(u,i/60,.001) for i in range(61)],.0024 if u in (0,1) else .0018,gold if u in (0,1) else depth,6)
    for v in (.978,.996,1):
        tube([cut(i/172,v,.001) for i in range(173)],.0019,gold if v==1 else weft,6)

    # Follow the same parameterisation for roots, forks and fruiting bodies.
    def stitch(panel,a,b,w,col,m=13):
        def at(t):
            u,v=a;x,y=b
            return panel(u+(x-u)*t+.06*(y-v)*sin(3*pi*t),v+(y-v)*t+.067*(u-x)*sin(5*pi*t),.0025)
        tube([at(i/m) for i in range(m+1)],[w*(1-.79*i/m) for i in range(m+1)],col,5)
    section('Root embroidery')
    for j in range(13):
        u=(j+.5)/13
        h=.164+.052*sin(6.99*j)
        if j in (0,12):h=.405
        def centre(t):
            return u+.0038*sin(1.13*j+9*t)+.0024*cos(j+6*t),.983-h*t
        tube([cut(*centre(i/35),.003) for i in range(36)],[.0023-.00185*i/35 for i in range(36)],gold,6)
        for k in range(7):
            t=.035+.111*k
            x,y=centre(t)
            dx=(-1)**k*(.03-.014*t)
            stitch(cut,(x,y),(x+dx,y-.19*h),.00169,flax)
            stitch(cut,(x+dx*.53,y-.099*h),(x+dx*.67,y-.31*h),.00127,gold,9)
            if k%2==1:ball(cut(x+dx,y-.19*h,.0024),.00228,trim,7,5)
    section('Cross grain overskirt')
    def fold(u,v,d=0):
        a=.66-3.007*u
        z=1.156-v*(.085+.789*sin(u*2.019)**1.11)
        w,r=dims(z,skirt)
        q=.03+.008*sin(9*a+12*v)+.0041*cos(19*a+16*v)+d
        return Vector(((w+q)*sin(a),-(r+q)*cos(a),z))
    grid(fold,72,37,sea)
    for v in (1,.987):
        tube([fold(i/110,v,.0015) for i in range(111)],.00245 if v==1 else .0017,gold,6)
    for j in range(18):
        t=.089+j*.049
        stitch(fold,(t,.991),(t-.045,.92+.023*sin(j)),.00161,flax)
    section('Wound girdle')
    for k in range(5):
        def sash(u,v):
            a=u*tau
            z=1.103+.018*k+.036*v+(-1)**k*.0173*sin(a-.66)+.006*cos(a*2)
            w=.197-.026*(z-1.10)/.107+.006*sin(pi*v)+.0024*sin(a*6)
            return Vector((w*sin(a),-(w-.012)*cos(a),z))
        grid(sash,64,7,[flax,weft,green,flax,weft][k],True)
        for v in (.02,.98):
            tube([sash(j/72,v) for j in range(72)],.00194,gold if v<.4 else trim,6,True)
    section('Saffron lining')
    for k,length in enumerate((.922,.784,.57,.396)):
        def scarf(u,v,d=0):
            return Vector((.094-.11*v+.004*k*v+(.044+.070*v)*(u-.5)+.013*sin(9*v+k),
                           -.187-.060*(1-exp(-8*v))-.009*k+.013*v+.009*sin(9*u+3*v)-d,
                           1.122-v*length+.114*(u-.5)*v*(-1)**k))
        grid(scarf,19,32,flax if k%2 else weft)
        for u in (.01,.064,.94,1):
            tube([scarf(u,i/37,.0008) for i in range(38)],.00162,trim if u<.05 or u==1 else gold,5)
        for v in (.955,.98,1):
            tube([scarf(j/26,v,.001) for j in range(27)],.0016,gold if v<1 else trim,6)
        if k<1:continue
        for j in range(3):
            f=.314+.235*j
            tube([scarf(.46+.12*sin(6*i/17),f+.196*i/17,.002) for i in range(18)],.0018,rust,5)
            for i in range(5):
                a=f+.034*i
                p=.46+.12*sin(6*.034*i/.196)
                leaf(scarf(p,a,.0035),scarf(p+.30*(-1)**i,a+.067,.006),.008,rust)
    section('Waist knot')
    ball((.104,-.185,1.116),(.042,.038,.036),weft,20,12,(0,.47,0))
    for j in range(-2,3):
        curve([(.079+.007*j,-.18,1.135),(.099+.009*j,-.224,1.12),(.124+.007*j,-.195,1.088)],
             [.004,.005,.0035],flax if j%2 else gold,7,5)


    # A single shoulder fall. The top spans the shoulder from brooch to back.
    # Radial pleats open as the hem swings down behind the arm.
    section('Navy mantle')
    starts=[(0,-.116,-.127,1.459),(.11,-.134,-.109,1.501),(.255,-.137,-.046,1.546),
            (.36,-.141,.019,1.545),(.47,-.137,.083,1.516),(.64,-.109,.117,1.472),
            (.83,-.045,.153,1.416),(1,.013,.169,1.354)]
    edges=[(0,-.164,-.198,1.223),(.105,-.206,-.146,1.167),(.21,-.292,-.122,1.085),
           (.31,-.362,-.061,1.017),(.391,-.373,.014,.962),(.465,-.336,.103,.888),
           (.54,-.368,.161,.824),(.63,-.318,.186,.765),(.71,-.322,.222,.653),
           (.777,-.255,.196,.575),(.85,-.233,.255,.492),(.921,-.147,.207,.599),(1,-.044,.224,.936)]
    def mantle(u,v,d=0):
        a=u*pi*1.243
        n=Vector((-sin(a),-cos(a),0))
        start=Vector(dims(u,starts))
        end=Vector(dims(u,edges))
        p=start.lerp(end,v)
        puff=.007+.065*sin(v*pi)**.77+(.005+.017*v)*sin(u*43-2.8*v)+d
        puff+=.047*exp(-((u-.34)/.17)**2-((v-.26)/.188)**2)
        puff-=.035*exp(-((u-.87)/.22)**2)*sin(v*pi)
        p+=n*puff
        p.z+=.048*exp(-((u-.388)/.131)**2-((v-.14)/.114)**2)
        p.y+=.043*exp(-((u-.89)/.18)**2-((v-.07)/.16)**2)
        return p
    grid(mantle,102,57,blue)
    for u in (0,.013,.987,1):
        tube([mantle(u,i/62,.001) for i in range(63)],.0023,gold if u in (0,1) else rim,6)
    for v in (1,.99,.969):
        tube([mantle(j/132,v,.0019) for j in range(133)],.00213,gold if v==1 else weft,6)
    section('Mycelium and fruiting bodies')
    for j in range(4):
        t=.142+.213*j
        def root(v):return t+.037*sin(v*8+.75*j)+.01*cos(29*v+j)
        tube([mantle(root(v),v,.0033) for v in [.085+i*.884/82 for i in range(83)]],
             [.0014+.0013*i/82 for i in range(83)],trim,6)
        for k in range(10):
            v=.93-.071*k
            a=root(v)
            step=(-1)**k*(.05+.03*sin(j+k)**2)
            stitch(mantle,(a,v),(a+step,v-.14),.00205,trim,18)
            stitch(mantle,(a+step*.5,v-.069),(a+step*.17,v-.212),.00169,flax,13)
            if k not in [1,5]:continue
            base=mantle(a+step,v-.14,.003)
            cap=base+Vector((0,0,.026))
            n=Vector((-sin(a*3.86),-cos(a*3.86),0))
            tdir=Vector((n.y,-n.x,0))
            curve([base,base+n*.009+Vector((0,0,.014)),cap+n*.011],.002,trim,6)
            def fungus(u,w):
                return cap+n*(.011+.008*sin(pi*u)*w)+tdir*((u-.5)*.045)+Vector((0,0,.014*sin(pi*u)*w))
            grid(fungus,12,4,flax)
            tube([fungus(i/14,0) for i in range(15)],.0019,trim,5)
            for i in range(1,8):
                tube([cap+n*.011,fungus(i/8,1)],.00093,gold,5)
    section('Sun pin')
    p=Vector((-.116,-.128,1.47))
    ball(p,(.036,.016,.033),gold,24,12)
    ellipse(p+Vector((0,-.016,0)),.033,.028,.0026,trim,36)
    ball(p+Vector((0,-.016,0)),(.029,.006,.022),weft)
    for j in range(11):
        a=j*tau/11
        leaf(p+Vector((0,-.024,0)),p+Vector((.029*sin(a),-.023,.024*cos(a))),.0038,trim)
    ball(p+Vector((0,-.026,0)),.005,gold,12,7)
    for j in range(3):
        q=p+Vector((.007*(j-1),-.063-.013*j,-.053-.026*j))
        curve([p,q+Vector((0,.009,.017)),q],.0026,gold,5)
        leaf(q,q+Vector((.011*(1-j),-.009,-.043)),.009,gold)

