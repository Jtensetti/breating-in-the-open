"""621 · The Herd Scout. Stormkin, Tavara. Coordinates use the illustrated plate scale."""
from form import *

U = 1.934 / 902
def pt(p):
    return tuple(i*U for i in p)
def ball3(p,r,c,n=14,m=8,rot=None):
    ball(pt(p), pt(r) if isinstance(r,(tuple,list)) else r*U,c,n,m,rot)
def radii(r):
    return [v*U for v in r] if isinstance(r,(tuple,list)) else r*U
def cord(p,r,c,n=6,loop=False):
    tube([pt(v) for v in p],radii(r),c,n,closed=loop)
def sweep(p,r,c,n=6,k=3):
    curve([pt(v) for v in p],radii(r),c,n,steps=k)
def binding(p,x,y,r,c,n=32):
    ring(pt(p),x*U,y*U,r*U,c,n)
def rows3(rows,c,n=24,f=0,amp=0):
    loft([pt(row[:5])+tuple(row[5:]) for row in rows],c,n,folds=f,amp=amp)
def grid(rows,c,closed=True,caps=True,smooth=True):
    verts=[pt(v) for row in rows for v in row]
    n=len(rows[0])
    faces=[]
    cols=[]
    colour=lambda i,j: c(i,j) if callable(c) else c
    for i in range(len(rows)-1):
        for j in range(n if closed else n-1):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
            cols.append(colour(i,j))
    if closed and caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
        cols.extend((colour(0,0),colour(len(rows)-2,0)))
    mesh(verts,faces,cols,smooth)

def params(rows,z):
    for a,b in zip(rows,rows[1:]):
        if z<=b[0]:
            f=max(0,(z-a[0])/(b[0]-a[0]))
            return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]
def surface(rows,a,z,h=0):
    x,y,c,d=params(rows,z)[:4]
    return (c+(x+h)*sin(a),d-(y+h)*cos(a),z)
def leaf(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),thick=.35):
    p,q=Vector(p),Vector(q)
    v=(q-p).normalized()
    u=v.cross(Vector(normal)).normalized()
    if u.length < .1: u=v.cross(Vector((1,0,0))).normalized()
    d=u.cross(v)
    rows=[]
    for t,b in [(0,.14),(.32,.93),(.58,1),(.85,.51),(1,.028)]:
        x=p.lerp(q,t)+Vector(bend)*sin(t*pi)
        rows.append([x+w*b*(u*sin(a*tau/6)+thick*d*cos(a*tau/6)) for a in range(6)])
    grid(rows,c)
def rosette(p,r,n,col,heart,normal=(0,-1,0)):
    p,ax=Vector(p),Vector(normal).normalized()
    u=ax.cross(Vector((0,0,1))).normalized()
    v=u.cross(ax)
    for i in range(n):
        t=tau*i/n
        e=u*cos(t)+v*sin(t)
        x=p+e*r*(1 if i%2 else .91)
        leaf(p,x,1.96*r/n,col[i%len(col)],ax*r*.12,ax,.42)
    ball3(p+ax*r*.093,.205*r,heart,12,7)

def feather(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),ridge=None,plump=.33):
    """A cambered vane with a raised shaft and a convex, tapering tip."""
    p,q,bend=Vector(p),Vector(q),Vector(bend)
    t=(q-p).normalized()
    x=t.cross(Vector(normal)).normalized()
    if x.length<.05: x=t.cross(Vector((1,0,0))).normalized()
    y=x.cross(t)
    rows=[]
    for f,r in [(0,.2),(.24,.91),(.45,1),(.67,.91),(.84,.68),(.953,.34),(1,.035)]:
        centre=p.lerp(q,f)+bend*sin(f*pi)
        rows.append([centre+w*r*(x*a+y*b*plump) for a,b in
            [(-1,-.15),(-.58,.63),(0,1.14),(.52,.63),(1,-.15),(0,-.95)]])
    grid(rows,c)
    if ridge:
        cord([rows[i][2] for i in range(1,7)],[.55,.72,.68,.51,.36,.15],ridge,4)


def build():
    rng=random.Random(621)
    gold=mat('Antique gold','e6a544',.63,.32)
    light=mat('Gold thread','ffd770',.18,.52)
    ochre=mat('Silk welt','bf8030',.18,.62)
    brass=mat('Burnished brass','b2722e',.67,.43)
    loden=mat('Forest wool','27443a',0,.82)
    juniper=mat('Facing','35533f',0,.77)
    lining=mat('Felt lining','182e29',0,.91)
    leather=mat('Breeches','6b4631',0,.62)
    hide=mat('Saddle belt','503023',0,.56)
    oil=mat('Buckle surround','38201c',0,.49)
    thread=mat('Chestnut thread','ad7250',0,.62)
    pomegranate,scarlet,vermilion,petal='851f21','b6271a','e8441e','ff7638'
    cream,cane,pale,sand='f1d8b8','dcba90','fff2e1','b18b67'
    ash,mist,fog,dove='887c7f','a6a0a4','c3bdba','756e71'
    shale,quill,ink,ebony='635e63','49464e','322e37','242029'
    sienna,flax,scale='965934','dfab78','c08756'
    claw=mat('Black keratin','362625',.07,.35)
    bill=mat('Slate bill','575158',.06,.31)
    pupil=mat('Black pupil','100c0c',0,.21)
    iris=mat('Golden iris','ffaf14',.15,.28)
    rust,orange,flame='a3371b','ef5e0e','ff9612'

    section('Seat of the riding breeches')
    seat=[(454,18,32,0,-1),(463,44,48,0,1),(484,67,55,0,3),
          (508,70,62,0,3),(534,60,55,0,2),(564,47,45,0,1),(580,45,41,0,0)]
    rows3(seat,leather,32)
    for a in (0,pi):
        cord([surface(seat,a,z,1.1) for z,*_ in seat],1.2,hide)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' long scaled tarsus')
        shank=[(14,11,16,85,5),(21,16,19,85,4),(31,17,17,85,4),
              (43,14,15,85,4),(60,11,12,84,5),(80,9.5,11,82,6),
              (99,9.1,10,81,8),(126,10,10.8,79,10),(161,13.4,14,76,11),(188,14,16,75,12)]
        shank=[(z,w,d,x*s,y) for z,w,d,x,y in shank]
        rows3(shank,scale,22)
        def sh(a,z,h=0):return surface(shank,a*s,z,h)
        # Scutes overlap downhill instead of forming perfect rings.
        for j in range(13):
            z=38+j*9.85
            bend=.34*sin(.47*j)
            def plate(u,v):
                a=bend+.95*u
                return sh(a,z+v*9.7-3.1*cos(u*1.72),.86+1.6*(1-u*u)*sin(v*pi))
            grid([[plate(k/5-1,v/3) for k in range(11)] for v in range(4)],flax,False)
            cord([plate(k/5-1,0) for k in range(11)],.73,sienna,5)
            for i in (-1,1):
                a=bend+i*(1.55+.08*sin(j))
                ball3(sh(a,z+1,.31),(1.6,4.7,4.2),flax,8,5)
        section(side+' toes and hooked talons')
        dx=s*85
        ball3((dx,4,14),(15,19,14),scale,16,9)
        for j,(xx,yy) in enumerate(((12,-77),(45,-40),(-42,-39),(-4,28))):
            rear=j==3
            fwd=Vector((xx*s,yy,0))
            axial=fwd.normalized()
            lateral=axial.cross(Vector((0,0,1)))
            def toe(t):
                z=29+3*t if rear else 10.1+24.4*(1-t)**2.41+1.9*t
                return Vector((dx,4,z))+t*fwd+lateral*sin(t*pi)*(3 if j!=2 else -3)
            sweep([toe(v) for v in (0,.23,.47,.68,.85,1)],
                  [12,11.3,9.7,8.6,9,7.8],scale,11)
            count=(13,9,9,5)[j]
            for k in range(1,count+1):
                t=k/count
                centre=toe(t)
                r=11.94-4.1*t
                arc=[centre+r*(lateral*cos(pi*g/8)+Vector((0,0,sin(pi*g/8)))) for g in range(9)]
                cord(arc,1.18,sienna,5)
                cord([p-axial*2.15 for p in arc[1:-1]],1.73,flax,5)
            root=toe(1)
            p=[root+axial*y+Vector((0,0,z)) for y,z in
                 [(-2,0),(4,1.56),(11,.16),(16,-3.9),(19,-8),(20,-11.43)]]
            if rear:p[-1].z-=10;p[-2].z-=5
            sweep(p,[6.8,7.46,6.1,4.4,2.38,.29],claw,12)
            sweep([p[k]+Vector((0,0,r)) for k,r in enumerate([6.7,7.33,5.99,4])],
                [.8,1.05,.73,.11],ash,5)

        section(side+' fitted breeches')
        legs=[(166,17,18,76,11),(174,19,21,76,11),(193,23,26,74,11),(216,27,32,72,8),
            (240,29,34,71,5),(256,28,30,70,2),(270,25,30,68,-3),
            (276,26,33,67,-5),(283,27,32,66,-8),(291,30,33,64,-10),
            (304,29,34,62,-10),(324,29,37,59,-9),(355,31,42,55,-7),
            (386,34,46,50,-3),(418,38,53,46,0),(455,39,55,41,2),
            (482,37,56,39,3),(510,33,50,36,2),(529,30,44,33,1),(550,18,31,29,1)]
        legs=[(z,w,d,x*s,y) for z,w,d,x,y in legs]
        def thigh(a,z,h=0):
            k=exp(-((z-279)/31)**2)
            v=k*(1.86*sin(3*a+.38*z)+.92*cos(2*a-.13*z))
            p=Vector(surface(legs,s*a,z,h+v))
            p.z+=k*(5.1*cos(a*2+z*.13)+2.25*cos(4*a-.08*z))
            return p
        grid([[thigh(tau*j/34,z) for j in range(34)] for z,*_ in legs],leather)
        for a in [1.32,1.44,-1.69]:
            cord([thigh(a,z,1) for z,*_ in legs],.91,hide)
        for z in [167,171,224]:
            cord([thigh(tau*j/32,z,.92) for j in range(32)],1.08,hide if z!=171 else thread,5,True)
        grid([[thigh(1.22+.055*j,z,1.6) for j in range(12)] for z in [166,179,199,222]],hide,False)
        for z in (180,199,219):
            pos=thigh(1.452,z,2.4)
            ball3(pos,(3.7,5.2,5.2),brass,11,7)
            ball3(thigh(1.452,z,5.1),(2.3,3.8,3.8),gold,10,7)
            ball3(thigh(1.452,z+1,7.4),1.01,light,7,4)

    section('Fitted riding coat')
    blouse=[(557,53,49,0,0),(575,49,46,0,0),(590,46,44,0,0),
            (613,50,45,0,-2),(637,58,55,0,-6),(654,63,63,0,-7),
            (671,65,65,0,-7),(690,63,60,0,-5),(709,61,51,0,-2),
            (724,64,43,0,0),(730,56,39,0,0),(738,40,32,0,0),(747,33,29,0,0)]
    def bod(a,z,d=0):
        p=Vector(surface(blouse,a,z,d))
        p.y+=exp(-((z-670)/29)**2)*max(0,cos(a))**2*(5.2*exp(-(p.x/14)**2)-3)
        return p
    grid([[bod(tau*i/52,z) for i in range(52)] for z,*_ in blouse],loden)
    for s in (-1,1):
        for a in (.63,pi-.53):
            def seam(z,h=0):
                return bod(s*(a+(.52 if a<1 else -.52)*((z-578)/160)**1.68),z,h)
            cord([seam(z,.66) for z in range(578,739,4)],1.41,lining)
            cord([seam(z,1.6) for z in range(578,739,4)],.68,ochre,5)
    cord([bod(pi,z,.71) for z in range(580,749,4)],.89,ochre,5)
    section('High collar and angled closure')
    throat=[(727,39,34,0,0),(737,35,33,0,0),(746,34,33,0,1),(755,36,34,0,1),
            (766,39,38,0,1),(771,40,40,0,2)]
    def collar(a,z,h=0):
        p=Vector(surface(throat,a,z,h))
        p.z+=min(1,(z-727)/36)*6.8*max(0,-cos(a))
        return p
    def seamgap(z):return max(0,(z-733)/38)*.36
    grid([[collar(seamgap(z)+(tau-2*seamgap(z))*j/54,z) for j in range(55)] for z,*_ in throat],juniper,False)
    for h,z,c in [(2.4,771,gold),(.93,766,ochre)]:
        cord([collar(seamgap(z)+(tau-2*seamgap(z))*j/54,z,.15) for j in range(55)],h,c)
    for s in (-1,1):
        cord([collar(s*seamgap(z),z,.7) for z in range(730,772,2)],2.14,gold)
    cord([collar(pi,z,.73) for z in range(731,772,2)],.82,ochre)
    lap=[(572,-.28),(593,-.44),(613,-.46),(645,-.39),(670,-.22),(687,-.05),(707,.21),(717,.28),(733,0)]
    def flap(z,d=0):return bod(params(lap,z)[0],z,d)
    cord([flap(z,1.15) for z in range(572,734,3)],2.97,ochre)
    cord([flap(z,3.78) for z in range(572,734,3)],.96,light)
    section('Four gold froggings')
    for j,z in enumerate([606,644,681,710]):
        a0=params(lap,z)[0]
        def frog(x,w,d=0):return bod(a0+x/58,z+w+x*(.22-.104*j),3+d)
        for s in (-1,1):
            path=[(4,0),(11,3.4),(17,3.4),(23,0),(17,-3),(11,-3),(4,0)]
            sweep([frog(s*x,s*y,1.4) for x,y in path],[1.23,1.35,1.4,1.7,1.4,1.35,1.23],gold,6,2)
            ball3(frog(s*21,0,1.87),1.48,light,7,4)
        ball3(frog(0,0,1),7.26,brass,12,8)
        ball3(frog(0,0,3.3),6.2,gold,13,9)
        ball3(frog(0,0,7.5),3.12,light,12,7)
        ball3(frog(0,0,9.7),1.86,brass,8,5)
    section('Leather saddle belt')
    def belt(a,z,h=0):
        q=51+(587-z)*.315
        return Vector(((q+h)*sin(a),-(q-3+h)*cos(a),z-4*cos(a)))
    grid([[belt(j*tau/56,z) for j in range(56)] for z in [563,565,574,583,585]],hide)
    for z,col,r in [(563,oil,2.1),(567,thread,.78),(581,thread,.78),(585,oil,2.1)]:
        cord([belt(j*tau/56,z,.69) for j in range(56)],r,col,5,True)
    for s in (-1,1):
        for a in [.52,.83,1.17]:
            ball3(belt(a*s,575,.97),1.83,oil,8,4)
    section('Stamped rosette buckle')
    ball3((0,-57,570),(22,7,15),brass,20,10)
    cord([(19.6*sin(j*tau/32),-61.5,570+13.8*cos(j*tau/32)) for j in range(32)],1.99,gold,6,True)
    ball3((0,-62,570),(17,4.3,12),ochre,20,11)
    for i in range(8):
        a=tau*i/8
        leaf((0,-66,570),(15*cos(a),-64,570+10*sin(a)),2.35,light,(0,-1.56,0))
    ball3((0,-67,570),3.55,gold,11,7)


    # Two independent saddle skirts divide above the tail socket. Each spacing
    # value is measured across the front or rear in the illustrated elevation.
    cut=[(210,133,109,0,9),(250,132,107,0,8),(305,123,101,0,7),
         (350,113,97,0,6),(421,100,92,0,5),(470,93,85,0,4),
         (503,85,78,0,3),(535,72,65,0,1),(555,59,57,0,1),(575,53,49,0,0)]
    def opening(z,back):
        if back:
            return max(2.4, .31*(537-z)+9.3*exp(-((z-475)/36)**2))
        return max(2.4,(554-z)*.265)
    def hem(a):return 270+48.7*cos(a)+17*sin(a)**5
    def panel(a,z,d=0):
        k=max(0,(556-z)/344)
        return Vector(surface(cut,a,z,d+k*(1.12*sin(7*a+.007*z)+.8*cos(4*a+.02*z))))
    def edge(z,back):
        half=params(cut,z)[0]
        return asin(min(.96,opening(z,back)/half))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' poppy coat skirt')
        def cutpoint(u,v,d=0):
            z=570-v*(260+70*u)
            for _ in range(4):
                a=(1-u)*edge(z,False)+u*(pi-edge(z,True))
                z=570-v*(570-hem(a))
            return panel(s*a,z,d)
        grid([[cutpoint(i/42,j/46) for i in range(43)] for j in range(47)],loden,False)
        grid([[cutpoint(i/30,j/32,-2.86) for i in range(31)] for j in range(33)],lining,False)
        for u in (0,1):
            grid([[cutpoint(u,j/40,d) for d in (-2.86,0)] for j in range(41)],ochre,False)
            cord([cutpoint(u,j/56,.3) for j in range(57)],2.14,gold)
            cord([cutpoint(abs(u-.025),j/54,.65) for j in range(55)],1.2,ochre)
        cord([cutpoint(i/60,1,.35) for i in range(61)],2.4,gold)
        cord([cutpoint(i/60,.986,.33) for i in range(61)],1.15,ochre)
        for a in (.67,pi-.62):
            cord([panel(s*a,z,.85) for z in range(450,564,4)],1.18,lining)
            cord([panel(s*(a+.013),z,1.35) for z in range(450,564,4)],.71,ochre,5)
        for j in [0,1]:
            sweep([panel(s*a,z+j*1.41,1.41) for a,z in [(.69,543),(.86,537),(1.2,521),(1.42,513)]],
                  [.79,1.1,1.32,.77],ochre if j else lining)
        for rear in (False,True):
            section(side+(' rear poppies' if rear else ' front poppies'))
            # Work in arc length over the panel so each petal follows the cloth.
            def silk(x,z,d=0):
                w=params(cut,z)[0]
                offset=.72 if rear else .63
                a=offset+x/w+(.00084 if rear else .00041)*(475-z)
                return panel(s*(pi-a if rear else a),z,d+2.25)
            def stitch(path,r,c):
                sweep([silk(x,z,1.17) for x,z in path],r,c,5,3)
            def stitch_leaf(x,z,dx,dz,w,c):
                p,q=silk(x,z,1.36),silk(x+dx,z+dz,1.4)
                n=Vector((s*.65,.75 if rear else -.75,0))
                leaf(p,q,w,c,n*2.85,n,.37)
            def poppy(x,z,r):
                # Eight overlapping petals and a ring of pollen around the dark heart.
                for k in range(8):
                    a=tau*(k+.43)/8
                    color=(scarlet,vermilion,pomegranate,vermilion)[k%4]
                    def bloom(u,v,d=0):
                        off=.56*u*(1-.18*v)
                        t=r*(.16+.86*v-.17*(u*v)**2)*(1-.13*(k%2))
                        return silk(x+t*cos(a+off),z+t*sin(a+off),2.1+d+(k%2)*2.34+2.55*sin(v*pi)-1.44*u*u)
                    grid([[bloom(i/3-1,j/6) for i in range(7)] for j in range(7)],color,False)
                    cord([bloom(i/4-1,1,.52) for i in range(9)],.81,petal if k%3 else scarlet,5)
                    cord([bloom(0,v,.51) for v in (.04,.21,.45,.69,.89)],[.93,1.11,.8,.54,.11],scarlet if k%2 else pomegranate,4)
                ball3(silk(x,z,5),r*.31,oil,12,7)
                for k in range(11):
                    a=tau*k/11
                    ball3(silk(x+r*.275*cos(a),z+r*.275*sin(a),10.85),1.25,light if k%3 else ochre,6,4)
            mid=408 if rear else 447
            low=hem(pi-.72 if rear else .72)+12
            stitch([((12 if rear else 36),low),(20,low+25),(13,mid-66),(-5,mid-26),(0,mid),(4,mid+23),(1,mid+39),(-8,mid+58)],
                   [1.5,1.89,1.97,1.56,1.45,1.21,1.18,.74],gold)
            for x,z,a,h in [(19,low+26,1,24),(12,mid-64,-1,22),(8,mid-57,-1,5),(-1,mid-38,1,20),(1,mid+27,1,22),(3,mid+37,-1,17),(-5,mid+53,-1,8)]:
                stitch_leaf(x,z,16*a,h,3.8,ochre)
                stitch_leaf(x,z,6*a,h+3,2.44,light)
            stitch([(19,low+26),(29,low+47),(41,low+58)],[1.68,1.1,.42],light)
            stitch([(4,mid+30),(20,mid+46),(23,mid+61)],[1.33,1.24,.51],gold)
            for x,z,dx in [(-8,mid+58,-9),(23,mid+57,4),(30,low+45,10)]:
                stitch_leaf(x,z,dx,15,7,scarlet)
                stitch_leaf(x,z,dx-3,13,3.43,vermilion)
                stitch([(x,z),(x+dx*.92,z+6),(x+dx,z+14)],[.78,1.04,.47],gold)
            stitch([(14,mid-66),(-5,mid-78),(-12,mid-89)], [1.73,1.52,.42],gold)
            for x,z,dx,dz in [(-6,mid-78,-8,13),(-9,mid-82,-11,6),(-10,mid-86,-7,-4),
                    (16,mid-54,9,9),(16,mid-56,11,-4),(22,mid-62,11,3),(18,mid-65,6,9),
                    (30,low+46,17,5),(23,low+38,12,-2),(24,low+45,-2,13),
                    (-4,mid-35,-14,-9),(-4,mid-31,-13,-2),(3,mid+28,12,-2)]:
                stitch_leaf(x,z,dx,dz,2.4,light if dx<0 else ochre)
            poppy(0,mid,24 if rear else 27)

    section('Tail fan and black bars')
    # A single vane can carry the full pale/dark/pale band around its circumference.
    def banded(p,q,w,layer):
        p,q=Vector(p),Vector(q)
        d=(q-p).normalized()
        u=d.cross(Vector((0,1,0))).normalized()
        v=u.cross(d)
        rows=[]
        for t,r in [(0,.17),(.18,.7),(.4,1),(.62,.95),(.71,.91),(.79,.86),(.893,.78),(.942,.61),(.99,.16),(1,.021)]:
            centre=p.lerp(q,t)+Vector((0,10.6*sin(pi*t),2.3*sin(t*pi)))
            rows.append([centre+w*r*(u*x+v*y) for x,y in [(-1,-.04),(-.58,.22),(0,.44),(.54,.24),(1,-.05),(0,-.33)]])
        def shade(i,j):
            if 4<=i<=5:return quill if layer%2 else ink
            return cream if layer%2 else 'efd9bf'
        grid(rows,shade)
        cord([row[2] for row in rows],[.47,.73,.77,.71,.64,.59,.56,.52,.33,.13],ash,4)
    for i in range(-4,5):
        a=i/4
        banded((i*1.12,56,499-7*abs(a)),(a*52,193-27*abs(a),168+74*abs(a)),14.7,i)
    section('Tail coverts')
    for layer in (0,1,2):
        for i in range(-4,5):
            a=i/4
            z1=[259,353,412][layer]
            y1=[185,155,128][layer]-[18,12,8][layer]*abs(a)
            col=[cream if i%2 else pale, cream if i%3 else cane,shale if i%2 else ash][layer]
            feather((i*.65,58+layer*1.8,503-9*abs(a)),(a*[47,30,11][layer],y1,z1+(45 if layer<2 else 21)*a*a),
                    [13.8,11,7.2][layer],col,(a*.72,12,0),(a*.26,1,0),sand,.46)


    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder')
        socket=[(624,13,16,92,3),(641,25,24,88,2),(666,29,30,82,1),(690,27,34,76,0),
                (711,23,29,72,0),(723,15,20,68,0),(728,6,9,65,0)]
        rows3([(z,w,d,x*s,y) for z,w,d,x,y in socket],cane,28)
        def vane(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),ridge=None,t=.44):
            def mirror(v):return (s*v[0],v[1],v[2])
            feather(mirror(p),mirror(q),w,c,mirror(bend),mirror(normal),ridge,t)
        for d in (-1,1):
            for i in range(6):
                a=i/5
                vane((65+8*a,15*d,722-6*a),(72+35*a,(34-12*a)*d,651+17*a),
                     9,cream if i%2 else 'efd0a0',(3,d*7,0),(.35,d,0),sand,.61)
        section(side+' bound armhole')
        def aperture(t):
            return Vector((s*(60+6*cos(t)),40*sin(t),681+48*cos(t)))
        cord([aperture(tau*j/44) for j in range(44)],4.85,lining,8,True)
        cord([aperture(tau*j/44)+Vector((s*3.1,0,0)) for j in range(44)],2.55,gold,6,True)
        section(side+' folded wing')
        wing=[(459,12,16,144,34),(484,21,24,139,27),(536,31,34,125,17),
            (584,34,40,107,9),(630,30,39,93,4),(664,25,37,85,1),(691,16,24,87,1),
            (703,5,12,89,1)]
        rows3([(z,w,d,x*s,y) for z,w,d,x,y in wing],ash,32)
        section(side+' dark primaries')
        # The longest three tips fold in toward the hip. Others cup the arm.
        for j in range(10):
            a=j/9
            y=-27+91*a
            x=120+47*sin(pi*a*.91)
            low=395-111*sin(.89*pi*a)
            vane((116+15*a,-6+30*a,546-23*a),(x,y+11,low),16,
                 ink if j%2 else quill,(16,4,0),(1,a*.35-.2,0),shale,.63)
        for d in (-1,1):
            for i in range(6):
                a=i/5
                z=401-106*sin(a*pi*.95)+22*a
                x=114+69*a
                vane((104+31*a,16+d*21,552-41*a),(x,24+39*d+27*a,z),
                     14.42,quill if i%3 else ink,(11,d*6,1),(.4,d,0),shale,.54)
        section(side+' long grey secondaries')
        for d in (-1,1):
            for i in range(8):
                a=i/7
                vane((98+31*a,12+d*20,597-24*a),(110+84*a,31+d*(47-19*a),480-65*a-40*sin(a*pi*.93)+9*cos(15*a)),
                    15.9,[mist,ash,fog,ash,dove][i%5],(9,d*17,2),(.41,d,0),ash,.64)
            for i in range(7):
                a=i/6
                vane((84+29*a,3+d*19,646-28*a),(89+86*a,12+d*(51-16*a),561-70*a-31*sin(pi*a)+5*cos(16*a)),
                    16.8,[mist,fog,ash,mist][i%4],(10,d*19,2),(.32,d,0),fog,.55)
        section(side+' layered coverts')
        for d in (-1,1):
            for j in range(7):
                a=j/6
                vane((78+17*a,1+d*21,670-21*a),(85+63*a,9+d*(44-5*a),612-30*a-18*sin(pi*a)),
                     14.4,[fog,mist,ash,mist][j%4],(7,d*14,0),(.26,d,0),fog,.54)
            for j in range(6):
                a=j/5
                vane((83+13*a,d*13,699-14*a),(76+48*a,1+d*(35-10*a),645-11*a+8*sin(a*7)),
                     11.7,mist if j%2 else fog,(8,d*11,0),(.3,d,0),ash,.56)
        for j in range(6):
            a=j/5
            vane((95+29*a,-9,689-96*a),(119+55*a,23+9*a,619-108*a),17.3,
                 mist if j%2 else ash,(6,0,3),(1,-.12,0),fog,.54)

    section('White gorget and crown')
    neck=[(715,17,20,0,-13),(729,26,28,0,-7),(751,28,30,0,-5),(773,26,28,0,1),
          (789,22,25,0,4),(798,23,26,0,3),(810,31,31,0,0),(820,35,38,0,-4),
          (836,39,42,0,-9),(850,38,43,0,-10),(862,32,36,0,-9),
          (871,22,28,0,-6),(876,11,15,0,-5),(877,3,7,0,-5)]
    rows3(neck,cream,40)
    for i in range(19):
        a=tau*i/19
        norm=Vector((sin(a),-cos(a),0))
        for z,end in [(799,746),(824,780)]:
            p=Vector(surface(neck,a,z,-4))
            q=Vector(surface(neck,a+.05,end+3.1*sin(a*3),1.35))
            leaf(p,q,6.6,cream if i%3==0 else pale,norm*5,norm,.57)
    for s in (-1,1):
        for j in range(11):
            a=.61+j*.229
            norm=Vector((s*sin(a),-cos(a),0))
            feather(Vector(surface(neck,s*a,835,-3)),(s*(16+19*sin(a)),1+17*j/3,803-13*j/6),
                8.44,ash if j>6 else (cream if j%2 else pale),
                norm*7,norm,sand if j>6 else cane,.47)
        for j in range(4):
            a=j/3
            feather((s*(21-11*a),8,859-17*a),(s*(36-7*a),98-16*a,786+44*a),
                     10,shale if j%2 else mist,(s*8,6,19),(s*.9,.2,.1),ash,.47)
        for j in range(4):
            feather((s*(2+3*j),-44+j*2,838+j*2),(s*(12+j*5),-31+8*j,870+2*j),5+j*.72,
                    pale if j%2 else cream,(s*1,-3,3),(s*.25,-1,0),cane,.56)
    section('Hooked bill and ochre cere')
    rows=[(-32,21,827,13),(-42,19.5,827,12),(-52,15,826,10),
        (-64,11,825,9),(-77,8.2,820,8.5),(-85,6.47,812,7.44),
        (-88,4.87,804,5.9),(-88,2.1,797,3.8),(-86,.32,792,1.3)]
    def billpoint(row,t):
        y,w,z,h=row
        return Vector((w*sin(t),y,z+h*(1.12 if cos(t)>0 else .63)*cos(t)))
    grid([[billpoint(row,j*tau/24) for j in range(24)] for row in rows],
         lambda i,j:flame if i<2 else bill if i<5 and min(j,23-j)<6 else ink)
    for s in (-1,1):
        cord([billpoint(row,s*pi/2) for row in rows],[1.67,1.55,1.33,1.21,.87,.79,.51,.36,.13],ebony,5)
        cord([billpoint(row,s*.78) for row in rows],[1.01,1.29,1.1,.94,.78,.62,.44,.28,.12],mist,5)
        ball3((s*11.3,-53,832),(3.8,7.2,4.4),iris,12,8,(.38,.08,s*.22))
        ball3((s*14.35,-54,833),(1.6,4.5,2.29),ink,12,7,(.4,.08,s*.26))
    cord([billpoint(row,0) for row in rows],[1.61,1.53,1.21,1,.95,.8,.69,.53,.18],shale,5)
    section('Orange eyes and lashes')
    for s in (-1,1):
        def eye(x,d,z):return Vector((s*(21+.78*x+.621*d),-42+.621*x-.78*d,842+z+.28*x))
        for x,d,z,r,c in [(0,-.8,0,(21,7.3,17),rust),(0,.96,0,(19,7.3,14),orange),
                (0,3.22,0,(14,6.52,12),flame),(-.58,4.96,1,(11.97,5.8,10.6),ebony),
                (-.81,6.84,1,(9.1,5.26,9.3),iris),(-1.35,9.12,1.7,(5.62,4.67,7.18),pupil)]:
            ball3(eye(x,d,z),r,c,21,13,(0,-s*.27,s*.67))
        ball3(eye(-1.72*s-1.42,13.43,4),1.88,pale,11,7)
        ball3(eye(1.46,13.15,1),.84,cream,8,6)
        sweep([eye(-11.36,5,-2.35),eye(-4,9.2,7.39),eye(4,9.1,9.61),
               eye(11,7.1,8.51),eye(17,4.9,10.2),eye(23,.6,13)],[.81,2.1,2.28,1.81,1.29,.17],ebony)
        sweep([eye(-13.1,2.2,-4),eye(-8,6.24,-9.6),eye(1,7.1,-10),eye(11,6.3,-6.2),eye(17,4.1,-3)],
            [.72,1.31,1.86,1.58,.22],rust)
        for j in range(4):
            sweep([eye(8+j*2.7,7.6-j*.81,8),eye(14+j*3,8.9-j,9.3+.39*j),
                   eye(19+j*3.26,10.81-j,13+j*1.08)],[1.38,.96,.08],ebony,5)
            feather(eye(-13,1,6+j*2.6),eye(16+j*4,-8,14+5*j),4.6,pale if j%2 else cream,(s*.5,-4.4,1),(s*.53,-.85,.1),cane)
            feather(eye(-8,1,-10-j*2.31),eye(22+j*1.5,-9,-10-j*6),5.12,pale if j%2 else cream,(s*.63,-4.3,1),(s*.53,-.85,.1),cane)
    section('Loose black crest feathers')
    # Individually swept quills build an uneven arc above and behind the skull.
    for s in (-1,1):
        paths=[(19,80,900,8,8,8),(33,127,878,4,10,21),(62,120,853,9,7,23),
               (79,112,813,15,5,26),(94,134,798,13,6,37),(70,117,775,19,9,34),
               (61,104,749,15,14,32),(48,84,736,13,13,28),(45,64,760,15,10,17)]
        for i,(x,y,z,dx,dy,dz) in enumerate(paths):
            a=i/8
            start=(s*(11+24*a),-6+17*a,863-34*a)
            end=(s*x*(1+.11*s*sin(i*1.8)),y+7*s*cos(i),z+9*s*sin(i*.88))
            bend=(s*dx,dy,dz)
            feather(start,end,5.47+.52*sin(3*i),ink if i%3 else quill,bend,(s*.64,-.57,.49),shale,.39)
            sweep([Vector(start).lerp(Vector(end),u)+Vector(bend)*sin(pi*u) for u in [0,.28,.6,.87,1]],
                [1.32,1.28,.88,.53,.07],ebony,5,2)

