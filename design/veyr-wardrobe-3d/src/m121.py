"""121 · The Dance in Oruun. Local dimensions are in the scale of the wardrobe plate."""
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
    skin='bd754f'
    bronze='91482e'
    brows='2f1e1b'
    lip='963d2f'
    hair='21191b'
    strand='362422'
    sheen='5d3a2a'
    # Anatomical profiles are defined relative to the chin.
    def p(x,y,h):return (x,y,z+h)
    section('Portrait')
    loft([(z-.115,.068,.071,0,.01),(z-.03,.056,.063,0,.012),(z+.026,.062,.072,0,.018),(z+.086,.077,.081,0,.019)],skin)
    profile=[(0,.026,-.087,-.034),(.007,.041,-.1,.005),(.023,.061,-.106,.039),(.047,.074,-.102,.067),(.072,.086,-.101,.093),(.095,.092,-.102,.111),(.115,.094,-.095,.12),(.132,.093,-.095,.123),(.148,.095,-.103,.122),(.164,.096,-.101,.117),(.19,.094,-.093,.108),(.211,.082,-.078,.092),(.231,.057,-.054,.068),(.244,.019,-.017,.041),(.245,.002,.003,.022)]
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
    tip=-.131
    loft([(z+h,w,d,0,y) for h,w,d,y in [(.071,.006,.007,-.103),(.077,.015,.013,-.106),(.085,.019,.016,tip+.016),(.091,.018,.017,tip+.017),(.105,.012,.014,-.106),(.132,.011,.01,-.098),(.153,.016,.009,-.092)]],skin,24)
    for s in [-1,1]:
        ball(p(.012*s,-.113,.081),(.01,.012,.0085),skin,n=12,m=7)
        ball(p(.012*s,-.122,.079),(.0048,.0022,.0027),'522a25',10,6)
        # Eye shaped to follow the plane of the cheek
        def eye(u,v):
            x=.014+.052*u
            y=-.099+.018*u-.0075*sin(pi*u)*sin(pi*v)
            h=.119+.004*u+(.0125)*sin(pi*u)**.8*(2*v-1)
            return p(s*x,y,h)
        face_grid(eye,18,6,'f9d8b7')
        centre=Vector(eye(.45,.5))
        for r,dep,color in [(.011,-.0002,'311f19'),(.0084,-.0017,'9b6634'),(.0057,-.0031,'231519')]:
            ball(centre+Vector((0,dep,.0002)),(r,.0033,r),color,16,8,rot=(0,0,.27*s))
        ball(centre+Vector((-.0032,-.006,.003)),.00225,'fff8df',n=10,m=6)
        for side in [0,1]:
            tube([eye(i/20,side) for i in range(21)],[.001+(.0027 if side else .0012)*sin(i*pi/20) for i in range(21)],'321d20' if side else bronze,7)
        curve([p(s*x,y,h) for x,y,h in [(.013,-.103,.143),(.029,-.103,.147),(.051,-.094,.151),(.076,-.073,.143)]],[.003,.0061,.0044,.001],brows)
        # Inlaid cheek markings
        for i in range(2):
            curve([p(s*.043,-.102,.092-.012*i),p(s*.059,-.091,.097-.011*i),p(s*.074,-.075,.106-.01*i)],[.0005,.00255,.00105],'ffecc7',6)
        # Thin ear blade and rim
        def ep(u,v):
            return p(s*(.084+.139*u),-.004+.044*u-.016*sin(pi*v)+.009*sin(tau*v),.058+.034*u+.065*(1-u)**1.23*v+.009*sin(u*pi))
        face_grid(ep,18,7,skin)
        for t in (0,1,.62):
            tube([ep(j/15,t) for j in range(16)],[.0096*(1-j/16)**.74 for j in range(16)],bronze if t==.62 else 'cf8357',8)
        ball(p(s*.095,-.007,.085),(.012,.012,.026),skin)
    def lips(u,v):
        x=(u-.5)*.084
        h=.049+(.005)*(2*u-1)**2+(.009*(2*v-1)+.003*abs(sin(tau*u)))*sin(pi*u)
        return p(x,-.098-.011*sin(pi*u)-.004*sin(pi*v)*sin(pi*u),h)
    face_grid(lips,20,6,lip)
    tube([lips(i/18,.51) for i in range(19)],.00135,'4a201c',6)
    return skin


def build():
    green,shade,light='304333','1c2b24','41553f'
    straw,reed,gilt='c59356','926138','e7b666'
    gold=mat('Burnished gold','e6ac59',.6,.32)
    jade=mat('Willowmere jade','468367',.12,.21)
    rust,red,darkred='a8412e','d95a32','762b22'
    leather,walnut,bright,black='613926','41251d','855134','231619'
    hair,strand,sheen='21191b','362422','533427'
    skin=portrait(790*U)
    section('Pinned chignon')
    ball3((0,6,856),(48,42,44),hair,26,16)
    ball3((0,24,836),(45,38,35),hair,24,16)
    ball3((0,58,810),(40,31,32),hair,22,12)
    for i in range(11):
        a=tau*i/11
        path=[(39*sin(a),43,809+31*cos(a)),(40*sin(a+.45),73,804+26*cos(a+.45)),(24*sin(a+.99),95,802+18*cos(a+.99)),(9*sin(a+1.3),99,804+8*cos(a+1.3))]
        sweep(path,[9,10,9,4],strand if i%3==0 else hair,8)
        sweep([(x,y+6,z) for x,y,z in path],[1.3,1.8,1.6,.45],sheen,5)
    for s in (-1,1):
        for i in range(6):
            f=i/5
            path=[(s*3,-39+17*f,881+16*f),(s*16,-44+12*f,880+17*f),(s*35,-35+8*f,868+17*f),
                  (s*47,-14,854+17*f),(s*49,13,841+9*f),(s*39,54,832+3*f),(s*14,68,805)]
            sweep(path,[6,9,10,10,9,8,3],hair if i%3 else strand,9)
            sweep([(x+s*4,y-4,z+5) for x,y,z in path],[.3,.96,1.1,1.2,1.3,.8,.2],sheen,5)
        for i in range(2):
            sweep([(s*x,y+12*i,z+5*i) for x,y,z in [(42,-28,857),(47,-26,844),(44,-29,827),(51,-18,808),(47,-14,792),(55,-9,777),(50,-5,758)]],
               [5,4,3.8,2.7,2.1,1.7,.32],strand if i else hair,8)
        section('Gold drops')
        ball3((s*48,-10,824),3.7,gold,10,7)
        sweep([(s*48,-10,823),(s*47,-13,816),(s*48,-11,805)],.9,gilt,5)
        ball3((s*48,-11,804),(2.6,2.7,5),gold,10,6)
        section('Pinned chignon')
    section('Flax sun hat')
    def hat(a,r,d=0):
        return Vector((133*sin(a)*r,-130*cos(a)*r+6,891-39*r*r+40*r*cos(a)+10*r*r*sin(a)**4+d))
    grid([[hat(j*tau/64,r,d) for j in range(64)] for d in (-1.9,1.9) for r in
           ([.11,.25,.41,.53,.66,.8,.91,1] if d<0 else [1,.91,.8,.66,.53,.41,.25,.11])],
           lambda i,j: straw if i>7 else 'b17d43',True,False)
    for r in [.48,.63,.76,.89,1]:
        cord([hat(j*tau/64,r,1.9) for j in range(64)],1.0,reed,5,True)
        cord([hat(j*tau/64,r,-1.9) for j in range(64)],.78,reed,5,True)
    for j in range(20):
        a=tau*j/20
        cord([hat(a+.08*k/6,.39+.6*k/6,1.96) for k in range(7)],.74,gilt,5)
        cord([hat(a+.08*k/6,.39+.6*k/6,-1.96) for k in range(7)],.8,reed,5)
        cord([hat(a+k*.042,.999) for k in range(4)],2.8,rust,7)
    cord([hat(j*tau/64,1) for j in range(64)],2.3,reed,6,True)
    rows3([(860,51,54,0,8),(880,58,59,0,6),(901,50,53,0,6),(912,30,31,0,6),(916,4,6,0,8)],straw,40)
    for r,z in [(18,914),(26,912),(33,908),(39,904)]:
        binding((0,8,z),r,r+1,.87,reed)
    section('Windblown hat sash')
    for i in range(5):
        cord([((59-i*.88)*sin(a),7-(60-i*.85)*cos(a),872+i*5+14*cos(a)+2*sin(2*a+.94*i))
              for a in [j*tau/52 for j in range(52)]],4.6,[darkred,rust,'b94931',rust,darkred][i],8,True)
    ball3((20,64,874),(13,14,12),rust)
    for i in range(2):
        def ribbon(t,u):
            return Vector((20+14*t+8*sin(t*7+i)+u*(9+3*i),66+74*sin(min(1,t*3.4)*pi/2)+4*sin(t*12+u*2)+7*i,
                875-(209-34*i)*t+(6*u+2*sin(13*u))*t**6))
        rows=[[ribbon(k/24,j/5-1) for j in range(11)] for k in range(25)]
        grid(rows,rust if not i else 'b6422e',False)
        for j in [0,5,10]:
            cord([r[j] for r in rows],1.18,darkred if j else red,6)
    for s in (-1,1):
        side='Left' if s==1 else 'Right'
        section(side+' leg')
        rows3([(288,24,29,59*s,-7),(314,27,34,58*s,-8),(340,29,36,55*s,-7),
          (370,35,43,54*s,-6),(405,41,52,52*s,-3),(443,46,61,49*s,4),
          (468,46,65,46*s,5),(497,39,48,44*s,5),(516,24,30,40*s,3)],skin,28)
        section(side+' riding boot')
        boot=[(32,18,23,60,8),(44,21,30,60,4),(61,20,25,60,3),
              (72,21,24,60,3),(80,18,19,60,4),(88,20,22,60,5),
              (99,17,19,59,5),(116,18,20,59,4),(147,23,25,58,4),
              (183,29,31,57,3),(209,31,33,56,1),(232,30,30,55,0),(244,28,28,54,0),(251,31,34,54,-3),(260,28,32,55,-5),(272,30,34,56,-8),(284,28,35,57,-8),(310,31,37,58,-8),(319,32,38,58,-8)]
        boot=[(z,x,y,s*d,e) for z,x,y,d,e in boot]
        rows3(boot,leather,24,5,.021)
        def bp(a,z,h=0): return surface(boot,s*a,z,h)
        for z,r,c in [(312,1.5,bright),(318,3.1,walnut),(320,1.18,straw)]:
            x,y,d,e=params(boot,z)
            binding((d,e,z),x,y,r,c)
        cord([bp(pi,z,.9) for z,*_ in boot],1.26,bright,6)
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
        def strap(a,h=0):
            return bp(a,63-10*sin(a)+h,2.4)
        grid([[strap(tau*i/28,h) for i in range(28)] for h in [-6,0,6]],bright,True,False)
        for h in [-6,6]:
            cord([strap(tau*i/28,h) for i in range(28)],1.16,walnut,6,True)
        cord([strap(a,h) for a,h in [(.42,-7),(1.2,-7),(1.2,7),(.42,7)]],1.6,gold,6,True)
        for z in [87,103,133,239,258]:
            sweep([bp(-1.5,z+6),bp(-.3,z-3),bp(.52,z+2),bp(1.7,z-5)],[1.1,3.8,3.1,.7],leather)
    section('Split dance coat')
    skirt=[(15,154,136,0,18),(110,146,130,0,17),(217,132,123,0,15),(325,118,108,0,8),
           (423,106,94,0,5),(479,101,83,0,4),(520,87,68,0,3),(553,64,55,0,2),(570,58,50,0,2)]
    def skirt_p(s,t,v,h=0):
        # The front crossing follows the left thigh, the rear slit is centred.
        offset=.52*(1-v)**.66*max(0,min(1,(.85-v)*9))
        start=.535+s*offset if s==1 else offset-.535
        start-=(.02 if s>0 else .21)*v**5
        end=pi-.34*(1-v)**1.37
        a=s*(start+(end-start)*t)
        if s>0:
            a+=.18*sin(pi*v)
        else:
            a-=.17*sin(pi*v)
        b=70+24*cos(t*tau+.15)-18*sin(t*pi)+9*cos(3*tau*t+s*.3)
        z=b+(562-b)*v
        fold=(1-v*.69)*(9.4*sin(a*12-v*2)+2.5*sin(a*24+v)+3.6*sin(a*6))
        if s<0: fold+=4*sin(a*4+v*18)*sin(v*pi)
        return Vector(surface(skirt,a,z,h+fold))
    # A darker hanging lining closes the rear vent.
    grid([[surface(skirt,pi-.58+1.16*j/28,z,-13+5*sin(j*.91)) for j in range(29)] for z in [77,156,312,404,489,534]],shade,False)
    for s in (-1,1):
        section('Split dance coat')
        def cloth(t,v,h=0): return skirt_p(s,t,v,h)
        rows=[[cloth(j/56,i/23) for j in range(57)] for i in range(24)]
        grid(rows,green,False)
        for t in (0,1):
            bound=[cloth(t,i/40) for i in range(41)]
            cord(bound,3.36,shade)
            cord([cloth(t,i/40,2.5) for i in range(41)],1.65,gilt)
            d=1-2*t
            cord([cloth(t+d*.043,i/40,1.6) for i in range(41)],1.24,straw,5)
            grid([bound,[cloth(t,i/40,-6) for i in range(41)]],shade,False)
        for v,r,c in [(0,2.9,reed),(.007,1.4,gilt),(.022,1.1,straw)]:
            cord([cloth(j/80,v,1.45) for j in range(81)],r,c,6)
        for u in [.016]:
            def ivy(v): return cloth(u+.005*sin(v*28),v,2.2)
            cord([ivy(i/50) for i in range(51)],1.25,gilt,5)
            for i in range(19):
                v=.028+.047*i
                leaf(ivy(v),cloth(.037 if i%2 else .003,v+.048,2.7),2.8,gilt,
                     (0,-1.7,1),(s*.4,-1,0))
        section('Poppy embroidery')
        def silk(t,v,h=2.65):
            return cloth(1-t,v,h)
        def stem(t,v): return silk(.142+.019*sin(7*v)+t,v)
        cord([stem(0,i*.018+.071) for i in range(33)],1.65,straw,6)
        for i in range(12):
            v=.094+.037*i
            d=(-1)**i
            p=stem(0,v)
            q=stem(.064*d,v+.088)
            sweep([p,stem(.023*d,v+.053),q],[1.45,1.12,.52],gilt,5)
            for u in [.20,.45,.69]:
                leaf(stem(.04*u*d,v+.06*u),stem((.034+.026*u)*d,v+.056*u+.047),
                     3.95,straw,(0,1.7,1),(s*.4,1,0))
        for t,v in [(.227,.76),(.095,.72),(.236,.37)]:
            sweep([stem(0,v-.16),silk(t*.8+.034,v-.053),silk(t,v)],1.34,gilt,6)
            leaf(silk(t,v-.024),silk(t+.012,v+.026),7.3,red,(0,4.2,0),(s*.4,1,0),.7)
            ball3(silk(t,v-.014),5.9,'7b7341',10,6)
        centre=silk(.157,.575,6)
        normal=Vector((s*.58,.84,.06)).normalized()
        right=Vector((.84,-s*.58,0))
        for i in range(9):
            a=tau*i/9
            direction=right*sin(a)+Vector((0,0,cos(a)))
            leaf(centre,centre+direction*(33+3*sin(i))+normal*2,12.7,
                 ['d4522c','c44328','db5d34'][i%3],normal*6,normal,.39)
        ball3(centre+normal*6,10.2,darkred)
        for i in range(11):
            a=tau*i/11
            ball3(centre+normal*12+right*7*sin(a)+Vector((0,0,7*cos(a))),1.84,gold,8,5)
    section('Wrapped bodice')
    bod=[(548,64,55,0,1),(565,58,52,0,1),(581,58,52,0,1),(599,60,55,0,1),
         (620,66,60,0,-1),(638,75,68,0,-6),(660,81,73,0,-11),(679,84,71,0,-10),
         (698,87,64,0,-5),(719,92,55,0,0),(732,90,49,0,2),(743,68,42,0,3),
         (752,44,37,0,3),(759,32,34,0,4)]
    def bp(a,z,h=0):
        x,y,z=surface(bod,a,z,h)
        if cos(a)>.05: y+=exp(-((z-666)/40)**2)*(8*exp(-(x/13)**2)-7*exp(-((abs(x)-32)/23)**2))
        return Vector((x,y,z))
    grid([[bp(j*tau/56,z,-3) for j in range(56)] for z,*_ in bod],lambda i,j: skin if i>3 else shade)
    for s in (-1,1):
        section('Wrapped bodice')
        edges=[-.81,-.73,-.62,-.42,-.09,.18,.39,.49,.56,.63,.66,.72,.92,1.08]
        if s<0: edges[:5]=[.7,.54,.39,.21,.03]
        def wrap(i,t,h=0):
            a=edges[i]+(pi-edges[i])*t
            z=bod[i][0]
            return bp(a*s,z,h+1.28*sin(21*t+.031*z)+2*sin(t*9+.02*z))
        panel=[[wrap(i,j/42) for j in range(43)] for i in range(len(bod))]
        grid(panel,green,False)
        for t,r,c in [(0,3.4,shade),(.002,1.56,gilt),(.053,1.17,straw)]:
            cord([wrap(i,t,2.4 if t else 0) for i in range(len(bod))],r,c,6)
        for i in range(4,12):
            leaf(wrap(i,.021,2.2),wrap(i+1,.046 if i%2 else .01,2.2),3.12,gilt,(0,-2,0),(s*.4,-1,0))
        for j in (0,1):
            cord([wrap(i,.44+.06*j,1.44) for i in range(8,13)],1.35,gilt)
        section('Jade necklace')
        necklace=[(s*x,y,z) for x,y,z in [(0,-63,727),(15,-59,732),(28,-45,740),(36,-23,748),(32,6,757),(17,30,762),(0,33,763)]]
        sweep(necklace,2.3,walnut)
        for p,q in zip(necklace,necklace[1:]):
            for f in (.15,.58):
                ball3(Vector(p).lerp(Vector(q),f),2.76,gold,8,5)
        side='Left' if s>0 else 'Right'
        section(side+' arm')
        hand(s*143*U,-38*U,463*U,s,skin)
        rows3([(458,10,12,s*143,-38),(473,11,13,s*142,-36),(494,13,16,s*136,-31),
          (523,17,18,s*125,-19),(548,20,20,s*116,-9),(562,20,21,s*111,-6),(590,18,23,s*103,1)],skin)
        section(side+' gathered sleeve')
        sleeve=[(543,23,26,116,-8),(557,25,26,112,-5),(578,22,22,108,-1),(592,21,24,106,0),
            (602,30,31,104,4),(613,27,29,101,6),(621,30,32,99,5),(636,27,31,96,6),
            (650,27,28,92,5),(674,26,31,88,3),(699,29,33,84,2),(715,25,31,82,2),
            (731,18,24,80,2),(737,7,11,78,2)]
        sleeve=[(z,w,d,x*s,y) for z,w,d,x,y in sleeve]
        def sp(a,z,h=0): return Vector(surface(sleeve,a*s,z,h))
        rows=[]
        for i,(z,*_) in enumerate(sleeve):
            row=[]
            for j in range(36):
                a=tau*j/36
                p=sp(a,z,1.35*sin(8*a+.024*z))
                p.z+=(5*sin(2*a+.13*z) if i in range(4,8) else 0)+max(0,cos(a))**4*23*max(0,1-i*.5)
                row.append(p)
            rows.append(row)
        grid(rows,green)
        cord(rows[0],2.2,straw,6,True)
        for z,r,c in [(584,3,red),(589,4,darkred),(593,2.4,rust),(621,2.6,straw)]:
            cord([sp(a,z+3.4*sin(2*a+.13*z),2) for a in [tau*i/36 for i in range(36)]],r,c,7,True)
        for d in (-1,1):
            sweep([sp(d*.06,588,2),sp(d*.38,567,2),sp(d*1.14,546,2)],1.75,gilt)
            for i in range(3):
                leaf(sp(d*(.42+.33*i),621,3),sp(d*(.09+.33*i),644,2),3.46,gilt,(0,-2,0),(s*.4,-1,0))
                leaf(sp(d*(.3+.32*i),581-7*i,2),sp(d*(.68+.34*i),570-8*i,2),3.1,straw)
    section('Jade necklace')
    ball3((0,-62,720),(8,5,11),gold)
    ball3((0,-65,720),(7,5,9),jade)
    section('Knotted waist sash')
    def belt(a,z,h=0):
        r=62+.38*(571-z)
        return Vector(((r+h)*sin(a),1-(r-8+h)*cos(a),z-4*cos(a)))
    grid([[belt(tau*j/52,z,r) for j in range(52)] for z,r in
        [(544,2),(549,4),(556,1),(563,3),(573,2),(583,3),(590,2)]],rust)
    for z in [552,561,578,587]:
        cord([belt(a,z+5*sin(2*a+z*.074),4) for a in [tau*j/52 for j in range(52)]],
             3.43,darkred if z==561 else 'b85333',7,True)
    grid([[belt(tau*j/52,z,6) for j in range(52)] for z in [555,574]],walnut,True,False)
    for z in [555,574]:
        cord([belt(tau*j/52,z,7) for j in range(52)],1.26,gold,6,True)
    for i in range(20):ball3(belt(i*tau/20,566,7),2.23,gold,8,5)
    section('Chased buckle')
    ball3((7,-68,561),(26,8,19),gold,24,10)
    ball3((7,-73,561),(21,5,15),reed,20,8)
    for i in range(8):
        a=tau*i/8
        leaf((7,-79,561),(7+18*sin(a),-76,561+13*cos(a)),3.7,gold,(0,-1,0))
    ball3((7,-80,561),4.3,gilt)
    section('Hip cords and tassels')
    for s in [-1,1]:
        path=[]
        for j in range(25):
            t=j/24
            a=s*(.6+t*2.15)
            z=551-48*sin(pi*t)
            path.append(Vector(surface(skirt,a,z,7+2.6*cos(a*8))))
        cord(path,3.2,reed)
        cord([p+Vector((0,0,2)) for p in path],1.53,gilt)
    for i,(x,end,c) in enumerate([(-38,437,straw),(-63,365,gilt),(-50,316,rust)]):
        p=Vector((x,-108,end))
        sweep([(-36,-67,549),(-42-i*3,-84,516),(x,-98,466),p],2.55,c)
        ball3(p,6.45,gold,10,7)
        ball3(p+Vector((0,0,-7)),5.4,rust,10,6)
        for j in range(7):
            a=tau*j/7
            sweep([p+Vector((0,0,-9)),p+Vector((4*sin(a),4*cos(a),-19)),
                  p+Vector((7*sin(a)+4*i,7*cos(a)-4,-48-10*i+4*sin(3*a)))],[1.65,2.43,1.34],c,5)
