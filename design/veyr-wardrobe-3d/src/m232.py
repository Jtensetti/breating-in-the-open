"""232 · At the Apple Scales. The two diagonal panels leave a side opening for the tail."""
from m211 import U, xyz, at, sph, seg, pipe, circle, surround, shape, skin, spow, stitch
from form import *
import form

def build():
    rng=random.Random(232)
    reed=mat('Green apple scales','919533',0,.68)
    lime=mat('Golden olive tips','b1aa3b',0,.59)
    fern=mat('Dark olive skin','61652a',0,.69)
    speck=mat('Sun speckles','d4c95c',0,.57)
    jaw=mat('Cream chin','f2ce90',0,.77)
    throat=mat('Old honey','cc9f62',0,.74)
    rust=mat('Rust red wool','a73b20',0,.79)
    madder=mat('Dark red twill','75271b',0,.8)
    gold=mat('Grain silk','f4ba48',.13,.53)
    thread=mat('Cornsilk','ffe08c',.06,.53)
    ochre=mat('Dark gold','c77323',.09,.61)
    green=mat('Deep green sash','344028',0,.83)
    moss=mat('Apple leaf','5a662d',0,.74)
    pine=mat('Forest edge','242e1d',0,.86)
    white=mat('Natural ivory','f6dab4',0,.8)
    oatmeal=mat('Biscuit linen','c89c69',0,.75)
    light=mat('Shirt seams','fff0d6',0,.76)
    clay=mat('Apron madder','be562a',0,.73)
    linen=mat('Striped apron','e1b06b',0,.73)
    tan=mat('Fustian','785331',0,.85)
    brown=mat('Fustian piping','503322',0,.76)
    hide=mat('Walking shoes','6a3b22',0,.56)
    leather=mat('Laces and worn edges','bf7b40',0,.61)
    sole=mat('Alder sole','4b2b1b',0,.8)
    brass=mat('Shoe eyelets','d89b37',.47,.38)
    # The jaw volume is broader and flatter than the other quay workers.
    section('Muzzle and throat')
    shape([(614,66,69),(636,63,63),(664,61,65),(696,67,72),(712,76,80)],reed)
    for i in range(5): circle((0,-2,640+i*10),64-i*.33,65+i*.65,1.75,fern)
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
        z+=11*exp(-((j-6)/3.3)**2)*exp(-((acos(cos(a))-.85)/.32)**2)
        return Vector((w*spow(sin(a),.92),y,z))
    def facecolour(j,i):
        if j<6: return (jaw if j>1 else throat) if cos(i*tau/48)>.05 else fern
        if j<9 and cos(i*tau/48)>.05: return ('cfc463','a6a338','99992d')[j-6]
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
    section('Olive scales')
    for j in [3.1,4,4.87,6.83,7.63,8.33,9.1,9.98,10.8,11.65,12.41,13.2,14.04,14.82,15.63,16.4]:
        count=int(skull[round(j)][1]*tau/(11 if j<6 else 12.6))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if j<6 and y>1:continue
            if (y<0 and 25<abs(x)<82 and 765<z<820) or (z<716 and y>25): continue
            if z>864: continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 and y<-20 else rng.choice([reed,lime,'b5b550',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['867e24','999038','a19e31','6b7325','8b8935'])
            tile(v,t*rng.uniform(5.88,7.48),b*rng.uniform(5.6,7.6),normal,c,1.4 if j<6 else 2.02)
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.1*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.91*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(16*s,-113,762)
        sph(p,(9,6,8),'b2b65a',12,7,(-.3,0,s*.14))
        sph((s*16,-118,762),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*51,-78,788); e=(0,0,s*.54)
        def eye(x,y,z): return at(p,e,(s*x*.89,y,z))
        sph(p,(30,16,28),'77762a',20,12,e)
        sph(eye(0,-8,0),(25,15,25),'492a13',20,12,e)
        sph(eye(0,-11,0),(21.5,15,21),mat('Amber iris','dc7f10',.1,.22),21,13,e)
        sph(eye(-2,-18,-2),(17.5,9,17.4),mat('Honey iris','ffd12c',.16,.22),20,12,e)
        sph(eye(-6,-25,0),(7.16,4.5,15.43),mat('Reptile pupil','301712',.1,.13),18,12,e)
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

    section('Nuchal knobs')
    for s in (-1,1):
        for j,a in [(13.45,2.4),(14.8,1.56),(15.89,.94),(12.8,2.8)]:
            p=head(j,s*a)
            sph(p,(9,10,9),reed,11,7)
            sph(p+Vector((s*sin(a)*3,-cos(a)*3,5)),(5.5,6.6,4.7),lime,9,6)
    for j in (17.85,16.3,14.,11.1,9.1):
        p=head(j,pi)
        sph(p,(13,13,13),reed,12,8)
        sph(p+Vector((0,5,4.3)),(7.5,7.6,7.6),lime,10,7)
        for k in range(3):
            sph(p+Vector((4*k-4,9,9-abs(k-1)*2)),2.55,speck,7,5)

    for section_name in ('Muzzle and throat','Olive scales','Smile and eyes','Nuchal knobs'):
        vs=form._parts[section_name][0]
        for j,(x,y,z) in enumerate(vs):
            w=1.169+.026*exp(-((z/U-744)/38)**2)
            vs[j]=(x*w,1.076*y+7*U,(682+.89*(z/U-683))*U)
    def shell(rows,folds=0):
        def at_z(a,z,h=0):
            for u,v in zip(rows,rows[1:]):
                if z<=v[0]:break
            t=max(0,min(1,(z-u[0])/(v[0]-u[0])))
            w,r,x,y=[p+(q-p)*t for p,q in zip(u[1:],v[1:])]
            h+=folds*(.7*sin(a*7+.06*z)+.27*sin(a*3-.19*z))
            return Vector((x+(w+h)*sin(a),y-(r+h)*cos(a),z))
        return at_z
    def grid(fn,n,m,c):
        gridverts=[xyz(fn(i/n,j/m)) for j in range(m+1) for i in range(n+1)]
        faces=[(q,q+1,q+n+2,q+n+1) for j in range(m) for i in range(n) for q in [j*(n+1)+i]]
        mesh(gridverts,faces,c)
    def scales(fn,start,end,size,cols,span=pi):
        for j,z in enumerate(range(start,end,size)):
            rx=(fn(.5*pi,z)-fn(-.5*pi,z)).length*.5
            n=max(3,round(rx*2*span/size))
            for i in range(n):
                a=(i+.5*(j%2)+rng.uniform(-.13,.13))*span*2/n-span
                p=fn(a,z+rng.uniform(-.14,.14)*size)
                tang=(fn(a+.03,z)-fn(a-.03,z)).normalized()
                up=(fn(a,z+1)-fn(a,z-1)).normalized()
                normal=tang.cross(up).normalized()
                c=rng.choice(cols) if not callable(cols) else cols(a,z)
                tile(p,tang*size*.48,up*size*.52,normal,c,size*.155)

    section('Neck scales')
    neck=[(524,64,69,0,-8),(590,67,72,0,-4),(630,61,67,0,-1),
          (667,61,66,0,-2),(691,66,73,0,-4)]
    shape(neck,reed,36)
    scales(shell(neck),568,691,13,[reed,lime,'b4a741',speck],.97)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' pebbled arm')
        arm=[(354,23,24,183,-23),(374,23,25,184,-22),(393,20,20,182,-19),
             (423,21,24,175,-15),(437,19,21,169,-11),(451,18,22,165,-9),(473,22,24,159,-6),
             (502,22,23,151,-4),(522,23,25,142,-1),(548,22,26,139,1),
             (574,24,25,130,3),(600,21,22,121,5),(617,14,16,112,6),(625,11,15,109,5)]
        arm=[(z,w,r,s*x,y) for z,w,r,x,y in arm]
        shape(arm,reed,23)
        scales(shell(arm),363,432,10,[reed,fern,'867d22','ad9e2b','ab9e37'])
        section(side+' grip')
        for j in range(3):
            y=-44+j*19
            x=(181+6*sin(j*pi/2))*s
            z=[306,294,299][j]
            ps=[(x,y,374),(x+s*7,y-3,350),(x+s*7,y-3,z+20),(x-s*2,y-6,z+5),(x-s*9,y-9,z)]
            pipe(ps,[11,11.2,9.2,8.7,6.6],reed,10,3)
            for k in range(1,3):sph(ps[k],(10,9,11),lime,10,6)
            sph(ps[-1],(7.5,7.2,9),lime,10,6,(0,s*.65,0))
            sph(at(ps[-1],None,(s*4,-3,-3)),(4.5,5.1,6),throat,9,6,(0,s*.69,0))
        pipe([(s*175,-37,377),(s*170,-55,361),(s*156,-60,344),(s*151,-63,335)],[13,10,9,7],reed,10,3)
        sph((s*151,-63,335),(7,7,9),lime,11,6)


        section(side+' shin')
        shin=[(58,21,24,80*s,1),(82,24,24,s*80,3),(100,20,22,s*78,2),
             (124,24,26,s*76,2),(148,28,30,s*73,1),(161,31,31,s*72,1)]
        shape(shin,reed,23)
        scales(shell(shin),71,152,11,[lime,reed,'b4a43d','82802a'])
        section(side+' tied walking shoe')
        def foot(x,y,z):
            return Vector((s*(81+x-y*.153),y+x*.15,z))
        shoe=[(-115,9,23),(-111,24,36),(-99,34,41),(-83,39,43),(-58,38,47),
             (-42,35,55),(-25,32,63),(-11,31,73),(9,32,68),(28,31,71),(39,25,66),(44,12,53)]
        def profile(y):
            for a,b in zip(shoe,shoe[1:]):
                if b[0]>=y:break
            t=(y-a[0])/(b[0]-a[0])
            return a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t
        def upper(a,y,h=0):
            w,z=profile(y)
            return foot((w+h)*sin(a),y,14+(z-14)*max(0,cos(a))**.81+cos(a)*h)
        skin([[upper(tau*j/24,y) for j in range(24)] for y,_,_ in shoe],hide,24)
        skin([[foot((r+1.66)*sin(tau*j/20),y,10+7*cos(tau*j/20)) for j in range(20)] for y,r,t in shoe],sole,20)
        sph(foot(0,-79,6),(34,22,6),sole,16,8)
        shape([(0,26,23,s*78,15),(12,30,27,s*78,15),(19,31,28,s*78,15)],sole,22)
        for k in (-1,1):
            pipe([foot(k*(r+1.3),y,16) for y,r,t in shoe],2.42,leather,6)
            pipe([upper(k*.71,y,1.3) for y in range(-65,-14,5)],1.86,brown,5)
            for i in range(4):
                y=-53+i*10
                sph(upper(k*.464,y,1.51),3.7,brass,8,5)
                if i<3:
                    pipe([upper(k*.464*(1-u/3),y+10*u/6,3.8+.77*k) for u in range(7)],1.96,leather,5)
            pipe([foot(k*x,y,z) for x,y,z in [(0,-27,67),(13,-29,72),(23,-30,65),(14,-34,61),
                   (0,-27,65),(11,-41,58),(14,-59,52)]],2.43,leather,6,3)
        pipe([upper((i-12)*.063,-72,1.12) for i in range(25)],1.41,leather,6)
        pipe([foot(30*sin(tau*i/32),3-32*cos(tau*i/32),67-4*cos(tau*i/32)+2*sin(tau*i/16))
              for i in range(32)],3.73,leather,7,cl=True)
        section(side+' gathered trouser leg')
        leg=[(132,35,38,69*s,2),(149,39,40,67*s,1),(156,53,53,68*s,3),
            (174,61,68,67*s,-1),(202,62,70,65*s,-7),(231,60,67,65*s,-7),
            (272,61,70,61*s,-4),(314,55,72,57*s,-2),(352,51,71,53*s,1),
            (391,46,62,45*s,1),(437,36,49,42*s,1),(454,33,45,38*s,1)]
        base=shell(leg)
        def trouser(a,z,h=0):
            r=4.16*cos(11*a+.019*z)+1.85*sin(7*a+.05*z)+h
            p=base(a,z,r)
            p.z+=max(0,1-abs(z-186)/103)*(5*sin(5*a+.07*z)+6*sin(3*a+.02*z))
            return p
        skin([[trouser(tau*j/48,z) for j in range(48)] for z,*_ in leg],tan,48)
        pipe([trouser(s*pi*.51,z,1.31) for z,*_ in leg],2.16,brown,5)
        stitch([trouser(s*pi*.48,z,1.87) for z,*_ in leg],ochre,1.32,11)
        shape([(131,32,33,69*s,1),(137,37,36,69*s,1),(148,39,39,69*s,1),
               (154,39,40,69*s,1)],tan,36,wr=.048,f=11)
        for z,r in [(133,33),(150,39)]:circle((69*s,1,z),r,r,2.1,brown,n=30)
    section('Clove seat')
    shape([(307,55,46),(333,80,63),(361,91,74),(387,94,77),(424,89,72),(453,83,67)],tan,32)
    section('Quay spiral')
    # The tail passes through a high notch in the rear cloth. A diagonal
    # plane gives the curl enough width to read from the side and behind.
    path=[(-45,46,349),(-52,72,338),(-66,98,323),(-76,119,311),(-75,136,307)]
    for j in range(56):
        t=j/55
        r=48-42*t
        a=-pi/2+tau*1.52*t
        path.append((-65+r*.81*cos(a),154+r*.86*cos(a)+6*t,355+r*sin(a)))
    radii=[20,19,18.3,17.7,16.9]+[15.91-12.1*i/55 for i in range(56)]
    pipe(path,radii,reed,15,2)
    for j in range(3,57,2):
        p=Vector(path[j]); v=(Vector(path[j+1])-Vector(path[j-1])).normalized()
        u=v.cross(Vector((-.81,.76,0))).normalized()
        d=v.cross(u)
        r=radii[j]
        for k in range(9):
            a=tau*(k+.25*(j%4))/9
            normal=u*sin(a)+d*cos(a)
            tile(p+normal*(r*.963),v*(r*.26),v.cross(normal)*r*.31,normal,
                 rng.choice([reed,lime,'85882d','a29c37']),r*.111)
    sph(path[-1],3.84,lime,8,5)
    section('Linen blouse')
    blouse=[(454,84,71,0,1),(477,93,81,0,1),(493,99,87,0,-1),
            (507,104,96,0,-4),(520,103,96,0,-4),(543,98,92,0,-3),
            (576,101,91,0,-2),(605,104,84,0,1),(631,107,79,0,2),
            (649,91,69,0,2),(669,67,66,0,2)]
    shirt=shell(blouse)
    def lawn(u,z,h=0):
        a0=.72*max(0,(z-542)/128)**.71
        a=a0+u*(tau-2*a0)
        return shirt(a,z,h+2.32*sin(24*a+.036*z)+1.64*sin(9*a+.06*z))
    grid(lambda u,v:lawn(u,457+212*v),84,30,white)
    for u in (0,1):
        for d,r,c in [(0,3.43,oatmeal),(.011,2.18,light)]:
            pipe([lawn(abs(u-d),z,1.43) for z in range(537,670,4)],r,c,5)
    pipe([lawn(j/84,668,1) for j in range(85)],3.26,light,6)
    section('Shirt cord')
    for s in (-1,1):
        p=lawn(.011 if s>0 else .989,614,2)
        pipe([p,(s*20,-87,604),(s*5,-92,595)],2.61,oatmeal,6,3)
        pipe([(0,-94,594),(s*13,-94,586),(s*22,-102,568),(s*14,-103,562),
              (s*5,-96,583),(0,-94,594),(s*6,-103,565),(s*7,-106,542)],
             2.43,oatmeal,6,3)
    sph((0,-96,595),(6,7,9),oatmeal,13,7)
    section('Cropped red coat')
    def coat(u,v,h=0):
        a0=.56-.07*v
        a=a0+u*(tau-2*a0)
        z=533-17*cos(a)+v*(139+15*cos(a))
        return shirt(a,min(668,z),7+h+1.31*sin(11*a+.023*z))
    grid(coat,84,26,rust)
    for u in (0,1):
        pipe([coat(u,j/25,1.4) for j in range(26)],3.81,madder,6)
        stitch([coat(abs(u-.012),j/16,1.87) for j in range(17)],gold,1.27,8)
    for v in (0,1):
        pipe([coat(i/90,v,1.23) for i in range(91)],4.81,madder,7)
        stitch([coat(i/78,abs(v-.044),1.85) for i in range(79)],gold,1.38,8)
    # Raised grain is built as tapered kernels and a central awn on each.
    def grain(f,x0,z0,x1,z1,w,c):
        n=hypot(z1-z0,x1-x0)
        dx,dz=(z1-z0)*w/n,(x0-x1)*w/n
        def point(u,v):
            x=x0+(x1-x0)*v
            z=z0+(z1-z0)*v
            k=sin(pi*(.01+.98*v))**.81
            return f(x+dx*k*cos(u*tau),z+dz*k*cos(u*tau),1.41+2.2*sin(tau*u)*k)
        grid(point,6,4,c)
        pipe([f(x0,z0,1.77),f((x0+x1)/2,(z0+z1)/2,3.8),
              f(x1+(x1-x0)*.26,z1+(z1-z0)*.26,1.77)],[.61,.91,.27],thread,4)
    def stalk(f,x,z,dx,dz,size):
        def at_stem(t,h=2):return f(x+t*dx,z+t*dz,h)
        pipe([at_stem(i/12) for i in range(13)],1.84*size,gold,5)
        for k in range(4):
            t=.41+.127*k
            for sign in (-1,1):
                u=dx*t+x
                v=dz*t+z
                length=.153*size
                grain(f,u,v,u+dx*length+sign*dz*.102*size,
                      v+dz*length-sign*dx*.102*size,3.33*size,gold)
        grain(f,x+dx*.92,z+dz*.92,x+dx*1.058,z+dz*1.058,2.63*size,thread)
        for sign in (-1,1):
            t=.18 if sign<0 else .03
            grain(f,x+dx*t,z+dz*t,x+dx*(.33+t)+sign*dz*.143*size,
                  z+dz*(.33+t)-sign*dx*.143*size,3.26*size,gold)
    section('Seven ears of grain')
    def back(x,z,h=0):return coat(.5-x/535,z/133+.063,h+.16)
    stalk(back,0,9,0,79,1)
    for s,side in [(-1,'Right'),(1,'Left')]:
        stalk(back,s*8,9,s*32,82,.89)
        stalk(back,s*17,8,s*55,54,.87)
        stalk(back,s*22,10,s*61,23,.81)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' front wheat')
        def lapel(x,z,h=0):
            return coat(.072+x/574 if s==1 else 1-(.072+x/574),.072+z/139,h)
        stalk(lapel,-7,4,-12,95,.94)
        stalk(lapel,-6,9,14,76,.88)
        section(side+' full sleeve')
        sleeve=[(439,24,28,169*s,-9),(452,32,31,167*s,-7),
              (461,35,36,164*s,-6),(472,40,43,s*162,-5),(488,42,47,s*160,-2),
              (508,41,48,s*153,0),(532,36,43,s*140,2),(561,36,40,s*128,2),
              (590,30,35,s*118,3),(610,19,23,s*111,3)]
        puff=shell(sleeve)
        def cotton(a,z):
            h=3.46*sin(12*a+.023*z)+1.62*cos(7*a+.05*z)
            p=puff(a,z,h)
            p.z+=4*sin(5*a+.03*z)+5*cos(3*a+.046*z)
            return p
        grid(lambda u,v:cotton(tau*u,439+169*v),48,19,white)
        for k in range(12):
            a=tau*(k+.23)/12
            pipe([cotton(a-.0024*(z-445),z) for z in range(446,570,8)],1.19,light,4)
        section(side+' gathered cuff')
        cuff=shell([(432,27,33,s*171,-9),(440,29,34,s*170,-8),(447,24,30,s*168,-8),
               (454,27,32,s*166,-7),(462,34,36,s*164,-7)],1.97)
        def turn(a,z):return cuff(a,z)+Vector((0,0,s*7*sin(a)+1.74*sin(7*a)))
        grid(lambda u,v:turn(u*tau,432+30*v),44,10,white)
        for z,c in [(432,light),(445,oatmeal),(451,light)]:pipe([turn(tau*j/44,z) for j in range(44)],2.21,c,5,cl=True)
        section(side+' short jacket sleeve')
        over=shell([(538,52,54,s*128,2),(559,51,55,s*126,1),(583,47,51,s*120,1),
            (610,38,43,s*112,1),(628,23,35,s*107,1),(640,9,22,s*102,2)])
        def cap(a,z,h=0):
            p=over(a,z,h+1.23*sin(9*a+.045*z))
            p.z+=20*sin(a)*s*max(0,(635-z)/97)
            return p
        grid(lambda u,v:cap(tau*u,538+102*v),45,17,rust)
        pipe([cap(tau*j/44,540) for j in range(44)],4.24,madder,6,cl=True)
        stitch([cap(tau*j/35,547,1.09) for j in range(36)],gold,1.51,9)

    section('Wound apple sash')
    sash=shell([(431,98,93,0,0),(442,103,96,0,0),(454,99,94,0,1),
            (474,99,92,0,1),(487,102,91,0,1),(496,99,90,0,1)])
    for i in range(4):
        def wrap(a,v):
            z=433+i*14+v*20+5*sin(2*a+.92*i)
            return sash(a,z,1.9+3.44*sin(pi*v))
        grid(lambda u,v:wrap(u*tau,v),64,5,green)
        for v,r,c in [(0,2.36,pine),(.33,1.26,moss),(.77,1.35,moss)]:
            pipe([wrap(j*tau/64,v) for j in range(64)],r,c,5,cl=True)
    # The rear hem is cut high on the wearer's right. The foreground
    # stripe hinges up at the same knot, keeping the crate face smooth.
    for rear in (False,True):
        section(('Rear' if rear else 'Front')+' diagonal apron')
        def panel(u,v,h=0):
            a=(u-.5)*pi
            slit=80*exp(-abs((u-.338)/.126)**1.73)*min(1,u*7,(1-u)*7) if rear else 0
            hem=376-175*u+28*sin((u-.27)*pi)**2+slit
            z=448+(hem-448)*v
            w=99+40*sin(v*pi*.56)**.72
            d=95+20*sin(v*pi*.58)
            r=h+3.13*sin(21*a-.01*z)+1.42*sin(16*a-.14*v)
            line=.26+.21*u
            ridge=(7.11*exp(-((v-line)/.078)**2)-3.4*exp(-((v-line-.094)/.073)**2))
            r+=sin(v*3*pi+.96*a)*sin(pi*v)*5.14+ridge
            z-=10*sin(pi*v)*sin(pi*u)*sin(v*pi*2.7+.51*a)
            return Vector(((w+r)*sin(a),(d+r)*cos(a)*(1 if rear else -1),z))
        def stripes(j):
            return (green,moss,linen,white,linen,clay,clay,clay,linen,white,linen,linen)[j%12]
        n=144;m=20
        vs=[xyz(panel(k/n,j/m)) for j in range(m+1) for k in range(n+1)]
        fs=[];cs=[]
        for j in range(m):
            for k in range(n):
                q=j*(n+1)+k
                fs.append((q,q+1,q+2+n,q+1+n));cs.append(stripes(k))
        mesh(vs,fs,cs)
        for v,r,c in [(.94,1.18,clay),(.976,1.42,white),(1,2.47,oatmeal)]:
            pipe([panel(k/144,v,1.33) for k in range(145)],r,c,5)
        if not rear:
            for u in (0,1):pipe([panel(u,j/24,1) for j in range(25)],2.41,linen,5)
        for k in range(73):
            u=k/72
            p=panel(u,1)
            if rear and (.14<u<.48 or k in (0,72)): continue
            pipe([p,p+Vector((1,1 if rear else -1,-11)),p+Vector((rng.uniform(-1,4),2 if rear else -2,rng.uniform(-25,-14)))],
               [1.71,1.54,1.21],white if k%4 else linen,4)
    section('Right hip knot')
    sph((-76,-76,438),(22,18,18),green,18,10,(0,.47,0))
    for j in range(5):
        pipe([(-92+5*j,-76,427),(-85+5*j,-91,433),(-80+5*j,-91,447),(-74+5*j,-78,455)],
            3.46,moss if j%2 else green,6,3)
    for j in range(3):
        def knot(u,v):
            return Vector((-75-v*(12+6*j)+(u-.5)*(28+16*v),-86-27*sin(v*1.83)-11*j+
                           8*u+2.7*cos(2*tau*u),435-v*(187-38*j)+(11-7*j)*(.5-u)))
        grid(knot,14,21,green)
        for u in (0,1):pipe([knot(u,i/21) for i in range(22)],1.86,pine,5)
        for v in (.91,.965,1):pipe([knot(i/15,v) for i in range(16)],1.43,moss if v!=1 else pine,5)
        for k in range(12):
            p=knot(k/11,1)
            pipe([p,p+Vector((1,-3,-9)),p+Vector((rng.uniform(-1,3),-5,rng.uniform(-28,-17)))],
                 [1.72,1.52,1.18],moss if k%3 else green,4)
