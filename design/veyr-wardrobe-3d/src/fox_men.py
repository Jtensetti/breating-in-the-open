"""Salt Hoof, adult men. Dimensions are local drawing units until metres().

The two side openings in the shirt connect directly to the sleeve rings. A
shared inseam joins both legs. Trims and rigid fittings stay independently
editable. The brush has a single skin with alternating long and short points.
"""
from math import sin, cos, pi, tau
import form
from form import section, mesh, tube, ball, loft, mat, box
from mathutils import Vector

SIDES = ((-1, 'Right'), (1, 'Left'))
INK, PAW, RUST, CREAM, FOX, TAWNY = '251c1c', '462c23', '983c18', 'fff0d4', 'c45a21', 'e58437'
BARK, OAK, HIDE, LINEN, HONEY = '3b2923', '744327', 'a47141', 'e1c096', 'da9637'


def metres(height):
    for verts, *_ in form._parts.values():
        verts[:] = [tuple(x*height/910 for x in v) for v in verts]


def stripe(path, r, color, sides=5, loop=False):
    tube(path, r, color, sides, closed=loop)


def pip(p, r, color):
    ball(p, r, color, 7, 4)


def grid(rows, color, *, closed=True, cap=True, smooth=True):
    n = len(rows[0])
    faces, colors = [], []
    def face(f, i, j):
        faces.append(f)
        colors.append(color(i,j) if callable(color) else color)
    for i in range(len(rows)-1):
        for j in range(n if closed else n-1):
            a, b = i*n+j, i*n+(j+1)%n
            face((a,b,b+n,a+n),i,j)
    if closed and cap:
        face(tuple(range(n-1,-1,-1)),0,0)
        face(tuple(range(n*(len(rows)-1),n*len(rows))),len(rows)-2,0)
    mesh([p for row in rows for p in row],faces,colors,smooth)


def patch(rows, color):
    grid(rows,color,closed=False,cap=False)


def profile(rows, z):
    for a,b in zip(rows,rows[1:]):
        if z <= b[0]:
            f = max(0,(z-a[0])/(b[0]-a[0]))
            return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]


def ellipse(rows, a, z, extra=0):
    rx,ry,x,y = profile(rows,z)
    return (x+(rx+extra)*sin(a),y-(ry+extra)*cos(a),z)


def ring(rows, z, r, c, n=18):
    stripe([ellipse(rows,j*tau/n,z,1) for j in range(n)],r,c,5,True)


class Panels:
    """Dressed anatomy. Branches share perimeter vertices with the trunk."""
    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def loop(self, points):
        ids = []
        for p in points:
            ids.append(len(self.v))
            self.v.append(p)
        return ids

    def face(self, ids, c):
        self.f.append(tuple(ids))
        self.c.append(c)

    def join(self, start, end, c, omit=()):
        for i in range(len(start)):
            if i not in omit:
                j=(i+1)%len(start)
                self.face((start[i],start[j],end[j],end[i]),c(i) if callable(c) else c)

    def emit(self):
        # Drop the unused interior of the two removed sleeve patches.
        used = sorted(set(k for f in self.f for k in f))
        index = {k:i for i,k in enumerate(used)}
        mesh([self.v[k] for k in used], [tuple(index[k] for k in f) for f in self.f], self.c)


def tunic(c, edge, girth, reach, bare=False, shirt=None):
    """16 sides per arm with extra rows immediately around the elbow and wrist."""
    section('Shoulders and continuous sleeves')
    rows=[(522,68,57,0,1),(546,74,62,0,0),(558,76,62,0,-1),
          (569,72,60,0,0),(595,74,60,0,0),(622,77,64,0,-3),
          (641,80,68,0,-5),(661,83,70,0,-6),(685,87,68,0,-5),
          (705,87,61,0,-3),(724,82,50,0,0),(739,52,40,0,0),
          (746,34,32,0,-1)]
    rows=[(z,x+girth,y+girth*.6,a,b) for z,x,y,a,b in rows]
    body=Panels()
    loops=[]
    for i,(z,*_) in enumerate(rows):
        line=body.loop(ellipse(rows,tau*j/24,z) for j in range(24))
        if i:
            def dye(j):
                return shirt if shirt and j in [0,23] else c
            body.join(loops[-1],line,dye,(4,5,6,7,16,17,18,19) if 7<=i<=10 else ())
        else:
            body.face(reversed(line),c)
        loops.append(line)
    body.face(loops[-1],c)
    for s,side in SIDES:
        opening=[(4,8),(4,9),(4,10),(5,10),(6,10),(7,10),(8,10),(8,9),
                 (8,8),(8,7),(8,6),(7,6),(6,6),(5,6),(4,6),(4,7)]
        prev=[loops[i][s*j] for j,i in opening]
        # Height, lateral centre, front offset, projected half-widths and tilt.
        arm=[(673,97+girth,0,18,36,43,c),(658,105+girth,0,24,35,34,c),
             (638,110+girth,0,28,32,25,c),(616,115+girth,2,27,30,13,c),
             (606,118+girth,3,31,34,9,c),(596,121+girth,4,29,30,7,c),
             (586,123+girth,3,33,34,6,c),(577,126+girth,2,29,31,6,c)]
        def off(t):
            return reach-(reach-126-girth)*(t-461)/116
        if bare:
            arm += [(573,off(573),1,33,35,6,c),(567,off(567),0,34,36,6,edge),
                    (550,off(550),-3,32,34,6,c),(546,off(546),-4,30,32,6,edge),
                    (544,off(544),-4,21,23,4,c),(527,off(527),-6,21,23,4,FOX),
                    (500,off(500),-12,16,18,3,RUST),(483,off(483),-15,14,16,3,'733619'),
                    (469,off(469),-18,13,15,2,PAW),(460,reach,-19,13,15,2,PAW)]
        else:
            arm += [(556,off(556),0,31,32,6,c),(541,off(541),-4,27,28,5,c),
                    (532,off(532),-7,29,30,5,c),(511,off(511),-12,25,26,5,c),
                    (508,off(508),-13,30,31,5,edge),(504,off(504),-14,31,31,5,edge),
                    (480,off(480),-17,29,30,5,c),(477,off(477),-17,29,30,5,edge),
                    (475,off(475),-17,22,22,4,c),(466,off(466),-18,20,20,4,c),
                    (461,reach,-19,19,19,3,edge)]
        for k,(z,x,y,w,d,h,col) in enumerate(arm):
            def point(a):
                q=1+.026*sin(5*a+z*.13+s)
                return (s*(x+w*sin(a)*q),y-d*cos(a)*q,z+h*sin(a)+1.2*sin(3*a+z*.14))
            line=body.loop(point(tau*j/16) for j in range(16))
            body.join(prev,line,col)
            prev=line
        body.face(line,PAW)
        section(side+' working paw')
        loft([(406,8,15,s*(reach+1),-26),(416,15,20,s*(reach+2),-25),
              (432,16,21,s*(reach+2),-23),(449,14,17,s*reach,-22),
              (460,13,15,s*reach,-19),(469,12,14,s*reach,-18)],PAW,12)
        for k in range(4):
            y=-40+9.5*k
            tip=[375,367,369,377][k]
            stripe([(s*(reach+5),y,422),(s*(reach+6),y,403),
                    (s*(reach+1),y-1,tip+10),(s*(reach-8),y-3,tip+3)],
                   [5.4,5.1,4.6,3.8],PAW,6)
            stripe([(s*(reach-7),y-3,tip+4),(s*(reach-12),y-4,tip+2),
                    (s*(reach-14),y-4,tip+5)],[3.6,2.1,.3],INK)
        stripe([(s*(reach-4),-30,440),(s*(reach-13),-40,426),
                (s*(reach-15),-47,412),(s*(reach-14),-49,397)],[9,7,6,4.3],PAW,8)
        stripe([(s*(reach-14),-49,398),(s*(reach-12),-49,392)],[4,.3],INK)
    section('Shoulders and continuous sleeves')
    body.emit()
    return rows


def breeches(c, boot, stance, fullness, top, boot_edge):
    section('Joined seat and folded trousers')
    pants=Panels()
    waist=[(420,98,72,0,2),(449,95,74,0,3),(478,88,71,0,4),
           (501,80,65,0,3),(524,73,60,0,2),(537,67,54,0,2)]
    prev=None
    for z,*_ in waist:
        line=pants.loop(ellipse(waist,tau*j/24,z) for j in range(24))
        if prev is None:
            hem=line
        else:
            pants.join(prev,line,c)
        prev=line
    pants.face(line,c)
    crotch=pants.loop([(0,41,401),(0,0,396),(0,-38,403)])
    for s,side in SIDES:
        # The back-to-front bridge in the fork belongs to both legs.
        prev=[hem[s*j] for j in range(13)]+crotch
        offset=fullness
        rows=[(top-12,25,27,stance,0),(top+4,30,33,stance,0),
              (top+15,41,43,stance,0),(top+31,46,49,stance,2),
              (top+46,41,45,stance+1,3)]
        for z,w,d,x,y in [(161,51,54,65,2),(189,53,55,64,1),(208,48,54,63,0),
                          (235,46,51,61,-3),(249,49,51,60,-4),(264,48,54,59,-5),
                          (281,50,54,58,-6),(299,51,55,57,-6),(318,52,57,56,-4),
                          (353,50,59,54,-1),(380,49,61,52,0),(399,47,63,50,2)]:
            if z>top+52:
                rows.append((z,w+offset,d+offset,x+(stance-67)*max(0,(370-z)/250),y))
        for z,w,d,x,y in reversed(rows):
            def point(j):
                a=tau*(j-2)/16
                q=1+.05*sin(5*a+.057*z+s)+.035*cos(7*a-.106*z)
                return (s*max(2.2,x+w*sin(a)*q),y-d*cos(a)*q,z+min(5,(400-z)*.12)*sin(2*a+.13*z+s))
            line=pants.loop(point(j) for j in range(16))
            pants.join(prev,line,c)
            prev=line
        pants.face(line,c)
        section(side+' heeled boot')
        def foot(x,y,z):
            return (s*(stance+x-y*.16),y+x*.16,z)
        shoe=[(0,27,66,-39),(5,31,68,-39),(10,32,69,-39),(13,31,68,-39),
              (23,31,65,-37),(33,29,55,-27),(44,25,38,-12),(56,24,30,-5),
              (67,25,27,0),(78,24,27,0)]
        shaft=[(90,27,29,-1),(99,23,26,-1),(110,27,29,-1),
               (123,25,27,0),(145,27,29,0),(194,34,37,2),(228,36,38,1),
               (241,32,37,0),(255,36,38,0)]
        shoe += [i for i in shaft if i[0]<top-20]
        if top>95:
            shoe += [(top-19,32,35,0),(top-15,35,37,0),(top+5,35,37,0),(top+8,33,35,0)]
        grid([[foot(rx*sin(tau*j/16),y-ry*cos(tau*j/16),z) for j in range(16)]
              for z,rx,ry,y in shoe],
             lambda i,j: INK if i<2 else boot_edge if i==2 or i==len(shoe)-2 else boot)
        # The ankle has an independent heel counter. Keep the two sole contacts flat.
        stripe([foot(26*sin(tau*j/16),-39-65*cos(tau*j/16),11) for j in range(16)],1.9,boot_edge,4,True)
        stripe([foot(0,28,19),foot(0,26,56),foot(0,26,72)],2.1,boot_edge)
    section('Joined seat and folded trousers')
    pants.emit()


def portrait(cheek, ear, snout, chin, notch=False, whiskers=False):
    section('Guard hair and throat')
    skull=[(767,18,22,0,-18),(776,31,34,0,-15),(788,42,45,0,-8),
           (800,cheek,50,0,-5),(811,cheek,51,0,-4),(822,46,49,0,-5),
           (840,45,46,0,0),(854,36,39,0,4),(864,23,27,0,5),(868,8,11,0,3)]
    def face(a,z):
        x,y,h=ellipse(skull,a,z)
        return x, y, h
    grid([[face(tau*j/24,z) for j in range(24)] for z,*_ in skull],
         lambda i,j: CREAM if i<3 and min(j,23-j)<6 else RUST if i<4 else FOX)
    throat=[(706,29,25,0,2),(743,35,36,0,-1),(763,36,37,0,-5),
            (784,39,42,0,-7),(799,32,31,0,-7)]
    grid([[ellipse(throat,tau*j/16,z) for j in range(16)] for z,*_ in throat],
         lambda i,j: LINEN if min(j,15-j)<3 else RUST)
    for j in range(-3,4):
        stripe([(j*7,-31,783),(j*8,-41,764),(j*7,-42,chin+5*abs(j))],
               [7,7,.35], CREAM if j%2 else LINEN,5)
    for k in range(3):
        for j in range(9):
            a=1.2+j*.485+.12*(k%2)
            z=857-k*23
            p=Vector(face(a,z))
            q=Vector(face(a, max(z-26,779)))
            n=Vector((sin(a),-cos(a),0))
            stripe([p-n*5,q+n*2,q+n*(10+3*sin(j*4))+Vector((0,3,-15-4*cos(j)))],
                   [8,10,.5],[RUST,FOX,'a94817'][j%3],4)
    for j in range(-3,4):
        stripe([(j*8,-29,845),(j*8,-12,861),(j*10,-6,870+4*cos(j))],
               [5,8,.35],TAWNY if j%2 else FOX)
    section('White jaw and tapered muzzle')
    nose=[(-33,31,26,805),(-53,24,22,803),(-69,18,16,799),
          (-snout+8,15,12,796),(-snout,10,9,795),(-snout-4,5,6,794)]
    grid([[(r*sin(tau*j/16),y,z+h*cos(tau*j/16)) for j in range(16)] for y,r,h,z in nose],
         lambda i,j: TAWNY if min(j,15-j)<4-i*.5 else CREAM)
    ball((0,-snout+24,784),(16,28,8),CREAM,12,6)
    for s,side in SIDES:
        ball((s*9,-snout+21,791),(10,22,9),CREAM,10,6,(0,0,s*.24))
        for k in range(5):
            z=814-6*k
            stripe([(s*19,-45,z-1),(s*(cheek-9),-32,z-1),(s*(cheek+15-k),-18,z-9-k)],
                   [7,11,.4],[RUST,TAWNY,CREAM,CREAM,LINEN][k],6)
        stripe([(0,-snout-3,794),(0,-snout-3,787),(s*10,-snout+3,784),
                (s*17,-69,785),(s*22,-56,790),(s*26,-51,793)],
               [1,1.3,1.1,1.1,1,.2],BARK)
        for k in range(3):
            p=(s*(15+k*1.6),-snout+10+k*4,791+2*(k%2))
            pip(p,1.03,OAK)
            if whiskers:
                stripe([p,(s*(45+k*5),-79+k*6,793+4*k),(s*(77+k*4),-72+k*7,779+8*k)],
                       [.63,.46,.12],HIDE,4)
        section(side+' amber gaze')
        def eye(x,d,z):
            return (s*(20+.91*x+.43*d),-50+.43*x-.91*d,821+z+x*.16)
        rot=(0,-s*.2,s*.47)
        for d,r,col in [(-1,(15,6,10),RUST),(1,(12,6,8),INK),
                        (4,(8.6,4.7,6.1),HONEY),(7,(3.4,2.1,5.6),INK)]:
            ball(eye(0,d,0),r,col,9,5,rot)
        pip(eye(-1.5*s,9,2),1.6,CREAM)
        stripe([eye(-11,3,1),eye(-4,7,5.5),eye(4,7,5.8),eye(14,2,4)],
               [.7,1.7,2,.4],INK,5)
        stripe([eye(-13,.4,10),eye(-6,4,13),eye(4,4,14),eye(12,1,11)],
               [1,2.5,2,.5],TAWNY,5)
        section(side+' cupped ear')
        ear_rows=[(834,16,13,34,1),(846,24,14,34,2),(858,23,12,36,2),
                  (871,19,10,39,4),(878,16,9,43,5),(887,12,8,45,6),
                  (901,7,5,ear-2,7),(910,1,1,ear,7)]
        def inside(j,i):
            z,w,d,x,y=ear_rows[i]
            a=tau*j/16
            u=sin(a)
            if notch and s==1 and i==4 and u>.55:
                u*=.47
            return (s*(x+w*u), y-d*cos(a)+6*u,z)
        grid([[inside(j,i) for j in range(16)] for i in range(len(ear_rows))],
             lambda i,j: (PAW if i>=3 else FOX) if min(j,15-j)>2 or i<1 else 'a9603a')
        for k in (-1,0,1):
            stripe([(s*(35+9*k),-10+3*k,847),(s*(40+7*k),-11+3*k,863),
                    (s*(48+5*k),-6+3*k,893-11*abs(k))],
                   [4,5,.3],CREAM if k else LINEN)
        section('White jaw and tapered muzzle')
    loft([(790,3,3,0,-snout-4),(795,8,6,0,-snout-4),(801,9,6,0,-snout-3),
          (804,5,4,0,-snout-2)],INK,12)
    for s,_ in SIDES:
        pip((s*4,-snout-9,798),(2,1.5,1.6),'120e11')


def brush(tip, back, width, sway):
    """Single closed skin. Stagger the ivory transition between neighbouring hairs."""
    section('White tipped brush')
    rows=[(tip,1,1,sway,back-25),(tip+23,16,14,sway,back-16),
          (tip+61,34,33,sway,back-7),(tip+104,47,45,sway*.9,back),
          (tip+134,width-2,width-5,sway*.8,back),(tip+159,width,width-3,sway*.7,back-1),
          (tip+193,width+1,width,sway*.6,back-4),(tip+220,width-1,width-1,sway*.4,back-9),
          (tip+248,width-3,width-2,sway*.3,back-14),(390,44,43,sway*.2,back-26),
          (427,37,38,0,145),(456,31,32,0,127),(478,25,29,0,107),
          (491,21,24,0,90),(500,18,20,0,70),(508,13,16,0,48)]
    def plume(i,j):
        z,w,d,x,y=rows[i]
        a=tau*j/24
        amount=1 if 1<i<11 else .2 if i in (1,11) else 0
        q=1+amount*(.045*sin(a*7+i*.41)+.034*sin(a*10-i*.35))
        return (x+w*sin(a)*q,y-d*cos(a)*q,z+amount*(9*(-1)**j+3*sin(a*4)))
    grid([[plume(i,j) for j in range(24)] for i in range(len(rows))],
         lambda i,j: (CREAM if j%5 else 'f3d9b2') if i<4 else
                     (RUST if i>=10 or j%5==1 else FOX))
    for k in (3,6,8):
        for j in range(5):
            a=tau*j/5+k*.4
            z=rows[k][0]
            stripe([ellipse(rows,a,z,-6),ellipse(rows,a,z-23,1),
                    ellipse(rows,a+.06,z-51,9)],
                   [7,8,.3],CREAM if k==3 else TAWNY if j%4==0 else FOX,5)


def skirt(side, top, length, radius, depth, gap, front, wave=0, pad=0):
    """Cut one half skirt, with a triangular vent and depth-adjustable overlap."""
    def sample(u,t,bias=0):
        open_front=front*t**1.25
        open_back=gap*min(1,t*length/102)**.66
        a=open_front+u*(pi-open_front-open_back)
        fold=(2*sin(17*a+side*t)+1.5*sin(9*a))*t
        x=81+(radius-81)*t**.68+bias+fold+pad
        y=71+(depth-71)*t**.64+bias+fold+pad
        return (side*x*sin(a),3-y*cos(a),top-length*t+wave*t*t*cos(a)+4*t*sin(6*a))
    return sample


def panel(fn, c, trim, n=20, m=10):
    rows=[[fn(i/n,j/m) for i in range(n+1)] for j in range(m+1)]
    patch(rows,c)
    for path in [rows[-1],[r[0] for r in rows],[r[-1] for r in rows]]:
        stripe(path,2.6,trim,5)


def belt(z, rx, ry, c, trim, w=25):
    rows=[(z-w/2,rx-2,ry-2,0,0),(z-w/2+3,rx,ry,0,0),
          (z+w/2-3,rx,ry,0,0),(z+w/2,rx-2,ry-2,0,0)]
    grid([[ellipse(rows,j*tau/24,h) for j in range(24)] for h,*_ in rows],
         lambda i,j: c if i==1 else trim)


def buckle(p,w,h,metal):
    x,y,z=p
    stripe([(x+w*a,y,z+h*b) for a,b in [(-1,-.7),(-1,.7),(-.7,1),(.7,1),(1,.7),
            (1,-.7),(.7,-1),(-.7,-1)]],2.65,metal,6,True)
    stripe([(x-w,y,z),(x+3,y-1,z)],1.9,metal)


def sash(side,z,col,shade,trim,length):
    section('Bias wrapped sash')
    belt(z,83,73,col,shade,44)
    for s in (-1,1):
        a=[tau*j/24 for j in range(25)]
        patch([[(85*sin(v),-75*cos(v),z+s*21*sin(v)+d) for v in a]
               for d in (-8,0,8)],lambda i,j: col if i else shade)
    section('Knotted silk ends')
    ball((side*45,-71,z-2),(21,15,16),col,10,6,(0,.6,0))
    for k,reach in enumerate((length,length*.62)):
        def pt(u,t):
            return (side*(44+u*19+(-16+24*k)*t+7*sin(6*t)), -74-47*t**.62-9*k-5*cos(6*u+t*4),
                    z-6-reach*t+8*u)
        cloth=[[pt(j/3-1,i/9) for j in range(7)] for i in range(10)]
        patch(cloth,lambda i,j: trim if i==8 else shade if j in (0,5) else col)
        for p in cloth[-1]:
            stripe([p,(p[0]+2,p[1]-1,p[2]-16)],[1.5,.4],trim,4)


def sprig(at, c, size=1, branches=5):
    """Raised stem and pointed leaves on a garment parameterised in two axes."""
    stripe([at(0,i/10) for i in range(11)],1.3*size,c,4)
    for i in range(branches):
        t=.03+i*.73/branches
        s=-1 if i%2 else 1
        stripe([at(0,t),at(s*.35,t+.09),at(s*.73,t+.14),at(s,t+.19)],
               [1,1.2,3*size,.2],c,5)
