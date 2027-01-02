"""S304 · The Night Watch in the Bell Vault."""
from shadow_interim import *


def cap():
    section('Tilted cap')
    rows=[(844,45,51,-1,5),(854,47,55,0,5),(864,48,54,1,6),
          (877,46,53,4,10),(889,40,44,10,16),(896,31,33,18,26),
          (903,23,25,27,36),(908,18,18,34,41),(914,12,10,42,49),
          (924,2,2,54,60)]
    shape(rows,lambda i,j:RED if i%2 else '661e19',20,warp=lambda i,a,x,y,z:
          (x+2*cos(a*7+i),y,z+(-14*sin(a)+12*cos(a)-4+4*cos(2*a+.94*i))*max(0,1-i/9)))


def stripes():
    section('Body piping')
    for s,side in SIDES:
        for j in range(5):
            a=s*(.071+.205*j)
            pipe([on(TORSO,sin(a)*w,h,2) for h,w,*rest in TORSO[4:11]],1.15,PIN,4)
        section(side+' chevrons')
        for i in range(2):
            def zig(t,u):
                a=t*tau
                h=451+16*i+u*5+19*abs(sin(t*4*pi))
                return (s*(151-(h-454)*.16)+26*sin(a),-36+(h-454)*.25-27*cos(a),h)
            sheet(zig,24,1,EMBER)
    section('Bell skirt')
    def hem(z):
        f=(z-57)/502
        return 119-28*f+6*sin(f*pi),111-36*f+7*sin(f*pi)
    rows=[57,62,70,78,87,100,146,209,279,366,423,468,505,523]
    def shade(i,j):
        return EMBER if i in (0,3) else BARK
    shape([(z,*hem(z)) for z in rows],shade,40,
          warp=lambda i,a,x,y,z:(x+3*cos(a*14)*sin(a),y-3*cos(a*14)*cos(a),z),cap=False)
    section('Skirt piping')
    for j in range(27):
        a=tau*j/27
        def pin(t,u):
            z=75+447*t
            x,y=hem(z)
            h=a+(u-.5)*.021
            return (x+3.4)*sin(h),-(y+3.4)*cos(h),z
        sheet(pin,7,1,PIN)
    section('Hem flowers')
    for back in (False,True):
        for j in range(7):
            x=(j-3)*33
            twig([(x,-170+340*back,89+9*i) for i in range(5 if j%2 else 3)],1.37,GOLD,EMBER,back)
    press('Hem flowers','Bell skirt',3.3)


def cape():
    section('Shoulder cape')
    def fall(t,u):
        a=.49+u*(tau-.98)
        f=1-(1-t)**6
        w=47+89*f+13*t
        d=43+19*f+15*t
        return w*sin(a),-d*cos(a),747-108*t+6*cos(9*a)*t
    sheet(fall,11,38,lambda i,j:EMBER if i==9 or j in (0,37) else BARK)
    section('Standing cowl')
    def cowl(t,u):
        a=tau*u
        d=49+11*sin(pi*t)+4*t
        return d*sin(a),-d*cos(a)+6,730+44*t-21*max(0,cos(a))**4
    sheet(cowl,6,26,lambda i,j:'3a2920' if i in (1,4) else BARK)
    section('Cape flowers')
    for x in (-103,-71,0,71,103):
        for q in (-1,1):
            if q<0 and x==0:continue
            twig([(x+3*sin(i),q*135,650+11*i) for i in range(5)],1.59,GOLD,EMBER,q>0)
    press('Cape flowers','Shoulder cape',3.6)


def sash():
    section('Striped sash')
    rows=[(506,107,94),(518,107,94),(528,104,91),(541,96,87),
          (553,81,73),(567,76,67),(578,71,64),(592,71,64),(601,71,65),(611,74,65)]
    tags=[RED,RED,GOLD,BONE,RED,OCHRE,GOLD,BONE,RED]
    shape(rows,lambda i,j:tags[i],24)
    section('Rosette')
    def pleat(t,u):
        a=tau*u
        r=4+46*t
        return 58+r*sin(a),-109-11*t*sin(9*a+2*t)-12*sin(pi*t),503+r*1.12*cos(a)
    sheet(pleat,6,45,lambda i,j:[RED,RED,GOLD,BONE,OCHRE][j%5])
    pipe([(55,-66,508),(58,-91,506),(58,-112,503)],11,RED,9)
    orb((58,-116,503),10,RED,8,4)
    section('Sash tails')
    for j,h in enumerate((198,256,274)):
        def strip(t,u):
            return 54+(j-1)*21*t+(u-.5)*24,-97-27*t-4*sin(8*t+j)-6*cos(7*u)-6*j,483-h*t
        sheet(strip,11,4,lambda i,m:OCHRE if m in (0,3) else BONE if i%3 else RED)
        for i in range(4):
            x,y,z=strip(1,(i+.5)/4)
            pipe([(x,y,z),(x+i*.48,y+3,z-22)],1.9,GOLD,4)


def chains():
    section('Chains')
    for s,side in SIDES:
        for j in range(3):
            knots=[(s*46,-56,733),(s*(35+6*j),-69,710),
                   (s*(22+5*j),-83,688-5*j),(s*10,-85,679-7*j),(0,-85,675-6*j)]
            pipe(knots,2,b.brass,5)
    section('Bell pendant')
    orb((0,-87,653),(18,8,18),b.brass,10,6)
    orb((0,-92,653),(15,5,15),COPPER,10,4)
    for i in range(7):
        a=tau*i/7
        petal((0,-98,653),13*sin(a),13*cos(a),2.6,GOLD)


def build():
    start(0)
    cap()
    stripes()
    cape()
    sash()
    chains()
