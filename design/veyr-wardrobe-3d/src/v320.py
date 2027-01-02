"""The Hostess at the Last Toast. One opening to the wearer's left."""
from horn_snow import *

SAGE='736131'
PEPPER='ce4a18'


def skirt():
    section('Left split skirt')
    rows=[(87,146,144),(98,146,142),(153,139,133),(215,132,131),
          (261,127,124),(299,126,121),(334,123,115),(380,118,107),
          (406,115,105),(430,111,98),(466,102,88),(498,97,77),
          (524,82,69),(561,64,54)]
    def opening(z):
        f=sqrt(max(0,min(1,(430-z)/343)))
        return .84-.23*f,.014+.51*f
    def at(a,z,lift=0):
        w,d=b.sample(rows,z)
        f=max(0,(560-z)/464)
        r=lift+f*(7*sin(14*a+.006*z)+5*sin(9*a-.008*z))
        return (w+r)*sin(a),-(d+r)*cos(a),z+f*f*8*sin(a*7)
    def hem(z,u):
        center,half=opening(z)
        a=center+half+u*(tau-2*half)
        return at(a,z)
    sheet_points=[[hem(z,j/44) for j in range(45)] for z,_,_ in rows]
    # Share the seam vertices above the slit with the narrow closing gusset.
    vertices=[xyz(p) for ring in sheet_points for p in ring]
    faces=[]
    tones=[]
    for i,(z,_,_) in enumerate(rows[:-1]):
        for j in range(45 if z>=430 else 44):
            a=i*45+j
            e=i*45+(j+1)%45
            faces.append((a,e,e+45,a+45))
            tones.append('a33825' if i==0 else VELVET)
    form.mesh(vertices,faces,tones)
    section('Buttonhole stitch')
    for u in (0,1):
        pipe([hem(z,u) for z,_,_ in rows if z<=430],2.6,GOLD,5)
    pipe([hem(98,j/44) for j in range(45)],1.9,GOLD,5)
    for i in range(17):
        a=1.27+.32*i
        c=GOLD if i%2 else 'b58643'
        p=at(a,124,3)
        for d in (-1,1):
            leaf(p,at(a+d*.16,138,3),5,c,(sin(a),-cos(a),0))
            leaf(at(a,136,3),at(a+d*.08,159,3),4.6,c,(sin(a),-cos(a),0))
        leaf(p,at(a,170,3),5.4,c,(sin(a),-cos(a),0))
    section('Ivory apron')
    for back in (False,True):
        sign=1 if back else -1
        def apron(t,u,lift=0):
            a=(u-.5)*1.31
            z=558-t*(131+76*(1-abs(u*2-1))**1.66)
            return at(a if not back else pi-a,z,8+lift)
        sheet(apron,9,14,CREAM)
        pipe([apron(1,j/14) for j in range(15)],2,RUST,4)
        for u in (0,1):pipe([apron(j/9,u) for j in range(10)],2,RUST,4)
        def get(x,z):
            a=x/119
            return at(a if not back else pi-a,391+z,12)
        vine(get,39,112,SAGE,'b32b1b')
    section('Right apron wing')
    sheet(lambda t,u:at(-.63-1.91*u,560-t*(137-59*sin(pi*u)),6),7,12,CREAM)
    section('Woven sash')
    sash=[(537,81,69),(542,82,70),(549,80,68),(580,64,53),(586,63,52),(591,62,51)]
    shape(sash,lambda i,j: GOLD if i in (1,3) else '682924',32)
    for j in range(16):
        a=j*tau/16
        def diamond(x,z):
            w,d=b.sample(sash,z)
            return (w+2)*sin(a+x),-(d+2)*cos(a+x),z
        pipe([diamond(x,z) for x,z in [(-.175,565),(0,578),(.175,565),(0,551)]],
             2.8,GOLD,4,True)


def build():
    k=2
    portrait(k)
    def shade(i,j):
        n=min(j,31-j)
        return SKIN[k] if i>=12 and (n<4 or n>=7) else PEPPER
    rows=body(k,shade)
    section('Lacing and facing')
    for s,side in SIDES:
        facing=[(11,585),(14,617),(17,632),(22,653),(53,665),(67,676),(62,709),(51,720)]
        band([on(rows,s*x,z,2,True) for x,z in [(51,720),(54,700),(47,674),(43,660)]],
             14,5,PEPPER,(0,1,0))
        pipe([on(rows,s*x,z,3) for x,z in facing],4.6,'df641d',6)
        pipe([on(rows,s*x,z,7) for x,z in facing],1.6,GOLD,5)
        for i in range(4):
            z=589+14*i
            x=s*(10+i*2)
            orb(on(rows,x,z,9),3.7,b.brass,6,3)
            pipe([on(rows,x,z,9),on(rows,0,z+7,10),on(rows,-x,z+14,9)],1.4,GOLD,4)
        pipe([on(rows,s*x,z,3) for x,z in ((0,693),(15,702),(22,718),(27,722))],1.9,b.brass,5)
    orb(on(rows,0,689,5),(12,4,12),b.brass,10,5)
    skirt()
    for s,side in SIDES:
        def dye(i,j):
            if i<6 or i>12:return SKIN[k]
            return 'eab886' if i in (6,12) else CREAM
        arm=arms(k,s,side,dye,[1,1,1,1,1,1,1.44,1.25,1.16,1.77,1.74,1.31,1.22,1.02,1,1])
        section(side+' poppy')
        def get(x,z):
            w,d,c,_=b.sample(arm,z+596)
            return on(arm,c+s*(.42*w+x),z+596,3)
        vine(get,15,54,SAGE,RED)
        legs(k,s,side,SKIN[k],ROSE)
        section(side+' toe flower')
        bloom((s*67,-80,23),11,PEPPER,False,6)
