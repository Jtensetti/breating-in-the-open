"""111 · The Pass Runner. Dimensions follow the turnaround, scaled to 1.78 m."""
from form import *
from mathutils import Euler, Matrix

U = 1.78/906
def xyz(p): return Vector(p)*U
def rot(e):
    return e if isinstance(e,Matrix) else Euler(e or (0,0,0)).to_matrix()
def at(p,e,q): return Vector(p)+rot(e)@Vector(q)
def sph(p,r,c,n=14,m=8,e=None):
    if isinstance(e,Matrix): e=e.to_euler()
    ball(xyz(p),tuple(xyz(r)) if hasattr(r,'__len__') else r*U,c,n,m,e)
def blk(p,d,c,b=0,e=None):
    if isinstance(e,Matrix): e=e.to_euler()
    box(xyz(p),xyz(d),c,b*U,e)
def seg(a,b,r,s,c,n=12): link(xyz(a),xyz(b),r*U,s*U,c,n)
def pipe(ps,r,c,n=7,k=1,cl=False):
    f=[q*U for q in r] if isinstance(r,list) else r*U
    ps=[xyz(p) for p in ps]
    if k==1: tube(ps,f,c,n,cl)
    else: curve(ps,f,c,n,k,cl)
def circle(p,rx,ry,r,c,e=None,n=24):
    pipe([at(p,e,(rx*cos(a*tau/n),ry*sin(a*tau/n),0)) for a in range(n)],r,c,6,cl=True)
def disc(p,rx,rz,h,c,e=None,n=24):
    seg(at(p,e,(0,h/2,0)),at(p,e,(0,-h/2,0)),rx,rz,c,n)
def surround(p,rx,rz,r,c,e=None,n=24):
    circle(p,rx,rz,r,c,rot(e)@rot((pi/2,0,0)),n)
def faceplate(p,pts,d,c,e=None,border=None,r=1.6):
    vs=[at(p,e,(x,y,z)) for y in (d/2,-d/2) for x,z in pts]
    n=len(pts)
    fs=[list(range(n)),list(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh([xyz(v) for v in vs],fs,c,False)
    if border: pipe(vs[n:],r,border,6,cl=True)
def spow(x,e): return copysign(abs(x)**e,x)
def skin(rows,c,n=28,smooth=True,closed=False):
    vs=[xyz(v) for row in rows for v in row]
    fs=[]; cs=[]
    for j in range(len(rows) if closed else len(rows)-1):
        for i in range(n):
            a=j*n; b=(a+n)%len(vs); u=(i+1)%n
            fs.append((a+i,a+u,b+u,b+i))
            if callable(c): cs.append(c(j,i))
    if not closed:
        fs+=[list(range(n)),list(range(len(vs)-n,len(vs)))]
        if callable(c): cs.extend([c(0,0),c(len(rows)-2,0)])
    mesh(vs,fs,cs if cs else c,smooth)
def shape(rows,c,n=28,exp=1,wr=0,f=6,seed=.4,p=(0,0,0),e=None):
    def point(a,j,row):
        z,w,d,x,y,q=(*row,0,0,0)[:6]
        wv=q or wr
        u=a*f+seed+j*.87
        b=1+wv*(sin(u)+.45*sin(3*a-j*1.14)+.15*sin(2*u))
        return at(p,e,(x+w*spow(sin(a),exp)*b,y-d*spow(cos(a),exp)*b,z+wv*min(w,d)*(sin(3*a+j*1.6)*1.3+sin(2*a-j*.53))))
    skin([[point(i*tau/n,j,row) for i in range(n)] for j,row in enumerate(rows)],c,n)
def stitch(ps,c,r=1,steps=9):
    for a,b in zip(ps,ps[1:]):
        a,b=Vector(a),Vector(b)
        nn=max(1,round((b-a).length/steps))
        for i in range(nn):
            seg(a.lerp(b,(i+.17)/nn),a.lerp(b,(i+.68)/nn),r,r,c,5)
def band(ps,w,d,c,edge=None,sew=None,out=(0,-1,0)):
    rows=[]
    for j,p in enumerate(ps):
        u=(Vector(ps[min(len(ps)-1,j+1)])-Vector(ps[max(0,j-1)])).normalized()
        v=u.cross(Vector(out)).normalized(); normal=v.cross(u)
        rows.append([Vector(p)+w*x*v/2+d*y*normal/2 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    skin(rows,c,4,False)
    for t in (0,1):
        if edge: pipe([a[2+t] for a in rows],1.4,edge,5)
        if sew: stitch([a[2+t].lerp(a[3-t],.11) for a in rows],sew,.74)
def buckle(p,w,h,r,c,e=None,prong=True):
    ps=[(w*x/2,0,h*z/2) for x,z in [(-.84,-1),(.84,-1),(1,-.82),(1,.82),(.84,1),(-.84,1),(-1,.82),(-1,-.82)]]
    pipe([at(p,e,v) for v in ps],r,c,7,cl=True)
    if prong: seg(at(p,e,(-w*.54,-r*.5,0)),at(p,e,(w*.05,-r*.5,0)),r*.48,r*.48,c,7)
def pin(p,r,c,e=None):
    sph(p,(r,r*.48,r),c,9,5,e)

def build():
    from court import hand
    umber='985637'; cheek='b86c44'; burnt='703624'; brow='3d241d'; white='ffecd3'
    pearl='e5dccd'; silver='beb6ab'; pewter='978e89'
    red='9a3528'; wine='75251e'; fold='862f22'; scarlet='b74932'; binding='692b1a'
    ochre='ca8b31'; wheat='d2a25f'; hide='684730'; old='8b5a31'; pale='e5bd83'
    canvas='be9363'; sand='d9b786'; sole='342620'; shoe='563728'; slate='403635'
    brass=mat('Weathered gold','d2a666',.62,.35)
    gilt=mat('Polished buckle','edd4ab',.5,.27)
    steel=mat('Bronze','88694d',.5,.42)
    section('Elven portrait')
    shape([(745,31,34,0,9),(772,25,28,0,6),(799,23,26,0,2),(828,26,26,0,2)],umber)
    profile=[(798,7,-46,-26),(801,13,-50,-15),(806,19,-51,0),(814,26,-50,17),
        (825,30,-49,30),(837,34,-49,40),(843,36,-47,43),(851,35,-45,45),
        (858,36,-48,46),(866,36,-49,44),(878,34,-46,40),(888,28,-38,33),
        (895,20,-28,24),(899,10,-16,13),(900,2,-9,3)]
    def portrait(j,a):
        z,w,lo,hi=profile[j]; x=w*sin(a); d=cos(a)
        y=(hi+lo)/2-(hi-lo)/2*spow(d,.64 if d>0 else 1)
        if d>0: y-=3.3*exp(-((z-840)/8)**2-((abs(x)-19)/10)**2)
        return (x,y,z)
    skin([[portrait(j,i*tau/56) for i in range(56)] for j in range(len(profile))],umber,56)
    shape([(830,2,3,0,-49),(832,5,6,0,-51),(835,7,7,0,-53),(838,6,7,0,-52),
           (845,4,5,0,-49),(853,4,4,0,-46),(860,5,3,0,-45)],umber,18)
    for s in (-1,1):
        sph((s*5,-52,833),(4,5,3),umber,12,7)
        sph((s*5,-56,832),(2.3,1,1.3),'512218',10,5)
        def lid(t,v):
            x=s*(6+21*t); z=850+2*t+(v-.41)*9*sin(pi*t)**.86
            y=-47.2+6*t+1.5*t*t-2.6*sin(pi*t)*sin(pi*v)
            return Vector((x,y,z))
        surf=[[lid(i/16,v/8) for i in range(17)] for v in range(9)]
        mesh([xyz(v) for row in surf for v in row],[(j*17+i,j*17+i+1,j*17+i+18,j*17+i+17) for j in range(8) for i in range(16)],'f8d7b3')
        p=lid(.455,.51); e=(0,0,s*.31)
        for q,r,c in [(0,4.35,'381a15'),(-.6,3.54,'9d653a'),(-1.25,2.4,'251618')]:
            sph(p+Vector((0,q,0)),(r,1.7,r),c,16,8,e)
        sph(p+Vector((-1,-2.8,1.3)),.97,white,8,6)
        for t in (0,1): pipe([lid(i/16,t) for i in range(17)],[.38+(.94 if t else .35)*sin(i*pi/16) for i in range(17)],'311b17' if t else burnt,7)
        pipe([(s*24,-42,854),(s*27,-40,853),(s*30,-38,855)],[1,.85,.1],brow,6,3)
        pipe([(s*x,y,z) for x,y,z in [(5,-49,861),(11,-48,863),(20,-44,865),(25,-41,865),(31,-35,860)]],[1,2.5,2.4,1.7,.2],brow,7,3)
        for j in (0,1):
            pipe([(s*17,-49,841-j*4.4),(s*24,-45,844-j*4.1),(s*31,-35,846-j*3.5)],[.3,1.12,.15],white,6,3)
    for l in (-1,1):
        ps=[]; rs=[]
        for i in range(23):
            t=i/11-1; f=1-t*t
            ps.append((14*t,-49-4*f,820+1.7*t*t+l*f*(1.9+(.9*sin(4*abs(t)) if l==1 else 0))))
            rs.append(.3+(2.1 if l<0 else 1.8)*f)
        pipe(ps,rs,'a95240' if l<0 else '7a3426',9)
    pipe([(x,-50-4.8*(1-(x/14)**2),820+1.6*(x/14)**2) for x in range(-14,15,2)],.65,'451a17',6)
    section('Long ears and pendants')
    for s in (-1,1):
        p=(0,0,0)
        def ear(t,f):
            x=s*(31+76*t); y=-10+47*t-7*sin(pi*t)
            z=828+24*t+9*sin(t*pi)
            return Vector((x,y+5*sin(pi*f)*(1-t),z+(22-19*sin(t*pi*.79))*(1-t)*f))
        rows=[]
        for j in range(21):
            t=j/20.07; row=[ear(t,i/8) for i in range(9)]
            rows.append(row+[a+Vector((0,5*(1-t)+.3,0)) for a in reversed(row)])
        skin(rows,lambda j,i: burnt if i<8 and j<10 else umber,18)
        for t in (0,.58,1):
            pipe([ear(i/20,t) for i in range(21)],[3.6*(1-i/21)**1.17 for i in range(21)],cheek if t==.58 else umber,7)
        sph((s*35,-8,835),(6,6,10),umber)
        pin((s*36,-13,831),2.4,gilt)
        seg((s*36,-13,831),(s*36,-13,817),.56,.6,brass,6)
        sph((s*36,-13,816),(1.2,1.2,3),gilt,9,6)
    section('Silver crown braids')
    sph((0,14,855),(38,42,45),pewter,28,16)
    sph((0,30,834),(34,31,34),silver,22,14)
    # Three interlocking strands, carried around the skull or over the luggage.
    def plait(ps,u,cycles,r,taper=False):
        points=[Vector(v) for v in ps]; n=int(cycles*12)
        for k in range(3):
            path=[]; gloss=[]; radii=[]
            for j in range(n+1):
                t=j/n; a=t*cycles*tau+k*tau/3
                g=t*(len(ps)-1); i=min(int(g),len(ps)-2)
                d=(points[min(i+2,len(ps)-1)]-points[max(0,i-1)]).normalized()
                b=d.cross(Vector(u)).normalized(); v=b.cross(d)
                centre=points[i].lerp(points[i+1],g-i)
                w=r*((1-.63*t*t) if taper else (.61+.42*sin(pi*t)**.54))
                path.append(centre+w*(v*cos(a)+b*.49*sin(2*a)))
                gloss.append(path[-1]+w*.58*(v*cos(a)+b*sin(2*a)).normalized())
                radii.append(w*.67)
            pipe(path,radii,[pearl,silver,'d5cabc'][k],8)
            pipe(gloss,[rr*.22 for rr in radii],'f3e7d8',5)
    for s in (-1,1):
        for j in range(4):
            q=j/3
            points=[(s*(4+28*q),-42+14*q,887-23*q*q),(s*(7+27*q),-32+17*q,895-24*q*q),
                    (s*(8+29*q),-15+20*q,899-30*q*q),(s*(8+28*q),7+17*q,900-33*q*q),
                    (s*(8+24*q),27+13*q,894-36*q*q),(s*(6+19*q),44+6*q,878-32*q*q),
                    (s*(5+14*q),53,860-25*q*q),(s*8,54,831)]
            plait(points,(s*(1-q),.04,q),3.12,5.72)
        pipe([(s*18,-39,880),(s*29,-29,875),(s*36,-13,870),(s*37,9,865),(s*33,27,852)],[2.5,4,5,4,2],silver,9,4)
        pipe([(s*31,-24,870),(s*35,-25,855),(s*33,-26,842),(s*34,-21,832)],[4,2.5,1.3,.25],pearl,7,4)
        plait([(s*35,12,847),(s*32,27,841),(s*24,43,833),(s*8,55,820)],(0,0,1),2,6)
    section('Long back plait')
    plait([(0,50,838),(0,56,814),(1,68,791),(2,83,775),(2,109,773),(1,133,765),(1,149,743),(0,151,717),(0,148,688)],(1,0,0),4.3,10.5,True)
    for z in (688,691,694): circle((0,149,z),8,7,1.6,brass)
    plait([(0,149,688),(2,152,671),(0,154,656),(0,154,649)],(1,0,0),1.35,4,True)
    # Sample the same folds for the garment, piping and overlaid leather.
    def cloth(rows,c,n=36,seed=1):
        def fn(j,a,q=0):
            z,w,d,x,y,u=rows[j]
            phase=7*a+j*1.15+seed
            b=1+u*(sin(phase)+.47*sin(3*a-j*1.36)+.18*sin(2*phase))
            z+=min(w,d)*u*(1.9*sin(a*2+j*1.42)+1.4*cos(a*3-j*.9))
            return Vector((x+(w*b+q)*sin(a),y-(d*b+q)*cos(a),z))
        skin([[fn(j,tau*i/n) for i in range(n)] for j in range(len(rows))],c,n)
        return fn
    def patch(fn,keys,c,edge,width=14,emit=True):
        rows=[]
        for j,a,b,r in keys:
            row=[fn(j,a+(b-a)*i/width,r) for i in range(width+1)]
            rows.append(row+[fn(j,a+(b-a)*i/width,r-5) for i in reversed(range(width+1))])
        if not emit: return rows
        skin(rows,c,2*(width+1))
        if edge:
            for i in (0,width): pipe([r[i] for r in rows],1.2,edge,6)
            for i in (0,-1): pipe(rows[i][:width+1],1.25,edge,6)
        return rows
    section('Brick red jacket')
    coat=cloth([(486,98,79,0,3,.023),(497,96,77,0,3,.03),(528,81,69,0,1,.031),
           (554,69,61,0,0,.03),(579,62,54,0,0,.025),(594,62,53,0,0,.038),
           (604,65,58,0,-1,.064),(617,69,59,0,-1,.052),(631,66,59,0,-3,.029),
           (648,71,67,0,-6,.032),(668,76,71,0,-8,.026),(691,81,68,0,-7,.029),
           (709,86,66,0,-4,.026),(731,91,55,0,0,.021),(746,87,46,0,1,.027),
           (755,69,42,0,0,.013),(767,41,38,0,1,.015)],red,44)
    for i in (0,1):
        pipe([coat(i,k*tau/44,1) for k in range(44)],1.9 if i==0 else .9,scarlet if i==0 else wheat,6,cl=True)
    for s in (-1,1):
        pipe([coat(j,.67*s,1.3) for j in range(15)],1.7,binding,6,2)
        stitch([coat(j,.63*s,1.5) for j in range(15)],wheat,.7)
        pipe([coat(j,pi+.55*s,1.5) for j in range(10)],1.5,scarlet,6,2)
    lap=patch(coat,[(0,-1.15,.22,6),(1,-1.14,.24,6),(2,-1,.4,5),(3,-.87,.53,5),(4,-.78,.57,4)],red,binding,21,False)
    for j,k in [(0,28),(1,25)]:
        for i,v in enumerate(lap[j]):
            v.z-=k*(1-abs(i-21)/21)
    # Swept lower front hem.
    skin(lap,red,44)
    pipe(lap[0][:22],2,scarlet)
    stitch(lap[1][:22],wheat,.8)
    pipe([lap[i][21] for i in range(5)],1.4,scarlet,6,2)
    section('Windproof collar')
    rows=[]
    for z,r,f in [(733,55,5),(744,66,9),(754,73,11),(765,64,10),(774,71,12),(785,68,12),(793,71,12),(798,69,13)]:
        row=[]
        for k in range(40):
            a=k*tau/40
            row.append(Vector((r*sin(a),-r*cos(a)*.96,z-f*cos(a)+2.5*sin(a*5+z*.13))))
        rows.append(row)
    inner=[[Vector((v.x*.84,v.y*.84,v.z-1)) for v in row] for row in reversed(rows)]
    skin(rows+inner,lambda j,i: red if j<7 else wine,40,True,True)
    for j in (2,4,7): pipe(rows[j],1.9,scarlet,7,cl=True)
    shape([(730,52,48),(748,56,52),(767,47,45),(777,30,30)],wine,22)
    flap=[(-31,22),(31,22),(27,-14),(0,-26),(-30,-18)]
    faceplate((0,-66,761),flap,10,red,(0,.02,0),scarlet)
    for s in (-1,1):
        for z in (751,773):
            pin((s*21,-73,z),4.6,steel)
            pin((s*21,-75,z),2.6,gilt)
        stitch([(s*27,-72,747),(s*27,-72,783)],pale,.7,7)
    section('Belt and loose ends')
    shape([(573,65,58),(576,69,62),(596,68,61),(600,65,58)],hide,38)
    for z in (576,597): circle((0,0,z),68,61,1.6,old,None,38)
    blk((0,-62,586),(99,9,20),old,3)
    buckle((1,-69,586),28,26,3.1,gilt)
    for s in (-1,1):
        p=(43*s,-60,586)
        blk(p,(13,12,29),canvas,2,(0,0,s*.14))
        buckle((s*53,-48,586),11,22,2.1,brass,(0,0,.6*s),False)
        band([(s*65,-58,515),(s*61,-58,536),(s*52,-52,559),(s*42,-54,577),(s*42,-58,597),
              (s*54,-44,615),(s*67,-27,610),(s*68,-7,592)],15,6,old,hide,wheat)
        buckle((s*64,-63,520),14,11,1.6,brass,(0,-s*.19,0),False)
    section('Canvas pack and drawcord')
    blk((0,92,659),(130,82,199),canvas,24)
    shape([(550,47,24,0,96),(558,61,33,0,96),(567,68,39,0,97),(589,69,39,0,96),
           (609,64,39,0,96),(644,63,39,0,96),(672,64,38,0,96),(695,62,38,0,96),
           (720,66,40,0,96),(742,62,38,0,96),(754,46,30,0,96)],canvas,32,.59,.037)
    shape([(712,58,36,0,96),(721,69,43,0,97),(731,71,44,0,97),(749,68,43,0,96),
           (758,56,40,0,96),(765,31,25,0,94)],sand,32,.72,.055)
    for z in (574,718):
        pipe([(69*spow(sin(a*tau/40),.64),96-42*spow(cos(a*tau/40),.64),z+3*cos(tau*a/10)) for a in range(40)],2.3,old,7,cl=True)
    for s in (-1,1):
        ps=[(s*50,130,570),(s*54,134,597),(s*54,136,631),(s*55,135,675),(s*55,132,707),(s*55,133,721)]
        pipe(ps,2.5,hide,7,3)
        stitch([Vector(p)+Vector((-4*s,0,0)) for p in ps],pale)
        ps=[(s*66,74,744),(s*71,93,730),(s*71,116,724),(s*71,117,675),(s*71,119,650),
            (s*68,87,641),(s*63,64,636)]
        pipe(ps,2.8,wheat,7,3)
        for z in (648,716):
            sph((s*70,118,z),5,hide,11,8)
            pipe([(s*70,120,z),(s*71,128,z-19),(s*71,126,z-37),(s*71,119,z-36),(s*69,116,z)],[2,2,2,2,1.2],old,6,3)
        pipe([(s*66,86,612),(s*64,115,610),(s*53,134,609),(s*31,137,611),(0,138,614)],2.8,old,7,3)
        sph((s*53,136,611),5,hide)
        pipe([(s*53,136,611),(s*47,140,598),(s*50,138,593)],2.2,wheat,7,3)
    section('Ochre Y harness')
    for s in (-1,1):
        breakline=[(s*54,-31,591),(s*65,-44,624),(s*70,-47,654),(s*66,-56,688),(s*62,-59,710),
             (s*62,-47,738),(s*61,-27,751),(s*60,0,754),(s*59,28,750),(s*63,57,734)]
        band(breakline,18,8,ochre,hide,wheat)
        band([(s*61,48,738),(s*67,86,722),(s*65,121,710),(s*48,139,698),(s*28,141,680),(s*9,141,663)],19,8,ochre,old,pale,(0,1,0))
        buckle((s*65,-64,702),19,17,2.2,gilt,(0,0,s*.19),False)
        buckle((s*67,-49,650),18,12,1.8,brass,(0,s*.18,s*.35),False)
    surround((0,143,661),16,16,3,steel)
    band([(0,95,548),(0,122,552),(0,137,572),(0,143,614),(0,144,651)],20,8,ochre,old,pale,(0,1,0))
    band([(-60,-62,702),(-39,-69,704),(-20,-76,705),(1,-79,704),(30,-73,703),(52,-66,703),(61,-61,702)],14,6,canvas,hide,pale)
    buckle((-21,-81,705),11,16,1.9,gilt,prong=False)
    section('Jade pendant and tassel')
    for s in (-1,1):
        for k in range(2):
            ps=[(s*(45+k*3),-48,767),(s*(34+k*4),-65,737),(s*(18+k*4),-81,707),(s*(3+k*3),-88,684)]
            pipe(ps,2.3,old if k else pale,7,3)
    sph((3,-90,670),(10.7,9,12),mat('Moss jade','869566',.11,.22),18,12)
    for z in (684,656):
        sph((3,-91,z),(5,5,4),brass,12,7)
        circle((3,-91,z),6,6,1.5,gilt)
    for i in range(15):
        a=tau*i/15
        pipe([(3+4*cos(a),-90+4*sin(a),653),(3+6*cos(a),-88+6*sin(a),636),
              (3+11*cos(a),-84+10*sin(a),610+3*sin(a*4))],[1.6,2,.8],pale if i%2 else canvas,6,3)
    section('Reinforced seat')
    cloth([(400,18,30,0,9,.03),(420,56,54,0,8,.03),(442,81,69,0,9,.03),(466,91,74,0,6,.035),
           (494,89,72,0,2,.034),(518,78,64,0,0,.03)],lambda j,i: slate if cos((i+.5)*tau/36)<-.12 else fold)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        def dress(rows,seed):
            return cloth([(z,w,d,s*x,y,u) for z,w,d,x,y,u in rows],red,32,seed)
        section(side+' sleeve')
        sleeve=dress([(461,14,16,131,-22,.03),(492,16,19,131,-18,.039),(501,21,24,131,-16,.058),
            (511,29,30,131,-13,.075),(522,28,30,128,-10,.089),(531,23,26,125,-6,.084),
            (547,33,35,119,-3,.074),(562,35,35,116,0,.079),(580,29,33,111,3,.063),
            (594,37,42,110,4,.065),(612,34,40,107,4,.072),(638,30,39,103,3,.042),
            (663,33,40,96,2,.045),(691,37,43,89,1,.047),(710,34,39,83,0,.04),
            (732,28,32,78,0,.02)],s*1.1)
        pipe([sleeve(j,1.37*s,1.1) for j in range(2,15)],1.2,fold,6,2)
        mantle=dress([(651,36,45,91,3,.04),(661,39,47,91,2,.048),(675,36,47,90,1,.047),
            (703,35,46,87,0,.044),(729,29,38,78,0,.028),(743,12,23,75,0,.018)],s)
        for j in (0,1):
            ps=[mantle(j,k*tau/32,1) for k in range(32)]
            pipe(ps,1.5,scarlet,7,cl=True)
            stitch(ps,pale,.61,9)
        pipe([mantle(j,s*.91,1) for j in range(6)],1.3,scarlet,6,2)
        section(side+' cuff and hand')
        shape([(462,16,18,131*s,-24),(466,18,19,131*s,-24),(488,18,20,131*s,-21),(494,20,21,131*s,-20)],wine,22)
        shape([(469,18,19,131*s,-23),(472,20,21,131*s,-23),(480,19,21,131*s,-22),(483,18,20,131*s,-22)],canvas,22)
        for z in [471,481]: circle((s*131,-23,z),19,21,1.2,old)
        buckle((s*139,-42,476),11,11,1.3,brass,(0,0,s*.49))
        hand(*xyz((s*132,-25,469)),s,umber)
        section(side+' snow trousers')
        leg=dress([(135,23,26,76,1,.03),(150,29,31,76,1,.04),(158,40,43,76,2,.09),
           (174,38,42,77,2,.084),(189,50,54,77,1,.091),(200,54,57,72,-1,.081),
           (216,50,51,70,-3,.078),(237,52,54,69,-4,.09),(254,45,54,66,-4,.061),
           (273,47,56,65,-5,.047),(296,49,59,63,-7,.052),(314,51,58,60,-4,.05),
           (332,52,56,59,-1,.051),(350,53,60,58,2,.063),(369,55,61,56,5,.05),
           (392,56,63,54,6,.044),(427,54,65,49,5,.037),(459,52,64,46,3,.028),
           (485,49,58,40,2,.02),(513,44,55,38,1,.025)],1.67*s)
        section(side+' knee and cargo pocket')
        patch(leg,[(j,-r+.06*s,r+.06*s,3) for j,r in [(6,.62),(7,.79),(8,.81),(9,.87),(10,.92),(11,.99),(12,.81)]],slate,hide)
        panel=patch(leg,[(j,a*s,b*s,4.6) for j,a,b in [(14,3.23,4.02),(15,2.47,4.16),(16,2.3,4.3),(17,2.11,4.33),(18,2.07,4.34)]],slate,hide)
        patch(leg,[(j,.5*s,1.77*s,r) for j,r in [(13,5),(14,10),(15,10),(16,9),(17,4)]],fold,binding)
        flap=patch(leg,[(j,.46*s,1.81*s,r) for j,r in [(16,15),(17,10)]],red,old)
        stitch(flap[0][:15],wheat,.73)
        pin(flap[0][5]+Vector((s*2,-2,3)),2.9,steel)
        pipe([leg(j,s*1.45,1.32) for j in range(2,14)],1.7,binding,7,2)
        stitch([leg(j,s*1.39,1.32) for j in range(2,14)],wheat,.8)
        section(side+' calf bindings')
        shape([(48,20,24,s*76,0),(80,20,22,s*76,0),(105,22,25,s*76,0),(130,26,30,s*76,0),
               (149,27,30,s*76,0),(161,28,33,s*76,0)],hide,24)
        for k in range(9):
            z=66+k*10; r=20+7*(k/9)**1.5; p=(s*76,0,z); e=(.08*sin(k),s*(.24 if k%2 else -.19),0)
            shape([(-6,r+1,r+5),(-4,r+2,r+6),(4,r+2,r+6),(6,r+1,r+5)],sand if k%2 else canvas,22,p=p,e=e)
            for h in (-5,5): circle(at(p,e,(0,0,h)),r+1.6,r+5.6,.95,hide,e,20)
        section(side+' mountain boot')
        p=(s*79,0,0); e=(0,0,s*.175)
        def foot(x,y,z): return at(p,e,(x,y,z))
        def mk(rows,c,q=.75): shape(rows,c,24,q,p=p,e=e)
        mk([(3,29,67,0,-29),(7,31,69,0,-29),(13,31,69,0,-29)],sole)
        for j in range(10):
            blk(foot(0,-84+j*12,3),(44 if j<8 else 36,8,6),sole,1.3,e)
        mk([(11,31,70,0,-29),(14,31,70,0,-29),(17,30,69,0,-29)],canvas)
        mk([(16,30,68,0,-29),(24,30,64,0,-28),(30,28,55,0,-22),(39,25,40,0,-10),
               (52,23,31,0,0),(71,22,26,0,1)],shoe)
        mk([(15,27,23,0,-75),(21,26,22,0,-75),(26,21,19,0,-73),(30,8,10,0,-71)],old,.88)
        pipe([foot(26*cos(j*pi/16),-66,16+15*sin(j*pi/16)) for j in range(17)],1.6,canvas)
        for k in range(3):
            ps=[foot(25*cos(j*pi/16),-57+13*k,18+(18+7*k)*sin(j*pi/16)) for j in range(17)]
            pipe(ps,3,hide,7)
            pipe([a+Vector((0,-2,1)) for a in ps],1,canvas,6)
        for t in (-1,1):
            pipe([foot(t*24,9,65),foot(t*23,18,47),foot(t*25,22,29),foot(t*25,25,16)],1.5,old,7,2)
