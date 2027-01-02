"""723 · On the Way to the Paddock.

Foxfolk child in a fully buttoned Stormkin wool coat.
The default build follows the plate. Pass raised_cuffs=True to turn up both
deep boot cuffs for the tall-grass fitting study. The boot shafts remain
separate from the gathered trouser legs and the boot cuffs in either case."""
from form import *

U = 1.19 / 913
def pt(p):
    return tuple(i*U for i in p)
def ball3(p,r,c,n=14,m=8,rot=None):
    ball(pt(p), pt(r) if isinstance(r,(tuple,list)) else r*U,c,n,m,rot)
def radii(r):
    return [v*U for v in r] if isinstance(r,(tuple,list)) else r*U
def cord(p,r,c,n=7,loop=False):
    tube([pt(v) for v in p],radii(r),c,n,closed=loop)
def sweep(p,r,c,n=7,k=3):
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

def stitches(points,col,r=1.05,step=12):
    path=[Vector(v) for v in points]
    for a,b in zip(path,path[1:]):
        n=max(1,round((b-a).length/step))
        for i in range(n):
            cord([a.lerp(b,(i+.08)/n),a.lerp(b,(i+.72)/n)],r,col,5)

def build(raised_cuffs=False):
    orange,apricot,copper,rust='c75824','dd732e','ae411d','81311c'
    chocolate,walnut,leather,sole='42211c','5a2c20','70412d','30201e'
    tawny,suede='945934','ae7040'
    cream,flax,ivory='f5d9b1','dab080','fff2dc'
    blue,slate,binding_blue='495678','394361','607091'
    olive,moss,piping,lichen='655e32','514e2a','817241','92804d'
    ribbon,red,wine='a63d28','c65b34','77291c'
    gold=mat('Honey brass','e0a14d',.54,.31)
    thread='efbd68'
    ink=mat('Nose and claws','26191a',.03,.22)
    rng=random.Random(723)

    section('Gathered blue trousers')
    rows3([(307,41,49,0,4),(326,82,75,0,4),(362,95,84,0,5),(414,74,60,0,4)],blue,36,9,.03)
    for s in (-1,1):
        side='Right' if s<0 else 'Left'
        leg=[(132,27,30,55,1),(151,31,34,55,2),(167,34,37,55,2),(179,33,38,55,2),
             (189,34,36,55,1),(196,39,39,55,0),(208,47,45,56,-1),(223,54,49,58,-3),
             (239,56,52,60,-6),(258,54,54,59,-7),(277,53,55,58,-5),(296,52,60,55,-1),
             (324,54,63,53,2),(354,54,64,51,5),(386,46,54,46,5),(406,35,43,43,5)]
        leg=[(z,w,d,x*s,y) for z,w,d,x,y in leg]
        def lp(a,z,h=0):
            if raised_cuffs: h-=6*max(0,min(1,(210-z)/16))
            p=Vector(surface(leg,s*a,z,h))
            f=exp(-((z-218)/53)**2)
            v=(2+2.2*f)*sin(9*a+.028*z)+1.4*cos(6*a-.046*z)+f*1.9*sin(4*a+.081*z)
            return p+Vector((s*sin(a)*v,-cos(a)*v,f*(6*sin(3*a+.084*z)+2*sin(7*a+.04*z))))
        grid([[lp(j*tau/44,z) for j in range(44)] for z,*_ in leg],blue)
        for a in (1.42,-1.36):
            cord([lp(a,z,.8) for z,*_ in leg],1.53,slate)
            stitches([lp(a-.055,z,1.05) for z,*_ in leg],binding_blue,.79,10)
        for a in (.55,1.49,2.4,-.52,-1.62,-2.36):
            sweep([lp(a,189),lp(a-.1,207,1.6),lp(a+.08,230,1.5),lp(a+.17,244)],
                  [.46,2.8,2.41,.2],blue)
        cord([lp(a*tau/40,189,1.1) for a in range(40)],2.72,slate,6,True)

        section(side+' paddock boot')
        boot=[(39,29,39,56,4),(55,32,36,56,2),(65,33,35,56,1),(74,30,31,56,1),
              (84,32,35,56,3),(100,31,33,56,4),(117,32,34,56,3),(136,35,37,56,2),
              (151,36,39,56,2),(159,35,38,56,2)]
        boot=[(z,w,d,x*s,y) for z,w,d,x,y in boot]
        def bp(a,z,h=0): return surface(boot,s*a,z,h)
        rows3(boot,leather,28,6,.034)
        def foot(x,y,z):
            return Vector((s*(56+x-y*.158),y+.158*x,z))
        heel=[(0,23,19),(5,24,20),(15,22,18),(22,23,21)]
        grid([[foot(rx*sin(tau*j/24),13-ry*cos(tau*j/24),z) for j in range(24)]
              for z,rx,ry in heel],lambda i,j: sole if i==0 else walnut)
        shoe=[(-115,6,0,11),(-111,22,0,23),(-104,31,0,34),(-91,36,0,40),(-75,37,0,44),
              (-53,34,2,47),(-35,31,8,56),(-23,30,14,66),(-5,31,15,73),(15,32,15,64),
              (30,23,15,50),(38,10,15,40)]
        grid([[foot(x*w,y,z+h) for x,h in [(1,3),(.93,0),(-.93,0),(-1,3),(-1,8),(-.96,12),(.96,12),(1,8)]]
              for y,w,z,top in shoe],lambda i,j: sole if j in (0,1,2,3,7) else tawny)
        grid([[foot(.97*w*sin(tau*j/24),y,z+9+(top-9-z)*max(0,cos(tau*j/24))**.68+min(0,cos(tau*j/24))*5)
              for j in range(24)] for y,w,z,top in shoe],lambda i,j: tawny if i<4 else leather)
        for d in (-1,1):
            cord([foot(w*d*.99,y,z+9) for y,w,z,t in shoe],1.44,'b07a4d',5)
            path=[foot(d*x,y,z) for x,y,z in [(29,25,25),(31,4,36),(32,-9,45),(28,-27,47),(19,-33,58),(8,-31,69),(0,-31,71)]]
            sweep(path,2.15,walnut)
            stitches([p+Vector((d*s*1.5,-1.5,2)) for p in path],flax,.91,9)
        for a in (0,pi):
            cord([bp(a,z,.9) for z,*_ in boot[3:]],1.5,walnut,6)
        cord([foot(36*sin(a),-76-5*cos(a),10+34*max(0,cos(a))**.67)
            for a in [-pi/2+pi*j/20 for j in range(21)]],1.75,walnut)
        section(side+' boot turnup')
        if raised_cuffs:
            cuff=[(146,35,38),(151,37,39),(158,41,43),(165,42,45),(183,43,47),(188,44,48),(193,45,49),(193,40,43),(184,35,39),(151,32,34)]
        else:
            cuff=[(147,34,37),(153,38,41),(155,42,44),(150,43,46),(134,41,44),(123,44,47),
                 (117,44,46),(115,40,43),(118,36,39),(132,35,37)]
        def fold(a,row):
            z,x,y=cuff[row]
            f=sin(5*a+.018*z)+.61*sin(8*a-.013*z)
            return Vector((s*(56+sin(a)*(x+1.86*f)),2-cos(a)*(y+1.91*f),z+1.85*f))
        grid([[fold(j*tau/36,k) for j in range(36)] for k in range(len(cuff))]+
             [[fold(j*tau/36,0) for j in range(36)]],lambda i,j: suede if i in range(1,7) else tawny,True,False)
        for k in ([1,6] if raised_cuffs else [2,6]):
            cord([fold(j*tau/36,k) for j in range(36)],1.74,'c68851',6,True)
        cord([fold(1.48,k) for k in range(1,8)],1.6,tawny,6)

    section('Cream shirt')
    rows3([(590,53,46,0,0),(625,44,43,0,1),(656,36,37,0,0),(681,35,34,0,0),
           (694,38,36,0,0),(705,34,33,0,0)],cream,42,13,.036)
    for s in (-1,1):
        sweep([(s*3,-48,621),(s*4,-38,659),(s*5,-36,681),(s*17,-31,693),(s*32,-17,700),(s*35,9,702)],2.2,flax)
    ball3((0,-38,682),5.72,leather,12,8)
    ball3((0,-41,682),4.52,gold,10,6)
    section('Overlapping wool coat')
    coat=[(349,120,105,0,7),(376,117,102,0,7),(412,108,97,0,7),(455,97,87,0,6),
          (494,87,80,0,5),(526,79,71,0,4),(550,78,70,0,4),(582,80,73,0,3),
          (614,87,71,0,1),(642,95,64,0,2),(660,85,56,0,4),(675,60,47,0,5),(687,48,42,0,4)]
    def cp(a,z,h=0):
        ripple=1.4*sin(9*a+.019*z)+.7*cos(16*a-.025*z)
        return Vector(surface(coat,a,z,h+ripple))
    def cut(s,z):
        points=[(349,-.01,.50,.39),(376,-.14,.42,.32),(412,-.32,.27,.23),
                (455,-.50,.19,.12),(494,-.57,-.19,.03),(526,-.53,-.18,.0),(550,-.46,-.18,.0),
                (582,-.39,-.18,.0),(614,-.30,-.14,.0),(642,-.03,.02,.0),
                (660,.28,.34,.0),(675,.61,.64,.0),(687,.92,.89,.0)]
        a,b,v=params(points,z)
        return (a if s>0 else b),v
    def hem(a):
        return 363+12*cos(a)-10*cos(2*a)+3.6*sin(a*5)
    def coatpoint(s,u,z,h=0):
        start,back=cut(s,z)
        a=start+(pi-back-start)*u
        if z<376: z=hem(a)+(376-hem(a))*(z-349)/27
        return cp(s*a,z,h+(.5 if s>0 else -2.6))
    for s in (-1,1):
        panels=[[coatpoint(s,i/44,z) for i in range(45)] for z,*_ in coat]
        grid(panels,olive,False)
        for edge in [panels[0],[r[0] for r in panels],[r[-1] for r in panels[:6]],panels[-1]]:
            grid([edge,[(x*.933,y*.933,z+1) for x,y,z in edge]],moss,False)
            cord(edge,3.8,moss)
            cord([(x*1.015,y*1.018,z+.5) for x,y,z in edge],1.63,piping,6)
        stitches([coatpoint(s,i/44,356,1.23) for i in range(45)],thread,1.18,13)
        for t in [.015,.984]:
            path=[coatpoint(s,t,349+i*10,1.9) for i in range(34)]
            if t>.5: path=path[:15]
            stitches(path,thread,1.11,14)
        # Angled pocket welt and a narrow seam around the shoulder.
        pocket=[cp(s*a,z,1.25) for a,z in [(.74,389),(.72,420),(.69,459),(.65,489),(.65,514)]]
        sweep(pocket,3.6,moss)
        stitches([p+Vector((2.3*s,-1,0)) for p in pocket],thread,.86)
        cord([cp(s*a,z,1.75) for a,z in [(.64,511),(.7,556),(.81,589),(.95,622),(1.24,649),(1.48,661)]],1.74,moss,6)
    cord([cp(pi,z,1.9) for z,*_ in coat[4:]],1.47,moss,6)
    stitches([cp(pi-.045,z,2.55) for z,*_ in coat[4:]],piping,1.03)
    section('Olive shawl collar')
    for s in (-1,1):
        rows=[]
        for i in range(7):
            t=i/6
            row=[]
            for j in range(28):
                f=j/27
                a=(.92+(pi-.92)*f)*s
                r=41+t*25
                row.append(Vector((r*sin(a),-(r+1)*cos(a)+3,688-24*t+9*f)))
            rows.append(row)
        grid(rows,olive,False)
        cord(rows[-1],3.72,moss)
        stitches([v+Vector((0,.3,5)) for v in rows[-1]],thread,1.09)
        inner=[Vector((s*x,y,z)) for x,y,z in [(32,-23,689),(32,-41,672),(12,-59,659),(-4,-69,644),(-18,-73,630)]]
        outer=[Vector((s*x,y,z)) for x,y,z in [(53,-37,666),(51,-56,649),(33,-70,635),(8,-77,623),(-26,-74,612)]]
        if s<0:
            inner=inner[:-1]
            outer=outer[:-1]
        middle=[p.lerp(q,.5)+Vector((0,-4,1)) for p,q in zip(inner,outer)]
        grid([inner,middle,outer],olive,False)
        cord(inner,2.66,piping)
        cord(outer,3.74,moss)
        stitches([p.lerp(q,.8)+Vector((0,-3,0)) for p,q in zip(inner,outer)],thread,1.15,11)
    section('Wooden buttons')
    for a,z in [(-.30,605),(-.40,558),(-.45,506),(-.354,457)]:
        p=cp(a,z,6)
        n=Vector((sin(a),-cos(a),0))
        v=Vector((cos(a),sin(a),0))
        cord([cp(a,z,2),cp(a+.17,z,2.2)],1.93,tawny,6)
        ball3(p,(10.7,4.2,10.7),tawny,16,8,(0,0,a))
        cord([p+n*3.1+v*8.46*cos(tau*i/22)+Vector((0,0,8.46*sin(tau*i/22))) for i in range(22)],1.5,thread,6,True)
        for d in (-1,1):
            ball3(p+n*4.3+v*d*2.7,1.78,walnut,8,5)
    section('Clover and daisy embroidery')
    p=cp(.675,609,4)
    n=Vector((.56,-.83,0))
    u=Vector((.83,.56,0))
    for i in range(3):
        a=tau*i/3
        v=u*sin(a)+Vector((0,0,cos(a)))
        w=u*cos(a)-Vector((0,0,sin(a)))
        for d in [-1,1]:
            leaf(p,p+v*19+w*d*4,5.9,'87953b',(0,-.8,0),n,.43)
        path=[p+v*x+w*y+n*1.45 for x,y in [(0,0),(11,9),(16,9),(20,5),(18,0),(20,-5),(16,-9),(11,-9),(0,0)]]
        sweep(path,1.11,thread,5,2)
    sweep([p,cp(.64,596,4),cp(.59,585,3)],1.95,thread,5)
    for s in [-1,1]:
        def back(a,z,h=2): return cp(s*(pi-a),z,h)
        sweep([back(.6,375),back(.57,404),back(.54,428),back(.5,443)],1.92,'b9b344')
        normal=Vector((s*.48,.86,.14))
        for a,z,b,h in [(.56,396,.75,422),(.54,401,.375,420)]:
            leaf(back(a,z),back(b,h),4.46,'a3a741',(0,2,1),normal,.52)
            sweep([back(a,z,3.4),back((a+b)*.5,(z+h)*.5,5),back(b,h,3.2)],1.02,thread,5)
        rosette(back(.511,442,3.4),19.6,9,[ivory,'fff3dd',cream],gold,normal)
        ball3(back(.511,442,7.2),5.84,'dda042',12,7)

        side='Left' if s>0 else 'Right'
        section(side+' sleeve')
        sleeve=[(467,30,31,132,-16),(485,32,34,130,-12),(506,33,36,125,-6),
                (523,34,36,121,-2),(542,30,32,114,1),(551,34,35,111,3),
                (564,30,33,106,4),(589,29,33,97,5),(610,29,34,90,4),
                (631,25,30,86,3),(650,16,19,83,4),(658,7,10,81,3)]
        sleeve=[(z,w,d,x*s,y) for z,w,d,x,y in sleeve]
        def sp(a,z,h=0):
            p=Vector(surface(sleeve,a*s,z,h))
            f=sin(7*a+.05*z)+.8*cos(4*a-.065*z)
            return p+Vector((s*sin(a)*f,-cos(a)*f,2*f))
        grid([[sp(tau*j/34,z) for j in range(34)] for z,*_ in sleeve],olive)
        cord([sp(1.33,z,1.3) for z,*_ in sleeve],1.28,moss,6)
        def cuff(a,z,h=0):
            q=sp(a,z,h)
            q.z-=8*cos(a)+6*sin(a)
            return q
        grid([[cuff(tau*j/34,z,h) for j in range(34)] for z,h in [(464,-6),(462,4),(467,8),
              (503,8),(507,6),(509,2),(504,-2)]],lambda i,j: olive if i in (2,3) else moss,True,False)
        for z in [469,502]:
            cord([cuff(tau*j/34,z,8) for j in range(34)],1.66,piping,6,True)
            stitches([cuff(tau*j/28,z-3 if z>480 else z+3,8.5) for j in range(29)],thread,.96,12)
        rows3([(427,22,23,s*139,-24),(436,23,25,s*138,-23),(445,18,21,s*136,-21),
               (456,21,24,134*s,-18),(479,24,25,132*s,-16)],cream,36,10,.072)
        binding((139*s,-24,430),22,23,1.7,flax,24)
        section(side+' paw')
        paw=[(365,9,13,144,-32),(374,16,18,144,-32),(388,17,20,144,-31),
             (403,15,16,143,-30),(419,14,16,141,-27),(438,15,16,139,-24)]
        paw=[(z,w,d,x*s,y) for z,w,d,x,y in paw]
        grid([[surface(paw,j*tau/24,z) for j in range(24)] for z,*_ in paw],lambda i,j: walnut if i<3 else orange)
        for j in range(12):
            a=tau*j/12
            out=Vector((sin(a),-cos(a),0))
            leaf(surface(paw,a,425,-1),surface(paw,a+.08,391+3*sin(3*a),2.6),5.45,
                 copper if j%2 else apricot,out*2.35,out,.56)
        for j in range(4):
            y=-45+9.4*j
            z=[348,339,341,350][j]
            sweep([(149*s,y,381),(151*s,y,366),(146*s,y-1,z+9),(138*s,y-3,z+2)],[6.36,5.63,5.15,4.2],chocolate,9)
            ball3((138*s,y-3,z+2),4.26,chocolate,9,6)
            sweep([(141*s,y-2,z+4),(137*s,y-3,z+1),(133*s,y-4,z-1)],[3.3,2.4,.4],ink,6)
        sweep([(s*139,-42,393),(s*132,-50,384),(s*129,-52,375),(s*128,-51,369)],[8,6.6,5.62,4.68],walnut,9)
        ball3((s*128,-51,369),4.68,chocolate,9,6)

    section('White-tipped brush')
    tail=[(132,1,1,3,111),(146,12,12,3,120),(171,27,26,3,135),(196,39,36,3,144),
           (226,44,44,2,146),(250,47,45,2,145),(286,46,43,1,141),(323,39,36,0,131),
           (359,32,31,0,119),(392,28,26,0,111),(427,22,22,0,107),(449,17,18,0,103),(479,10,14,0,89)]
    grid([[surface(tail,a*tau/36,z,1.23*sin(a*2.7+.022*z)) for a in range(36)] for z,*_ in tail],
        lambda i,j: cream if i<=4 else orange)
    for k,z in enumerate([461,414,368,330,297,267,241,207,181]):
        for i in range(16):
            a=tau*(i+.48*(k%2))/16
            p=Vector(surface(tail,a,z,-3))
            end=z-rng.uniform(49,83)
            n=Vector((sin(a),-cos(a),0))
            q=Vector(surface(tail,a+.09,max(133,end),2.4))
            col=rng.choice([apricot,'ce5d29',orange,'d26a35']) if k<6 else rng.choice([ivory,cream,'f4cea8'])
            if k==5: q.z+=20
            leaf(p,q,7 if z>355 else 9.7,col,n*3.2,n,.30)

    section('Fox cub and cheek ruffs')
    rows3([(675,29,29,0,0),(701,30,32,0,-1),(724,39,40,0,0),(746,51,58,0,-3)],cream,32,10,.037)
    skull=[(714,14,24,0,-18),(721,40,49,0,-6),(732,62,69,0,-2),(749,78,79,0,2),
           (767,75,79,0,3),(786,72,78,0,3),(805,69,72,0,2),(822,64,68,0,3),
           (838,53,55,0,4),(849,34,34,0,6),(854,12,15,0,5)]
    def face(a,z,h=0): return Vector(surface(skull,a,z,h))
    grid([[face(a*tau/44,z) for a in range(44)] for z,*_ in skull],
         lambda i,j: cream if i<3 and min(j,43-j)<12 else (apricot if i<=4 else orange))
    for k in range(23):
        a=.57+(tau-1.14)*k/22
        v=Vector((sin(a),-cos(a),0))
        for i,z in enumerate((804,773,756,743)):
            p=face(a,z,-11)
            q=face(a,762-9*i,10)+Vector((0,6,-3*i+4*sin(8*a)))
            if i>=2: q+=v*(-5*(i-2))
            col=(cream if i>=2 and cos(a)>-.24 else [apricot,copper,orange][(i+k)%3])
            leaf(p,q,12.3,col,v*7.5,v,.49)
    for j in range(13):
        a=-1.24+2.48*j/12
        normal=Vector((sin(a),-cos(a),0))
        leaf(face(a,738,-4),Vector((36*sin(a),-38*cos(a),699+9*abs(a))),9.5,cream if j%2 else ivory,normal*3,normal,.5)
    # A short upturned muzzle, a smiling mouth, and rounded whisker pads.
    muzzle=[(-42,45,33,753),(-68,39,29,751),(-85,30,21,750),(-102,22,15,751),
            (-114,15,11,753),(-120,8,7.5,756)]
    grid([[(x*sin(a*tau/36),y,z+h*cos(a*tau/36)) for a in range(36)] for y,x,h,z in muzzle],
         lambda i,j: (apricot if i<3 else 'e88f4a') if min(j,35-j)<max(2,7-i) else ivory)
    ball3((0,-87,733),(22,28,13),cream,20,10)
    ball3((0,-107,742),(15,8,4.65),walnut,18,9)
    ball3((0,-111,739.8),(9,4,2.2),'c4745a',14,7)
    for s in (-1,1):
        ball3((s*13,-97,748),(15.3,23,9.97),ivory,18,9,(.1,0,s*.27))
        ball3((s*36,-62,749),(25,22,15),cream,16,9,(.1,-s*.2,s*.32))
        sweep([(s*x,y,z) for x,y,z in [(0,-119,743),(8,-117,741),(17,-109,742),(25,-98,745),(32,-89,749),(35,-82,751)]],
              [1.32,1.63,1.49,1.35,1.11,.25],chocolate)
        for i in range(3):
            ball3((s*(15.6+i*3.1),-114+3.5*i,749+i%2*2),1.25,leather,7,5)
            sweep([(s*(16+3*i),-114+3.5*i,749),(s*(36+2*i),-110+4*i,749+3*i),
                   (s*(59+4*i),-102+4*i,738+7*i)],[.67,.53,.11],flax,5)
    rows3([(749,2,3,0,-121),(754,8,7,0,-121),(759,11,7,0,-120),(764,9,6,0,-118),
           (766,3,2,0,-119)],ink,22)
    cord([(0,-124,752),(0,-121,743)],1.47,walnut)
    ball3((-2,-126,763),(3,1.4,1.3),'916255',9,5)
    for s in [-1,1]:
        ball3((s*5.5,-126.7,758),(3.1,1.62,2.18),'110e12',10,6)
        section('Chestnut eyes')
        def eye(x,d,z):
            return Vector((s*(30+.887*x+.46*d),-67+.46*x-.887*d,782+z+.085*x))
        for x,d,z,r,c in [(0,0,0,(19,8,14),rust),(0,2.6,0,(15.8,7.9,11.38),chocolate),
                           (0,4.6,0,(14.83,7.25,10.05),ivory),(-.56,6.68,0,(10.66,6.26,10.2),walnut),
                           (-1,8.44,-.7,(9.28,5.41,9.48),'ae5d21'),(-1.6,11.02,.58,(6.81,4.12,8),ink)]:
            ball3(eye(x,d,z),r,c,20,11,(0,-s*.08,s*.48))
        ball3(eye(-3.3*s-1.1,14.58,4.4),2.41,ivory,10,7)
        ball3(eye(2.84,14.9,-1.7),1.04,thread,9,6)
        sweep([eye(-15,4,.5),eye(-9,8.2,9.5),eye(1,8.4,12.2),eye(11,7.5,8.2),eye(17,2,2.2)],
            [.94,1.93,2.28,2.13,.22],chocolate)
        sweep([eye(-16,.6,13),eye(-6,3.8,18),eye(5,3.1,19.4),eye(19,-1,13.3)],
            [1.3,3.21,3.12,.32],'ffb46d')
        sweep([eye(-14,2,-1),eye(-7,7,-8.4),eye(3,8,-9.6),eye(15,2,-1)],
            [.3,1.2,1.58,.44],rust)
        section('Tufted ears')
        ears=[(812,19,15,52,1),(832,30,18,55,1),(852,30,17,57,1),(870,25,15,61,3),
              (888,17,12,66,4),(903,9,7,72,6),(912,3,3,76,6),(913,1,1,76,6)]
        def ear(t,z,h=0):
            w,d,x,y=params(ears,z)
            return Vector((s*(x+w*t),y-d*sqrt(max(0,1-t*t))+t*9-h,z))
        grid([[(s*(x+w*sin(a*tau/24)),y-d*cos(a*tau/24)+9*sin(a*tau/24),z) for a in range(24)]
              for z,w,d,x,y in ears],lambda i,j: chocolate if i>=4 else (copper if i==3 else orange))
        levels=[(830,.4),(846,.84),(868,.8),(886,.72),(902,.55),(910,.06)]
        grid([[ear((j/8-1)*f,z,1.7+2.6*(j/8-1)**2) for j in range(17)] for z,f in levels],'a95b42',False)
        for i in (-1,1):
            sweep([ear(i*f,z,4) for z,f in levels],[2.5,4,4.4,4,2.6,.67],chocolate)
        for j in range(11):
            t=(j/5-1)*.59
            leaf(ear(t*.82,834,4),ear(t,902-37*abs(t),4),5.88,cream if j%2==0 else flax,(0,-4,0))

    section('Soft olive hat')
    def brim(a,t,d=0):
        k=sin(a)
        h=819-45*t*t+66*t*cos(a)+9*t*t*sin(4*a+.56)+6*t**3*cos(7*a+.18)
        return Vector((134*k*t,-127*cos(a)*t+8,h+d))
    grid([[brim(a*tau/72,t,d) for a in range(72)] for t,d in
          [(.41,-3),(.55,-3),(.69,-3),(.81,-3),(.91,-3),(1,-2.61),(1,2.61),(.91,3),(.81,3),(.69,3),(.55,3),(.41,3)]],
          lambda i,j: moss if i<5 else lichen,True,False)
    cord([brim(a*tau/72,1,0) for a in range(72)],3.3,piping,7,True)
    for d in (-1,1):
        stitches([brim(a*tau/72,.955,d*3.35) for a in range(73)],thread,1.09,12)
    # The crown is biased towards the back and lightly crushed into the scarf.
    def crown(a,z,x,y,cy,fold,tilt):
        k=1+fold*(sin(4*a+.031*z)+.61*sin(6*a-.016*z))
        return Vector((x*sin(a)*k,cy-y*cos(a)*k,z+tilt*cos(a)+5*sin(3*a+.052*z)))
    grid([[crown(a*tau/48,*row) for a in range(48)] for row in [
        (796,82,73,11,.018,32),(814,85,79,10,.036,34),(830,82,83,15,.058,35),
        (836,78,87,19,.082,28),(849,76,82,24,.083,23),(870,62,65,21,.064,13),
        (881,40,41,20,.055,6),(886,14,14,18,.068,1),(887,3,4,16,.028,.1)]],olive)
    section('Red hat band and knot')
    def band(a,t,h=0):
        return crown(a,802+t*24,84+h,83+h,11,.018,35)
    grid([[band(a*tau/56,t,h) for a in range(56)] for t,h in [(0,1),(.1,5),(.34,6),(.6,4),(.86,6),(1,3)]],ribbon,True,False)
    for t,h,r,c in [(0,2,3.7,wine),(.45,6,2.2,red),(.98,3,3.53,ribbon)]:
        cord([band(a*tau/56,t,h) for a in range(56)],r,c,7,True)
    ball3((-36,93,773),(16,16,18),ribbon)
    for i in (0,1):
        def sash(t,u):
            return Vector((-36-28*t+i*35*t+u*(11+7*sin(pi*t))+.9*sin(u*6),
                            96+45*sin(1.86*t)+6*sin(t*8+u*3)+8*i,
                            773-(111+29*i)*t+(u*12+sin(7*u)*2.1)*t**5))
        rows=[[sash(j/20,k/5-1) for k in range(11)] for j in range(21)]
        grid(rows,ribbon if i else red,False)
        for j in [0,10]:
            cord([r[j] for r in rows],1.56,wine,5)
            stitches([r[1 if not j else 9] for r in rows],tawny,.82,10)
