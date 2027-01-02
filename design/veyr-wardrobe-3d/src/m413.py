"""413 · On the Way to School. Paired satchels and a flared snow coat."""
from math import sin, cos, pi, tau
from form import section, loft, ball, mat, box
from fox_men import stripe, grid, patch, SIDES, ellipse, metres
from elf_children import lower

BLUE, SHADE, OCHRE = '425574', '2b334f', 'c68225'
CREAM, RED, YARN = 'f7d8ac','a53922','efbb72'
HIDE, EDGE, STRAP = '734125','9e6037','ad432a'


def sprigs(shape,z,count):
    """Repeated split branches sit just above the two-tone sawtooth band."""
    for h,c in [(0,SHADE),(4,YARN),(9,RED),(14,YARN)]:
        stripe([shape(i*tau/64,z+h,1) for i in range(64)],2.3,c,5,True)
    stripe([shape(i*pi/count,z+5+8*(i%2),3.7) for i in range(2*count)],1.5,CREAM,5,True)
    for j in range(count):
        a=j*tau/count
        stripe([shape(a,z+t,1.5) for t in (15,23,31,37)],[1.7,1.6,1.5,.7],YARN)
        for k in (-1,1):
            for h in (19,27):
                stripe([shape(a+.33*k*t/count,z+h+2*t,1.8) for t in (0,2,4)],
                       [1,2.1,.5],YARN)
        ball(shape(a,z+38,2),1.9,CREAM,6,4)


def breeches(metal):
    lower(123,'755032',metal)
    for s,side in SIDES:
        # Tuck the lace ends inside the deep striped gaiter.
        import form
        vs=form._parts[side+' boot and bindings'][0]
        for j,(x,y,z) in enumerate(vs):
            if z>=92:
                vs[j]=(s*55+.69*(x-s*55),.71*y,z)
        section(side+' snow gaiter')
        for z,c in ((89,CREAM),(105,RED),(116,CREAM)):
            h=11 if c==RED else 16
            rows=[(z+i,w,d,s*55,0) for i,w,d in [(0,35,38),(3,39,42),(h-2,39,42),(h,36,39)]]
            loft(rows,c,48,16,.035)
            for i in range(16):
                stripe([ellipse(rows,i*tau/16,z+t,1) for t in (1,4,h-3,h-1)],2,c)
        loft([(131,37,41,s*55,0),(140,42,45,s*55,0),(153,44,47,s*55,0),
              (175,42,46,s*55,0),(183,32,39,s*55,0)],'755032',32,8,.055)
        section(side+' knee repair')
        def pad(x,h):
            return (s*57+x,-68+x*x*.009+h*h*.0038,247+h)
        ball((s*57,-49,247),(36,13,44),'66412a')
        def padloop(i,t):
            a=tau*i/32
            return pad(36*t*sin(a)**3+52*t*sin(a)*cos(a)**2,
                       46*t*cos(a)**3+67*t*cos(a)*sin(a)**2)
        grid([[padloop(i,t) for i in range(32)] for t in (.01,.33,.67,1)],
             'a94b32' if s==-1 else '696c77',cap=False)
        stripe([padloop(i,.99) for i in range(32)],2.1,'543221',5,True)
        for j in range(20):
            stripe([padloop(j*1.6,t) for t in (.86,1.13)],1.7,YARN)
        section(side+' side darning')
        for j in range(13):
            z=186+j*12
            x=107+2*sin(.04*z)
            stripe([(s*(x-5),-6,z),(s*(x+3),0,z+1),(s*(x-5),7,z)],1.5,YARN)


def satchel(d,label,metal):
    z=534+5*d
    section(label+' satchel')
    box((0,d*95,z),(91,41,90),HIDE,10)
    box((0,d*113,z+23),(95,14,44),EDGE,6)
    for s in (-1,1):
        stripe([(s*40,d*114,z+h) for h in (-34,-13,2)],2.3,EDGE)
    for h in (4,31):
        stripe([(x,d*120,z+h) for x in (-40,-20,0,20,40)],1.6,HIDE)
    stripe([(x,d*121,z+10+10*(j%2)) for j,x in enumerate(range(-36,37,9))],1.6,YARN)
    section(label+' lock')
    ball((0,d*116,z-5),(13,8,12),metal,16,8)
    for i in range(5):
        a=i*tau/5
        ball((6*sin(a),d*123,z-5+6*cos(a)),2.7,HIDE,7,5)
    ball((0,d*125,z-5),3,YARN,8,5)


def mantle(metal):
    section('Shoulder wrap')
    def edge(a,t):
        r=76+19*t+5*sin(6*a+t)
        return (r*sin(a),-r*cos(a),722-39*t-15*cos(a)**4-21*t*max(0,-cos(a))**4)
    grid([[edge(i*tau/48,t/10) for i in range(48)] for t in range(11)],OCHRE,cap=False)
    for t,r,c in [(0,12,OCHRE),(.48,10,'bd761c'),(.62,10,OCHRE),(1,8,'c17720')]:
        stripe([edge(i*tau/48,t) for i in range(48)],r,c,9,True)
    for j in range(48):
        pts=[edge((j+k)*tau/48,1) for k in (0,.5)]
        stripe([(x*1.09,y*1.09,z) for x,y,z in pts],2.2,RED)
    section('Sun pin')
    ball((0,-97,683),(19,10,19),metal)
    stripe([(15*sin(i*tau/22),-105,683+15*cos(i*tau/22)) for i in range(22)],1.8,YARN,6,True)
    for i in range(7):
        a=tau*i/7
        ball((8*sin(a),-106,683+8*cos(a)),3.3,HIDE,7,4)
    ball((0,-107,683),4,CREAM,7,5)


def build():
    from nave_child import head
    head(413)
    metal=mat('Weathered brass','d39844',.58,.35)
    breeches(metal)
    section('Blue snow coat')
    rows=[(363,126,97,0,0),(388,124,96,0,0),(423,117,91,0,0),(468,111,85,0,0),
          (540,91,78,0,0),(566,88,73,0,0),(632,94,69,0,0),(670,95,64,0,0),
          (696,80,54,0,0),(713,44,42,0,0)]
    def coat(a,z,r=0):
        return ellipse(rows,a,z,r+max(0,(560-z)/197)*3*cos(10*a+.008*z))
    grid([[coat(i*tau/64,z) for i in range(64)] for z,*_ in rows],BLUE)
    section('Snow coat border')
    sprigs(coat,367,24)
    section('Red girth')
    for h,c in [(0,STRAP),(-8,'852b20'),(8,'852b20')]:
        stripe([coat(i*tau/48,545+h,5) for i in range(48)],9 if h==0 else 2,c,6,True)
    for s,side in SIDES:
        section(side+' red harness')
        for d in (-1,1):
            def band(t,u):
                x=12+t*56+u*10
                y=84-37*t-5*u*t+6*sin(pi*t)
                return (s*x,d*y,558+125*t-u*5)
            patch([[band(i/20,u) for u in (-1,0,1)] for i in range(21)],STRAP)
            for u in (-1,1):
                stripe([band(i/20,u) for i in range(21)],1.8,'79251c')
        stripe([(s*68,y,683+5*cos(y*.03)) for y in range(-48,49,12)],10,STRAP,7)
        section(side+' blue sleeve')
        sleeve=[(438,35,36,s*160,-12),(454,42,43,s*160,-11),(480,43,43,s*157,-9),
                (511,37,39,s*150,-5),(554,35,36,s*139,-2),(610,32,35,s*113,0),
                (662,32,35,s*89,0),(683,28,30,s*80,0),(699,11,14,s*62,0)]
        loft(sleeve,BLUE,32)
        sprigs(lambda a,z,r:ellipse(sleeve,a,z,r),453,8)
        section(side+' elbow darn')
        def darn(a,z,r=0):
            return ellipse(sleeve,s*(pi*.5+a),z,r)
        patch([[darn(i*.14,z,2) for i in range(-5,6)] for z in range(562,614,10)],'93634d')
        for k in (-1,1):
            for z in range(564,613,10):
                stripe([darn(k*t,z,h) for t,h in ((.56,0),(.68,3),(.83,-2))],1.6,YARN)
            for i in range(-4,5,2):
                stripe([darn(i*.14,587+k*z,2.6) for z in (21,29)],1.5,YARN)
        section(side+' mitten')
        x=s*162
        loft([(343,7,9,x,-20),(351,18,19,x,-20),(375,21,24,x,-18),
              (405,20,23,x,-16),(422,17,18,x,-15),(433,20,22,x,-14),
              (449,18,20,x,-12)],CREAM,22,6,.025)
        ball((s*165,-39,397),(12,11,24),CREAM,11,6,(.35,0,0))
        for z in [419,428]:
            stripe([(x+20*sin(i*tau/18),-15-21*cos(i*tau/18),z) for i in range(18)],2,RED,6,True)
        section(side+' red star')
        def star(a,t):
            v,w=sin(a)*t,cos(a)*t
            return (s*(183-.021*v*v),-18+v,388+w)
        for i in range(8):
            stripe([star(i*pi/4,t) for t in (0,9,18)],[2.5,2,1],RED)
        ball((s*182,-18,388),3.5,RED,7,5)
    satchel(-1,'Chest',metal)
    satchel(1,'Rear',metal)
    mantle(metal)
    metres(1.22)
