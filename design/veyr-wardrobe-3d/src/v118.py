"""V118 · Afterparty in Haldren."""
from elf_river import *


def bob():
    section('Platinum bob')
    def edge(t,u):
        a=.76+u*4.86
        r=44+12*sin(pi*t)+3*cos(40*u)
        z=876-90*t-33*t*abs(sin(a))**4+10*t*cos(a)
        return (r*sin(a)-6*t,7-r*1.03*cos(a),z)
    sheet(edge,8,36,lambda i,j:HAIR[0] if j%4 else 'd8b994')
    for j in range(12):
        t=j/11
        pipe([(20,-23+19*t,878),(11,-41+9*t,898),(-12,-47+8*t,897),
              (-34-9*t,-41+15*t,873),(-46-10*t,-38+15*t,826),(-52-15*t,-33+17*t,783),
              (-49-19*t,-32+20*t,748+25*t)],
             [3,6,9,10,9,7,1.1],HAIR[0] if j%3 else IVORY,5)
    section('Ear drops')
    for j in (0,1):
        cord(lambda t:(48+8*j+8*t,-19-28*t,818-(110-42*j)*t),11,2.4,b.brass)
    orb((57,-33,771),(7,7,9),JADE)
    orb((55,-24,818),5,b.brass,8,4)


def arm():
    section('Mechanical root')
    orb((85,1,686),(30,28,30),b.iron,10,5)
    silver=form.mat('Polished steel','c2af9e',.78,.26)
    section('Shoulder cup')
    orb((94,1,689),(35,37,35),silver,14,7)
    for z in (673,683):
        shape([(z,31,34,95,0),(z+4,32,35,95,0)],b.iron,14,cap=False)
    orb((119,-16,697),10,b.iron,9,4)
    orb((123,-19,697),7,silver,8,4)
    section('Upper casing')
    shape([(600,16,19,120),(610,17,20,118),(633,19,22,110),(659,24,27,103),
           (675,24,27,98),(690,20,20,92)],lambda i,j:b.iron if i in (0,4) or j==5 else silver,12,.73)
    section('Hinge')
    orb((122,-2,590),(19,22,21),b.iron,12,6)
    for s in (-1,1):
        orb((122,-2+s*20,590),(14,4,14),silver,10,5)
        orb((122,-2+s*23,590),(8,4,8),b.iron,9,5)
    section('Forearm casing')
    shape([(455,14,15,169,-37),(466,15,17,166,-34),(503,16,19,153,-23),
           (543,23,24,139,-12),(571,20,22,127,-6),(582,16,18,124,-4)],
          lambda i,j:b.iron if i==0 or j in (1,5,9) else silver,12,.79)
    for j in range(3):
        orb((155-j*9,-41+5*j,497+20*j),3,b.iron,6,3)
    section('Left hand trim')
    for j in range(4):
        for z in (385,401):
            orb((165+j*7.2,-43,z),(4,5,4),silver,7,4)


def dress():
    rows=[(458,102,84),(484,100,81),(508,90,72),(533,72,61),(557,65,56),
          (574,62,54),(598,66,55),(619,71,63,0,-6),(639,83,74,0,-9),(664,87,75,0,-9),
          (691,86,59,0,-5),(715,78,43),(730,43,33),(744,30,30)]
    section('Patent dress')
    def finish(i,j):
        return PATENT if j not in (7,31) else WINE
    shape(rows,finish,40,warp=lambda i,a,x,y,z:(x+2*sin(5*a+i),y+2*cos(5*a+i),z))
    section('Smoke insert')
    def insert(t,u):
        z=621+105*t
        x=(u-.5)*(7+78*sin(pi*t)**.7)
        return on(rows,x,z,4)
    sheet(insert,12,14,'382428')
    press('Smoke insert','Patent dress',3)
    section('Patent collar')
    shape([(728,34,35),(746,33,34),(763,32,33)],lambda i,j:PATENT if i else WINE,20,cap=False)
    for q in (-1,1):buckle((0,35*q,747),22,20,2,dye=b.iron)
    section('Patent overlap')
    def overlap(t,u):
        a=-.49+u*5.57
        h=473-(90-32*sin(a+.21))*t
        return (104+14*t)*sin(a),-(86+4*t)*cos(a),h
    sheet(overlap,7,40,lambda i,j:WINE if j==0 or i==6 else PATENT)
    section('Patent point')
    def side(t,u):
        return (-88-45*t-21*sin(2.4*t)-18*sin(u*pi),-39+105*u+24*t,497-225*t+61*u*t)
    sheet(side,13,9,lambda i,j:WINE if j in (0,8) else PATENT)
    section('Patent clasp')
    buckle((-82,-64,483),21,16,3,dye=b.iron)
    band([(-77,-54,485),(-49,-57,527)],12,4,b.iron)
    buckle((58,62,508),18,19,2,dye=b.iron)
    section('Garter')
    for h in (360,406):
        shape([(h,49,60,-53),(h+12,49,60,-53)],BLACK,18,cap=False)
        buckle((-61,-60,h+6),15,12,2,dye=b.iron)
    # Arc length resampling gives every tooth the same pitch around the bend.
    def path(t):
        z=729-266*t
        x=-43*sin(t*pi*2.52)-6*t
        return V(on(rows,x,z,9))
    samples=[path(i/500) for i in range(501)]
    d=[0.]
    for p,q in zip(samples,samples[1:]):d.append(d[-1]+(p-q).length)
    knots=[]
    for j in range(43):
        goal=d[-1]*j/42
        i=next((k for k in range(1,len(d)) if d[k]>=goal),500)
        knots.append(samples[i-1].lerp(samples[i],(goal-d[i-1])/(d[i]-d[i-1])))
    section('Zip tape')
    band(knots,14,3,BLACK)
    section('Zip teeth')
    for i,p in enumerate(knots):
        v=knots[min(42,i+1)]-knots[max(i-1,0)]
        form.box(xyz(p+V((0,-3,0))),xyz((11,3,4)),form.mat('Zip metal','d4c0ab',.69,.27),rot=(0,-atan2(v.x,-v.z),0))
    section('Zip pull')
    buckle(knots[-1]+V((0,-6,-10)),12,23,2.3,dye=b.iron)
    section('Diagonal piping')
    for q in (-1,1):
        cord(lambda t:on(rows,-69*t,731-83*t,5,q>0),16,2.5,b.iron)
    for s,side in SIDES:
        section(side+' leg zip')
        for q in (-1,1):
            p=[]
            for h in range(75,363,16):
                x=s*(86-44*max(0,(h-160)/265))
                p.append((x,q*96,h))
            pipe(p,3.8,FLAX,5)
        press(side+' leg zip',side+' leg',2.2)


def build():
    start(0)
    bob()
    arms(0)
    arm()
    legs(0)
    footwear(0)
    dress()
