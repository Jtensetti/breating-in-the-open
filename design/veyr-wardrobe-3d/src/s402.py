"""S402. Brocade chair, the returning sash and a pierced tail vent."""
from knyt_interim import *

ROWS=[(72,215,164),(117,213,167),(169,211,168),(266,201,158),
      (320,191,148),(389,173,140),(462,153,128),(528,131,109),
      (593,113,104),(644,109,91),(681,96,81),(714,78,70)]


def coat(a,z,r=0):
    w,d=b.sample(ROWS,z)
    q=2.3*cos(18*a)+r
    return V(((w+q)*sin(a),-(d+q)*cos(a),z))


def train(t,u,back):
    # The facing sweeps from the left pin to the right hem on each side.
    a=.88-(1.2+.49*t)*t+(u-.5)*(.57+.36*t)-(.38*t**2 if back else 0)
    z=673-500*t+(.5-u)*124*t
    return coat(pi-a if back else a,z,22+10*sin(3*pi*u)+9*cos(5*u+t*4))


def brocade():
    section('Jacket body')
    verts=[b.xyz(coat(tau*j/32,z)) for z,_,_ in ROWS for j in range(32)]
    faces=[]
    shades=[]
    for j in range(32):
        for i in range(len(ROWS)-1):
            # Two sectors of the back seam are opened for the tail.
            if i==2 and j in (15,16):continue
            u,v=i*32+j,i*32+(j+1)%32
            faces.append((u,v,v+32,u+32))
            shades.append(OXBLOOD if j%4 else '872128')
    form.mesh(verts,faces,shades)
    section('Coat braid')
    for z in (73,709):pipe([coat(tau*j/36,z,2) for j in range(36)],4,b.brass,5,True)
    section('Vent bezel')
    for r,c in ((45,BRONZE),(39,b.brass)):
        pipe([(12+r*sin(a),163,218+r*1.22*cos(a)) for a in [tau*i/24 for i in range(24)]],4,c,6,True)
    for j in range(10):
        a=tau*j/10
        orb((12+44*sin(a),168,218+54*cos(a)),4,CLOUD,5,3)
    section('Gold brocade')
    for i,z in enumerate((84,177,270,363,456,549,628)):
        for j in range(12 if i<4 else 10):
            n=12 if i<4 else 10
            a=tau*(j+.5*(i%2))/n
            if (i<3 and abs(a-pi)<.39) or (z>525 and abs(a-pi)<.46):continue
            h=64 if i==6 else 82
            def pos(dx,dz):return coat(a+dx/b.sample(ROWS,z)[0],z+h*dz,3)
            for s in (-1,1):
                for f in (0,.31):
                    points=[pos(0,f),pos(17*s,f+.18),pos(23*s,f+.40),
                            pos(5*s,f+.24),pos(12*s,f+.20)+V((sin(a),-cos(a),0))*3]
                    form.mesh([b.xyz(p) for p in points],[(l,(l+1)%4,4) for l in range(4)],
                              'cf8c44' if f else 'ac5f30')
            leaf=[pos(0,.35),pos(6,.67),pos(0,.94),pos(-6,.67)]
            form.mesh([b.xyz(p) for p in leaf],[(0,1,2,3)],SATIN)


def sash():
    for back in (False,True):
        name='Rear' if back else 'Front'
        section(name+' diagonal sash')
        sheet(lambda t,u:train(t,u,back),22,9,lambda i,j:
              'c78747' if j in (0,8) else 'e4b779' if j in (2,6) else 'fae4bf')
        section(name+' pearls')
        for j in range(2):
            for i in range(26):
                t=(i+.45*j)/26
                p=train(t,.04+j*.105,back)
                p.y+=6 if back else -6
                orb(p,7.8 if j==0 else 6.3,CLOUD,5,3)
    section('Ruby pin')
    orb((75,-81,673),(33,16,34),b.brass,10,5)
    orb((75,-97,673),(21,10,24),'9c1733',10,5)
    for j in range(12):orb((75+27*sin(tau*j/12),-97,673+27*cos(tau*j/12)),4,CLOUD,5,3)
    section('Company ship')
    # A shallow swept hull, three masts, square sails and a pennant.
    def place(x,z):return V(on(ROWS,x,z,9,True))
    pipe([place(x,592+7*(x/38)**2) for x in (-38,-23,0,23,38)],[3,6,7,6,3],b.brass,5)
    for i in (-1,0,1):
        x=i*21
        h=58-12*abs(i)
        pipe([place(x,591),place(x,594+h)],2.3,b.brass,5)
        sheet(lambda u,v:place(x+(u-.5)*(22-6*v),603+(h-16)*v)+V((0,3+6*sin(pi*u),0)),
              4,3,PEACH if i==0 else SATIN)
    petal(place(0,652),20,-2,5,b.brass,True)


def plume():
    section('Pleated hat')
    def fold(i,a,x,y,z):
        return x*(1+.054*cos(12*a)),y+36, z+42*cos(a)
    shape([(821,93,105),(849,129,141),(888,168,173),(932,161,182),
           (949,133,156),(950,56,81),(949,21,28)],
          lambda i,j:'422e2e' if j%4<2 else JET,48,warp=fold)
    pipe([fold(2,a,168*sin(a),-173*cos(a),888) for a in [tau*j/48 for j in range(48)]],4,b.brass,5,True)
    section('Rose')
    bloom((0,217,885),28,b.brass,True,10)
    section('White plume')
    def arc(t):
        return V((220*t,-113+207*t,889+150*sin(t*pi*.96)-31*t))
    pipe([arc(i/20) for i in range(21)],[7-6*i/20 for i in range(21)],CLOUD,6)
    for j in range(19):
        t=j/20
        p=arc(t)
        along=(arc(t+.04)-p).normalized()
        normal=along.cross(V((.6,-.75,.2))).normalized()
        for s in (-1,1):
            width=(12+44*sin(pi*t)**.76)*s
            end=arc(t+.10)+normal*width+V((0,0,-12))
            mid=(p+end)*.5+V((0,-7,8))
            pipe([p,mid,end],[5,7,.6],CLOUD if j%3 else 'e9d2b5',4)


def build():
    stage(4)
    brocade()
    sash()
    plume()
    section('High collar')
    shape([(664,77,73),(701,79,77),(724,84,86),(731,87,88)],
          lambda i,j:WINE if i<2 else b.brass,22)
    for s,side in SIDES:
        section(side+' sleeve')
        shape([(505,32,35,s*210,-28),(516,36,37,s*206,-28),(534,34,36,s*196,-24),
               (579,28,34,s*169,-13),(601,32,36,s*157),(625,44,47,s*138),
               (658,55,50,s*113),(686,44,43,s*98),(700,23,25,s*86)],
              lambda i,j:b.brass if i==0 else OXBLOOD if j%5 else WINE,14)
        section(side+' sleeve trim')
        sprout((s*194,-49,530),1.04,-s)
        sprout((s*115,-51,620),1,s)
