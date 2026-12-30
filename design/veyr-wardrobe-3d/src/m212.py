"""212 · A Break by the Cableway. Barefoot Knytling in an open work vest."""
from m211 import (U, xyz, at, sph, blk, seg, pipe, circle, surround, shape, skin,
                  spow, stitch, band, buckle, pin, faceplate)
from form import *
import form


def build():
    rng=random.Random(212)
    reed='748133'
    lime='989f38'
    fern='546321'
    speck='aeb54c'
    jaw='ecd490'
    throat='c8ac73'
    belt=mat('Weathered cowhide','59412e',0,.76)
    flax=mat('Braided hemp','c29a62',.015,.73)
    ink='3c3028'
    brass=mat('Tarnished brass','b08848',.6,.37)
    gilt=mat('Brushed edges','eed197',.56,.33)
    rough=mat('Tobacco duck','614e41',0,.81)
    knee=mat('Repaired canvas','473329',0,.8)
    shade='524137'
    stitchcol='e0bf83'
    tape=mat('Webbing','d2b37e',0,.78)
    rust=mat('Burnt orange canvas','b15120',0,.81)
    wear=mat('Worn seams','dd7e38',0,.71)
    hide='833913'
    # The line master's jaw, eye and scute construction rescaled about the
    # cheekbones. The uncovered occipital crest runs all the way to the nape.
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
    section('Olive scales')
    for j in [3.1,4,4.87,6.83,7.63,8.33,9.1,9.98,10.8,11.65,12.41,13.2,14.04,14.82,15.63,16.4]:
        count=int(skull[round(j)][1]*tau/(11 if j<6 else 12))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if j<6 and y>1:continue
            if (y<0 and 25<abs(x)<82 and 765<z<820) or (z<740 and y>25): continue
            if z>864: continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 and y<-20 else rng.choice([reed,lime,'b5b550',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['697428','62752c','899633','555f22','75872a'])
            tile(v,t*rng.uniform(5.5,7.1),b*rng.uniform(5.6,7.6),normal,c,1.4 if j<6 else 2.45)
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
        sph(eye(0,-8,0),(25,15,25),'492a13',20,12,e)
        sph(eye(0,-11,0),(21.5,15,21),mat('Amber iris','dc7f10',.1,.22),21,13,e)
        sph(eye(-2,-18,-2),(17.5,9,17.4),mat('Honey iris','ffb813',.16,.22),20,12,e)
        sph(eye(-6,-25,0),(11.7,4.5,13.3),mat('Reptile pupil','301712',.1,.13),18,12,e)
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
    for j in (17.85,16.3,15.,13.3,11.1,9.1,7.36):
        p=head(j,pi)
        sph(p,(11,11,11),reed,12,8)
        sph(p+Vector((0,5,4.3)),(7.5,7.6,7.6),lime,10,7)
        for k in range(3):
            sph(p+Vector((4*k-4,9,9-abs(k-1)*2)),2.55,speck,7,5)
    section('Pale scar above left eye')
    path=[head(10.8+.28*j,.079+.055*j)+Vector((.35,-1.7,1)) for j in range(13)]
    pipe(path,[.52+3.1*sin(pi*i/12) for i in range(13)],'ca8151',7,3)
    pipe([p+Vector((0,-2.5,1)) for p in path],1.2,'ffc692',5)
    for i in (3,5,8,10):
        pipe([path[i]+Vector((-4,-5,4)),path[i]+Vector((4,-3,-5))],1.18,'dda176',5)
    for section_name in ('Muzzle and throat','Olive scales','Smile and eyes','Nuchal knobs','Pale scar above left eye'):
        vs=form._parts[section_name][0]
        for j,(x,y,z) in enumerate(vs):
            w=1.145+.063*exp(-((z/U-802)/68)**2)
            vs[j]=(x*w,1.076*y+.006,z-23*U)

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

    section('Speckled breast and belly')
    body=[(400,108,97,0,-12),(410,113,107,0,-15),(433,117,112,0,-20),
          (469,121,119,0,-24),(492,118,115,0,-22),(527,108,102,0,-18),
          (556,104,96,0,-11),(582,112,95,0,-5),(608,116,92,0,1),
          (632,108,80,0,5),(651,83,74,0,4),(672,68,73,0,4),(692,64,69,0,4)]
    torso=shell(body)
    def ventral(a,z):
        if abs(a)<.71+.078*sin(z*.028):
            return rng.choice([jaw,'e5cc7e','e6ca82','d9ba68']) if z<550+22*cos(a*3.1) else rng.choice([lime,speck,'bab556'])
        return rng.choice([fern,reed,'838735'])
    skin([[torso(i*tau/56,z) for i in range(56)] for z,*_ in body],
         lambda j,i:jaw if cos(i*tau/56)>.74 and j<6 else lime if cos(i*tau/56)>.74 else fern,56)
    scales(torso,419,687,13,ventral,1.085)
    for j in range(7):
        a0=1-j*.098
        path=[torso(t*a0/20,539+j*5.2+16*cos(t*pi/20),1.3) for t in range(-20,21)]
        for t,p in enumerate(path):
            if t%2==j%2:
                sph(p,(4.2,2.4,4.14),rng.choice([speck,'bdb456',jaw] if j<4 else [lime,speck]),7,5)

    section('Canvas seat')
    seat=[(251,77,68,0,7),(272,100,81,0,4),(299,122,98,0,0),
          (340,133,106,0,0),(369,134,108,0,-1),(394,127,109,0,-2),
          (417,120,112,0,-6)]
    waist=shell(seat,1.85)
    # Construct the seat around the tail socket. Rings of quads end at
    # either side of the opening before closing again below the waistband.
    def seat_panel(u,v):
        z=251+166*v
        gap=.162*sqrt(max(0,1-((z-372)/20)**2))
        return waist((u*2-1)*(pi-gap),z)
    grid(seat_panel,58,50,rough)
    for z in [251,417]:
        mesh([xyz(waist(j*tau/58,z)) for j in range(58)],[tuple(range(58))],rough)
    section('Hardware belt')
    shape([(393,129,114,0,-4),(396,134,121,0,-5),(416,130,124,0,-7),(421,126,122,0,-7)],belt,52)
    for z in (396,417):circle((0,-5,z),132,121,1.7,ink)
    for a in [-2.56,-1.8,-1.11,-.096,1.11,1.8,2.56]:
        p=(133*sin(a),-6-124*cos(a),406)
        blk(p,(14,9,35),rough,2,(0,0,a))
        pin(at(p,(0,0,a),(0,-5,5)),3,brass,(0,0,a))
    pin((7,-131,409),6,brass)
    pipe([(0,-114,396),(0,-112,378),(2,-108,342),(0,-104,314)],2,shade,6,3)
    section('Fly and slanted pocket welts')
    for s in (-1,1):
        ps=[waist(s*(.55+i*.057),396-i*3.2,2.1) for i in range(13)]
        pipe(ps,4,shade,7)
        stitch([p+Vector((0,-3,2)) for p in ps],flax,.91)
        pipe([waist(s*(.035+.0014*(z-328)),z,1.3) for z in range(321,395,3)],1.9,shade,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' pebbled arm')
        arm=[(354,23,24,197,-23),(374,23,25,196,-22),(393,20,20,192,-19),
             (423,21,24,188,-15),(451,26,32,181,-10),(473,28,34,175,-5),
             (502,26,30,162,-4),(522,28,30,154,-1),(548,34,38,148,1),
             (574,41,43,139,3),(600,39,42,131,5),(617,31,30,122,7),(625,19,23,111,5)]
        arm=[(z,w,r,s*x,y) for z,w,r,x,y in arm]
        shape(arm,reed,23)
        scales(shell(arm),366,628,10,[reed,fern,'647324','7f902f','919e38'])
        section(side+' grip')
        for j in range(3):
            y=-44+j*19
            x=(196+6*sin(j*pi/2))*s
            z=[306,294,299][j]
            ps=[(x,y,374),(x+s*7,y-3,350),(x+s*7,y-3,z+20),(x-s*2,y-6,z+5),(x-s*9,y-9,z)]
            pipe(ps,[11,11.2,9.2,8.7,6.6],reed,10,3)
            for k in range(1,3):sph(ps[k],(10,9,11),lime,10,6)
            sph(ps[-1],(7.5,7.2,9),lime,10,6,(0,s*.65,0))
            sph(at(ps[-1],None,(s*4,-3,-3)),(4.5,5.1,6),throat,9,6,(0,s*.69,0))
        pipe([(s*186,-37,377),(s*181,-55,361),(s*166,-60,344),(s*165,-63,335)],[13,10,9,7],reed,10,3)
        sph((s*165,-63,335),(7,7,9),lime,11,6)


        section(side+' cargo trouser')
        rows=[(124,32,34,73,3),(135,39,42,73,3),(141,55,49,73,2),(152,63,59,76,1),
              (167,70,62,77,2),(176,65,58,77,0),(187,58,58,77,-1),(194,62,66,79,-1),
              (217,66,71,79,-6),(246,72,76,77,-5),(264,72,79,75,-4),(281,68,82,72,0),
              (313,71,86,69,2),(348,71,88,67,0),(378,60,78,59,1),(390,48,68,58,2)]
        rows=[(z,w,r,s*x,y) for z,w,r,x,y in rows]
        lg=shell(rows,3.8)
        skin([[lg(a*tau/38,z) for a in range(38)] for z,*_ in rows],rough,38)
        for k in range(3):
            pipe([lg(s*(a*.124-1.6),151+13*k+7*sin(a*.16+4*k),1) for a in range(30)],
                 [4.1*sin(pi*a/29)+.32 for a in range(30)],shade,6)
        for a in (-1.28,1.22,1.98,2.4):
            path=[lg(s*a,z,1.8) for z in range(154,372,5)]
            pipe(path,1.98,shade,5)
            stitch(path,flax,.57)
        section(side+' darned knee')
        def patch(u,v,h=0):
            return lg(s*(-.485+.974*u+.097*(v-.5)),193+62*v+6*u+2*sin(4*u),6+h)
        grid(patch,19,12,knee)
        for u in (0,1):
            pipe([patch(u,k/18) for k in range(19)],1.9,belt,6)
            pipe([patch(k/18,u) for k in range(19)],1.9,belt,6)
            for k in range(7):
                t=(k+.55)/7
                pipe([patch(u-.049,t,1.4),patch(u+.046,t+.03,1.4)],1,stitchcol,5)
                pipe([patch(t,u-.049,1.4),patch(t-.022,u+.046,1.4)],1,stitchcol,5)
        section(side+' bellows pocket')
        def pocket(p,e,w,h,d,c,welt):
            blk(p,(w,d,h),c,5,e)
            for k in (-1,1):
                pipe([at(p,e,(k*(w*.5-5),-d*.5,z*h)) for z in (-.41,.4)],1.7,welt,6)
            pts=[(-w*.54,h*.48),(w*.54,h*.48),(w*.49,h*.23),(w*.13,h*.11),(-w*.44,h*.19)]
            faceplate(at(p,e,(0,-d*.61,0)),pts,5,c,e,welt,1.75)
            pin(at(p,e,(0,-d*.61-3,h*.261)),5.7,brass,e)
            stitch([at(p,e,(x,-d*.63-4,z+3)) for x,z in pts[2:]],stitchcol,.82)
        orient=(.044,.013*s,s*1.28)
        p=(s*136,-24,253)
        pocket(p,orient,64,100,24,rough,belt)
        band([at(p,orient,(0,-15,z)) for z in (-45,9)],12,4,shade,belt,flax,(-s,-.5,0))
        section(side+' seat pocket')
        pocket((s*83,78,365),(.03,0,pi-s*.63),73,42,17,rough,belt)
        section(side+' ankle binding')
        shape([(38,31,34,73*s,2),(48,32,33,73*s,2),(67,26,29,73*s,3),
               (89,29,34,72*s,2),(119,36,38,72*s,0),(140,44,43,73*s,1)],ink,26,.95,.03)
        for j in range(6):
            w=31+abs(j-1)*2.87
            circle((s*73,1,51+15*j),w,w*1.046,6.45,shade if j%2 else ink,((-1)**j*.142,-s*.081,0))
        for k in (-1,1):
            pipe([(73*s+s*(34+7*i/33)*sin(i*.139),1-(36+8*i/33)*cos(i*.139),95+k*(i-13)*1.69) for i in range(-9,33)],
                 2.8,belt,6)
        for j in (-1,1):
            pipe([(s*81,38,113),(s*(83+10*j),44,97),(s*(81+13*j),49,78)],
                 [3.7,2.9,1.7],belt,6,3)
        section(side+' splayed foot')
        sph((s*73,1,29),(30,37,29),reed,18,11)
        sph((s*77,-29,22),(43,63,21.5),reed,20,11,(.10,0,s*.14))
        for k in (-1,0,1):
            x=s*(80+39*k)
            toe=[(s*(73+16*k),-33,26),(s*(76+27*k),-61,20),
                 (x,-91+14*k*k,15),(x+3*s*k,-107+16*k*k,12.25)]
            pipe(toe,[20,18,15,12],reed,12,4)
            sph(toe[-1],(14,17,11.65),lime,13,9)
            sph(Vector(toe[-1])+Vector((s*k*1.8,-11,1)),(9,12,7),throat,11,7)
            for j in range(5):
                p=Vector(toe[1]).lerp(Vector(toe[-1]),j/5)
                sph(p+Vector((0,0,15-j)),(10-j*.5,5,4.4),speck if j==3 else lime,9,5)
    section('Buttonhole welt')
    surround((0,106,372),24,19,4,belt)
    section('Spiral tail')
    # The tail drops below the central strap and coils across the back in relief.
    path=[(0,89,372),(0,114,370),(0,140,362),(-12,156,350),(-14,166,337)]
    for j in range(50):
        t=j/49
        r=36-31*t
        a=pi+tau*1.38*t
        path.append((20+r*cos(a),173+19*t,331+r*sin(a)))
    radii=[18,18,17,16,15]+[14-.184*j for j in range(50)]
    pipe(path,radii,reed,13,2)
    for k in (-1,0,1):
        for j,p in enumerate(path[4:38:3]):
            r=radii[4+3*j]
            sph(Vector(p)+Vector((k*.51*r,r*(.783 if k else .99),0)),(r*.29,r*.21,r*.34),lime,8,5)
    sph(path[-1],5.14,lime,9,6)


    # Cut armholes directly into two ruled panels, with a single back seam.
    outline=[(388,149,137,0,-8),(433,142,135,0,-14),(471,135,137,0,-16),
             (501,128,132,0,-14),(544,119,115,0,-7),(587,133,109,0,-1),
             (611,140,96,0,1),(629,140,86,0,6),(649,131,89,0,5),(667,127,82,0,4)]
    vest=shell(outline,1.3)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' open vest')
        def panel(u,v,h=0,back=False):
            z=405+v*250+(1-v)**3*(34 if back else 8)*cos(1.57*u)
            z+=(-7 if back else 2)*sin(2.4*u)-v**3*9*u
            hole=min(1,max(0,(z-470)/165))
            spread=.804*sin(hole*pi*.882)**.66
            if back:a=pi*(1-u)+(pi*.5+spread)*u
            else:a=(.633+.040*v+.028*sin(6.7*v))*(1-u)+(pi*.5-spread)*u
            p=vest(s*a,z,h+1.6*sin(8*a+.034*z))
            p.x+=s*3*v**4*u
            p.z-=v**5*(5+1*u+8*u*u)
            if back:p.y+=max(0,1-u)*12*v**5
            return p
        for back in [False,True]:
            grid(lambda u,v:panel(u,v,0,back),25,48,rust)
            for u in (0,1):
                line=[panel(u,i/56,1,back) for i in range(57)]
                pipe(line,4.2 if u else 3.8,hide if not u and not back else wear,7)
                p=[panel(.078 if u==0 else .927,i/47,2,back) for i in range(48)]
                stitch(p,stitchcol,.82)
                pipe(p,1.07,wear,5)
            for v in (0,1):
                pipe([panel(i/44,v,1,back) for i in range(45)],4,wear,7)
                stitch([panel(i/24,.038+v*.93,2,back) for i in range(25)],stitchcol,.84)
        def bridge(u,v):
            p=panel(u,1)
            q=panel(u,1,0,True)
            return p.lerp(q,v)+Vector((s*(13+2*u),0,5-2*u))*sin(pi*v)
        grid(bridge,16,24,rust)
        for u in (0,1):
            pipe([bridge(u,i/30) for i in range(31)],4.3,wear,7)
        section(side+' patchwork')
        def darn(u,v,d=1.6):
            return panel((.525 if s>0 else .66)+.278*(u-.5)+s*.063*(v-.5),
                         (.216 if s<0 else .436)+.164*(v-.5)-s*.042*(u-.5),d,True)
        grid(darn,13,9,hide)
        for k in range(8):
            t=(k+.5)/8
            for j in (0,1):
                pipe([darn(t,j-.099,2.4),darn(t+.055,j+.099,2.4)],.89,flax,5)
                pipe([darn(j-.077,t,2.4),darn(j+.081,t+.054,2.4)],.89,flax,5)
        section(side+' vest pocket')
        p=panel(.27,.181,5)
        pocket(p,(.062,0,s*.9),46,57,15,rust,hide)
        section(side+' front brace')
        strap=[(s*x,y,z) for x,y,z in [(51,-129,412),(53,-140,439),(53,-146,466),
            (54,-142,495),(56,-131,525),(61,-114,558),(66,-105,587),
            (72,-92,615),(84,-89,638),(90,-72,657),(95,-38,664),(98,-14,666),
            (98,15,666),(96,45,663),(90,72,652)]]
        def web(path,width,normal):
            band(path,width,5,tape,belt,stitchcol,normal)
            for k in (-1,0,1):
                pipe([Vector(p)+Vector((5*k,3*normal[1],0)) for p in path],.94,flax,5)
        web(strap[:10],24,(0,-1,0))
        web(strap[9:],24,(0,0,1))
        buckle((s*56,-135,527),29,18,3.8,brass,(.46,0,.27*s))
        buckle((s*52,-143,426),29,24,3.6,brass,(0,0,.31*s),False)
        blk((s*52,-139,407),(17,8,32),belt,3,(0,0,.31*s))
        pin((s*52,-145,402),5.5,brass)
        band([(s*52,-135,402),(s*52,-127,398),(s*52,-114,405)],15,5,belt,ink,flax,(0,0,-1))
        section(side+' rear brace')
        backstrap=[(s*x,y,z) for x,y,z in [(90,72,652),(78,96,636),(60,106,618),
                    (39,115,593),(15,121,564),(5,123,557)]]
        web(backstrap,25,(0,1,0))
    section('Central back strap and keepers')
    web([(0,119,569),(0,123,539),(0,128,498),(0,130,457),(0,135,438),(0,134,429),(0,111,410)],25,(0,1,0))
    faceplate((0,124,566),[(-26,12),(0,19),(26,12),(12,-18),(-12,-18)],9,belt,
              (0,0,pi),flax,1.57)
    for x,z in [(-17,574),(17,574),(0,556)]:pin((x,131,z),4,brass,(0,0,pi))
    buckle((0,133,449),31,23,3.8,brass,None,False)
    blk((0,136,434),(22,9,30),belt,4)
    pin((0,141,432),5.7,brass)
    section('Line coil')
    a=.897
    p=Vector((114,-100,353))
    for j in range(3):
        e=(.08*j,.14*.85-j*.126,a+.094*j)
        loop=[at(p,e,(16.1*cos(k*tau/44),-5*j,33*sin(k*tau/44))) for k in range(44)]
        pipe(loop,3.8,flax,8,cl=True)
        for k,v in enumerate(loop):
            if k%2:continue
            pipe([v+Vector((2,-3,1)),v+Vector((-1,-3,-1))],.83,belt,5)
    pipe([(92,-85,410),(103,-103,387),(114,-105,381),(121,-97,383),(111,-85,410)],4,belt,8,4)
    for k in range(3):
        circle((113,-105,376+4*k),11,9,2.7,flax)
    pin((96,-93,407),6,brass,(0,0,a))
