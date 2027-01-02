"""Fitted copies of the four original adult Birdfolk men using the expansion's wing sockets."""
from bird_men import *
import bird_men as adult

IDS=('612','622','632','642')
HIP=(472,)*4
KNEE=(258,)*4
ANKLE=(115,)*4
STANCE=(59,)*4
EYE=(828,836,834,859)
WAIST=(548,)*4
UNIT=tuple(size/(eye+53) for size,eye in zip((1.98,1.975,1.97,2.01),EYE))
CLOTH=('b77424','22213a','842d1d','e0c7a6')
DARK='292638'
OAT='f6dbaa'
OCHRE='da9840'
COLD='373446'
TEA='c59760'
SNOW='f6e8d4'
BRICK='a2441c'
TWILL='41436b'
BRONZE='d99748'
VINE='Reversible blue vine'
COLLAR='Storm collar'
LINING='inner fleece'
UP='upper latch'
DOWN='lower latch'
RING='Tether ring'
LACE='side laces'
APRON='Foundry leather'
LAPEL='Crossed silk lapels'
JAW='Singing mandible'
ENDS='Sash ribbons'
WRAP='coat hem'
ANCHOR=V((25,-75,554))
FANS=['fan '+str(i) for i in range(5)]
TAIL=['Tail fan '+str(i) for i in (-1,0,1)]


def dye(name,palette):
    colors=form._parts[name][2]
    for i,c in enumerate(colors):
        colors[i]=palette.get(c,c)


def anatomy(k):
    b.scale(UNIT[k],1)
    rows=adult.body(0)
    adult.lower(1)
    school=(1,0,0,2)[k]
    adult.wings(school)
    palette=[('ede4d9','caa48c',SNOW,'8c7977','fff5e3','efd6ae'),
             ('412726','65311c','9c562d','ce8846','733e26','945336'),
             ('161828','28283b','3a4163','5b608d','303451','444873'),
             ('352c37','464050','f3e5d7','f6e8db','deccc1','efdbcb')][k]
    dye(UPPER,{'48393b':CLOTH[k],adult.FLIGHT[0][4]:palette[4],
               '77594b':(OAT,TEA,BRICK,'bf7952')[k]})
    paint={'5d6272':('30304e','c3965f','c8a572','ccab87')[k],
           '94623d':('8a705e','e29a2e','514a53','8d654c')[k],
           'c58b58':('ddc0a3','edb843','866f73','bf9166')[k]}
    for part in [LOWER]+[side+' '+toe for _,side in SIDES for toe in TOES]:dye(part,paint)
    # Keep support loops at the knee while widening or tapering the trouser bag.
    verts=form._parts[LOWER][0]
    for i,p in enumerate(verts):
        x,y,z=V(p)/UNIT[k]
        if z<197-1e-4 or z>407:continue
        a=min(1.,max(0.,(404-z)/99))
        x=copysign(max(1.5,59+(abs(x)-59)*(1+(.25,.03,.13,-.11)[k]*a)),x)
        y*=1+(.14,.02,.08,-.13)[k]*a
        z-=max(0,(246-z)/49)*(38,11,11,49)[k]
        verts[i]=b.xyz((x,y,z))
    for part in TAIL+[side+' '+v for _,side in SIDES for v in FANS+['coverts']]:
        dye(part,dict(zip(adult.FLIGHT[school],palette)))
        tail=part in TAIL
        verts=form._parts[part][0]
        for i,p in enumerate(verts):
            x,y,z=V(p)/UNIT[k]
            z+=548-adult.WAIST[school]
            if tail:
                a=min(1,max(0,(543-z)/300))
                z+=(94,-34,18,74)[k]*a
                y+=12+19*a
                x*=.94
            elif k==3 and part.endswith('coverts'):
                z-=41*min(1,max(0,(z-576)/112))
            verts[i]=b.xyz((x,y,z))
    return rows


def portrait(k):
    z=EYE[k]
    plume=(SNOW,'6f3a24','2d324c','211d26')[k]
    cheek=('fff5e4','74351c','3a4163','f8efe9')[k]
    stripe=('8a7770','cd9153','515070','7a685a')[k]
    scale=(1.34,1.17,1.22,.91)[k]
    w=(47,39,37,22)[k]
    rows=[(686,32,31,0,0),(704,36,35,0,2),(717,w,36,0,2)]
    rows+=[(h,w*(1-.09*sin(i)),w+1,0,3) for i,h in enumerate(range(728,z-44,13))]
    rows+=[(z+h,r*scale,d*scale,0,y) for h,r,d,y in
           [(-43,30,34,2),(-32,34,38,-3),(-17,38,43,-5),(-8,40,44,-6),(4,40,45,-6),
            (17,36,42,-5),(27,33,38,-3),(35,26,28,0),(40,16,19,1),(42,6,9,3)]]
    section(NECK)
    shape(rows,lambda i,j:cheek if z-42<rows[i][0]<z+10 and min(j,21-j)<8 else plume,22)
    section('Nape feathers')
    for s,side in SIDES:
        for i in range(8):
            a=s*(.22+.377*i)
            for layer in range(2 if k!=3 else 1):
                h=z-(16+42*layer)
                if k in (0,2) and layer and i>=3:h+=34
                color=cheek if layer==0 and i<6 else stripe if i%2 else plume
                if k==2 and i<3 and layer:color='bdb4ae'
                feather(spot(rows,a,h),spot(rows,a,h-38+6*cos(i),7),
                        12,color,plume if i%2 else None,(cos(a),sin(a),0),(.9*sin(a),-5*cos(a),1))
    section('Swept crest')
    for s,side in SIDES:
        for i in range(15):
            q=i/14
            p=V((s*(6+31*q)*scale,-34+34*q,z+25-31*q))
            dest=V((s*(9+(82,47,36,26)[k]*q),(78,131,114,124)[k]-46*q+7*sin(17*q),
                    z+(52,42,38,47)[k]-(23,77,74,98)[k]*q+9*sin(31*q)))
            if k==0:dest.y-=35*q
            feather(p,dest,10 if k!=3 else 7,('bf271c' if k==3 and i<8 else plume if i%2 else cheek),stripe,
                    (s*(1-q),-.4*q,q),(s*11,8,(12,17,14,55)[k]))
            if k==3:
                feather(p,(s*24*q,28+14*q,z+53-26*q),9,'b41d21','e6452c',(1,0,0),(0,-9,4))
    section(BILL)
    path=[[(41,18,-6,16),(55,18,-9,16),(68,14,-14,12),(73,10,-23,10),(73,5,-32,7),(70,1,-39,1)],
          [(39,20,-7,15),(60,19,-9,17),(80,16,-14,15),(96,12,-22,11),(103,6,-31,8),(100,1,-44,1)],
          [(37,22,-9,15),(58,21,-10,17),(83,17,-16,16),(103,13,-21,14),(118,9,-28,11),(126,5,-37,7),(127,1,-49,1)],
          [(31,16,-6,12),(48,16,-7,12),(68,14,-9,10),(95,10,-14,8),(114,7,-20,6),(137,4,-32,4),(150,.5,-45,.5)]][k]
    bill=('40383b','45414a','554c56','be8653')[k]
    b.skin([[(w*sin(tau*j/14),-y,z+h+d*cos(tau*j/14)) for j in range(14)]
             for y,w,h,d in path],lambda i,j:INK if j in (3,10) else
             GOLD if k==1 and i<=1 else bill if j not in (4,5,6,7,8,9) else '362c34')
    if k==3:
        section(JAW)
        b.skin([[(w*.87*sin(tau*j/10),-y,z+h-d+2+min(4,d*.54)*cos(tau*j/10)) for j in range(10)]
                for y,w,h,d in path], '7a533a')
    for s,side in SIDES:
        section(BILL)
        orb((s*9,-53,z+1),(2,5,1.8),INK,7,4,(.2,0,0))
        section(GAZE)
        x=24*scale
        y=-4-35*scale
        for dx,dy,dz,r,c,n,m in [(0,1,1,13,DARK,10,6),(.3,-4,.3,11,INK,9,5),
                (1,-7,0,8,'ffae27',10,5),(1,-10,0,5,'17111e',8,5),(.1,-14,3,1.8,CREAM,6,4)]:
            orb((s*(x+dx),y+dy*.69,z+dz),(r,r*.61,r),c,n,m,(0,0,s*.48))
        pipe([(s*9,y-6,z+6),(s*(x-3),y-3,z+11),(s*(x+9),y+4,z+17),
              (s*(x+15),y+17,z+16)],[2.5,5,4,.9],cheek if k==0 else plume,6)
        for i in range(3):
            feather((s*(x-8+i*5),y-5+i,z+8+i*2),(s*(x+22+i*6),y+13+i*8,z+15+i*3),
                    4,cheek if k==0 else plume,stripe,(.33*s,0,1),(0,-5,2))


def taper(k,s,t,u,pad=0):
    a0=(.05,.08,1.05,.04)[k]+(.09,.26,.13,.16)[k]*t
    a1=(2.51,2.52,2.32,2.49)[k]-.26*t
    a=a0+(a1-a0)*u
    depth=(142-45*u,251+45*u,200-36*u,378+37*u)[k]
    z=544-depth*t+10*t*t*sin(5*u+.61)
    q=1-(1-t)**3
    r=2.3*sin(13*u+2*t)*t+pad
    w=79+q*(54,61,73,55)[k]+t*t*(0,12,0,12)[k]+r
    d=65+q*(52,62,69,55)[k]+r
    return V((s*w*sin(a),-d*cos(a),z))


def skirt(k):
    for s,side in SIDES:
        section(side+' '+WRAP)
        def panel(t,u,pad=0):return taper(k,s,t,u,pad)
        n=(7,14,9,17)[k]
        base=CLOTH[k] if k!=2 else '4b3631'
        trim=(OCHRE,'c99654','b87849','c8a47a')[k]
        sheet(panel,n,14,lambda i,j:trim if i==n-1 or j in (0,13) else base)
        if k==1:
            def at(t,q):return panel(t,.76+q,4)
            for i in range(3):
                w=(i-1)*.063
                a=.45+.136*i
                stroke([at(.92-t*(.92-a),w*2*t) for t in (0,.25,.5,.75,1)],1.9,TEA,(0,1,0))
                for j in range(5):
                    t=.81-j*(.78-a)/5
                    u=w*2*(.92-t)/(.92-a)
                    for sign in (-1,1):
                        stroke([at(t,u),at(t-.034,u+sign*.026),at(t-.061,u+sign*.036)],
                               [1,4,1],GOLD,(0,1,0))
        if k==3:
            def overlap(t,q):
                a=.07+t*(.1+.11*q)+q*(2.49-.55*t)
                h=538-t*(137+218*(1-q))
                return spot([(141,161,146),(402,151,143),(495,117,99),(541,85,72)],s*a,h,7)
            sheet(overlap,10,14,lambda i,j:OAT if j in (0,13) or i==9 else 'e6d2b8')
            cord(lambda t:overlap(t,0),10,1.8,TEA)


def neckline(k):
    section(COLLAR)
    for s,side in SIDES:
        def collar(t,u):
            a=s*(pi*u+(.14+t*.29)*(1-u))
            w=46+t*(23,33,13)[k]
            d=62-16*u+9*t
            h=681+26*u+t*((46,31,44)[k]+30*sin(2.42*u))
            if k in (0,2):
                d+=u*(9+6*t)
                w+=6
                h-=13*u*t
            return V((w*sin(a),-d*cos(a),h))
        sheet(collar,6,12,lambda i,j:(OCHRE if k==0 else TEA) if i==5 or j==0 else CLOTH[k])
        if k!=1:continue
        for i in range(15):
            q=i/14
            p=collar(.92,q)
            orb(p,14,'b28d6b',7,4)
            feather(p+V((0,0,14)),collar(.36,q)+V((s*9,8*sin(pi*(q-.5)),0)),
                    13,OAT if i%2 else FLAX,'ac866a',(cos(pi*q),sin(pi*q),0))


def latch(s,j):
    return V((s*(81-7*j),-20,553+29*j))


def guard(k,rows):
    neckline(k)
    section('Front and rear harness')
    for back in (False,True):
        for s,side in SIDES:
            def strap(t,q):
                a=s*((pi if back else 0)+(-1 if back else 1)*(.034+(.78-.04*back)*t+.256*q))
                return spot(rows,a,601+(39 if back else 0)+t*(111-39*back),6)
            sheet(strap,10,4,lambda i,j:COLD if j in (1,2) else CHAR)
        path=[on(rows,0,h,6,back) for h in range(520,645 if back else 605,8)]
        b.band(path,23,4,COLD,(0,1 if back else -1,0))
        b.buckle(path[-1],26,14,2)
    for s,side in SIDES:
        section(side+' '+LINING)
        def lining(t,q):
            a=t*tau
            return V((s*(78+q*8-5*cos(a)),42*sin(a),665+56*cos(a)))
        sheet(lining,22,3,lambda i,j:'ffe9c9' if j==0 else 'dfbb84')
        pipe([lining(i/22,.97) for i in range(22)],8,OAT,6,True)
        for i in range(11):
            a=(.25+i/22)
            orb(lining(a,.73),10,'ffedc8',6,3)
        for j,name in enumerate((DOWN,UP)):
            anchor=latch(s,j)
            section(side+' hinges')
            b.band([anchor+V((-s*17,-18,0)),anchor,anchor+V((-s*7,38,0))],18,5,CHAR,(s,0,0))
            section(side+' '+name)
            b.buckle(anchor+V((4*s,12,0)),24,18,2.2,s*pi/2)
        section(side+' ankle down')
        for i in range(10):
            a=tau*i/10
            feather((s*59+22*sin(a),6-25*cos(a),163),
                    (s*59+28*sin(a),8-31*cos(a),118+6*sin(14*a)),12,SNOW,FLAX,(cos(a),sin(a),0))
    section('Throat buckle')
    b.buckle(on(rows,43,688,13),22,18,3,.54)


def sash(k):
    x=(-37,-42,38)[k-1]
    colors=[None,('472b24','6b4130'),(BRICK,'c77b46'),(INDIGO,'3f3c5a')][k]
    section('Bound waist')
    shape([(h,82+3*cos(i),69+2*cos(i),0,1) for i,h in enumerate(range(513,575,7))],
          lambda i,j:colors[i%2],24,cap=False)
    if k==1:b.buckle((7,-71,551),34,24,3)
    else:orb((x,-69,530),17,colors[0],8,5)
    orb((x,-80,536),15,colors[0],8,5)
    section(ENDS)
    for j in range(2):
        def ribbon(t,u):
            v=2*u-1
            r=1-(1-t)**3
            return V((x+copysign((22+19*j)*r,x)+v*(14+5*r),
                      -94-((71 if k==2 else 106)+8*j)*r+v*3,534-t*(160+58*j+22*(k==3))+13*v*t))
        sheet(ribbon,13,7,lambda i,j:GOLD if i==11 or j==0 else
              INDIGO if k==3 else '9f3722' if j%3 or k==1 else OAT)
        for i in range(9):
            p=ribbon(1,i/8)
            stroke([p,p+V((i%3,0,-13-7*(i%2)))],[1.9,1],TEA if k==3 else BRICK)


def rider(k,rows):
    neckline(k)
    sash(k)
    section('Diagonal overlap')
    sheet(lambda t,q:spot(rows,-.57+.82*t+1.07*q,563+128*t,5),
          10,7,lambda i,j:TEA if j==0 else '25243b')
    for j in range(4):
        h=579+29*j
        x=-28+12*j
        pts=[on(rows,x+dx,h+dx*.17,11) for dx in (-15,0,15)]
        pipe(pts,3,b.brass,6)
        for v in pts[::2]:orb(v,5,b.brass,6,3)
    section(RING)
    centre=V((40,-102,532))
    b.band([ANCHOR,(33,-90,544),centre],16,5,CHAR)
    pipe([centre+V((12*sin(tau*i/14),0,12*cos(tau*i/14)-11)) for i in range(14)],3,b.brass,6,True)
    for s,side in SIDES:
        section(side+' leg wraps')
        shape([(64,17,18,s*59,6),(72,20,20,s*59,8),(118,25,26,s*59,12),
               (157,30,31,s*59,6),(193,37,37,s*59,2)],'5e3726',13)
        for direction in (-1,1):
            def cordon(t):
                r=19+17*t
                return V((s*59+r*sin(direction*t*tau*2.6),7+3*sin(pi*t)-r*cos(t*tau*2.6),71+117*t))
            cord(cordon,22,2.4,'9e6142')


def founder(k,rows):
    neckline(k)
    sash(k)
    section(APRON)
    def leather(t,u):
        r=1-(1-t)**3
        v=2*u-1
        return V((v*(77+44*r),-(87+54*r-23*v**2),530-t*(266-19*v**2)))
    sheet(leather,14,16,lambda i,j:'6c4735' if i==13 or j in (0,15) else '47312b')
    cord(lambda q:leather(1,q),16,2.1,TEA)
    for s,side in SIDES:
        section(side+' '+LACE)
        def loop(i,j):return spot(rows,s*(1.12+.55*i),581+j*21,10)
        for j in range(3):
            for i in range(2):
                orb(loop(i,j),5,b.brass,7,4)
                if j<2:pipe([loop(i,j),loop(1-i,j+1)],2.2,GOLD,5)
        section(side+' apron tie')
        for d in (-1,1):
            pipe([leather(.18,0 if s<0 else 1),taper(k,s,.08,.094),
                  taper(k,s,.31,.05)+V((s*4,7*d,0))],2.7,TEA,5)
        section(side+' leg wraps')
        shape([(72,19,21,s*59,8),(80,22,25,s*59,8),(116,25,27,s*59,12),
               (164,29,30,s*59,6),(188,38,38,s*59,3)],'57372d',14)
        section(side+' calf buckle')
        for i in range(2):
            h=97+48*i
            anchor=V((s*(84+5*i),2,h))
            b.buckle(anchor,19,13,2.4,s*pi/2)
            b.band([anchor+V((-s*9,-19,0)),anchor,anchor+V((-s*12,32,0))],12,4,LEATHER,(s,0,0))


def singer(k,rows):
    sash(k)
    section(LAPEL)
    for s,side in SIDES:
        def collar(t,u):
            a=s*(-.12+1.01*t+.32*u)
            h=633+t*78
            return spot(rows,a,h,8+4*s)
        sheet(collar,11,4,lambda i,j:'c4936f' if j in (0,3) else 'fff0d6')
    section('Five gold clasps')
    for j in range(5):
        h=564+19*j
        p=[on(rows,x,h,13) for x in (-19,0,19)]
        pipe(p,2.7,b.brass,6)
        for v in p:orb(v,4.2,b.brass,7,4)
    section(VINE)
    # Both faces in the drawing belong to a single stole, closed over the
    # right shoulder. Keep one colour grid for the edge and the silk.
    rails=[(145,-157,108),(134,-155,201),(132,-153,289),(115,-152,414),
           (99,-124,568),(82,-91,664),(65,-56,696),(61,-15,719),
           (61,15,719),(65,60,697),(82,84,653),(106,111,558),(126,128,410),
           (141,133,287),(144,152,196),(157,154,112)]
    def stole(t,u,lift=0):
        v=u*2-1
        w=t*15
        i=min(14,int(w))
        x,y,h=V(rails[i]).lerp(V(rails[i+1]),w-i)
        a=pi*min(1,max(0,(w-5)/5))
        hem=max(0,1-min(t,1-t)*5)
        r=lift+2.7*sin(v*5+17*t)
        return V((-x+(21+5*hem)*v+11*hem*sin(w*5),y-r*cos(a),
                  h+v*hem*27*cos(t*34)+r*sin(a)))
    sheet(stole,45,9,lambda i,j:OAT if j in (0,8) or i in (0,44) else
          TWILL if j in (1,7) else INDIGO)
    for back in (False,True):
        def place(t,u=0):
            q=.493+.205*sin(t*16.6)+u
            return stole(.024+t*.381 if not back else .976-t*.381,q,3.8)
        out=(0,1 if back else -1,0)
        stroke([place(i/46) for i in range(47)],1.8,OAT,out)
        for j in range(14):
            t=.055+j*.064
            d=-1 if j%2 else 1
            stroke([place(t),place(t+.024,.106*d),place(t+.047,.153*d)],
                   [.65,4.5,1.1],GOLD,out)


def build(k):
    rows=anatomy(k)
    portrait(k)
    skirt(k)
    (guard,rider,founder,singer)[k](k,rows)
