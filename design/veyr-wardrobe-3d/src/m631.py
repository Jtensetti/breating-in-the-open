"""631 · The Pear Picker. Pattern follows the atlas at the height of the talons."""
from form import *

U = 1.72 / 848
def pt(p):
    return tuple(i*U for i in p)
def ball3(p,r,c,n=14,m=8,rot=None):
    ball(pt(p), pt(r) if isinstance(r,(tuple,list)) else r*U,c,n,m,rot)
def radii(r):
    return [v*U for v in r] if isinstance(r,(tuple,list)) else r*U
def cord(p,r,c,n=5,loop=False):
    tube([pt(v) for v in p],radii(r),c,n,closed=loop)
def sweep(p,r,c,n=5,k=3):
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

def barred(p,q,w,bend,normal,base,patch,quill,amount=.56):
    """The pale bars on each flight feather jog where they meet its shaft."""
    p,q,bend=Vector(p),Vector(q),Vector(bend)
    t=(q-p).normalized()
    x=t.cross(Vector(normal)).normalized()
    if x.length<.05:x=t.cross(Vector((1,0,0))).normalized()
    y=x.cross(t)
    rows=[]
    for j in range(25):
        f=j/24
        r=.045+.99*sin(pi*(.01+.985*f))**.61
        row=[]
        for a,b in [(-1,-.16),(-.58,.65),(0,1.1),(.58,.65),(1,-.16),(0,-.96)]:
            k=f+sin(f*pi)*.018*(1-abs(a))
            u=p.lerp(q,k)+bend*sin(k*pi)
            row.append(u+r*w*(x*a+y*b*amount))
        rows.append(row)
    grid(rows,lambda i,j:patch if i%5 in (0,1) and 3<=i<22 else base)
    cord([rows[i][2] for i in range(0,25,2)],[1.13-.071*i for i in range(13)],quill,4)

def build():
    wood=mat('Olive quills','9a9123',0,.67)
    leaflight=mat('Yellow wing edges','bfaf2d',0,.63)
    bottle=mat('Green shoulders','70691d',0,.72)
    pale=mat('Pale streak','ded45b',0,.56)
    soot=mat('Umber barring','45312c',0,.65)
    sepia=mat('Umber flight feathers','574131',0,.69)
    sand=mat('Wheat bars','ebc992',0,.71)
    quill=mat('Ochre shaft','b8945e',0,.58)
    scarlet=mat('Vermilion crest','e52823',.015,.46)
    crimson=mat('Red neck stripe','ac2020',0,.56)
    red=mat('Crest shadow','881b1c',0,.66)
    honey=mat('Warm flax','d3a762',0,.69)
    pearl=mat('Cream down','fff0c1',0,.74)
    ivory=mat('Pale neck','f9e1b4',0,.77)
    cream=mat('White lawn','ffe1b5',0,.81)
    milk=mat('Shirt seams','fff2d6',0,.71)
    wine=mat('Kharoven red','932c23',0,.73)
    poppy=mat('Scarlet lapels','b43824',0,.68)
    darkwine=mat('Lining','5b1d21',0,.83)
    saffron=mat('Pear linen','e1a132',0,.77)
    butter=mat('Apron binding','fbc35b',0,.75)
    ochre=mat('Gathered canvas','97733e',0,.85)
    malt=mat('Cuff piping','664825',0,.72)
    olive=mat('Moss felt','434523',0,.82)
    pine=mat('Moss lining','253422',0,.72)
    brass=mat('Socket brass','965d2e',.43,.39)
    gilt=mat('Old gold','eaa944',.44,.36)
    gold=mat('Harvest stitch','ffd176',.14,.42)
    blue=mat('Blue silk','60829a',.12,.45)
    jet=mat('Charcoal eye mask','2a1c20',0,.54)
    black=mat('Polished pupil','100d11',.05,.17)
    talon=mat('Claw','362422',.03,.35)
    bark='895e40'
    dark='573529'
    ash='ce9f72'
    silver='bfa383'
    rng=random.Random(631)
    section('Gathered breeches')
    rows3([(284,44,37,0,4),(318,97,72,0,7),(391,104,75,0,6),(451,84,66,0,4),(499,64,53,0,0)],ochre)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        section(side+' foot and talons')
        # The two forward and two opposing toes grip a branch.
        dx=s*54
        shank=[(14,14,19,dx,7),(23,19,22,dx,6),(32,16,19,dx,7),
               (43,13,16,dx,7),(55,12,13,dx,8),(72,10,12,54*s,10),
               (88,11,13,55*s,12),(104,14,16,55*s,12),(127,16,17,56*s,12)]
        rows3(shank,bark,18)
        for z in range(34,109,8):
            x,y,c,d=params(shank,z)
            binding((c,d,z),x-1,y-1,2.1,dark,16)
            ball3((c,d-y+1,z+2.35),(x*.73,2.9,3.8),ash,10,5)
        for j,(xx,yy) in enumerate([(0,-78),(42,-60),(-32,35),(42,28)]):
            v=Vector((xx*s,yy,0))
            w=v.normalized()
            lateral=w.cross(Vector((0,0,1)))
            def toe(t,z):
                return Vector((dx,6,z))+v*t+lateral*(sin(t*pi)*(-4 if j==2 else 4))
            base=[toe(t,z) for t,z in [(0,28),(.2,22),(.44,14),(.68,10),(.82,10),(1,12)]]
            sweep(base,[14,13,10.8,9,10,8.5],bark,10)
            count=12 if j in (0,1) else 8
            for i in range(1,count):
                t=i/count
                centre=toe(t,10+17*(1-t)**2.4+1.4*t)
                r=12-3.1*t
                pts=[centre+r*(lateral*cos(pi*k/7)+Vector((0,0,sin(pi*k/7)))) for k in range(8)]
                cord(pts,1.46,dark,4)
                cord([v+w*2.15 for v in pts[1:-1]],1.54,ash,4)
            p=base[-1]
            sweep([p-w*3,p+w*4+Vector((0,0,1)),p+w*13+Vector((0,0,-1)),
                  p+w*19+Vector((0,0,-6)),p+w*22+Vector((0,0,-11.5))],[6.5,7.3,5.3,3.1,.42],talon,10)
            sweep([p+Vector((0,0,7)),p+w*9+Vector((0,0,6)),p+w*17+Vector((0,0,1))],[1,1.08,.22],silver,5)

        section(side+' full trouser leg')
        leg=[(101,20,23,55,8),(116,22,25,55,8),(123,33,33,56,7),(130,45,47,58,5),
             (144,54,60,61,3),(159,57,64,61,-4),(176,54,63,61,-7),(197,63,69,62,-6),(216,63,68,62,-8),
             (230,60,66,62,-8),(256,57,63,59,-9),(293,57,64,55,-5),(344,59,68,51,2),
             (396,58,70,50,5),(436,50,54,46,6),(479,36,43,38,5),(501,21,30,31,4)]
        leg=[(z,w,d,x*s,y) for z,w,d,x,y in leg]
        def trouser(a,z):
            r=3.56*sin(9*a+.033*z)+1.55*cos(13*a-.005*z)
            if z<220:r+=4*cos(6*a+z*.054)
            p=Vector(surface(leg,a,z,r))
            if 121<z<230:p.z+=8*cos(3*a+z*.048)+2.12*sin(7*a-z*.06)
            return p
        grid([[trouser(j*tau/44,z) for j in range(44)] for z,*_ in leg],ochre)
        cord([trouser(s*pi/2,z) for z,*_ in leg[1:-1]],1.3,malt,5)
        rows3([(101,23,24,55*s,8),(106,24,26,55*s,8),(117,26,27,55*s,8),(121,27,29,55*s,8)],ochre,36,12,.065)
        for z in (102,119):binding((55*s,8,z),22 if z==102 else 27,25 if z==102 else 29,1.7,malt)
    
    section('Gathered pear pocket')
    # One continuous panel. At the two pins the lower edge turns upwards.
    # Loose at centre front, it forms a pouch. The back rises above the tail.
    def apron(a,v,h=0):
        c=cos(a);s=sin(a);front=max(0,c);rear=max(0,-c)
        side=exp(-abs((abs(a)-.76)/.26)**1.39)
        hem=278-39*front+139*side+169*rear**1.67
        z=506+v*(hem-506)
        z+=12*sin(pi*v)*side*cos(v*pi*3)+4*v*v*sin(a*5.5)**2
        w=76+68*sin(pi*.54*v)**.83
        d=63+34*sin(pi*.54*v)**.8
        gathered=sin(v*pi*.94)**.91
        billow=(13*front**2+13*rear**2)*gathered
        drape=(4.1*sin(10*pi*v+1.6*abs(a))+2.7*sin(17*pi*v))*side*pow(v,.44)
        radius=h+3.45*sin(19*a+.01*z)+1.52*cos(11*a)+drape+4.42*rear*v*sin(14*a)
        return Vector(((w+radius)*s,4-(d+radius+billow)*c,z))
    def striped(i,j):
        return ('65534a',butter,saffron,saffron,saffron,saffron,saffron,butter)[j%8]
    grid([[apron(-pi+tau*j/216,i/26) for j in range(216)] for i in range(27)],striped,True,False)
    for v,r,c in ((1,2.3,butter),(.949,1.3,'b36624')):
        cord([apron(-pi+tau*j/144,v,1.2) for j in range(144)],r,c,5,True)
    # A second curved fold turns out from the face of the apron.
    def pocket(u,v):
        a=u*.76
        k=(1-u*u)
        p=apron(a,.75+.25*v,.7)
        p.y-=k*(13*sin(v*pi)+5*(1-v))
        p.z+=8*(1-v)*k+3.45*cos(2*pi*u)*sin(v*pi)
        return p
    grid([[pocket(j/36-1,i/11) for j in range(73)] for i in range(12)],
         lambda i,j: striped(i,j+4),False)
    cord([pocket(j/36-1,0) for j in range(73)],2.3,butter,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' apron button')
        x,y,z=apron(.76*s,.938,6)
        ball3((x,y,z),(9,6,9),dark,18,9,(0,0,.76*s))
        ball3((x+3*s,y-2,z),(7,5,7),gilt,18,9,(0,0,.76*s))
        ball3((x+6*s,y-4,z),3.7,brass)
        for j in range(4):
            path=[apron(s*(.765+.11*k+.037*j),.94-.019*k-.068*j,2.16) for k in range(8)]
            sweep(path,[.85,1.56,2,2.15,2.1,1.68,1.18,.43],butter,5,2)


    section('Lawn chemise and standing collar')
    body=[(490,64,53,0,2),(524,56,48,0,1),(546,55,48,0,0),(570,60,54,0,-6),
          (602,69,67,0,-9),(620,72,72,0,-10),(635,74,68,0,-7),(649,78,59,0,-3),
          (670,83,47,0,0),(685,65,41,0,1),(695,41,36,0,0),(706,34,32,0,-2)]
    def chemise(a,z,h=0):
        k=1.5*sin(25*a+.02*z)+.92*sin(17*a-.018*z)
        return surface(body,a,z,k+h)
    grid([[chemise(tau*j/76,z) for j in range(76)] for z,*_ in body],cream)
    for s,side in [(-1,'Right'),(1,'Left')]:
        for j in range(4):
            path=[chemise(s*(.055+.132*j+(.23+.03*j)*i/16),619+i*5,1.66) for i in range(17)]
            cord(path,1.4,milk if j else honey)
        sweep([(s*x,y,z) for x,y,z in [(0,-83,614),(7,-77,647),(24,-57,664),(30,-34,683),(33,-27,696)]],
              [2.4,3.8,5,4,2.1],cream,8)
        section(side+' puffed shirt sleeve')
        sleeve=[(584,24,34,93*s,0),(595,29,39,93*s,0),(607,29,41,92*s,1),
             (623,28,44,90*s,0),(644,23,41,87*s,1),(662,21,34,86*s,2),
             (675,15,28,81*s,2),(681,8,17,78*s,2)]
        def fold(a,z):
            p=Vector(surface(sleeve,a,z,2.3*sin(13*a+.013*z)+.8*sin(9*a)))
            p.z-=13*sin(a)*s*min(1,(684-z)/63)
            return p
        grid([[fold(tau*j/52,z) for j in range(52)] for z,*_ in sleeve],cream)
        cord([fold(tau*j/52,590) for j in range(52)],2.3,milk,5,True)
        for k in range(13):
            a=(k*tau+.7)/13
            cord([fold(a-.03*j,591+9*j) for j in range(10)],1.2,milk,4)
    section('Laced moss bodice')
    bodice=[(502,66,59,0,-2),(530,61,55,0,-3),(548,60,54,0,-3),(570,65,61,0,-5),
             (590,72,72,0,-9),(609,77,79,0,-10),(621,77,79,0,-10),(632,76,76,0,-9)]
    def fitted(a,z,h=0):
        p=Vector(surface(bodice,a,z,h))
        p.z-=max(0,(z-591)/41)*11*max(0,cos(a))**4
        return p
    grid([[fitted(tau*j/48,z) for j in range(48)] for z,*_ in bodice],olive)
    for z,r,c in [(632,2.55,pine),(628,1.15,honey)]:
        cord([fitted(tau*j/56,z,.9) for j in range(56)],r,c,5,True)
    cord([fitted(0,z,.87) for z in range(520,633,4)],1.84,pine)
    for s in (-1,1):
        cord([fitted(s*.213,z,1.42) for z in range(519,632,4)],1.24,pine)
        for i in range(5):
            z=535+i*19
            ball3(fitted(s*.213,z,2.1),4.4,gilt,10,5)
            ball3(fitted(s*.213,z,4.2),2.65,dark,8,5)
            if i<4:
                cord([fitted(.213*s*(1-2*u/8),z+19*u/8,5+s*.93) for u in range(9)],1.56,ochre)
    section('Embroidered waistcoat')
    jacket=[(530,82,70,0,-4),(543,80,68,0,-4),(563,75,72,0,-6),
            (591,82,84,0,-9),(618,88,89,0,-11),(642,89,76,0,-7),(664,93,61,0,-1),
            (683,90,54,0,1),(691,68,48,0,3),(699,48,42,0,3)]
    def vest(u,z,h=0):
        opening=.405+.19*max(0,(z-625)/74)
        a=opening+u*(tau-2*opening)
        p=Vector(surface(jacket,a,z,1.3*sin(9*a+.019*z)+h))
        p.z+=8*cos(a)*max(0,(550-z)/20)
        return p
    grid([[vest(j/72,z) for j in range(73)] for z,*_ in jacket],wine,False)
    for z,r,c in [(531,3.7,darkwine),(536,1.66,gold),(541,1.25,brass),(696,1.94,darkwine)]:
        cord([vest(i/80,z,.89) for i in range(81)],r,c)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' raised lapel')
        def lapel(t,z,h=0):return vest((0 if s==1 else 1)+s*(t*.138),z,h+1.55)
        grid([[lapel(j/13,z) for j in range(14)] for z,*_ in jacket],poppy,False)
        for t,r,c in [(0,3.7,darkwine),(.046,1.55,gold),(.93,1.48,gilt),(1,3,darkwine)]:
            cord([lapel(t,532+i*5,1.37) for i in range(34)],r,c)
        # Gold tendrils, blue leaves and star-shaped pear flowers.
        def vine(x,z,h=0):return Vector(lapel(.40+x/55,z,h+2.35))
        sweep([vine(x,z,1.23) for x,z in [(0,543),(-3,571),(0,600),(-4,625),(1,657),(0,676)]],1.47,gold)
        for k in range(7):
            z=546+k*18
            for j in (-1,1):
                leaf(vine(-1,z),vine(j*12,z+14+3*j),3.3,blue if (j+k)%3 else gold,
                     (s*1,-3,1),(s*.68,-.72,0))
        for x,z,r in [(3,569,8),(-1,604,11),(4,655,9)]:
            rosette(vine(x,z,3.48),r,7,[gold,ivory,honey],saffron,(s*.64,-.77,0))
        # Piping around the cap sleeve. The wing exits below the edge.
        def arch(t):
            return Vector((s*(92+13*cos(t)**2),-54*cos(t)+2,606+76*sin(t)))
        sweep([arch(pi*j/22) for j in range(23)],5.66,darkwine,8,2)
        cord([arch(pi*j/25)+Vector((s*4,0,2)) for j in range(26)],1.88,gold)
        grid([[arch(pi*j/24)+Vector((-s*30*u,0,1.8-5*u)) for j in range(25)] for u in [0,.5,1]],wine,False)
    section('Pear blossom on the back')
    def back(x,z,h=0):return Vector(vest(.5-x/438,z,h+2))
    sweep([back(x,z) for x,z in [(0,544),(-3,562),(1,598),(-1,635),(0,674)]],1.7,gold,6,3)
    for s in (-1,1):
        for i in range(4):
            z=545+i*26
            sweep([back(s*x,z+dz) for x,dz in [(0,0),(12,12),(30,17),(39,25)]],1.23,gold)
            leaf(back(s*12,z+12),back(s*14,z+28),3.6,gilt,(0,3,1),(0,1,0))
            leaf(back(s*20,z+15),back(s*35,z+10),3.65,blue,(0,3,1),(0,1,0))
            leaf(back(s*28,z+18),back(s*42,z+31),3.2,blue if i%2 else honey,(0,2,2),(0,1,0))
        for x,z,r in [(36,600,10),(53,665,10)]:
            rosette(back(s*x,z,3),r,7,[honey,gold,blue],ivory,(s*.51,.86,0))
    rosette(back(0,667,2.8),15.6,9,[gold,honey,ivory],saffron,(0,1,0))
    section('Open standing collar')
    collar=[(689,47,42,0,2),(697,44,40,0,2),(711,44,41,0,3),(719,48,45,0,3)]
    def band(u,z,h=0):
        a=.49+(tau-.98)*u
        return Vector(surface(collar,a,z,h))
    grid([[band(j/48,z) for j in range(49)] for z,*_ in collar],wine,False)
    for z in (691,717):
        cord([band(i/48,z,1.63) for i in range(49)],2.1,gold)
    for i in range(13):
        u=(i+.5)/13
        p=band(u,704,1.3)
        normal=Vector((p.x,p.y,0)).normalized()
        leaf(p,band(u+.036,713,1.54),2.8,gold,normal*2,normal)
        leaf(p,band(u-.037,697,1.54),2.7,blue,normal*2,normal)
        ball3(p,2.15,saffron,7,5)
    section('Diamond woven sash')
    def waist(a,t,h=0):
        r=2.3*cos(6*a+t*3)+2.35*sin(t*3*pi+.32*cos(a))+h
        return Vector(((80-13*t+r)*sin(a),-(70-7*t+r)*cos(a),492+42*t+5*sin(2*a+t*3)))
    grid([[waist(j*tau/76,t/14) for j in range(76)] for t in range(15)],wine,True,False)
    for t,r,c in [(.05,3,darkwine),(.19,1.83,brass),(.73,1.94,blue),(.96,2.73,darkwine)]:
        cord([waist(j*tau/80,t,1.66) for j in range(80)],r,c,5,True)
    for j in range(17):
        a=tau*j/17
        for x in (0,1):
            path=[waist(a+u*tau/17,.46+v*(.32-.12*x),1.77) for u,v in [(0,0),(.5,1),(1,0),(.5,-1)]]
            cord(path,1.62,blue if x else honey,5,True)
        ball3(waist(a+pi/17,.45,2),2.28,gold,7,5)
    section('Fringed hip ties')
    ball3((51,-65,504),(20,14,18),poppy,18,11,(0,.47,0))
    for j in range(-2,3):
        sweep([(40+j*4,-68,490),(47+j*4,-81,498),(52+j*4,-79,509),(62+j*4,-58,517)],2.44,honey if j%2 else blue)
    for j in (0,1):
        def tie(u,v,h=0):
            return Vector((47+v*(12+j*23)+(u-.5)*(28+9*v),-70-53*sin(v*pi*.60)+9*u+5*j+2.3*sin(u*13)-h,501-v*(131+j*58)+(u-.5)*8))
        grid([[tie(k/16,v/21) for k in range(17)] for v in range(22)],poppy,False)
        for u in (0,1):cord([tie(u,i/21,1) for i in range(22)],2,honey)
        for k in range(6):
            cord([tie(u,(k+t)/6,1.85) for u,t in [(0,.5),(.5,1),(1,.5),(.5,0)]],1.57,blue if k%2 else honey,5,True)
            ball3(tie(.5,(k+.5)/6,2),2.23,gold,8,5)
        for i in range(12):
            p=tie(i/11,1)
            sweep([p,p+Vector((1,2,-14)),p+Vector((rng.uniform(-1,3),4,rng.uniform(-36,-24)))],[1.38,1.43,.88],wine,5,2)


    section('Barred tail fan')
    for j in range(-4,5):
        d=j/4
        p=(j*6,66,424)
        q=(54*d,185-27*abs(d),141+97*abs(d)**1.55)
        if j:barred(p,q,17.1,(-d*7,24,7),(d*.42,1,0),soot if j%2 else sepia,sand,quill,.54)
        else:feather(p,q,16.3,bottle,(0,28,5),(0,1,0),quill,.6)
    section('Olive tail coverts')
    for i in range(-4,5):
        d=i/4
        feather((d*26,69,434),(d*53,154-14*abs(d),333+38*abs(d)**1.6),13.3,leaflight if i%2 else wood,
                (d*7,19,3),(d*.28,1,0),pale,.52)
    for s,side in [(-1,'Right'),(1,'Left')]:
        def flip(v):return (s*v[0],v[1],v[2])
        section(side+' folded wing')
        limb=[(385,14,24,149,47),(437,26,34,144,36),(499,34,38,127,19),
              (546,35,38,109,9),(591,29,34,96,3),(622,22,25,91,2),(650,14,17,88,1)]
        rows3([(z,w,d,x*s,y) for z,w,d,x,y in limb],bottle,28)
        section(side+' barred primaries')
        for j in range(10):
            t=j/9
            p=(124+29*t,1+26*t,489+33*t)
            q=(153+21*cos(t*pi)+14*sin(t*pi),118-87*t,243+170*t**1.55+9*cos(t*5*pi))
            barred(flip(p),flip(q),20.6,flip((37-t,4,0)),flip((.95,.32-.85*t,0)),
                   soot if j%2 else sepia,sand,quill,.55)
        for d in (-1,1):
            # Two-sided, shingled secondary feathers wrap the wing fold.
            section(side+' barred secondaries')
            for j in range(5):
                t=j/4
                p=(115+29*t,4+d*(26-13*t),526-17*t)
                q=(158+36*t,71+d*(29-13*t)-9*t,359-128*t+22*sin(4*pi*t))
                barred(flip(p),flip(q),17.1,flip((16,d*10,3)),flip((.51*t,d,0)),soot if j%2 else sepia,sand,quill,.47)
            section(side+' yellow wing coverts')
            for i,(high,n) in enumerate([(590,7),(605,7),(611,6)]):
                for j in range(n):
                    t=j/(n-1)
                    x0=90+26*t-i*3
                    y0=4+d*(31-14*t)
                    z0=high-34*t
                    x1=115+78*t-i*14
                    y1=27+d*(43-18*t)-i*9
                    z1=449+58*i-121*t-9*sin(pi*t*3)
                    feather(flip((x0,y0,z0)),flip((x1,y1,z1)),16.5-i*.93,
                        [wood,leaflight,wood,bottle][(i+j)%4],flip((8,d*(13+i*2),0)),flip((.26*t,d,0)),pale if j%2 else bottle,.52)
            section(side+' ivory shoulder fringe')
            for j in range(6):
                t=j/5
                feather(flip((82+12*t,d*(24-t*11),643-10*t)),flip((86+40*t,d*(43-18*t),604-32*t)),11.3,
                     ivory if j%2 else cream,flip((2,d*11,0)),flip((.41*t,d,0)),milk,.56)
        section(side+' outer coverts')
        for j in range(8):
            t=j/7
            feather(flip((113+11*t,15-27*t,585-14*t)),flip((174+18*t,64-74*t,336+83*t)),18.23,
                    wood if j%2 else leaflight,flip((7,0,0)),flip((1,.37-.78*t,0)),pale,.54)
    section('Pale throat and green nape')
    neck=[(649,24,23,0,-12),(666,30,31,0,-10),(684,30,32,0,-8),(701,29,29,0,-6),
          (726,30,33,0,-4),(744,36,37,0,-6),(757,43,47,0,-11),(773,47,54,0,-12),
          (793,48,57,0,-11),(806,43,52,0,-8),(819,37,43,0,-7),(829,26,29,0,-5),(834,12,17,0,-5)]
    def plumage(i,j):
        k=min(j,43-j)
        if i>=9:return crimson if k<5 or k>15 else bottle
        if k<9 or (i<7 and k<12):return ivory
        return wood if k<17 else bottle
    grid([[surface(neck,tau*j/44,z) for j in range(44)] for z,*_ in neck],plumage)
    for i in range(17):
        a=tau*i/17
        norm=Vector((sin(a),-cos(a),0))
        for z,end in [(711,667),(741,696),(766,724)]:
            p=Vector(surface(neck,a,z,-4))
            q=Vector(surface(neck,a+.04,end+4*sin(3*a),2))
            c=(pearl if i%2 else ivory) if cos(a)>-.19 else (wood if i%2 else bottle)
            leaf(p,q,8.35,c,norm*5,norm,.52)
    section('Cream cheek fans')
    for s in (-1,1):
        for j in range(11):
            a=.68+j*.197
            normal=Vector((s*sin(a),-cos(a),0))
            feather(Vector(surface(neck,s*a,789,-3)),(s*(16+22*sin(a)),-32+j*8,731+1.66*j),
                    10.77,(ivory if j%2 else pearl) if j<7 else (wood if j%2 else bottle),normal*7,normal,
                    honey if j<7 else pale,.47)
        for i in range(5):
            angle=1.53+.31*i
            normal=Vector((s*sin(angle),-cos(angle),0))
            feather(Vector(surface(neck,s*angle,810,-4)),(s*(46-3.6*i),21+8*i,771-2*i),11.27,
                    leaflight if i%2 else wood,normal*6,normal,pale,.55)
    section('Straight chisel bill')
    bill=[(-55,18,776,15),(-67,15.5,777,14.4),(-80,13.2,777,13),
          (-95,11,778,11),(-109,9.1,778,9),(-129,7.1,777,7.4),
          (-145,5.4,775,6.1),(-158,3.8,773,4.52),(-170,1.3,770,2.1),(-173,.45,769,.52)]
    def billrow(row,a):
        y,w,z,h=row
        return Vector((w*sin(a),y,z+h*(1.09 if cos(a)>0 else .58)*cos(a)))
    grid([[billrow(row,j*tau/24) for j in range(24)] for row in bill],
        lambda i,j: ('75645a' if min(j,23-j)<4 else '57463d') if min(j,23-j)<6 else ('ca9e62' if i<6 else '796259'))
    for s in (-1,1):
        cord([billrow(row,s*pi/2) for row in bill],[1.68,1.43,1.12,1.09,.87,.7,.61,.45,.28,.13],jet,6)
        cord([billrow(row,s*.76) for row in bill],[.82,.94,.71,.64,.59,.56,.47,.29,.12,.08],silver,5)
        ball3((s*10.4,-77,785),(1.6,7.6,1.76),jet,13,7,(.04,.21,s*.18))
    cord([billrow(row,0) for row in bill],[2.2,1.91,1.83,1.51,1.31,1,.85,.54,.27,.11],silver,6)
    section('Golden eyes and cheek stripe')
    for s in (-1,1):
        def eye(x,d,z):
            return Vector((s*(27+.66*x+.75*d),-56+.75*x-.66*d,793+z+.097*x))
        for x,d,z,r,c in [(0,-.8,0,(24,9,16),jet),(0,2.46,0,(15,8.9,13.4),soot),
             (0,5.1,0,(12.5,8.6,11.36),black),(0,9.47,0,(10.13,7.2,9.53),gilt),
             (-.64,12.85,0,(6.44,5.52,7.64),black)]:
            ball3(eye(x,d,z),r,c,21,12,(0,-s*.104,s*.85))
        ball3(eye(-2.6*s-1.11,17.51,3.12),1.96,milk,9,6)
        ball3(eye(2.2*s,17.93,-1.47),.94,ivory,8,5)
        sweep([eye(-11,6,0),eye(-4,10.4,9),eye(4,10.4,10),eye(12,5,4)],[.85,1.9,2.31,.53],dark,7)
        sweep([eye(-16,2,9),eye(-6,4,14),eye(4,4,16),eye(18,-2,11)],[.76,3.34,3,.34],pearl,7)
        sweep([eye(-11,5,-2),eye(-4,8,-11),eye(4,7,-11),eye(17,2,-7)],[.7,1.72,2.26,.32],jet,6)
        for j in range(5):
            feather(eye(-5,1.3,-12-3*j),eye(24,-7,-5-j*6),5.87,ivory if j%2 else pearl,
                 (s*1,-3,1),(s*.65,-.76,0),honey,.38)
        sweep([(s*x,y,z) for x,y,z in [(12,-70,778),(22,-66,775),(32,-59,771),(43,-43,759),(44,-33,754)]],[2,5.7,6.3,5.35,.9],crimson)
    section('Scarlet crest')
    for i in range(-5,6):
        a=i/5
        feather((16*a,-64,793+6*abs(a)),(40*a+3,28+11*abs(a),845-29*abs(a)**1.5),
                8.82,scarlet if i%3 else crimson,(a*7,-18,18),(a*.36,-.77,.68),'ff8450',.7)
    for i in range(-6,7):
        a=i/6
        feather((29*a,-32,828-11*abs(a)),(48*a,78-34*abs(a),819-37*abs(a)),
                 9.67,crimson if i%3 else scarlet,(a*8,1,13),(a*.73,.44,.67),'f76631',.63)
    for i in range(-5,6):
        a=i/5
        feather((28*a,9,826),(41*a,67-15*abs(a),751+26*abs(a)),
                10.35,red if i%2 else crimson,(a*6,17,0),(a*.5,1,0),'f86d46',.55)

