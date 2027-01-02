"""242 · Under the Jetty. Spotted Knytling in wrap layers and a folded hood."""
from m211 import (U, xyz, at, sph, blk, seg, pipe, circle, surround, shape, skin,
                  spow, stitch, band, buckle, pin, faceplate)
from form import *
import form


def build():
    rng=random.Random(242)
    reed='bc942d'
    lime='e1b932'
    fern='a68929'
    speck='eccf52'
    jaw='f0dac0'
    throat='ceae87'
    belt=mat('Weathered cowhide','59412e',0,.76)
    flax=mat('Braided hemp','c29a62',.015,.73)
    ink='3c3028'
    brass=mat('Tarnished brass','b08848',.6,.37)
    gilt=mat('Brushed edges','eed197',.56,.33)
    rough=mat('Damp canvas','694734',0,.81)
    knee=mat('Repaired canvas','473329',0,.8)
    shade='524137'
    stitchcol='e0bf83'
    tape=mat('Webbing','d2b37e',0,.78)
    oil=mat('Beeswax oilskin','b66b13',.057,.394)
    wear=mat('Glazed creases','d58621',.067,.45)
    hide='833913'
    # Build on the cable worker’s jaw profile. A longer throat clears the rolled hood.
    ivory=mat('Cream drill','efd5a8',0,.77)
    oat=mat('Sleeve facing','c19966',0,.84)
    slate=mat('Quarry blue','464451',0,.82)
    trim=mat('Slate weave','595766',0,.68)
    gold=mat('Pale wharf vines','ffe1a3',.085,.54)
    seam='dba056'
    spot='655447'
    section('Muzzle and throat')
    shape([(596,54,49),(636,48,48),(664,47,51),(696,57,65),(712,73,78)],jaw)
    for i in range(5): circle((0,-2,640+i*10),48-i*.26,49+i*.9,1.21,throat)
    skull=[(680,19,-45,10),(688,45,-71,34),(699,64,-91,53),(710,78,-108,72),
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
        if j<9 and cos(i*tau/48)>.05: return ('e6c46f','dbb744','d1ab38')[j-6]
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
    section('Mottled cheek pebbles')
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
            c=rng.choice([jaw,'efd5ac','e6c89a']) if j<6 and y<-20 else rng.choice([reed,lime,'ccaa41',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['c69929','b69521','b3922a','c4a037','b8a52a'])
            tile(v,t*rng.uniform(5.5,7.1),b*rng.uniform(5.6,7.6),normal,c,1.4 if j<6 else 2.45)
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.1*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.89*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(16*s,-113,762)
        sph(p,(9,6,8),'efcb50',12,7,(-.3,0,s*.14))
        sph((s*16,-118,762),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*54,-75,786); e=(0,0,s*.56)
        def eye(x,y,z): return at(p,e,(s*x*.89,y,z))
        sph(p,(30,16,28),'99692c',20,12,e)
        sph(eye(0,-8,0),(25,15,25),'492a13',20,12,e)
        sph(eye(0,-11,0),(21.5,15,21),mat('Amber iris','dc7f10',.1,.22),21,13,e)
        sph(eye(-2,-18,-2),(17.5,9,17.4),mat('Honey iris','ffb813',.16,.22),20,12,e)
        sph(eye(-6,-25,0),(10,4.6,13),mat('Reptile pupil','301712',.1,.13),18,12,e)
        sph(eye(-8,-28,7),2.6,'fff5d8',10,7)
        sph(eye(-1,-27,4),1.25,'ffe697',8,6)
        for k in range(9):
            u=pi*(1+k/8); x=cos(u)*19; z=sin(u)*16-1
            sph(eye(x,-20,z),(1.2,1.2,1.7),'ffd766',7,4)
        pipe([eye(*v) for v in [(-36,-9,-5),(-29,-14,9),(-18,-11,23),(-3,-8,31),(14,-6,28),(28,-5,15),(35,-1,-1)]],[2,6,8,8,7,5,.5],lime,9,3)
        pipe([eye(*v) for v in [(-30,-10,-3),(-24,-13,11),(-13,-15,21),(3,-14,24),(18,-13,19),(25,-11,8),(29,-6,-2)]],[1,3,3.8,3.8,3.5,2,.8],'dfa336',7,3)
        pipe([eye(*v) for v in [(-33,-21,-4),(-16,-19,-16),(1,-17,-21),(21,-12,-20),(29,-8,-10),(40,1,-14)]],[1,4,5,5,3,.8],'c58426',8,3)
        for k in range(6):
            q=pi*(.15+.13*k); sph(eye(cos(q)*30,-13,30*sin(q)+1),(3.8,2.5,3.8),speck,9,5,e)


    section('Granite spots and nuchal knobs')
    for s in (-1,1):
        for j,a in [(13.3,2.38),(14.8,1.62),(15.89,.94),(12.4,2.86),(11.8,2.11)]:
            p=head(j,s*a)
            sph(p,(9,10,9),reed,11,7)
            sph(p+Vector((s*sin(a)*3,-cos(a)*3,5)),(5.5,6.6,4.7),lime,9,6)
    for j in (17.85,15.72,13.2,10.6,8.35):
        p=head(j,pi)
        sph(p,(10,10,10),reed,12,8)
        sph(p+Vector((0,5,4.3)),(7.5,7.6,7.6),lime,10,7)
    for j,n in [(7.6,17),(9.5,15),(11.3,17),(13.1,14),(14.8,11),(16.0,8)]:
        for i in range(n):
            a=(i+.33*j+rng.uniform(-.135,.135))*tau/n
            p=head(j,a)
            if p.y<-31 and (p.z<804 or (abs(p.x)>17 and p.z<825)):continue
            t=(head(j,a+.016)-head(j,a-.016)).normalized()
            b=(head(j+.08,a)-head(j-.08,a)).normalized()
            norm=t.cross(b).normalized()
            r=rng.uniform(7.7,12.41)
            tile(p+norm*1.29,t*r,b*r*.92,norm,rng.choice([spot,'786349','69583c']),1.87)
            for k in range(5):
                ang=k*tau/5
                d=t*cos(ang)+b*sin(ang)
                tile(p+d*r*.65+norm*1.84,t*r*.387,b*r*.41,norm,'847250' if k%2 else spot,1.8)
    for name in ['Muzzle and throat','Mottled cheek pebbles','Smile and eyes','Granite spots and nuchal knobs']:
        vs=form._parts[name][0]
        for j,(x,y,z) in enumerate(vs):
            w=1.069+.093*exp(-((z/U-737)/51)**2)
            vs[j]=(x*w,1.03*y-.015,z-16*U+.018*y)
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


    section('Seat and shoulders')
    shape([(283,80,74),(315,95,85),(374,100,88),(435,94,83),(557,95,86),(600,85,72),
           (628,66,59),(649,55,49)],ivory,40)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' dock boot')
        # Broad toe and heel, a loose heel shaft with a folded double cuff.
        def foot(x,y,z):
            return Vector((s*(70+x-.211*y),y+.21*x,z))
        sole=[(-109,19,23),(-100,35,34),(-83,46,44),(-66,47,51),(-52,44,55),
              (-34,41,66),(-16,39,70),(5,38,77),(21,36,68),(36,33,57),(43,23,42)]
        for top in [0,1]:
            def row(y,w,h):
                return [foot(w*spow(sin(a),.75 if top else .43),y,
                             12+(h-12)*max(0,cos(a))**.81 if top else 7+7*spow(cos(a),.19))
                        for a in [i*tau/28 for i in range(28)]]
            skin([row(y,w-(2 if top else 0),h) for y,w,h in sole],rough if top else ink,28)
        for k in (-1,1):
            pipe([foot(k*w,y,13) for y,w,h in sole],2.65,belt,6,3)
            stitch([foot(k*w,y,15) for y,w,h in sole],flax,.84)
        for i in range(3):
            y,w,h=sole[3+i]
            pipe([foot((w-1)*sin(a),y+5*i+2*cos(a*3),13+(h-10)*max(0,cos(a))**.8)
                  for a in [(j/20-.5)*pi for j in range(21)]],(1.7 if i!=2 else 4),belt,6)
        shape([(38,34,39,s*71,2),(58,38,41,s*72,2),(71,31,34,s*72,2),(85,34,37,s*71,2),
               (105,31,36,s*71,2),(127,38,39,s*71,2),(151,40,44,s*71,2),
               (167,40,46,s*71,3)],rough,29,.94,.045,5)
        for i in range(3):
            circle((s*72,0,66+i*11),36-i,39-i,3.8,shade,(sin(i+1)*.14,s*.14*(-1)**i,0))
        section(side+' turned boot cuff')
        shape([(121,47,50,s*71,1),(125,50,53,s*71,0),(140,47,50,s*71,1),
               (159,48,50,s*71,1),(168,46,51,s*71,1)],belt,30,.97,.014,4)
        for z in [125,164]:
            circle((s*71,1,z),49 if z<135 else 47,52,2.4,rough)
            stitch([(s*71+49*sin(a),1-53*cos(a),z+(-4 if z>150 else 3)) for a in [i*tau/41 for i in range(42)]],flax,.57)
        section(side+' tucked breeches')
        br=[(155,35,37,71,3),(171,38,44,71,3),(183,43,45,71,2),(192,50,53,71,0),
            (208,58,66,69,-4),(229,59,68,67,-5),(255,55,66,67,-1),(281,53,67,65,2),
            (315,51,70,62,4),(351,49,71,60,6)]
        br=[(z,w,r,s*x,y) for z,w,r,x,y in br]
        leg=shell(br,4.91)
        skin([[leg(k*tau/36,z) for k in range(36)] for z,*_ in br],rough,36)
        for a in [1.32,-1.27]:
            ps=[leg(s*a,z,1.3) for z in range(173,323,5)]
            pipe(ps,1.9,belt,6)
            stitch(ps,flax,.79)
        for k in range(3):
            pipe([leg(s*(j*.09-1),188+17*k+9*cos(j*.16+k),.58) for j in range(30)],
                 [4.1*sin(pi*i/29)+.15 for i in range(30)],shade,5)
        section(side+' full sleeve')
        cuff=[(391,25,25,157,-22),(410,31,31,155,-22),(422,40,37,155,-19),
              (435,41,40,153,-15),(449,41,44,152,-12),(463,36,41,147,-10),
              (477,38,45,144,-5),(500,36,44,139,-2),(541,33,46,129,4),
              (565,37,52,116,7),(588,31,42,99,5),(603,19,29,92,3)]
        cuff=[(z,w,r,s*x,y) for z,w,r,x,y in cuff]
        sleeve=shell(cuff,4.3)
        skin([[sleeve(k*tau/40,z) for k in range(40)] for z,*_ in cuff],ivory,40)
        for k in range(6):
            a=s*pi*k/5
            pipe([sleeve(a+.15*sin(t*.4+k),405+3*t,.72) for t in range(22)],
                 [.21+2*sin(i*pi/22) for i in range(22)],'d6b387',6)
        shape([(385,26,31,157*s,-21),(390,30,31,157*s,-21),(402,32,32,157*s,-21),
               (409,34,35,157*s,-20)],oat,28,.97,.02)
        for z in [386,391,405]:
            circle((s*157,-21,z),27+(z-386)*.32,31+(z-386)*.22,2.69,ivory)
        section(side+' mottled hand')
        wrist=[(306,24,29,173,-35),(317,26,30,175,-35),(340,20,20,173,-29),
               (363,17,19,165,-24),(387,18,22,157,-21),(411,19,21,153,-19)]
        wrist=[(z,w,r,s*x,y) for z,w,r,x,y in wrist]
        shape(wrist,reed,23)
        scales(shell(wrist),314,387,9,[reed,lime,'c9a129',speck,spot])
        for j in range(3):
            y=-54+j*18
            x=s*(174+9*sin(j*pi/2))
            z=[284,272,279][j]
            ps=[(x,y,321),(x+s*4,y-2,307),(x-s,y-3,z+11),(x-8*s,y-5,z)]
            pipe(ps,[12.2,11,9,7.3],reed,12,4)
            sph(ps[-1],(8.7,7.8,10),lime,11,7)
            for i in (0,1,2):sph(Vector(ps[i])+Vector((s*5,-3,3)),(5.2,6,4.4),spot if i==0 and j==2 else lime,8,4)
        pipe([(s*165,-46,331),(s*154,-55,315),(s*148,-58,295)],[12,10,7.9],reed,10,4)
        sph((s*147,-59,293),8.2,lime,10,6)
    section('Linen undershirt')
    bl=[(229,135,118,0,-1),(266,129,107,0,-2),(332,114,106,0,-2),
        (391,108,97,0,-2),(464,99,87,0,-3),(568,95,87,0,0),(620,81,73,0,-3),(646,57,62,0,-5)]
    dress=shell(bl,2.79)
    def fall(u,v,d=0):
        z=632-v*(375+11*cos(u*tau*4)+7*sin(u*tau*9)+6*cos(u*tau))
        slot=.221*sqrt(max(0,1-((z-359)/26)**2))
        a=(2*u-1)*(pi-slot)
        return dress(a,z,d+(2+3*v)*sin(20*a+.02*z))
    grid(fall,106,62,ivory)
    for v in (.978,.994,1):
        pipe([fall(j/120,v,1.24) for j in range(121)],1.65,oat,6)
    section('Tail socket')
    surround((0,106,359),24,24,4.5,trim)
    section('Speckled coil')
    path=[(0,70,359),(0,104,358),(-8,132,343),(-6,156,321)]
    for j in range(55):
        t=j/54
        a=pi+tau*1.41*t
        r=44-37*t
        path.append((36+r*cos(a),174+24*t,323+r*sin(a)))
    radii=[20,19,18,17]+[17-.218*j for j in range(55)]
    pipe(path,radii,reed,14,2)
    for k in range(3):
        for j,p in enumerate(path[4:48:2]):
            r=radii[4+2*j]
            v=(Vector(path[5+2*j])-Vector(p)).normalized()
            n=v.cross(Vector((0,1,0))).normalized()
            p=Vector(p)+n*r*.67*(k-1)+Vector((0,r*(.69 if k!=1 else .91),0))
            sph(p,(r*.31,r*.24,r*.32),spot if (j+k*2)%5==0 else lime,8,5)
    sph(path[-1],5.53,lime)


    panels=[(268,144,122,0,0),(310,135,118,0,0),(366,127,116,0,-1),
            (422,107,104,0,-2),(474,104,99,0,-3),(494,114,112,0,-6),
            (522,108,109,0,-5),(555,100,103,0,-3),(595,99,99,0,-3),
            (626,94,86,0,2),(654,73,71,0,3)]
    robe=shell(panels,1.58)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' slate wrap')
        def overlap(u,v,d=0):
            end=306+31*s*cos(4.5*u+.46)+121*exp(-((u-.985)/.111)**2)
            z=634-(634-end)*v
            front=.617-1.09*min(1,v*3.27)+.168*sin(v*5.36)
            a=front+u*(pi+.056-front)
            offset=2.74*sin(a*12-z*.058)+1.58*sin(a*21+z*.082)
            offset+=(14 if s<0 else 3)*max(0,cos(a))
            z+=19*exp(-((u-.935)/.109)**2)*v**6
            return robe(s*a,z,d+offset)
        grid(overlap,64,40,slate if s>0 else trim)
        for u in (0,.061):
            line=[overlap(u,j/62,1.2) for j in range(63)]
            pipe(line,2.77 if not u else 1.26,slate if not u else oat,6)
            stitch(line,flax,.82)
        stitch([overlap(.025,j/45,2.4) for j in range(46)],gold,.99)
        for v in (1,.966):
            line=[overlap(j/66,v,1.7) for j in range(67)]
            pipe(line,2.4 if v==1 else 1.28,slate,6)
            stitch(line,flax,.84)
    section('Double rope belt')
    def fibre(a,h,k=0):
        w=126+3*sin(a*3+2*h)
        r=137+3*cos(a*3+.4)
        z=431+25*h+5*cos(a*2+h*2)+7*sin(a+.84*h)
        return Vector(((w+k)*sin(a),-(r+k)*cos(a)-2,z))
    for h in (0,1):
        for k in range(3):
            def cord(t):
                a=t*tau
                phase=18*a+tau*k/3
                return fibre(a,h,6.45*cos(phase))+Vector((0,0,6.45*sin(phase)))
            pipe([cord(j/240) for j in range(240)],7.46,[flax,belt,'af773a'][k],8,cl=True)
    section('Knotted rope ends')
    sph((64,-135,433),(23,19,19),belt,16,10)
    for h in (0,1):
        for k in range(3):
            line=[]
            for j in range(52):
                a=tau*(j/18+k/3)
                t=j/51
                line.append((64+8*h+8*t*(2*h-1)+5.5*sin(a),-137-9*h-10*t+5.5*cos(a),
                             437-(84+41*h)*t))
            pipe(line,6.4,[flax,belt,'af773a'][k],7)
        end=Vector((56+24*h,-147-9*h,353-41*h))
        circle(end,11,11,3.54,brass)
        for i in range(12):
            q=Vector((sin(i*2.39),cos(i*2.39),0))
            pipe([end+q*7,end+q*8+Vector((0,0,-13)),
                  end+q*12+Vector((0,0,-28+3*sin(i)))],[2.92,2.7,1.74],flax if i%2 else 'b98141',6,3)


    # A working cut of the Merrowen mantle. Its left panel hangs lower.
    section('Cropped oilskin')
    def hem(a,v,d=0):
        width=114+110*v+28*sin(v*pi)
        drop=117+15*sin(a)+13*cos(a-.35)**2-87*exp(-((a+.18)/.77)**2)-67*exp(-((a-tau+.18)/.77)**2)
        z=620+18*sin(a*.5)**2-v*drop+6*sin(3*a)*v
        fold=(4+v*6)*sin(11*a+.9*v)+2*sin(22*a)
        y=128+22*v+7*cos(3*a)+fold*.8
        return Vector(((width+fold+d)*sin(a),-(y+d)*cos(a)+2,z))
    def cape(u,v,h=0):
        return hem(-.199+u*tau,v,h)
    grid(cape,128,30,oil)
    for u in (0,1):
        pipe([cape(u,k/20,1.3) for k in range(21)],3.7,wear,7)
    for v in (0,.934,1):
        pipe([cape(j/169,v,1.1) for j in range(169)],2.3 if v else 4.1,gold if v==1 else wear,6,cl=True)
    section('Canal vine')
    def vine(u,h=0):
        return cape(u,.868+.046*sin(28*pi*u)+h,2.1)
    pipe([vine(i/230) for i in range(230)],1.74,gold,6,cl=True)
    for j in range(55):
        u=(j+.5)/55
        q=cape(u+.013,.715+.069*sin(28*pi*u),2.71)
        p=vine(u)
        mid=(q+p)*.5
        n=Vector((sin(tau*u-.199),-cos(tau*u-.199),0))
        w=n.cross(q-p).normalized()*4.6
        mesh([xyz(x) for x in (p,mid+w,q,mid-w,mid+n*2.7)],
             [(i,(i+1)%4,4) for i in range(4)],gold)
        if j%3==0:
            sph(p+n*1.7,2.67,gold,8,4)
    section('Folded hood')
    def roll(u,v,d=0):
        a=u*tau
        back=.5-.5*cos(a)
        w=79+19*v+5*sin(5*v*pi)*back
        r=91+24*v+(.4+.6*v)*51*back
        z=626+39*back-41*v*back+22*sin(v*pi)+8*sin(5*a+v*3)+9*cos(v*5*pi)
        p=5*sin(5*a+4*v)+6*sin(5*v*pi)+d
        return Vector(((w+p)*sin(a),-(r+p)*cos(a),z))
    grid(roll,88,30,oil)
    for v in [0,.38,.77,1]:
        pipe([roll(j/94,v,1.25) for j in range(94)],4.86 if v in (0,1) else 2.71,wear,8,cl=True)
    section('Canal brooch')
    p=Vector((-28,-139,613))
    e=(0,0,-.17)
    sph(p,(26,9,24),belt,24,12,e)
    surround(at(p,e,(0,-8,0)),23,21,3.8,brass,e,32)
    pin(at(p,e,(0,-11,0)),6.1,gilt,e)
    for j in range(5):
        a=j*tau/5
        pipe([at(p,e,((5+i*1.31)*cos(a+.141*i),-11,(5+i*1.31)*sin(a+.141*i)))
              for i in range(11)],1.87,brass,6)
    for side,s in [('Left',1),('Right',-1)]:
        for part in ['full sleeve','mottled hand']:
            vs=form._parts[side+' '+part][0]
            for i,(x,y,z) in enumerate(vs):
                shift=max(0,min(1,(585-z/U)/111))
                vs[i]=(x+s*U*shift*(14+23*exp(-((z/U-446)/46)**2)),y,z)
        legs=form._parts[side+' tucked breeches'][0]
        for j,(x,y,z) in enumerate(legs):
            t=max(0,min(1,(z/U-202)/42))
            legs[j]=(x*(1-.163*t),y*(1-.149*t),z)

