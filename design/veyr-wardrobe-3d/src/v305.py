"""The Cutter in the Felt Workshop. Three real front channels and two open pockets."""
from horn_shift import *


CHECK=('992a20','65201a','b95a48','813023')
FOLDS=('Top checked fold','Middle checked fold','Bottom checked fold')


def two_tone(i,j):
    return CHECK[(i%2==0)*2+(j%3==0)]


def fold(i):
    # Each opening is bounded by the front lip, lining, two sides and a bottom.
    # Return the mouth as a target for the corresponding scrap.
    section(FOLDS[i])
    z=501-78*i
    d=120+25*i
    rings=[]
    for j in range(7):
        t=j/6
        row=[]
        for back in (False,True):
            for m in range(15):
                u=(m/7-1)*(1 if not back else -1)
                x=(68+5*i+2*t)*u
                y=-d-(4+39*t**.62 if not back else -4-t*3)+9*u*u
                h=z-(1-t)*72-18*sin(pi*abs(u))+6*abs(u)+6*int(back)*t
                row.append((x,y,h))
        rings.append(row)
    patch(rings,lambda j,m:two_tone(j,m),closed=True)
    # Turn the lip and lining into one shell with a shared bottom seam.
    _,faces,colours,smooth=form._parts[FOLDS[i]]
    for m in range(14):
        faces.append((m,m+1,28-m,29-m))
        colours.append(RUST)
        smooth.append(False)
    section('Channel stays')
    # Stitch each channel to the apron at both ends.
    for u in (-1,1):
        band([(u*(58+4*i),-d,z-12),(u*58,-114,z-14),(u*52,-81,z-18)],13,3,
             RUST,(0,0,1))
    return (0,-d-20,z)


def pocket(s,side):
    section(side+' scrap pocket')
    rings=[]
    for i in range(7):
        t=i/6
        x=145+5*(1-t)
        row=[]
        for j in range(24):
            a=tau*j/24
            row.append((s*x+40*b.spow(sin(a),.56),-128-29*b.spow(cos(a),.61),
                        311+114*t+8*abs(sin(a))**2-8*cos(a)*t))
        rings.append(row)
    patch(rings,lambda i,j:CLOUD if i==5 else FELT,closed=True)
    _,faces,colours,smooth=form._parts[side+' scrap pocket']
    faces.append(tuple(reversed(range(24))))
    colours.append(FELT)
    smooth.append(False)
    section(side+' pocket stitch')
    bloom((s*147,-157,359),16,LINEN,n=6)
    return s*145,-128,425


def skirt(s,side):
    section(side+' grey coat')
    def at(t,u,r=0):
        a=.57+(pi-1.11)*u
        w=95+58*(1-(1-t)**5)+58*t
        d=78+51*(1-(1-t)**6)+30*t
        r+=6*t*sin(9*a+3*t)
        return s*(w+r)*sin(a),-(d+r)*cos(a),554-t*(390+11*cos(5*a))
    sheet(at,14,16,lambda i,j:CLOUD if i==13 or j in (0,15) else FELT)
    for u in (0,1):
        pipe([at(i/14,u) for i in range(15)],3,LINEN,4)
        section(side+' hem flowers')
        def pt(x,z):
            return at(.954-z/403,(.13 if not u else .84)+x/452,3)
        vine(pt,34,63,GOLD,RED)
        bloom(pt(9,43),14,CREAM,n=5)
        section(side+' grey coat')
    pocket(s,side)


def boot(s,side):
    section(side+' shoe')
    sole=[(0,32,72,81,-24),(7,36,77,81,-24),(14,37,78,81,-24),
          (23,36,71,81,-21),(37,35,55,81,-13),(51,33,42,81,-5),
          (77,31,34,81,1),(102,35,42,81,3),(111,37,45,81,3)]
    rows=[(z,w,h,s*x,y) for z,w,h,x,y in sole]
    shape(rows,lambda i,j:INK if i==0 else LINEN if i in (1,7) else BARK,14,.86)
    section(side+' boot bindings')
    for j in range(4):
        z=51+13*j
        pipe([on(rows,s*(81+u),z,2) for u in (-11,0,11)],2,STRAW,4)


def build():
    k=2
    portrait(k)
    rows=body(k,lambda i,j:RUST if min(j,31-j)<6 else FELT)
    section('Felt collar')
    shape([(700,56,50),(724,45,41),(740,44,39)],RUST,16)
    for z in range(582,749,25):
        orb(on(rows,0,z,2),6,b.brass,6,4)
    for s,side in SIDES:
        section('Felt collar')
        def lapel(t,u):
            a=s*(.54+2.6*u)
            w=46+t*(94+8*sin(a)**2)
            return (w*sin(a),-(40+t*(73-41*max(0,-cos(a))))*cos(a),
                    738-t*(42+41*cos(a))+27*sin(pi*t)-32*t**5)
        sheet(lapel,6,13,lambda i,j:CLOUD if i==5 else FELT)
        pipe([lapel(1,j/13) for j in range(14)],3.7,LINEN,4)
        bloom(lapel(.74,.036),16,CREAM,n=6)
        bloom(lapel(.74,.8),12,RED,True,n=5)
        arm=arms(k,s,side,lambda i,j:CLOUD if i in (0,3) else FELT,
                  [2.41,2.52,2.47,2.29,1.94,1.81,1.94,1.84,1.79,1.92,1.93,1.89,1.72,1.48,1.29,1.07])
        section(side+' cuff flowers')
        for z,r,c in [(488,13,RED),(506,10,CREAM)]:
            w,d,x,y=b.sample(arm,z)
            bloom(on(arm,x+s*2,z,4),r,c,n=5)
        legs(k,s,side)
        boot(s,side)
        skirt(s,side)
    section('Floral point')
    def apron(t,u):
        return (u-.5)*(145+49*t),-84-30*(1-(1-t)**4),551-t*(348-48*abs(2*u-1))
    sheet(apron,12,10,lambda i,j:STRAW if i==11 else CREAM)
    vine(lambda x,z:(x,-117,223+z),43,99,PINE,RUST)
    for i in range(3):
        x,y,z=fold(i)
        section('Strip '+str(i+1))
        shape([(z-32,14,4,x,y),(z+10,14,4,x,y)],(CREAM,GOLD,STRAW)[i],6,.44)
    section('Thick offcut')
    shape([(387,21,11,-145,-128),(440,21,11,-145,-128)],STRAW,7,.55)
    section('Rear lining')
    sheet(lambda t,u:((u-.5)*(127+65*t),82+51*sin(1.5*t),553-340*t),9,7,RUST)

    for i in range(4):
        section('Rear checked loops')
        def back(t,u):
            d=2*u-1
            return (67+9*i)*d,84+15*i+35*sin(t*pi*.79)-14*d*d,549-i*81-t*(101+19*cos(2*pi*d))
        sheet(back,6,12,two_tone)
    section('Jacquard belt')
    shape([(536,107,91),(545,107,91),(567,96,79),(574,96,78)],
          lambda i,j:STRAW if i in (0,2) or j%4==1 else RUST,24)
    orb((66,-68,553),16,RUST,8,5)
