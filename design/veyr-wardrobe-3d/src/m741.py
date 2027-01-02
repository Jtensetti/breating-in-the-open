"""741 · Pilot of the Narrows. The wrap opens above a standing brush.
Adapted adult Foxfolk facial planes and fur tufts from the Dust Rider.
"""
from form import *
from v207 import pt,ball3,cord,sweep,binding,rows3,grid,params,surface,leaf
from math import *
from mathutils import Vector

rust,bark,chestnut,coal='ac4a2d','392526','76392b','261c23'
oyster,straw='f6d5aa','ca965c'
pine,green,forest='243938','364d48','172827'
claret,chilli,fire='793127','b0442f','d36639'

def fox():
    cream,shade,white='fae6c6','d5a77b','fff2e1'
    black,walnut,bright='23151b','42231e','8a4c30'
    dark=mat('Polished ebony','251b20',.08,.24)
    ochre,orange,garnet='d66b2b','ae461c','873419'
    gilt='f6bc56'
    rng=random.Random(741)
    section('White-tipped brush')
    tail=[(129,2,2,1,132),(156,16,19,1,138),(196,31,34,2,146),
          (237,42,45,2,148),(290,48,50,1,145),(344,45,48,0,137),
          (384,39,42,0,123),(429,29,30,0,108),(469,20,20,0,84),
          (491,17,14,0,57),(497,11,14,0,40)]
    grid([[surface(tail,a*tau/36,z,1.14*sin(a*2.7+.022*z)) for a in range(36)] for z,*_ in tail],
        lambda i,j: cream if i<=3 else orange)
    for layer,z in enumerate([480,459,434,396,358,308,271,239,214,178]):
        for i in range(15):
            a=tau*(i+.48*(layer%2))/15
            p=Vector(surface(tail,a,z,-3))
            end=z-rng.uniform(59,95)
            v=Vector((sin(a),-cos(a),0))
            q=Vector(surface(tail,a+.09,max(130,end),1.6))+v*2
            col=rng.choice([ochre,'ce5d29',orange,'d26a35']) if layer<6 else rng.choice([white,cream,'f4cea8'])
            if layer==5: q.z+=20
            leaf(p,q,7.1 if z>430 else 11.5,col,v*3.4,v,.31)

    section('Mask and ruff')
    neck=[(690,32,29,0,-6),(714,27,29,0,-4),(742,29,28,0,0),(764,34,33,0,2),(786,39,41,0,2)]
    rows3(neck,cream,28,11,.026)
    skull=[(757,11,15,0,-18),(765,26,34,0,-9),(779,40,44,0,-2),(793,49,50,0,0),
           (806,48,51,0,1),(818,45,48,0,3),(830,43,46,0,3),
           (841,35,37,0,4),(849,21,25,0,3),(852,6,9,0,2)]
    grid([[surface(skull,a*tau/36,z) for a in range(36)] for z,*_ in skull],
         lambda i,j: cream if i<2 and min(j,35-j)<=8 else (ochre if i<=3 else orange))
    for k in range(23):
        a=.73+(tau-1.46)*k/22
        v=Vector((sin(a),-cos(a),0))
        for i,z in enumerate((820,803,785)):
            p=Vector(surface(skull,a,z,-9))
            q=Vector(surface(skull,a,784 if i==0 else 773,5))+Vector((0,6,-9*i))
            if i==2: q+=v*(-5)
            elif i==1: q+=v*(6+4*sin(5*k))
            col=(cream if i==2 and cos(a)>-.1 else [ochre,'b4441e',orange][(i+k)%3])
            leaf(p,q,10.9,col,v*8,v,.64)
    # Tapered snout, chin and paired pale whisker cushions.
    muzzle=[(-24,29,25,787),(-42,26,22,784),(-59,20,16,781),
            (-74,14,10.6,779),(-83,9,8,778),(-90,5,5,779)]
    grid([[(x*sin(a*tau/32),y,z+h*cos(a*tau/32)) for a in range(32)] for y,x,h,z in muzzle],
         lambda i,j: (ochre if i<3 else 'd98c50') if min(j,31-j)<max(2,7-i) else white)
    ball3((0,-61,767),(15,23,8),cream,18,9)
    for s in (-1,1):
        section('Mask and ruff')
        ball3((s*10.4,-66,775),(10.7,21,7.2),white,16,8,(.09,0,s*.27))
        ball3((s*23,-37,780),(17,14,10),cream,14,8,(.1,-s*.2,s*.32))
        sweep([(s*x,y,z) for x,y,z in [(0,-86,772),(8,-83,770),(16,-67,769),(22,-53,773),(25,-48,776)]],
              [1.1,1.12,1.18,1.05,.2],walnut)
        for i in range(3):
            ball3((s*(13.9+i*2.2),-79+4*i,775+i%2*2),1.06,bright,7,5)
            sweep([(s*(14+2.2*i),-78+4*i,776),(s*26,-76+4*i,777+i),
                   (s*(39+2*i),-73+3*i,772+4*i)],[.49,.4,.06],shade,5)
    rows3([(775,2,2,0,-88),(779,7,5,0,-88),(783,8,5,0,-87),(785,6,4,0,-86),(786,2,2,0,-86)],dark,18)
    cord([(0,-89,778),(0,-87,772)],1.05,walnut)
    for s in (-1,1):
        section('Mask and ruff')
        ball3((s*4,-92,782),(2,.9,1.4),'100e11',8,5)
        section('Gaze')
        def eye(x,d,z):
            return Vector((s*(21+.87*x+.49*d),-42+.49*x-.87*d,806+z+.19*x))
        for x,d,z,r,c in [(0,-.8,0,(15,6.8,10.3),garnet),(0,1,0,(12,6,7.65),black),
                           (0,3.8,0,(9.8,4,5.7),'f2b856'),(-.6,5.8,0,(5.9,3.2,5.86),'bf631a'),
                           (-1,7.52,.46,(2.86,2.4,5.5),dark)]:
            ball3(eye(x,d,z),r,c,16,9,(0,-s*.23,s*.51))
        ball3(eye(-2.2*s-1.2,9.42,2),1.57,white,10,6)
        ball3(eye(2.2,9,-1.7),.71,gilt,8,5)
        sweep([eye(-11,3,0),eye(-4,6.8,5.9),eye(4,6.8,5.8),eye(10,3.5,2.95),eye(15,1,4.2)],
            [.78,1.71,2.13,1.75,.12],black)
        sweep([eye(-13,.4,9),eye(-4,3.2,12.5),eye(4,2,12.7),eye(13,-1,9.3)],
            [1.05,2.38,2.72,.6],cream)
        sweep([eye(-10,1.9,-1),eye(-5,5,-5.7),eye(4,5,-5.3),eye(10,2,-1)],
            [.3,1.1,1.55,.55],garnet)
        section('Tufted ears')
        ears=[(821,18,12,35,2),(840,23,13,35,2),(855,21,11,37,2),
              (875,16,9,42,3),(892,9.5,6,48,5),(904,3,3,56,5),(906,1,1,56,5)]
        def ear(t,z,h=0):
            w,d,x,y=params(ears,z)
            return Vector((s*(x+w*t),y-d*sqrt(max(0,1-t*t))+t*6-h,z))
        grid([[(s*(x+w*sin(a*tau/20)),y-d*cos(a*tau/20)+6*sin(a*tau/20),z) for a in range(20)] for z,w,d,x,y in ears],
             lambda i,j: walnut if i>=3 else orange)
        p=[(835,.43),(850,.8),(872,.79),(890,.66),(901,.12)]
        grid([[ear((j/6-1)*f,z,1.2+2.1*(j/6-1)**2) for j in range(13)] for z,f in p],'a95541',False)
        for i in (-1,1):
            sweep([ear(i*f,z,2.8) for z,f in p],[2.5,3.5,2.8,2.1,.8],walnut)
        for j in range(7):
            t=(j/3-1)*.52
            leaf(ear(t*.8,838,3),ear(t,891-35*abs(t),3),5,cream if j%2==0 else shade,(0,-2.7,0))

    section('Pale cheek tufts and throat')
    for s in [-1,1]:
        for i in range(6):
            a=i/5
            leaf((s*(16+18*a),-34+11*a,784+7*a),(s*(36+26*a),-29+12*a,766+15*a),
               7,white if i%2 else cream,(s*4,-5,2),thick=.56)
        for i in range(4):
            leaf((s*(3+6*i),-30+i,763),(s*(4+8*i),-34+2*i,700+i*9),
                8,cream if i%2 else white,(s*2,-4,0),thick=.56)
        for i in range(5):
            leaf((s*(4+i*4),-27,832),(s*(1+i*6),3,856+6*sin(3*i)),
                6,orange if i%2 else ochre,(0,-5,3),(0,-.7,.7),.62)

def legs():
    hide=mat('Weathered bullhide','573b30',.03,.43)
    rows=[(409,34,41,0,9),(442,68,56,0,8),(476,79,63,0,6),(523,61,52,0,5)]
    section('Seat')
    rows3(rows,'493a35')
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' salt-stained trousers')
        rows=[(126,21,24,57,4),(160,26,30,56,5),(172,31,34,55,5),
              (184,30,35,54,4),(192,35,39,55,3),(204,35,36,55,1),
              (218,30,32,55,0),(230,32,39,54,-3),(238,37,42,53,-7),
              (254,35,43,52,-7),(276,34,43,52,-7),(284,40,44,51,-11),
              (299,41,45,50,-7),(315,35,41,50,-8),(343,39,43,49,-7),
              (372,41,48,46,-2),(401,44,53,42,2),(449,44,52,39,1),(478,37,47,37,4)]
        rows3([(z,a,b,s*c,d) for z,a,b,c,d in rows],'453632',36,9,.044)
        for t in [-.11,.03]:
            cord([((c+a)*s,d+b*t,z) for z,a,b,c,d in rows[1:]],1.07,'6b5143')
        section(side+' stacked heel and welt')
        dx=58*s
        # The heel and forefoot meet the deck separately.
        rows3([(0,23,24,dx,15),(3,24,25,dx,15),(16,24,25,dx,15),(22,25,26,dx,13)],coal,26)
        rows3([(0,28,32,dx+5*s,-47),(4,31,37,dx+5*s,-47),(11,32,38,dx+5*s,-47),
               (15,32,51,dx+4*s,-32),(20,30,62,dx+3*s,-23)],'332424',36)
        for z,r,c in [(15,2.4,'251f21'),(18,1.3,'a47446'),(21,1.8,bark)]:
            binding((dx+3*s,-23,z),31,62,r,c)
        section(side+' deck boot')
        boot=[(19,31,61,61,-22),(24,31,61,61,-22),(32,30,59,61,-21),
              (38,27,51,60,-14),(45,24,42,59,-6),(55,23,30,58,1),
              (63,23,26,58,3),(74,22,25,58,4),(82,26,29,59,1),(89,24,26,57,2),
              (101,27,31,56,3),(114,25,28,56,4),(129,28,32,57,5),(146,31,35,57,6),
              (151,34,38,56,6),(154,33,38,56,4),(164,31,37,56,5)]
        boot=[(z,w,d,x*s,y) for z,w,d,x,y in boot]
        rows3(boot,hide,36,5,.029)
        for z in [19,58,152,163]:
            w,d,c,e=params(boot,z)
            binding((c,e,z),w,d,2.4,'7a543b')
        for k in range(3):
            band=[surface(boot,a*.06,62+18*k+5*sin(a*.06*2+k*1.6),2) for a in range(-34,34)]
            cord(band,[2+2*sin(pi*i/67) for i in range(68)],'694a38',8)
        for s2 in [-1,1]:
            cord([surface(boot,s2*1.96,z,1.4) for z,*_ in boot[2:]],1.35,'976946')
        cord([surface(boot,(-1+2*j/30)*1.3,30+6*cos(3*j/30-1.5),1) for j in range(31)],1.56,'a87a56')

def arms():
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' bunched sleeve')
        r=[(538,23,27,108,-1),(548,26,29,106,0),(555,25,28,105,1),
           (564,22,25,103,2),(571,26,27,103,4),(579,24,27,101,6),
           (593,27,32,97,5),(600,25,28,96,7),(613,24,29,94,5),
           (629,26,30,93,4),(638,24,32,90,3),(645,26,34,88,2),
           (664,27,36,81,1),(687,26,35,75,1),(704,21,31,71,1),
           (715,11,16,67,0),(718,5,8,66,0)]
        r=[(z,w,d,c*s,y) for z,w,d,c,y in r]
        rows3(r,green,28,7,.055)
        for i,z in enumerate([543,551,570,592,639]):
            cord([surface(r,a*tau/32,z+sin(a*tau/32*2+i)*3.3,1) for a in range(32)],
                  3.4 if i<2 else 1.8,forest if i!=0 else '526251',7,True)
        section(side+' dark forearm and paw')
        arm=[(406,9,13,132,-17),(420,13,18,132,-14),(433,12,17,131,-12),(446,12,14,130,-9),
            (472,13,16,125,-6),(502,15,18,118,-4),(518,18,20,114,-3),(545,18,21,108,-1),(556,14,18,105,0)]
        arm=[(z,w,d,c*s,y) for z,w,d,c,y in arm]
        rows3(arm,bark,24)
        for i in range(18):
            a=tau*i/18
            for k,z in enumerate([550,513,470]):
                n=Vector((sin(a),-cos(a),0))
                leaf(surface(arm,a,z),surface(arm,a+.05,z-51-6*cos(4*i)),5.3,
                    ([rust,'984727',chestnut][i%3] if k==0 else [chestnut,bark,'532c21'][i%3] if k==1 else bark),
                    n*2,n,.48)
        claw=mat('Horn nail','221921',0,.39)
        for k in range(4):
            y=(k-1.5)*8-16
            tip=378+4*abs(k-1)+4*(k==3)
            sweep([(s*133,y,416),(s*(136-k),y-1,402),(s*132,y-4,tip+10),(s*126,y-7,tip)],
                   [5.1,4.7,4.1,3.55],bark,9)
            sweep([(s*128,y-6,tip+3),(s*125,y-7,tip),(s*121,y-9,tip-3)],[3.1,2.4,.28],claw)
        sweep([(s*131,-23,435),(s*124,-31,423),(s*119,-35,413),(s*118,-34,402)],[8,7.3,6,4.5],bark)
        sweep([(s*118,-34,405),(s*118,-35,402),(s*119,-33,398)],[3.5,2.75,.4],claw)

def seam(f,c,r=1.6,n=48):
    cord([f(j/n) for j in range(n+1)],r,c,6)
def running(f,c,n):
    for i in range(n):
        cord([f((i+t)/n) for t in [.1,.38,.7]],.78,c,5)


def coat():
    section('Bottle green coat')
    twill=mat('Waxed estuary twill','29443f',.03,.72)
    brass=mat('Brushed bronze','cb8650',.41,.4)
    cordage=mat('Russet silk','b65934',.03,.44)
    top=[(501,74,57,0,4),(529,64,50,0,3),(562,56,46,0,2),
         (586,58,50,0,0),(611,64,58,0,-6),(634,68,65,0,-10),
         (654,71,67,0,-10),(676,68,58,0,-5),(696,69,46,0,-2),
         (710,60,39,0,0),(720,39,36,0,0),(730,35,34,0,1)]
    rows3(top,twill,48)
    for s in (-1,1):
        for a in [.06,.78,pi-.77,pi-.031]:
            seam(lambda t:surface(top,s*(a+.046*sin(t*pi)),534+171*t,1.3),'546356',.97)
        seam(lambda t:surface(top,s*(.04+1.23*t),681+38*t,3),forest,4.5)
        seam(lambda t:surface(top,s*(.04+1.23*t),681+38*t,6.6),straw,1.25)
    section('High split collar')
    def collar(a,t,h=0):
        k=abs(a-pi)/pi
        z=707+43*t-21*k**6
        return ((36+7*t+h)*sin(a),-(38+5*t+h)*cos(a),z)
    grid([[collar(.26+j*(tau-.52)/52,t/8) for j in range(53)] for t in range(9)],pine,False,False)
    for t,col,r in [(1,forest,3),(.89,straw,.94),(.13,green,2)]:
        seam(lambda u:collar(.26+u*(tau-.52),t,1.3),col,r)
    for a in [.26,tau-.26]:
        seam(lambda u:collar(a,u,2),forest,2.7)
    section('Four knotted frogs')
    for i,z in enumerate([587,615,643,671]):
        def face(x,h=0,dz=0):return Vector(surface(top,asin(x/params(top,z+dz)[0]),z+dz,h))
        for s in [-1,1]:
            ball3(face(18*s,3),(6,3.8,7.5),bark,12,8)
            ball3(face(18*s,7),4.4,brass,12,7)
            cord([face(18*s+5.25*cos(tau*j/18),7,5.25*sin(tau*j/18)) for j in range(18)],1.2,cordage,6,True)
            seam(lambda t:face(16*t,6,1.55*s),cordage,1.9,10)
            seam(lambda t:face(-16*t,6,1.55*s),cordage,1.9,10)
        for t in range(9):
            cord([face(t*3-13,7.7,-2),face(t*3-12,8.4,0),face(t*3-11,7.7,2)],.86,brass,5)
    skirt=[(252,115,91,0,2),(320,112,88,0,3),(391,104,80,0,4),
           (438,92,76,0,6),(487,82,71,0,4),(536,69,54,0,2)]
    def cut(a,z,h=0):
        return surface(skirt,a,z,h+.007*(531-z)*sin(11*a))
    # Hem rises from each long after point towards the tail root.
    for s in [-1,1]:
        section(('Right' if s<0 else 'Left')+' pointed coat tail')
        def panel(t,v,h=0):
            if t<.69:
                a=-.05+t*3.48
                z=331-58*t/.69+6*cos(pi*t/.69)
            else:
                q=(t-.69)/.31
                a=-.05+.69*3.48
                a+=q*(pi-a)
                z=267+254*(1-max(0.,1-q)**2.1)
            return cut(s*a,z+(528-z)*v,2*s+h)
        grid([[panel(i/72,j/20) for i in range(73)] for j in range(21)],twill,False,False)
        seam(lambda t:panel(t,0,1),forest,3,72)
        seam(lambda t:panel(t,.036,1.6),straw,1.14,72)
        seam(lambda t:panel(0,t,1.6),straw,1.4)
        running(lambda t:panel(.64,t,1.7),straw,25)
        seam(lambda t:panel(.69,t,1.4),'617564',1.48)
        seam(lambda t:panel(t,.85,1.3),cordage,1.45)
    section('Crossover fly')
    def overlap(t,u,h=0):
        a=-1.52+2.18*t
        z=309+200*t**1.25
        return cut(a,z+(531-z)*u,7+h)
    grid([[overlap(i/44,j/15) for i in range(45)] for j in range(16)],pine,False,False)
    seam(lambda t:overlap(t,0,1.5),forest,2.8)
    seam(lambda t:overlap(t,.03,1.5),straw,1.26)
    running(lambda t:overlap(t,.068,1.8),brass,32)
    seam(lambda t:overlap(t,.84,1.7),cordage,1.8)
    section('Brick red hip wrap')
    rows3([(514,78,66,0,3),(534,71,58,0,2),(561,66,55,0,2),(575,63,54,0,1)],claret,44)
    for k in range(5):
        def sash(a,v):
            z=512+k*10.9+v*20+sin(a+.6*k)*10
            return surface(top,a,z,12+max(0,(560-z)*.1)+sin(pi*v)*4+.46*k)
        grid([[sash(tau*j/68,i/7) for j in range(68)] for i in range(8)],
             [rust,chilli,claret,chilli,rust][k],True,False)
        for h,c in [(.06,claret),(.23,fire),(.91,claret)]:
            cord([sash(tau*j/68,h) for j in range(68)],1.1,c,5,True)
    section('Woven sash ends')
    for j in range(3):
        ball3((51-6*j,-53-6*j,534-4*j),(13,15,21),[claret,rust,chilli][j],18,12,(0,.6-.5*j,.6))
    for k in range(2):
        def band(u,v,h=0):
            a=.68-.307*k+.16*u+.17*v
            z=524-u*(225-52*k)+v*(8-17*k)
            return cut(a,z,11+8*k+3*cos(v*5)+3*sin(u*6)+h)
        grid([[band(i/26,j/8-1) for j in range(17)] for i in range(27)],chilli if k else claret,False,False)
        for i in [-1,1]:
            seam(lambda t:band(t,i,1.3),fire,1.34)
            running(lambda t:band(t,i*.83,1.5),straw,25)
        for i in [.72,.74,.85,.87,.96]:
            seam(lambda t:band(i,2*t-1,1.3),straw,1.25,18)
        for j in range(3):
            v=(j-1)*.52
            cord([band(.797+.047*cos(tau*i/4),v+.235*sin(tau*i/4),1.6) for i in range(4)],1.14,straw,6,True)
            ball3(band(.797,v,1.5),2,brass,9,6)
        for i in range(19):
            p=Vector(band(1,i/9-1))
            cord([p,p+Vector((2,0,-12-i%4*2))],[1.35,.61],fire if i%2 else rust,5)

def mantle():
    cream,ochre,blue,bronze=oyster,straw,'282239','81442c'
    section('Short pilot mantle')
    # Control rails run from the disc over the right upper arm to the spine.
    upper=[(-34,-56,696),(-48,-46,717),(-63,-32,730),(-67,0,734),(-64,34,731),(-45,42,716),(-33,39,710)]
    lower=[(-35,-58,695),(-82,-56,638),(-125,-42,615),(-141,0,610),(-121,47,622),(-76,53,637),(-9,59,663)]
    def rail(r,t):
        i=min(5,max(0,int(t*6)))
        f=t*6-i
        a,b,c,d=[Vector(r[max(0,min(i+j,6))]) for j in [-1,0,1,2]]
        return .5*(2*b+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3)
    def flap(t,u,h=0):
        n=Vector((-sin(t*pi),-cos(t*pi),0))
        return rail(upper,t).lerp(rail(lower,t),u)+n*(h+sin(u*pi)*(20*sin(pi*t)**.55+max(0,t-.65)*16))+Vector((0,0,3*sin(t*pi*10)*u))
    grid([[flap(i/56,j/24) for i in range(57)] for j in range(25)],'292338',False,False)
    seam(lambda t:flap(t,0),blue,4)
    seam(lambda t:flap(t,1),cream,2.1)
    seam(lambda t:flap(1,t),ochre,1.8)
    section('Paired sailor leaves')
    for start,stop in [(.065,.482),(.946,.53)]:
        def stem(t):
            return flap(start+(stop-start)*t,.775+.037*sin(t*pi*3),2)
        seam(stem,'e5a667',1.45,24)
        for i in range(12):
            t=.052+i*.071
            a=start+(stop-start)*(t+.075)
            n=(-sin(pi*a),-cos(pi*a),.03)
            leaf(stem(t),flap(a,.84 if i%2 else .57,3.8),3.7,cream if i%3 else ochre,normal=n)
            if i%2:ball3(flap(a,.52,3.5),2.1,cream,8,6)
    seam(lambda t:flap(.965,t,2.3),cream,1.15)
    for i in range(7):
        a=.15+i*.095
        leaf(flap(.966,a,2.6),flap(.927,a-.09,2.8),3.2,cream,normal=(0,1,0))
    section('Star compass')
    gold=mat('Hammered compass brass','d49c49',.58,.29)
    ball3((-37,-56,696),(16,7,16),bronze,24,12)
    for r in (12.9,14.7):
        cord([(-37+r*sin(i*tau/32),-62,696+r*cos(i*tau/32)) for i in range(32)],1.2,gold,6,True)
    for j in range(12):
        a=tau*j/12
        leaf((-37,-62,696),(-37+12*cos(a),-62,696+12*sin(a)),2.3,gold,(0,-1,0))
    ball3((-37,-65,696),3.1,ochre)
    

def build():
    fox()
    legs()
    arms()
    coat()
    mantle()
