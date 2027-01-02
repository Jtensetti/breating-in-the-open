"""211 · The Line Master. Coordinates use the height of the painted plate."""
from form import *
from mathutils import Euler, Matrix

U = 1.12/900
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
        nn=max(1,round((b-a).length/(steps*1.22)))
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

    blue='485667'; dark='2d3849'; twill='526377'; shade='394658'
    tape='c49f71'; wheat='d2b37e'; sand='e1c59b'; linen='ae885f'
    seam='785336'; red='91412a'; edge='b46542'; leather='542d20'; knee='443735'
    brass=mat('Weathered clips','c39056',.63,.37)
    gilt=mat('Brushed edges','ecd2a2',.61,.3)
    steel=mat('Brown bronze','846142',.65,.42)
    reed='929839'; lime='afb94e'; fern='828830'; speck='bec057'
    jaw='efca92'; throat='d8aa70'
    rng=random.Random(211)
    section('Muzzle and throat')
    shape([(612,54,49),(636,48,46),(660,43,43),(695,51,54),(711,58,66)],throat)
    for i in range(5): circle((0,-2,640+i*10),47-i*.2,44+i*.65,1.3,jaw)
    skull=[(683,22,-45,10),(688,45,-71,34),(699,64,-91,53),(710,78,-108,72),
           (723,89,-120,82),(732,94,-125,88),(737,97,-126,91),(744,98,-125,94),
           (754,97,-118,95),(767,94,-105,97),(780,90,-94,95),(798,88,-83,90),
           (814,84,-76,87),(832,78,-69,80),(846,71,-61,71),(858,55,-48,60),
           (867,34,-32,37),(871,15,-18,20),(873,3,-3,4)]
    def head(j,a):
        i=min(int(j),len(skull)-2)
        z,w,lo,hi=[x+(j-i)*(y-x) for x,y in zip(skull[i],skull[i+1])]
        d=cos(a)
        y=lo*spow(d,.86) if d>0 else hi*(-d)
        z+=13*exp(-((j-6)/3.3)**2)*exp(-((acos(cos(a))-.85)/.32)**2)
        return Vector((w*spow(sin(a),.92),y,z))
    def facecolour(j,i):
        if j<6: return (jaw if j>1 else throat) if cos(i*tau/48)>.05 else fern
        if j<9 and cos(i*tau/48)>.05: return ('d7c579','b6be63','96af56')[j-6]
        return fern
    skin([[head(j,i*tau/48) for i in range(48)] for j in range(len(skull))],facecolour,48)
    # Each scute is a shallow faceted domed hexagon fitted to the head.
    def tile(p,t,b,n,c,r=1):
        vv=[p+t*(q*cos(a))+b*(q*sin(a))+n*e for q,e in ((1,-.8),(.68,r*.75)) for a in [tau*i/6 for i in range(6)]]
        vv.append(p+r*n)
        fs=[(0,1,2,3,4,5)]
        for i in range(6):
            k=(i+1)%6; fs+=[(i,k,k+6,i+6),(6+i,6+k,12)]
        mesh([xyz(v) for v in vv],fs,c)
    section('Citrus facial scales')
    for j in [3.1,4,4.87,6.83,7.63,8.33,9.1,9.98,10.8,11.65,12.41,13.2,14.04,14.82,15.63,16.4]:
        count=int(skull[round(j)][1]*tau/(11 if j<6 else 12))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if (y<0 and 25<abs(x)<82 and 765<z<820) or (z<740 and y>25): continue
            if (z>814 and y>0) or (z>843) or (z>745 and y>50): continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 else rng.choice([reed,lime,'b5b550',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['91992f','9ca33c','a4a942','8d922d','919538'])
            tile(v,t*rng.uniform(5.1,6.6),b*rng.uniform(5.4,7),normal,c,1 if j<6 else 1.65)
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.1*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.89*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(16*s,-113,762)
        sph(p,(9,6,8),'b2b65a',12,7,(-.3,0,s*.14))
        sph((s*16,-118,762),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*52,-77,787); e=(0,0,s*.56)
        def eye(x,y,z): return at(p,e,(s*x*.89,y,z))
        sph(p,(30,16,28),'77762a',20,12,e)
        sph(eye(0,-8,0),(25,15,25),'4b2a1c',20,12,e)
        sph(eye(0,-11,0),(21.5,15,21),mat('Amber iris','dc7f10',.1,.22),21,13,e)
        sph(eye(-2,-18,-2),(17.5,9,17.4),mat('Honey iris','ffb813',.16,.22),20,12,e)
        sph(eye(-6,-25,0),(10.5,4.5,12.4),mat('Reptile pupil','301712',.1,.13),18,12,e)
        sph(eye(-8,-28,7),2.6,'fff5d8',10,7)
        sph(eye(-1,-27,4),1.25,'ffe697',8,6)
        for k in range(9):
            u=pi*(1+k/8); x=cos(u)*19; z=sin(u)*16-1
            sph(eye(x,-20,z),(1.2,1.2,1.7),'ffd766',7,4)
        pipe([eye(*v) for v in [(-36,-9,-5),(-29,-14,9),(-18,-11,23),(-3,-8,31),(14,-6,28),(28,-5,15),(35,-1,-1)]],[2,6,8,8,7,5,.5],lime,9,3)
        pipe([eye(*v) for v in [(-30,-10,-3),(-24,-13,11),(-13,-15,21),(3,-14,24),(18,-13,19),(25,-11,8),(29,-6,-2)]],[1,3,3.8,3.8,3.5,2,.8],'d3bd58',7,3)
        pipe([eye(*v) for v in [(-33,-21,-4),(-16,-19,-16),(1,-17,-21),(21,-12,-20),(29,-8,-10),(40,1,-14)]],[1,4,5,5,3,.8],'c3c35b',8,3)
        for k in range(6):
            q=pi*(.15+.13*k); sph(eye(cos(q)*30,-13,30*sin(q)+1),(3.8,2.5,3.8),speck,9,5,e)
    section('Panelled flight cap')
    # The crown is raked forward to leave space for the exposed forehead.
    def cap(j,a,b=0):
        z,r,d,tilt=[(727,96,98,52),(735,103,103,50),(754,105,106,48),(769,102,105,46),
            (782,103,108,41),(799,102,107,38),(828,93,99,29),(852,78,84,19),(871,58,63,8),
            (884,34,39,4),(890,13,16,1),(891,3,4,0)][j]
        return Vector(((r+b)*sin(a),13-(d+b)*cos(a),z+tilt*cos(a)))
    # Raise the front edge sharply above the eyes.
    def hat(j,a,b=0):
        return cap(j,a,b)+Vector((0,0,(1+cos(a))*.5*[51,50,45,38,34,27,17,8,2,0,0,0][j]))
    # Reduce the rear drop so the skull remains visible above the collar.
    def crown(j,a,b=0):
        return hat(j,a,b)+Vector((0,0,(1-cos(a))*.5*[48,45,40,34,27,23,14,7,2,0,0,0][j]))
    rows=[[crown(j,i*tau/44) for i in range(44)] for j in range(12)]
    rows+=[[crown(j,i*tau/44,-9) for i in range(44)] for j in reversed([0,2,4,6,8,10])]
    skin(rows,lambda j,i: twill if j<2 else blue if j<11 else dark,44,True,True)
    for j in [0,2]:
        pts=[crown(j,i*tau/48,1) for i in range(48)]
        pipe(pts,2.4,seam,7,cl=True)
        stitch(pts+[pts[0]],wheat,.9,9)
    for a in [0,pi/3,-pi/3,2*pi/3,-2*pi/3,pi]:
        pipe([crown(j,a,1) for j in range(2,12)],1.9,dark,7,2)
        stitch([crown(j,a+.042,1.8) for j in range(2,11)],tape,.84,8)
    for s in (-1,1):
        ps=[crown(j,s*a,1.5) for j,a in [(2,.95),(4,1.16),(5,1.42),(6,1.73),(6,2.04),(5,2.39),(3,2.64),(2,2.74)]]
        pipe(ps,2,seam,6,3)
        stitch(ps,wheat,.89,8)
    for n in range(-4,5):
        a=n*.296
        sph((96*sin(a),14,794+96*cos(a)),(10,11,10),'939237',13,8)
    section('Peak and leather ear guards')
    rows=[]
    for j in range(6):
        t=j/5
        row=[Vector((x*(82+5*t),-67-18*t-(1-x*x)*(24+25*t),835+13*(1-x*x)-6*t)) for x in [i/16-1 for i in range(33)]]
        rows.append(row+[v+Vector((0,0,9)) for v in reversed(row)])
    skin(rows,red,66)
    pipe(rows[-1][:33],2.3,leather,7)
    pipe(rows[-1][33:],2.1,edge,7)
    stitch([v+Vector((0,0,1.7)) for v in rows[-2][33:]],wheat,.93,6)
    for s in (-1,1):
        rows=[]
        for z,x,y,w in [(669,121,-32,6),(673,122,-33,17),(688,119,-31,30),(718,110,-23,41),
                        (752,103,-13,46),(785,98,-8,45),(796,94,-7,42)]:
            row=[Vector((s*(x-13*t*t+6*t),y+t*w,z-6*t)) for t in (i/7-1 for i in range(15))]
            rows.append(row+[u-Vector((9*s,0,0)) for u in reversed(row)])
        skin(rows,lambda j,i: red if i<14 else leather,30)
        for k in (0,14):
            pipe([row[k] for row in rows],3.7,leather,7,3)
            pipe([row[k]+Vector((1.5*s,0,0)) for row in rows],2,tape,6,3)
            stitch([row[1 if not k else 13]+Vector((1*s,0,0)) for row in rows],wheat,.92)
        p=(s*111,-51,692); e=(0,0,s*.71)
        disc(p,10,10,7,leather,e,14)
        pin(at(p,e,(0,-3,0)),8.7,brass,e)
        pin(at(p,e,(0,-6,0)),5.6,steel,e)
        sph((s*119,-32,666),(5,7,8),steel,12,7)
    def cloth(rows,c,n=36,seed=1):
        def fn(j,a,q=0):
            z,w,d,x,y,u=rows[j]
            phase=7*a+j*1.15+seed
            b=1+u*(sin(phase)+.47*sin(3*a-j*1.36)+.18*sin(2*phase))
            z+=min(w,d)*u*(1.9*sin(a*2+j*1.42)+1.4*cos(a*3-j*.9))
            return Vector((x+(w*b+q)*sin(a),y-(d*b+q)*cos(a),z))
        skin([[fn(j,tau*i/n) for i in range(n)] for j in range(len(rows))],c,n)
        return fn
    section('Quilted sailor jacket')
    torso=cloth([(416,126,97,0,3,.023),(426,126,96,0,3,.029),(445,111,86,0,1,.041),
        (470,91,79,0,0,.03),(492,77,69,0,0,.025),(505,77,69,0,0,.038),
        (517,82,74,0,-1,.026),(528,93,85,0,-4,.029),(546,94,91,0,-7,.025),
        (569,92,88,0,-6,.026),(591,97,81,0,-4,.019),(614,107,68,0,-2,.021),
        (631,102,56,0,0,.022),(644,89,51,0,0,.019),(650,66,45,0,1,.02)],blue,44)
    for j in (0,1):
        ps=[torso(j,tau*i/44,2) for i in range(44)]
        pipe(ps,2.1,dark if not j else seam,7,cl=True)
        if j: stitch(ps+[ps[0]],wheat,.93)
    for s in (-1,1):
        for a in (.35,.84):
            ps=[torso(j,s*a,1.3) for j in range(13)]
            pipe(ps,1.7,dark,7,2)
            stitch([torso(j,s*(a+.028),1.2) for j in range(12)],linen,.8,8)
        ps=[torso(j,a*s,3) for j,a in [(0,.45),(1,.27),(2,.13),(3,.04),(4,0)]]
        pipe(ps,3,shade,7,3)
        stitch(ps,wheat)
    band([torso(j,0,2) for j in range(6,14)],23,6,linen,seam,wheat)
    pipe([torso(j,0,5.1) for j in range(6,14)],1.2,leather,6,2)
    section('Sailor collar')
    for s in (-1,1):
        rows=[]
        for i in range(21):
            a=pi*i/20; h=624+59*sin(a*.58)**.76
            x=79*sin(a)*s; y=-68*cos(a)
            rows.append([Vector((x*u,y*u,h+z)) for u,z in [(1,-37),(1.02,-8),(1,0),(.9,2),(.86,-4),(.85,-33)]])
        skin(rows,blue,6)
        pipe([r[2] for r in rows],6,tape,9,2)
        pipe([r[3] for r in rows],3.7,linen,7,2)
        stitch([r[1] for r in rows],wheat,.88)
    section('Double buckle harness')
    for s in (-1,1):
        ps=[(s*56,-63,510),(s*67,-67,529),(s*70,-76,551),(s*69,-74,575),
            (s*70,-66,607),(s*76,-43,633),(s*77,-19,651),(s*76,5,654),(s*75,31,649),(s*73,53,642)]
        band(ps,21,9,red,leather,edge)
        band([(s*74,39,647),(s*68,59,636),(s*45,74,616),(s*21,84,596),(0,86,583)],24,9,red,leather,edge,(0,1,0))
        buckle((s*70,-75,609),29,19,3,gilt,(0,s*.14,s*.29),False)
        buckle((s*61,-70,526),28,12,2.3,brass,(0,s*.16,s*.24),False)
        blk((s*69,-80,560),(24,10,8),edge,2,(0,0,s*.22))
        pipe([(s*105,-33,598),(s*104,-17,630),(s*103,9,636),(s*103,36,625),(s*107,48,595),(s*104,39,551)],5,tape,8,3)
        stitch([(s*105,-34,600),(s*104,-17,632),(s*103,9,640),(s*104,37,629)],sand)
    band([(-66,-72,600),(-34,-83,601),(0,-87,601),(36,-83,601),(68,-71,600)],14,7,red,leather,tape)
    for s in (-1,1): buckle((s*31,-88,601),13,16,2,brass,(0,0,s*.19),False)
    band([(0,87,538),(0,95,562),(0,88,599)],32,12,red,leather,edge,(0,1,0))
    blk((0,91,599),(39,10,37),red,3)
    for s in (-1,1): stitch([(s*16,97,613),(-s*16,97,585)],sand,.92,6)
    section('Waist belt and pocket')
    shape([(482,80,73),(485,85,76),(512,84,76),(517,80,74)],red,40)
    for z in (485,514): circle((0,0,z),84,76,2,leather,None,40)
    blk((0,-78,500),(110,9,26),red,2)
    buckle((0,-86,500),34,33,3.8,gilt)
    for s in (-1,1):
        band([(s*47,-64,511),(s*64,-64,483),(s*81,-72,451),(s*100,-65,400)],18,8,red,leather,edge)
        buckle((s*102,-70,397),22,20,2.6,brass,(0,-s*.29,s*.32))
        band([(s*99,-65,401),(s*108,-63,363),(s*111,-61,351)],21,7,shade,seam,tape)
        pin((s*108,-68,360),3,brass)
    p=(-68,-54,499); e=(0,-.48,-.73)
    blk(p,(48,30,38),leather,6,e)
    blk(at(p,e,(0,-14,9)),(46,8,19),red,3,e)
    pin(at(p,e,(0,-19,5)),4,brass,e)
    section('Canvas line satchel')
    shape([(422,52,36,0,135),(427,78,49,0,136),(443,90,58,0,137),
           (473,96,58,0,136),(510,93,54,0,134),(538,84,47,0,131),
           (549,66,31,0,129)],tape,32,.67,.033)
    blk((0,136,531),(161,100,29),wheat,13)
    for s in (-1,1):
        ps=[(s*65,164,425),(s*74,178,451),(s*75,177,489),(s*73,171,514),(s*69,160,543)]
        pipe(ps,3.2,linen,7,3)
        stitch([v for v in ps],sand,.9,7)
        band([(s*94,121,459),(s*95,142,462),(s*89,167,469),(s*75,177,473)],12,5,linen,seam,wheat,(s,0,0))
        pipe([(s*83,126,544),(s*92,144,522),(s*101,143,501)],3.3,linen,7,3)
        pin((s*99,130,518),5,steel,(0,0,s*pi*.5))
    rows=[]
    for j in range(13):
        t=j/6-1
        rows.append([Vector((t*x,y-17*t*t,z+(13 if z<510 else -5)*abs(t)**1.8)) for x,y,z in [(71,166,520),(72,187,492),(72,202,489),(72,205,494),(69,195,529),(68,177,542),(70,153,548),(65,153,531)]])
    skin(rows,wheat,8)
    pipe([row[2] for row in rows],2.7,seam,7,2)
    stitch([row[3] for row in rows],sand,.93)
    band([(0,188,444),(0,198,469),(0,204,491),(0,202,505)],18,8,red,leather,tape,(0,1,0))
    buckle((0,212,484),21,31,2.8,brass,(0,0,pi))
    pin((0,202,462),4,brass)
    for s in (-1,1):
        stitch([(s*25,196,513),(-s*25,192,533)],linen,1,8)
    section('Ballooned trouser seat')
    shape([(258,41,53,0,12),(277,87,81,0,17),(306,116,100,0,14),(337,126,108,0,10),
        (374,127,99,0,9),(414,115,91,0,5),(457,89,70)],blue,40,wr=.032)
    section('Leather seat panel')
    rows=[]
    for z,w,d in [(253,60,86),(266,81,99),(295,98,119),(325,101,128),(352,99,124),(375,96,118)]:
        row=[Vector((w*t,d-19*t*t, z+12*t*t)) for t in (i/10-1 for i in range(21))]
        rows.append(row+[a-Vector((0,39,0)) for a in reversed(row)])
    skin(rows,knee,42)
    for k in (0,10,20):
        pipe([row[k] for row in rows],2,seam if k!=10 else leather,7,3)
        stitch([row[k]+Vector((0,2,0)) for row in rows],tape,.8)
    pipe(rows[-1][:21],2,seam)
    stitch([a-Vector((0,-1,5)) for a in rows[-1][:21]],tape,.8)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        def suit(rows): return cloth([(z,w,d,x*s,y,u) for z,w,d,x,y,u in rows],blue,32,s*.64)
        section(side+' rolled sleeve')
        sleeve=suit([(446,26,34,170,-14,.02),(461,31,37,167,-11,.034),(474,38,44,160,-6,.053),
          (487,42,45,156,-3,.061),(497,39,43,153,-1,.067),(509,35,39,146,0,.043),(522,43,46,141,1,.057),
          (532,38,43,137,2,.043),(547,42,47,131,3,.061),(561,39,46,125,4,.048),
          (579,42,48,116,3,.044),(603,42,47,104,4,.04),(624,31,36,99,4,.025),(634,19,23,98,3,.02)])
        for a in [.19,1.52,3.33]:
            pipe([sleeve(j,s*a,1.5) for j in range(2,13)],1.26,shade,6,2)
            stitch([sleeve(j,s*(a+.06),1.2) for j in range(2,13)],linen,.7,9)
        for j in (2,9):
            ps=[sleeve(j,i*tau/32,2) for i in range(32)]
            pipe(ps,1.8,dark,7,cl=True)
            stitch(ps+[ps[0]],wheat,.81)
        p=(s*171,-15,445); e=(0,-s*.44,0)
        shape([(-22,30,31),(-20,34,37),(5,35,38),(11,32,36),(22,32,35)],lambda j,i: tape if j<3 else dark,22,p=p,e=e)
        for z in (-19,-6,9,20): circle(at(p,e,(0,0,z)),33,37,1.9,linen if z<20 else shade,e)
        blk(at(p,e,(s*20,-31,0)),(17,9,26),linen,3,e)
        pin(at(p,e,(s*20,-36,3)),6,brass,e)
        section(side+' climbing hand')
        shape([(361,16,19,192*s,-30),(369,23,27,191*s,-29),(387,23,26,190*s,-25),
              (401,18,21,186*s,-22),(429,18,20,177*s,-17),(447,21,22,171*s,-14)],reed,20)
        for j in range(3):
            y=-46+j*17; x=(190+8*sin(j*pi/2))*s; z=[320,307,314][j]
            ps=[(x,y,382),(x+s*6,y-2,360),(x+s*8,y-2,z+20),(x-s*2,y-4,z+5),(x-s*8,y-7,z)]
            pipe(ps,[11,11.3,9,8,6.6],lime,10,3)
            for k in (1,2):
                sph(ps[k],(10,9,11),reed,10,6)
            sph(ps[-1],(7,7,9),throat,10,6,(0,s*.65,0))
        pipe([(s*179,-37,387),(s*172,-54,373),(s*164,-57,354),(s*165,-56,345)],[13,10,9,7],lime,10,3)
        sph((s*165,-58,345),(7,6,9),throat,10,6)
        for j in range(5):
            for i in range(-2,3):
                x=i*6+(j%2)*2
                sph((s*(181+2*j+x),-38-j*2+x*x/40,419-j*7),(4.1,3.3,4),rng.choice([reed,lime,speck]),7,4)
        section(side+' pleated trousers')
        leg=suit([(135,38,42,72,1,.026),(156,41,46,72,1,.03),(169,60,61,72,2,.057),
             (183,69,72,71,3,.055),(202,74,77,71,2,.064),(224,79,85,73,-1,.078),
             (249,88,89,79,-3,.061),(275,91,92,79,-3,.057),(301,87,92,77,-1,.051),
             (334,82,91,72,1,.056),(364,78,87,68,1,.045),(397,70,82,62,1,.045),
             (426,67,75,59,2,.037),(448,57,65,56,1,.024)])
        for a in (-.6,.38,.99,1.65,2.1,2.68):
            ps=[leg(j,a*s,2.35) for j in range(4,13)]
            pipe(ps,2.95,dark,7,2)
            stitch([leg(j,(a+.046)*s,2.6) for j in range(4,13)],linen,.75)
        ps=[leg(j,a*s,4) for j,a in [(11,.68),(11,.99),(10,1.42),(10,1.84),(10,2.13),(11,2.46)]]
        band(ps,16,9,shade,seam,tape,(s,0,0))
        section(side+' quilted knee')
        rows=[]
        for j,w in [(2,.48),(3,.56),(4,.58),(5,.56),(6,.51)]:
            row=[leg(j,(t*w+.1)*s,6)+Vector((0,0,10*(1-t*t)*(j-4)*.5)) for t in (i/8-1 for i in range(17))]
            rows.append(row+[a+Vector((0,16,0)) for a in reversed(row)])
        skin(rows,knee,34)
        border=rows[0][:17]+[row[16] for row in rows[1:4]]+rows[-1][16::-1]+[rows[k][0] for k in [3,2,1]]
        pipe(border,2,seam,6,cl=True)
        stitch([a+Vector((0,-2,0)) for a in border],tape,.91)
        for k in (1,-1):
            ps=[rows[j][8+3*k*(j-2)] for j in range(5)]
            stitch([a+Vector((0,-1.7,0)) for a in ps],linen,.83,7)
        section(side+' puttees')
        shape([(45,31,31,s*72,1),(57,30,36,s*72,1),(80,27,34,s*72,1),(116,31,37,s*72,1),
               (145,36,40,s*72,1),(165,40,44,s*72,1)],linen,24,wr=.02,f=13)
        for j in range(7):
            p=(72*s,0,57+j*12.7); r=29+abs(j-2)*1.62; e=(.08*sin(j),s*.17*cos(j*2.7),0)
            shape([(-8,r-2,r+4),(-6,r+2,r+8),(5,r+2,r+7),(8,r,r+6)],tape,18,wr=.028,f=9,p=p,e=e)
            circle(at(p,e,(0,0,6)),r+1,r+6,1.4,seam,e,18)
        p=(s*72,0,140)
        for z in (133,146): circle((s*72,0,z),39,44,2,leather)
        shape([(133,39,44),(146,39,44)],red,24,p=(s*72,0,0))
        band([(s*103,-6,78),(s*107,-10,106),(s*113,-6,145),(s*112,-4,159)],13,5,red,leather,tape,(s,0,0))
        for z,x in [(141,117),(84,108)]: pin((s*x,-7,z),5.8,brass,(0,0,s*pi/2))
        section(side+' open shoe')
        p=(s*74,0,0); e=(0,0,s*.2)
        def foot(x,y,z): return at(p,e,(x,y,z))
        shape([(0,33,45,0,-10),(5,36,48,0,-9),(13,36,47,0,-9),(19,34,44,0,-10)],knee,24,.68,p=p,e=e)
        shape([(9,34,40,0,-4),(18,36,45,0,-6),(32,34,41),(46,30,33),(58,29,30)],knee,24,.84,p=p,e=e)
        circle(foot(0,-8,7),36,49,1.9,seam,e)
        for k in (-1,0,1):
            length=103-17*abs(k)
            ps=[foot(k*18,-16,18),foot(k*22,-40,21),foot(k*27,-length*.77,15),foot(k*33,-length,10)]
            pipe(ps,[15,16,12,9],reed,12,3)
            sph(ps[2],(12,13,12),lime,12,7,e)
            sph(ps[-1],(9,12,9),lime,12,7,e)
            sph(foot(k*34,-length-8,9),(6.1,9,6.3),throat,11,6,e)
            for u in (-2,1):
                pipe([foot(k*27+11*cos(a*pi/10),-length*.77+u*3,15+11*sin(a*pi/10)) for a in range(11)],1.3,speck,5)
        for y in (-37,-17):
            ps=[foot(36*cos(a*pi/20),y,10+(27 if y<-25 else 36)*sin(a*pi/20)) for a in range(21)]
            pipe(ps,6.5,knee,8)
            stitch([a+Vector((0,-6.5,0)) for a in ps],wheat,.83,8)
    section('Tail socket and upward coil')
    shape([(348,33,27,0,105),(371,41,33,0,106),(386,37,34,0,101),(419,30,19,0,92)],shade,24)
    circle((0,106,354),34,29,2.4,seam)
    ps=[Vector(v) for v in [(0,103,377),(1,132,363),(-1,152,349),(-6,172,334),(-11,191,326)]]
    radii=[25,24,21,18,16]
    for i in range(76):
        a=-3.11+i*.116; r=50*exp(-i*.023)
        ps.append(Vector((-22+.9*r*sin(a),211-.94*r*sin(a),372+r*cos(a))))
        radii.append(13.4*exp(-i*.019))
    pipe(ps,radii,reed,16)
    for i in range(2,len(ps)-1,3):
        u=(ps[i+1]-ps[i-1]).normalized()
        v=u.cross(Vector((.82,-.67,0))).normalized(); w=u.cross(v)
        r=radii[i]
        for j in range(7):
            a=(j+i*.27)*tau/7; d=v*cos(a)+w*sin(a)
            tile(ps[i]+d*(r*.986),u*r*.39,u.cross(d)*r*.35,d,rng.choice([lime,fern,speck,reed]),r*.107)
    sph(ps[-1],radii[-1],lime)
