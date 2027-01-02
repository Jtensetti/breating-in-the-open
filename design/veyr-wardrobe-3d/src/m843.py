"""843 · Water's edge. A short right shoulder cloth above a crossover jacket."""
from math import sin,cos,tau,pi,sqrt
from form import section
import bear_cubs as c


def build():
    c.b.scale(1.307,894)
    brown,pale,dark='88502d','a8653d','442619'
    teal,pool,lining='326e72','548786','26484b'
    honey,gold,leaves='c58424','e3a73c','fdd592'
    c.head(brown,pale,dark,'dcaa72','644025','aa6a36',69,.94)
    section('Crossover jacket')
    jacket=[(452,108,97),(488,110,101),(529,116,106),(560,122,109),(609,136,117),
            (652,139,112),(682,134,103),(706,113,91),(730,89,77)]
    c.shape(jacket,teal,26)
    section('Standing collar')
    def edge(i,a,x,y,z):
        return x,y,z-55*max(0,cos(a))**4
    c.shape([(682,109,117),(709,107,117),(728,103,112),(735,101,109),(741,97,102),
             (736,82,85)],lambda i,j: pool if i in (0,2) else 'dfb67a' if i==3 else teal,
            28,warp=edge,cap=False)
    section('Cross fold')
    fold=[(494,-76),(542,-45),(584,-17),(623,11),(662,42),(695,70),(718,84)]
    rows=[]
    for z,x in fold:
        rows.append([c.on(jacket,x+u*5,z,10+2*sin(2*u)) for u in range(-5,6)])
    c.panel(rows,lambda i,k:pool if k in (0,1,7) else teal,8)
    c.pipe([r[0] for r in rows],2.2,'c79f60')
    section('Three wooden toggles')
    c.pipe([c.on(jacket,x,z,12) for x,z in [(0,516),(20,549),(32,598),(50,645),(58,667)]],
           4.5,'583011',5)
    for x,z in [(3,534),(23,583),(40,639)]:
        c.toggle(x,c.on(jacket,x,z,19)[1],z,-.13,'b97b40','724625',58)
    section('Rear opening')
    c.shape([(300,93,76),(344,115,93),(417,109,99),(479,102,92)],'393647',18)
    section('Water tail')
    c.orb((0,120,334),(20,39,26),brown,12,7)
    levels=[(284,167,133),(293,166,132),(335,153,124),(384,138,116),(445,120,107),(478,113,99)]
    for s,side in c.SIDES:
        section(side+'jacket skirts')
        c.b.skirt(s,levels,[(.002,.274),(.002,.267),(.002,.225),(.002,.18),(.002,.035),(.002,.025)],
                  teal,lining,pool,cut=13)
        section(side+'side insert')
        def gore(i,j):
            z,w,d=levels[i]
            a=pi*.5+(.31-.068*i)*j
            return s*(w+6)*sin(a),-(d+6)*cos(a),z+8
        rows=[[gore(i,j/3) for j in range(-3,4)] for i in range(5)]
        c.skin([r+[(x-5*s,y,z) for x,y,z in reversed(r)] for r in rows],'ae9251')
        for k in (0,-1):
            c.pipe([r[k] for r in rows],2.3,pool,5)
        c.sleeves(s,side,[(446,53,56,203,-18),(452,54,59,202,-16),(461,55,59,201,-14),
             (468,53,58,197,-9),(481,52,55,194,-6),(510,48,54,184,-3),
             (535,46,54,177,-1),(553,48,53,172,0),(572,50,53,165,1),
             (606,53,54,154,2),(648,56,60,143,0),(671,48,53,132,0),
             (687,33,41,113,0),(699,17,28,102,0)],teal,pool,13,.48,'ae9251')
        section(side+'short forearm')
        c.shape([(z,w,w+2,s*x,y) for z,w,x,y in
                 [(390,32,211,-21),(403,34,208,-22),(418,35,206,-20),
                  (439,36,202,-18),(462,36,199,-13),(482,34,194,-8)]],brown,14)
        section(side+'paw')
        c.paw(s,211,-21,402,brown,size=1.05)
        c.leg(s,side,'41425c',86,162,.95,True,'737078')
        c.boot(s,side,87,166,'744325','39281f','9f683c','764324',.98)
    section('Right leaf mantle')
    # A continuous sweep from the collar clasp to the single back point.
    top=[(-48,-98,694),(-64,-84,700),(-79,-68,708),(-91,-50,717),(-97,-26,722),
         (-102,0,726),(-98,28,724),(-91,58,720),(-77,76,718),(-57,89,711),
         (-33,97,707),(-11,98,705),(15,96,704),(43,91,702),(75,79,699)]
    lower=[(-85,-117,580),(-114,-104,569),(-155,-86,561),(-197,-71,551),(-227,-48,535),
           (-239,-8,530),(-228,40,532),(-207,67,537),(-175,84,539),(-149,96,537),
           (-121,111,532),(-93,123,527),(-61,131,525),(-31,131,527),(-3,127,533)]
    def at(i,t):
        x,y,z=[q+(r-q)*t for q,r in zip(lower[i],top[i])]
        w=sin(pi*t)
        m=max(0,1-abs(i-5)/4)
        return x-w*(12+28*m),y+w*max(-1,min(1,(i-5)/1.8))*(13+10*m),z+w*(14+23*m)
    cloth=[[at(i,t) for i in range(15)] for t in (0,.05,.17,.37,.59,.82,.95,1)]
    c.skin([r+[(x*.977,y*.972,z-2) for x,y,z in reversed(r)] for r in cloth],honey)
    for k in (0,1):
        c.pipe(cloth[k],2.6 if k==0 else 1.5,leaves,4)
    for j in range(14):
        def leaf(i,t):
            x,y,z=at(i,t)
            return x*1.013,y*1.014,z
        c.pipe([leaf(j,.05),leaf(j,.14),leaf(j+1,.24)],[1.3,6,.45],leaves,5)
    section('Mantle clasp')
    c.band([(-81,-110,662),(-63,-119,660),(-43,-125,657),(-13,-127,652)],13,10,'7c4629')
    c.pipe([(-51,-127,636),(-46,-130,658),(-39,-123,683)],[6,7,6],'d59d50',7)
    c.sash('c98523','9f5d17','eaa936',-65,487,121,112,162)
