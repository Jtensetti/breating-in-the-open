"""Motion copies of 611–641. Garments rebuilt around the shared adult wing sockets.
The original Blender studies, static GLBs and m611–m641 drawings remain independent.
"""
from bird_first import *

SNOW='Snow line'
QUILT='quilt skirt'
POCKET='rescue pocket'
POPPY='poppy coat'
APRON='Gathered pear pocket'
ARCH='apron arch'
BUTTON='apron button'
WRAP='split wrap'
MANTLE='Right signal mantle'
SASH='Knotted sash ends'
CLASP='Compass clasp'
ROPE=V((0,71,655))
PIN=V((-55,-51,687))
RED='9f251f'
TEA='dfb77d'
STORM='213d32'
SILK='456468'


def collar(k):
    warm=(None,'a62e22',STORM,RED)[k]
    section('Standing collar')
    for s,side in SIDES:
        def flap(t,q):
            a=s*(pi*q+(.14+.24*t)*(1-q))
            height=(77 if k==1 else 59)*(.65+.37*sin(2.42*q))
            return V(((42+t*(27 if k==1 else 11))*sin(a),-(62-24*q+11*t)*cos(a),
                      684+24*q+t*height))
        sheet(flap,5,10,lambda i,j:('db6644' if k==1 else GOLD) if i==4 or j==0 else warm)
        cord(lambda t:flap(t,0),5,1.9,FLAX if k==1 else GOLD)


def waist(k):
    section('Waist binding')
    colors=[None,(LEATHER,'4b2e2a'),(LEATHER,'4c2b21'),(RED,'97542e'),(SILK,'334b45')][k]
    shape([(523,79,67),(529,77,65),(547,73,62),(552,71,61)],
          lambda i,j:colors[0] if i==1 else colors[1],24,cap=False)


def cut(k,s,t,u,pad=0):
    a0=(.06,.07,.07,.76,.19)[k]+t*(.04,.06,.37,.09,.16)[k]
    a1=(2.4,2.52,2.57,2.36,2.54)[k]-.29*t
    a=a0+(a1-a0)*u
    depth=(0,89+20*sin(pi*u),238+101*u,226-118*u,235+35*u)[k]
    h=540-depth*t+10*t*t*sin(5*u+.61)
    q=1-(1-t)**3
    r=2.3*sin(13*u+2*t)*t+pad
    w=78+q*(0,44,41,98,36)[k]+t*t*(0,0,17,0,0)[k]+r
    d=67+q*(0,28,44,75,47)[k]+r
    return V((s*w*sin(a),-d*cos(a),h))


def rescue(k,rows):
    collar(k)
    waist(k)
    section('Cream Y harness')
    for back in (False,True):
        for s,side in SIDES:
            def at(t,q):
                z=646+61*t
                return spot(rows,s*((pi if back else 0)+(-1 if back else 1)*(.09+.79*t+.25*q)),z,6)
            sheet(at,7,3,TEA)
            cord(lambda t:at(t,.22),7,1.4,CREAM)
        path=[on(rows,0,h,7,back) for h in (528,550,575,590,610,628,647)]
        b.band(path,20,5,TEA,(0,1 if back else -1,0))
        b.buckle(path[-1],18,19,3)
        b.buckle(path[2],21,16,2)
    section(SNOW)
    for n in range(4):
        r=26+n*4
        pts=[ROPE+V((r*sin(tau*i/20),n*5+4*sin(3*tau*i/20),r*1.08*cos(tau*i/20)-n*3))
             for i in range(20)]
        pipe(pts,6,TEA if n%2 else 'b78855',5,True)
        for j in (0,5,10,15):pipe([pts[j],pts[j].lerp(pts[(j+1)%20],.24)],6.6,RUST,5)
    # The strap returns under the coil. Keep its across-grain vector
    # horizontal through the bend so the last ring has full width.
    path=[V(p) for p in [(0,49,665),(0,80,698),(0,94,674),(0,99,638),(0,92,609),(0,74,598),(0,39,596)]]
    hoops=[]
    for i,p in enumerate(path):
        tangent=path[min(len(path)-1,i+1)]-path[max(0,i-1)]
        out=V((1,0,0)).cross(tangent).normalized()
        hoops.append([p+V((x,0,0))+out*y for x,y in [(8,2),(-8,2),(-8,-2),(8,-2)]])
    b.skin(hoops,LEATHER,False)
    orb((0,98,622),5,b.brass,7,4)
    for s,side in SIDES:
        section(side+' '+QUILT)
        sheet(lambda t,q:cut(k,s,t,q),6,10,lambda i,j:SCARLET if (i+j)%2 else RED)
        cord(lambda q:cut(k,s,1,q),10,2.3,COPPER)
        section(side+' '+POCKET)
        x=s*74
        box((x,-69,485),(58,29,53),RED,3,(0,-s*.18,s*.46))
        box((x,-82,498),(60,7,23),'c14424',2,(0,-s*.18,s*.46))
        orb((x,-88,496),5,b.brass,7,4)
        section(side+' wool gaiter')
        shape([(62,17,20,s*63,8),(67,22,25,s*63,10),(80,20,23,s*63,13),
               (105,26,29,s*63,10),(138,27,30,s*63,5),(151,29,32,s*63,4)],
              lambda i,j:COPPER if i in (0,4) and j%2 else '78584a',12)
        section(side+' knee plate')
        orb((s*63,-52,254),(38,19,42),LEATHER,10,6)
        orb((s*63,-60,254),(32,15,37),b.iron,10,6)
        for dx in (-19,19):
            for h in (236,272):orb((s*63+dx,-72,h),4,b.brass,6,3)
    section('Spotted throat')
    for i in range(-2,3):
        for j in range(4):
            p=V((i*8,-29+i*i*.78,737+11*j+4*(i%2)))
            stroke([p,p+V((1,-2,7))],[.32,2.5],COAL)


def scout(k,rows):
    collar(k)
    waist(k)
    section('Gilt rosette')
    orb((0,-69,534),(21,7,16),b.brass,10,6)
    bloom(V((0,-76,534)),13,TEA,False,7)
    section('Gold frog closures')
    for j in range(4):
        h=575+j*33
        x=-21+5*j*j
        p=on(rows,x,h,6)
        orb(p,7,b.brass,7,4)
        for s in (-1,1):
            pipe([p,on(rows,x+14*s,h+5,7),on(rows,x+23*s,h,6),on(rows,x+11*s,h-4,7),p],
                 1.8,b.brass,4)
    for s,side in SIDES:
        stroke([spot(rows,s*.77,h,3) for h in range(548,706,9)],1.2,GOLD)
        section(side+' '+POPPY)
        sheet(lambda t,q:cut(k,s,t,q),13,13,lambda i,j:GOLD if i==12 or j in (0,12) else STORM)
        for rear in (False,True):
            def p(t,u):return cut(k,s,t,1-u if rear else u,6)
            back=(0,1 if rear else -1,0)
            stroke([p(.19+i*.068,.24+.053*cos(i)) for i in range(11)],2.2,GOLD,back)
            for i in range(5):
                t=.43+.11*i
                v=.23
                shift=.061 if i%2 else -.057
                stroke([p(t,v),p(t-.066,v+shift),p(t-.11,v+shift*1.41)],[1,4,1],WHEAT,back)
            for a,r in ((.312,9),(.51,22),(.79,13)):
                start=p(a,.186)
                for i in range(8):
                    angle=tau*i/8
                    dt=cos(angle)*r/259
                    du=sin(angle)*r/205
                    stroke([start,p(a+dt*.71,.186+du*.71),p(a+dt,.186+du)],
                           [1,r*.31,r*.21],SCARLET if i%2 else 'd14324',back)
                orb(start+V((0,3 if rear else -3,0)),r*.3,INK,6,3)
        section(side+' scout buttons')
        for h in (186,202,218):orb((s*90,-6,h),4,b.brass,7,4)
        section('Gold frog closures')


def pocket(t,q,pad=0):
    u=q*2-1
    r=(1-(1-t)**3)
    a=u*(.98+.09*r)
    h=530-256*t+101*abs(u)**3*t*t
    w=79+r*96
    d=74+r*(69+7*cos(9*u))+pad
    return V((w*sin(a),-d*cos(a),h))


def lip(t,q):
    u=2*q-1
    base=pocket(1,q)
    return base+V((u*4,-5-12*sin(pi*t)*(1-u*u),t*(69-62*abs(u)**3)))


def picker(k,rows):
    # Keep the inner flight groups outside the gathered side panels.
    for s,side in SIDES:
        for name in FANS+['coverts']:
            vs=form._parts[side+' '+name][0]
            for i,(x,y,z) in enumerate(vs):
                vs[i]=(x+s*min(28,max(0,(623-z/UNIT[k])*.22))*UNIT[k],y,z)
    collar(k)
    waist(k)
    section('Green bodice')
    for i in range(5):
        h=566+18*i
        for s in (-1,1):pipe([on(rows,s*(16-v*8),h+v*3,5) for v in range(5)],1.6,GOLD,4)
    section('Red embroidered waistcoat')
    for s,side in SIDES:
        def edge(t,u,r=0):return spot(rows,s*(.42+.18*t+.82*u),559+137*t+12*u,7+r)
        sheet(edge,8,7,lambda i,j:GOLD if j in (0,6) or i==0 else RED)
        stroke([edge(t,.44,2) for t in (0,.18,.41,.62,.85,1)],1.6,GOLD)
        for j in range(4):
            p=edge(.13+j*.22,.43,4)
            bloom(p,9,TEA,False,6)
            petal(p,s*9,13,2.6,TEAL)
    sheet(lambda t,q:spot(rows,2.+q*2.28,559+t*143,5),10,12,RED)
    for s,side in SIDES:
        def v(x,h):return on(rows,s*x,h,9,True)
        stroke([v(0,h) for h in range(568,697,12)],1.6,GOLD,(0,1,0))
        for i in range(3):
            h=590+i*31
            stroke([v(0,h),v(16,h+19),v(36,h+25)],1.5,GOLD,(0,1,0))
            bloom(v(36,h+25),10,TEA,True,6)
    section(APRON)
    # The mouth doubles back along the same edge as the outer apron.
    def fold(t,q):
        row=t*19
        return pocket(row/14,q) if row<=14 else lip((row-14)/5,q)
    sheet(fold,19,20,lambda i,j:TEA if i==18 else 'a76429' if j%3==0 else WHEAT)
    for s,side in SIDES:
        section(side+' '+ARCH)
        sheet(lambda t,q:cut(k,s,t,q),10,12,lambda i,j:TEA if i==9 else WHEAT if j%3 else 'a56429')
        section(side+' '+BUTTON)
        p=lip(1,1 if s==1 else 0)
        orb(p,9,b.brass,8,5)
    section('Apron knot')
    orb((47,-60,533),(19,16,17),RED,9,6)
    for j in range(2):
        section('Hip tie '+str(j))
        def strip(t,q):
            v=2*q-1
            r=1-(1-t)**3
            return V((43+10*j+45*r+v*13,-68-93*r+j*12+v*4,534-(142+j*43)*t))
        sheet(strip,11,6,lambda i,j:RED if j in (1,4) else TEA if i%4==0 else '8e2e28')


def pilot(k,rows):
    waist(k)
    section('Midnight lapels')
    for s,side in SIDES:
        def lapel(t,q):
            h=550+t*153
            a=s*(-.55+t*1.19+.43*q)
            return spot(rows,a,h,8+4*s)
        sheet(lapel,11,4,lambda i,j:'3c3a54' if j in (0,3) else NAVY)
        cord(lambda t:lapel(t,0),11,1.5,TEA)
        section(side+' '+WRAP)
        sheet(lambda t,q:cut(k,s,t,q),12,12,lambda i,j:'4b4256' if i==11 or j==11 else NAVY)
        def flap(t,q,r=0):
            a=.21+t*.12+q*(2.44-.42*t)
            h=533-t*(108+94*(1-q))
            p=spot([(318,123,128),(438,117,118),(511,86,84),(535,78,71)],s*a,h,7+r)
            return p
        sheet(flap,9,10,lambda i,j:'393953' if j==0 else NAVY)
        cord(lambda q:flap(1,q),10,1.6,TEA)
        section('Midnight lapels')
    section('Sea green cinch')
    shape([(508,81,73),(518,82,72),(533,79,69),(540,77,64),(557,70,62),(566,67,61),(575,66,61)],
          lambda i,j:SILK if i%2 else '2b4d4d',20,cap=False)
    orb((44,-62,524),17,SILK,10,5)
    section(SASH)
    for j in range(2):
        def sash(t,q):
            r=1-(1-t)**3
            v=2*q-1
            return V((44+27*r+j*21+v*9,-70-78*r+j*7+v*3,527-t*(202-j*55)+6*v))
        sheet(sash,11,5,lambda i,j:TEA if j==4 or i==10 else SILK)
    section(CLASP)
    orb(PIN,(16,8,16),b.brass,10,6)
    bloom(PIN-V((0,6,0)),13,TEA,False,8)
    section(MANTLE)
    def drape(t,q,h=0):
        a=q*pi
        x=-42-t*(69+33*sin(a))-(8+17*t)*sin(a)
        y=-(58+24*t+h)*cos(a)
        z=693+27*sin(a)-t*(78+10*q)+31*sin(t*pi)
        return V((x-h*sin(a),y,z))
    sheet(drape,11,13,lambda i,j:TEA if j in (0,12) or i==10 else '3b4b55')
    for rear in (False,True):
        def p(t,q):return drape(t,1-q if rear else q,3)
        stroke([p(t/10,.18+.07*sin(t)) for t in range(1,11)],1.7,TEA)
        for i in range(5):
            t=.24+.142*i
            stroke([p(t,.19),p(t-.042,.09),p(t-.1,.08)],[.66,3,.75],TEA)
            stroke([p(t,.19),p(t-.046,.26),p(t-.086,.27)],[.66,3,.75],TEA)


def build(k):
    rows=start(k)
    (None,rescue,scout,picker,pilot)[k](k,rows)
