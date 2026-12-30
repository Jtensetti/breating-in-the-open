"""321 · Above the Herd. Wingfolk scout of Tavara.
Four separately modelled, cambered wings seat in individual reinforced openings.
Pattern dimensions follow the plate. The folded carriage clears the coat skirts."""
from form import *
from court import hand, grid as face_grid

U = 1.82 / 916
def pt(p):
    return tuple(i*U for i in p)
def ball3(p,r,c,n=14,m=8,rot=None):
    ball(pt(p), pt(r) if isinstance(r,(tuple,list)) else r*U,c,n,m,rot)
def radii(r):
    return [v*U for v in r] if isinstance(r,(tuple,list)) else r*U
def cord(p,r,c,n=7,loop=False):
    tube([pt(v) for v in p],radii(r),c,n,closed=loop)
def sweep(p,r,c,n=7,k=2):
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

def portrait(z):
    skin='bb6d49'
    bronze='8a4028'
    brows='29181b'
    lip='8c372b'
    hair='21191b'
    strand='362422'
    sheen='5d3a2a'
    # Anatomical profiles are defined relative to the chin.
    def p(x,y,h):return (x,y,z+h)
    section('Portrait')
    loft([(z-.115,.051,.056,0,.003),(z-.03,.049,.051,0,.006),(z+.026,.055,.062,0,.011),(z+.086,.077,.081,0,.019)],skin)
    profile=[(0,.026,-.087,-.034),(.007,.041,-.1,.005),(.023,.063,-.106,.039),(.047,.076,-.102,.067),(.072,.086,-.101,.093),(.095,.088,-.102,.111),(.115,.091,-.095,.12),(.132,.093,-.095,.123),(.148,.095,-.103,.122),(.164,.096,-.101,.117),(.19,.094,-.093,.108),(.211,.082,-.078,.092),(.231,.057,-.054,.068),(.244,.019,-.017,.041),(.245,.002,.003,.022)]
    vs=[];fs=[];n=56
    for j,(h,rx,yf,yb) in enumerate(profile):
        for i in range(n):
            t=tau*i/n
            x=rx*sin(t);co=cos(t)
            y=(yf+yb)/2-(yb-yf)/2*copysign(abs(co)**(0.65 if co>0 else 1.),co)
            if co>0:
                y-=.006*exp(-((h-.095)/.022)**2-((abs(x)-.049)/.025)**2)
                y+=.005*exp(-((h-.068)/.024)**2-((abs(x)-.051)/.023)**2)
            vs.append(p(x,y,h))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                fs.append((a,b,b+n,a+n))
    fs.append(tuple(reversed(range(n))))
    mesh(vs,fs,skin)
    # Bridge, tip and nostrils
    tip=-.135
    loft([(z+h,w,d,0,y) for h,w,d,y in [(.071,.006,.007,-.103),(.077,.015,.013,-.106),(.085,.019,.016,tip+.016),(.091,.018,.017,tip+.017),(.105,.012,.014,-.106),(.132,.011,.01,-.098),(.153,.016,.009,-.092)]],skin,24)
    for s in [-1,1]:
        ball(p(.012*s,-.113,.081),(.01,.012,.0085),skin,n=12,m=7)
        ball(p(.012*s,-.122,.079),(.0048,.0022,.0027),'522a25',10,6)
        # Eye shaped to follow the plane of the cheek
        def eye(u,v):
            x=.014+.052*u
            y=-.099+.018*u-.0075*sin(pi*u)*sin(pi*v)
            h=.114+.006*u+(.0119)*sin(pi*u)**.8*(2*v-1)
            return p(s*x,y,h)
        face_grid(eye,18,6,'f9d8b7')
        centre=Vector(eye(.45,.5))
        for r,dep,color in [(.011,-.0002,'311f19'),(.0084,-.0017,'626033'),(.0057,-.0031,'231519')]:
            ball(centre+Vector((0,dep,.0002)),(r,.0033,r),color,16,8,rot=(0,0,.27*s))
        ball(centre+Vector((-.0032,-.006,.003)),.00225,'fff8df',n=10,m=6)
        for side in [0,1]:
            tube([eye(i/20,side) for i in range(21)],[.001+(.0027 if side else .0012)*sin(i*pi/20) for i in range(21)],'321d20' if side else bronze,7)
        curve([p(s*x,y,h) for x,y,h in [(.013,-.103,.143),(.029,-.103,.147),(.051,-.094,.151),(.076,-.073,.143)]],[.003,.0061,.0044,.001],brows)
        # Pollen freckles across the high cheekbones.
        for i in range(8):
            x=.034+.008*(i%4)+.003*(i//4)
            y=-.103+.004*(i%4)+.0023*(i//4)
            ball(p(s*x,y,.09+.008*(i//4)+.003*sin(5*i)),.0016+.00053*(i%3),'f6bc83',8,5)
        ball(p(s*.09,.003,.084),(.018,.017,.031),skin,16,9,(-.2,.06*s,0))
        ball(p(s*.099,-.005,.086),(.012,.012,.02),bronze,12,8)
        curve([p(s*x,y,h) for x,y,h in [(.092,-.012,.07),(.102,-.017,.082),(.103,-.012,.103),(.094,-.014,.104)]],
               [.0026,.0048,.004,.0024],skin,7,3)
    def lips(u,v):
        x=(u-.5)*.081
        h=.048+(.007)*(2*u-1)**2+(.009*(2*v-1)+.003*abs(sin(tau*u)))*sin(pi*u)
        return p(x,-.098-.011*sin(pi*u)-.004*sin(pi*v)*sin(pi*u),h)
    face_grid(lips,20,6,lip)
    tube([lips(i/18,.51) for i in range(19)],.00135,'4a201c',6)
    return skin



def build():
    teal,night,binding,blue='273f44','192930','41595c','324c51'
    hide,walnut,leather,bright,black='75422a','46251e','53342c','815039','20191c'
    golden,straw,wheat='e6ab55','c28d50','f0ca7e'
    gold=mat('Gilt fasteners','ecae4b',.62,.28)
    bronze=mat('Tarnished brass','b97837',.55,.37)
    silver=mat('Chased pewter','ceb6a1',.7,.28)
    antique=mat('Dark pewter','7d6258',.56,.36)
    garnet,rust,scarlet='8d271e','b24220','d7441a'
    hair,strand,sheen='241719','37211c','543128'
    rng=random.Random(321)
    skin=portrait(786*U)
    section('Swept dark hair')
    ball3((0,13,852),(50,49,48),hair,24,16)
    ball3((0,34,836),(42,37,42),hair,22,14)
    for s in (-1,1):
        for i in range(7):
            f=i/6
            path=[(s*3,-36+18*f,868+13*f),(s*20,-43+12*f,866+15*f),
                  (s*35,-33+10*f,859+17*f),(s*43,-13,844+21*f),(s*45,15,833+19*f),
                  (s*36,40,818+14*f),(s*25,48,799+8*f)]
            sweep(path,[6,9,9,10,9,9,5],strand if not i%3 else hair,8)
            sweep([(x+s*4,y-5,z+5) for x,y,z in path],[.3,.91,1.22,1.42,1.3,1,.28],sheen,5)
        for i in range(2):
            sweep([(s*x,y+8*i,z+5*i) for x,y,z in [(38,-26,854),(42,-23,842),(39,-27,826),
                    (46,-21,816),(43,-19,804),(40,-16,792),(46,-9,780)]],[4,3.8,3.25,2.52,1.91,1.4,.15],hair,7)
        section('Left plait' if s>0 else 'Right plait')
        # The plaits fall forward over the shoulders, clear of the wing roots.
        route=[(656,51,-56),(678,47,-61),(716,43,-57),(742,42,-39),
               (756,41,-16),(774,38,12),(796,35,33),(815,27,42),(830,22,39)]
        for k,c in enumerate([strand,hair,'492d23']):
            points=[]
            sizes=[]
            for j in range(85):
                t=j/84
                z=830-174*t-7*sin(pi*t)
                x,y=params(route,z)
                a=t*7.38*pi+k*tau/3
                r=7.4*(1-.63*t)
                points.append(Vector((s*(x+r*sin(a)),y+.53*r*cos(2*a),z)))
                sizes.append(r*.93)
            cord(points,sizes,c,8)
            cord([p+Vector((s*r*.45,-r*.69,0)) for p,r in zip(points,sizes)],
                 [r*.14 for r in sizes],sheen,4)
        cord([(51*s+5*cos(a),-56+4.4*sin(a),659) for a in [tau*i/14 for i in range(14)]],1.65,gold,6,True)
        for i in [-1,0,1]:
            sweep([(51*s,-56,658),(s*(52+1.66*i),-57,650),(s*(51+3*i),-56,638+i*3)],
                  [3.4,2.6,.2],strand if i else hair,6)
        section('Swept dark hair')

    section('Tilted felt hat')
    def brim(a,t,d=0):
        x=81*t*sin(a)
        y=3-84*t*cos(a)
        return Vector((x,y,864-6*t*t+.32*x-.12*y+6*t*t*sin(3*a+.16)+d))
    grid([[brim(a*tau/56,t,d) for a in range(56)] for t,d in [
         (.34,-2.1),(.48,-2.1),(.68,-2.1),(.83,-2.1),(1,-1.7),(1,1.7),(.83,2.1),(.68,2.1),(.48,2.1),(.34,2.1)]],
         lambda i,j: walnut if i<4 else '574035',True,False)
    cord([brim(a*tau/64,1) for a in range(64)],2.06,bright,7,True)
    cord([brim(a*tau/64,.967,2.2) for a in range(64)],.78,straw,5,True)
    def crown(a,z,x,y,offset,tilt):
        return Vector((offset+x*sin(a)*(1+.054*cos(3*a)),4-y*cos(a),z+tilt*sin(a)+5*cos(a)))
    grid([[crown(i*tau/40,*row) for i in range(40)] for row in [
        (854,53,53,0,17),(865,54,55,-1,15),(879,50,53,-3,11),(894,43,47,-7,4),
        (902,34,37,-9,-3),(905,25,29,-10,-6),(898,18,19,-9,-7),(896,6,9,-9,-2)]],'52392d')
    for t,c in [(0,walnut),(1,rust),(2,'9c3d26'),(3,walnut)]:
        cord([crown(i*tau/44,860+3.1*t,54.4,56.2,-1,16) for i in range(44)],2.12,c,7,True)
    section('Russet plumes')
    def plume(start,end,bend,width,col,n):
        start,end,bend,n=map(Vector,(start,end,bend,n))
        path=[]
        rows=[]
        for i in range(16):
            t=i/15
            p=start.lerp(end,t)+bend*sin(t*pi)
            u=(end-start+pi*bend*cos(pi*t)).normalized()
            v=u.cross(n).normalized()
            w=v.cross(u)
            r=width*(.03+sin(pi*t)**.77)
            rows.append([p+r*(v*a+w*b) for a,b in [(-1,0),(-.54,.21),(0,.32),(.62,.2),(1,0),(0,-.17)]])
            path.append(p+w*r*.29)
            if i>=3 and i<13:
                for d in (-1,1):
                    q=p+u*8+v*d*r*1.17
                    leaf(p,q,1.87,col,(0,0,.7),n,.48)
        grid(rows,col)
        cord(path,[1.34*(1-i/16) for i in range(16)],bright,5)
    for i,(q,h,c) in enumerate([((74,52,915),14,rust),((80,91,896),16,'8f3d23'),
            ((65,112,873),18,'374844'),((72,128,844),22,'6f2c1e'),((60,86,855),13,'354242')]):
        plume((27,-18,877),q,(4,4,h),6.2 if i<2 else 7.3,c,(.52,-.72,.46))
    for i in range(10):
        p=(29+rng.uniform(-7,8),-25+rng.uniform(-2,6),879+rng.uniform(-3,6))
        ball3(p,rng.uniform(1.5,2.85),gold,8,5)
    section('Paired antennae')
    for s in (-1,1):
        for k in (0,1):
            path=[(s*x,y,z) for x,y,z in [(23,-38,864),(36,-45,880),(57,-43,894-8*k),
                 (78,-39,890-13*k),(95,-38,877-23*k),(100-k*4,-36,864-39*k)]]
            sweep(path,[1.9,1.56,1.21,.96,.78,.62],bronze,7,4)
            ball3(path[-1],(1.86,1.66,4.4),gold,9,6,(0,-s*.4,0))

    section('Riding breeches')
    rows3([(432,36,49,0,3),(451,66,63,0,5),(494,69,57,0,6),(534,57,48,0,4),(568,50,45,0,3)],hide,32)
    for s in [-1,1]:
        side='Left' if s>0 else 'Right'
        section('Riding breeches')
        leg=[(209,25,26,60,2),(229,28,30,59,1),(245,30,33,57,1),(258,29,30,56,1),
             (265,31,34,54,-3),(274,28,32,53,-4),(282,29,35,51,-4),(289,27,32,50,-5),
             (305,29,35,49,-7),(330,31,39,48,-6),(357,35,46,47,-4),(384,40,53,46,-2),
             (410,43,56,45,0),(450,42,55,43,4),(479,36,51,39,5),(518,29,43,33,3),(540,24,36,28,1)]
        leg=[(z,w,d,x*s,y) for z,w,d,x,y in leg]
        def lp(a,z,h=0):
            p=Vector(surface(leg,s*a,z,h))
            f=exp(-((z-274)/20)**2)
            v=f*(1.9*sin(4*a+.07*z)+1.4*cos(2*a-.06*z))
            return p+Vector((s*sin(a)*v,-cos(a)*v,3.8*f*sin(3*a+.15*z)))
        grid([[lp(j*tau/32,z) for j in range(32)] for z,*_ in leg],hide)
        for a in (.37,1.63,2.72):
            cord([lp(a+.09*sin(z*.024),z,1) for z,*_ in leg],1.22,bright,6)
        section(side+' riding boot')
        boot=[(32,18,23,60,8),(44,21,30,60,4),(61,20,25,60,3),
              (72,21,24,60,3),(80,18,19,60,4),(88,20,22,60,5),
              (99,17,19,59,5),(116,18,20,59,4),(147,23,25,58,4),
              (183,29,31,57,3),(209,31,34,57,1),(232,32,34,56,0),(244,31,33,56,0)]
        boot=[(z,x,y,s*d,e) for z,x,y,d,e in boot]
        def bp(a,z,h=0):
            p=Vector(surface(boot,s*a,z,h))
            p.z+=min(1,max(0,(z-212)/29))*(cos(a)*8.6-8)
            return p
        grid([[bp(j*tau/28,z) for j in range(28)] for z,*_ in boot],leather)
        for z,r,c in [(236,1.23,bright),(243,2.95,walnut),(244,1.18,straw)]:
            cord([bp(tau*j/32,z,1.1) for j in range(32)],r,c,6,True)
        for a in [1.5,pi]:
            cord([bp(a,z,1) for z,*_ in boot],1.11,bright,6)
        for z in [79,99,113]:
            sweep([bp(a,z+5*sin(2.4*a+z*.12),1) for a in [-1.57,-1.1,-.4,.4,1.2,1.64]],[.44,2.24,2.96,2.2,1.61,.3],leather)
        grid([[bp(.72+j*.113,z,2.1) for j in range(16)] for z in [201,214]],bright,False)
        cord([bp(a,z,3.5) for a,z in [(1.26,200),(1.72,200),(1.72,216),(1.26,216)]],1.77,gold,7,True)
        cord([bp(1.27,208,3.5),bp(1.55,208,4)],1.25,gold)
        # The toe is turned out, the back of the heel sits under the shin.
        def foot(x,y,z):
            return Vector((s*(60+x-y*.108),y+.108*x,z))
        heel=[(0,18,17),(4,19,17),(16,17,16),(22,18,17)]
        grid([[foot(rx*sin(tau*j/22),13-ry*cos(tau*j/22),z) for j in range(22)]
            for z,rx,ry in heel],lambda i,j: black if i==0 else walnut)
        shoe=[(-102,4,0,9),(-99,18,0,17),(-92,25,0,24),(-79,28,0,29),(-59,28,0,34),
              (-41,25,3,41),(-23,22,13,51),(-4,21,17,56),(13,22,17,52),(27,17,17,40),(31,6,17,34)]
        out=[]
        for y,w,z,top in shoe:
            out.append([foot(x*w,y,z+h) for x,h in [(1,3),(.93,0),(-.93,0),(-1,3),(-1,7),(-.96,9),(.96,9),(1,7)]])
        grid(out,lambda i,j: '362019' if j in (0,1,2,3,7) else bright)
        grid([[foot(.97*w*sin(tau*j/20),y,z+6+max(0,top-5-z)*max(0,cos(tau*j/20))**.62)
            if j<6 or j>14 else foot(.95*w*sin(tau*j/20),y,z+5+3*cos(tau*j/20)) for j in range(20)]
            for y,w,z,top in shoe],lambda i,j: bright if i<=3 else leather)
        for s1 in (-1,1):
            cord([foot(w*s1*.99,y,z+7) for y,w,z,t in shoe],1.3,straw,5)
            sweep([foot(s1*x,y,z) for x,y,z in [(20,28,44),(23,9,38),(22,-2,31),(21,-12,21)]],1.7,bright)
        cord([foot(27.5*sin(a),-59-4*cos(a),7+27*max(0,cos(a))**.67)
            for a in [-pi/2+pi*j/16 for j in range(17)]],1.55,walnut)

    section('Split scout coat')
    coat=[(305,112,96,0,9),(342,111,94,0,9),(388,109,91,0,7),(420,103,87,0,6),
          (457,98,84,0,5),(491,88,75,0,4),(527,76,65,0,4),(550,62,54,0,3),
          (568,55,49,0,2),(583,53,47,0,2),(604,53,48,0,2),(627,54,50,0,1),
          (649,59,57,0,-1),(670,67,65,0,-5),(690,71,64,0,-5),(706,74,58,0,-2),
          (724,79,51,0,1),(739,87,47,0,3),(745,82,44,0,4),(751,57,38,0,3),
          (758,34,32,0,2),(774,32,31,0,2),(780,33,32,0,2)]
    def cp(a,z,h=0): return Vector(surface(coat,a,z,h))
    for s in (-1,1):
        section('Split scout coat')
        def skirt(t,v,h=0):
            a=.35*(1-v)+v*.008+(pi-.61*(1-v)-.016*v)*t
            z0=385+16*sin(2*t*pi)-72*t**1.7+6*sin(3*pi*t)
            z=z0+(573-z0)*v
            return cp(s*a,z,h+2.06*sin(8*a+v)*(1-v))
        panel=[[skirt(j/44,i/21) for j in range(45)] for i in range(22)]
        grid(panel,teal,False)
        for edge in [panel[0],[r[0] for r in panel],[r[-1] for r in panel]]:
            grid([edge,[(x*.93,y*.92,z+3) for x,y,z in edge]],night,False)
            cord(edge,2.54,night,7)
            cord([(x*1.017,y*1.021,z+.5) for x,y,z in edge],1.28,golden,6)
        for a in [.98,2.41]:
            cord([cp(s*a,z,1.9) for z in [383,420,457,491,527,550,569]],1.15,binding,5)
        path=[cp(s*a,z,2.24) for a,z in [(.56,557),(.72,531),(.87,514),(1.17,500),(1.37,487)]]
        sweep(path,3.54,night)
        sweep([p+Vector((s*1,-1.7,-2.1)) for p in path],1.14,bronze)
        section('Poppy embroidery')
        for rear in [False,True]:
            def silk(t,v,h=2):
                return skirt(1-t if rear else t,v,h)
            n=Vector((s*.48,.86 if rear else -.86,.09)).normalized()
            u=Vector((.86,-s*.48 if rear else s*.48,0))
            p=silk(.105,.438 if not rear else .34,3.8)
            for i in range(9):
                a=tau*i/9
                f=u*cos(a)+Vector((0,0,sin(a)))
                leaf(p,p+f*(18.8+1.6*sin(i))+n*1.87,6.8,[garnet,rust,scarlet][i%3],n*2.35,n,.37)
            ball3(p+n*3.1,4.52,bronze,11,7)
            for k in range(6):
                a=tau*k/6
                ball3(p+n*5.7+u*3.73*sin(a)+Vector((0,0,3.73*cos(a))),1.45,wheat,7,5)
            v=.438 if not rear else .34
            sweep([silk(.037,.045),silk(.084,.185),p,silk(.094,v+.16),silk(.056,v+.265)],1.27,golden,6)
            for t,z,b,h in [(.06,.12,.17,.22),(.08,.174,.035,.23),(.082,.178,.185,.31),
                            (.09,v+.11,.038,v+.22),(.085,v+.14,.129,v+.22)]:
                leaf(silk(t,z),silk(b,h),3.49,golden if z<v else rust,n*1.5,n,.43)
            leaf(silk(.066,v+.245),silk(.048,v+.31),2.87,scarlet,n*1.14,n,.5)
    section('High neck and riding bodice')
    rows3(coat[8:21],teal,46,9,.012)
    collar=[(744,37,35,0,2),(754,34,33,0,2),(767,33,32,0,2),(779,34,33,0,2)]
    rows3(collar,teal,36)
    for s in (-1,1):
        def collar_edge(a,z,h=0):return surface(collar,s*a,z,h)
        sweep([collar_edge(a,z,1.42) for a,z in [(0,744),(.18,759),(.21,770),(.33,775),
            (.57,777),(1.21,778),(1.86,778),(2.44,778),(pi,778)]],1.81,gold)
        seam=[cp(s*a,z,1.18) for a,z in [(.57,574),(.61,604),(.62,627),(.68,649),(.78,670),
              (.97,690),(1.21,706),(1.37,724),(1.54,740)]]
        cord(seam,1.16,bronze,6)
        chord=[cp(s*a,z,1.62) for a,z in [(1.26,693),(1.18,711),(1.11,724),(1.19,738),(1.47,745),(1.93,736),(2.04,724),(2.03,706),(1.91,691)]]
        sweep(chord,3.64,binding)
        sweep([p+Vector((s*1.63,0,1.24)) for p in chord],1.24,straw)
    cord([cp(pi,z,1.55) for z,*_ in coat[8:-2]],1.04,bright)
    wrap=[(-.25,568),(-.32,583),(-.39,604),(-.47,627),(-.47,649),
          (-.45,670),(-.33,690),(-.14,706),(.05,724),(.16,739),(.28,745)]
    sweep([cp(a,z,1.5) for a,z in wrap],3.7,night,7,2)
    sweep([cp(a,z,3.3) for a,z in wrap],1.44,gold,6,2)
    section('Braided frog fastenings')
    for a,z in [(.13,726),(-.14,699),(-.34,664),(-.39,627)]:
        def toggle(x,h,d=6):return cp(a+x/params(coat,z)[0],z+h,d)
        for h in [-1.6,1.6]:
            sweep([toggle(-15,h),toggle(0,h,8),toggle(15,h)],1.36,gold,6)
        for s in (-1,1):
            for d in [-1,1]:
                sweep([toggle(13*s,0),toggle(18*s,d*2),toggle(17*s,d*4.63),
                       toggle(14*s,d*5.3),toggle(12*s,d*2.04),toggle(13*s,0)],1.18,gold,5,2)
        ball3(toggle(-3,.5,8),3.68,gold,10,6)
    section('Twin side buckles')
    for s in (-1,1):
        for z in [605,636]:
            grid([[cp(s*(1.027+j*.084),z+h,2.45) for j in range(14)] for h in [-5.7,5.7]],leather,False)
            for h in [-5.7,5.7]:
                cord([cp(s*(1.027+j*.084),z+h,2.65) for j in range(14)],.86,bright,5)
            cord([cp(s*a,z+h,4.1) for a,h in [(1.23,-7),(1.49,-7),(1.49,7),(1.23,7)]],1.59,gold,6,True)
            cord([cp(s*1.22,z,4.65),cp(s*1.36,z,4.79)],1.25,gold)
    section('Chased belt buckle')
    def belt(a,z,h=0):return cp(a,z-4*cos(a),h)
    grid([[belt(j*tau/44,z,r) for j in range(44)] for z,r in [(560,3),(562,5),(578,5),(580,3)]],leather)
    for z in (562,578):
        cord([belt(j*tau/44,z,5.8) for j in range(44)],1.17,bright,6,True)
    for i in range(16):
        ball3(belt(i*tau/16,570,5.7),1.46,bronze,7,5)
    ball3((0,-57,566),(23,5.11,16.9),antique,24,10)
    cord([(21*sin(tau*i/36),-60,566+15*cos(tau*i/36)) for i in range(36)],1.76,silver,7,True)
    for i in range(10):
        a=tau*i/10
        leaf((0,-63,566),(17*sin(a),-61.5,566+12*cos(a)),2.58,silver,(0,-1,0))
    ball3((0,-64,566),4.15,silver,12,7)

    for s in (-1,1):
        side='Left' if s>0 else 'Right'
        section(side+' sleeve')
        sleeve=[(467,15,17,139,-24),(477,16,18,137,-23),(498,17,18,133,-19),
             (516,19,21,128,-16),(541,21,23,121,-11),(563,23,24,114,-4),
             (580,20,23,109,0),(590,23,25,106,4),(600,20,23,104,6),(614,23,25,100,6),
             (629,21,23,97,5),(657,20,25,91,3),(681,22,28,86,1),(704,24,29,82,2),
             (719,21,27,80,3),(733,14,16,79,3),(739,6,8,79,3)]
        sleeve=[(z,w,d,x*s,y) for z,w,d,x,y in sleeve]
        def sp(a,z,h=0):
            p=Vector(surface(sleeve,a*s,z,h))
            f=exp(-((z-596)/25)**2)
            v=(.81+1.2*f)*cos(5*a+.037*z)
            return p+Vector((s*sin(a)*v,-cos(a)*v,2.82*f*sin(3*a+.16*z)))
        grid([[sp(tau*j/32,z) for j in range(32)] for z,*_ in sleeve],teal)
        cord([sp(1.48,z,1.11) for z,*_ in sleeve],1.14,night,6)
        for z,c in [(468,bronze),(473,binding)]:
            cord([sp(tau*j/28,z,1.86) for j in range(28)],2.02,c,6,True)
        cord([sp(1.19,z,1.65) for z in [470,484,498,514,526]],1.48,bronze,6)
        for z in [482,499,515]:
            ball3(sp(.92,z,2.05),4.49,gold,10,6)
        section(side+' hand')
        hand(s*140*U,-25*U,460*U,s,skin)

    # Each opening and each wing has a separate root. The broad, outer pair
    # falls almost to the knees. The narrower pair folds further behind it.
    edge=mat('Wing edging','b66936',.21,.38)
    vein=mat('Amber venation','d8944d',.13,.37)
    glint=mat('Vein glint','f9c477',.1,.38)
    amber=mat('Amber membrane','e9b879',.035,.33,.23)
    pearl=mat('Clear membrane','efd5b0',.045,.37,.15)
    for s in (-1,1):
        side='Left' if s>0 else 'Right'
        for lesser in (False,True):
            section('Gold wing apertures')
            a=s*(pi-(.279 if lesser else .576))
            z=719 if lesser else 721
            root=cp(a,z,3.8)
            ball3(root,(6.4,4.76,14.4),night,16,9,(0,0,a))
            cord([cp(a+.084*sin(tau*i/28),z+14*cos(tau*i/28),6.2) for i in range(28)],1.9,gold,6,True)
            section(side+(' lesser wing' if lesser else ' long wing'))
            def wing(u,v):
                h=max(0,sin(pi*v))**.69
                w=(21.2 if lesser else 26.6)*h*(.58+.93*v)+2.13*(1-v)+.23
                x=abs(root.x)+(34 if lesser else 61)*v+(3 if lesser else 12)*h
                y=root.y+(126 if lesser else 133)*v+(22 if lesser else 10)*h
                height=z-v*(301 if lesser else 397)
                return Vector((s*(x+w*u),y+w*(.23*(1-u*u)-.53*u),height-6.1*u*h))
            grid([[wing(j/4-1,i/34) for j in range(9)] for i in range(35)],
                lambda i,j: amber if j in (0,7) or lesser else pearl,False)
            for u in (-1,1):
                cord([wing(u,i/38) for i in range(39)],[2.28-i*.043 for i in range(39)],edge,6)
            def veinpt(a,v):
                return wing(a+.061*sin(v*9.3+a) if abs(a)<1 else a,v)
            ribs=[-1,-.63,-.23,.23,.69,1]
            for a in ribs[1:-1]:
                path=[veinpt(a,i/30) for i in range(31)]
                cord(path,[1.44-i*.034 for i in range(31)],vein,5)
            for i,(l,r) in enumerate(zip(ribs,ribs[1:])):
                count=8 if lesser else 11
                for j in range(1,count+1):
                    v=(j+.37*(i%2)+rng.uniform(-.13,.13))/(count+1.5)
                    dv=(.022 if i>=2 else -.029)+rng.uniform(-.023,.022)
                    p=veinpt(l,v)
                    q=veinpt(r,v+dv)
                    m=veinpt((l+r)*.5,v+.44*dv+.009*sin(j*3.1))
                    cord([p,m,q],.67,vein,5)
                    if j%2==1 and j>2:
                        cord([m,veinpt((l+r)*.5+.05,v+.035),veinpt(r,v+.051)],.48,glint,4)
            for j in range(12):
                a=rng.choice(ribs[1:-1])
                x=veinpt(a,rng.uniform(.31,.96))
                ball3(x,1.52,glint,7,5)
