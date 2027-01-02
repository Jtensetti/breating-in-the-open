"""V416 · Grain King on the Quay. Floor-length mantle on the right."""
from math import sin,cos,pi,tau
from form import section,mat
import bear_men as b
from bear_tailoring import patch,sleeve,tail,leaf,tilt_head


def ear_rings(jade):
    for s,side in b.SIDES:
        section(side+'jade hoop')
        b.pipe([(s*(77+7*cos(a)),11+13*cos(a),847+19*sin(a)) for a in
                [i*tau/15 for i in range(15)]],6,jade,7,True)


def court_dress(s,side,gold):
    section(side+'court shoe')
    oxblood='651e19'
    # Taper the nose in the last third of each shoe, turning the sole up slightly.
    def point(i,a,x,y,z):
        toe=max(0,cos(a))
        return x+s*52*toe**3,y-(62 if i<3 else 37)*toe**6,z+4*toe**5
    b.shape([(0,41,81,s*84,-32),(7,42,82,s*84,-32),(11,43,82,s*84,-32),
             (17,41,72,s*84,-26),(29,38,53,s*84,-12),(36,35,43,s*84,-6),
             (39,30,35,s*84,-1)],lambda i,j:'291815' if i==0 else 'be8944' if i==1 else oxblood,18,warp=point)
    b.buckle((s*99,-84,38),31,14,3,.12*s,gold)
    section(side+'stocking')
    b.shape([(24,30,35,s*84,-6),(36,32,38,s*84,-4),(52,30,35,s*84,-3),
             (61,33,36,s*84,-2),(67,32,36,s*84,-1),(109,44,52,s*81,5),
             (145,51,58,s*79,6),(176,47,51,s*79,3),(212,40,44,s*79,0)],'f8e3cb',16)
    section(side+'slashed breeches')
    flutes=[(187,49,59,80),(193,52,61,80),(210,51,56,80),(223,72,80,85),
            (253,87,98,93),(281,92,113,97),(302,89,116,95),(333,85,116,90),
            (367,68,97,72),(412,61,83,67),(462,54,76,62)]
    def p(i,a,x,y,z):
        pinch=(6*cos(10*a+.7*i)+3*sin(6*a))*(0 if i<=2 else 1)
        return x+pinch*sin(a),y-pinch*cos(a)-min(12,max(0,(z-305)/6)),z+pinch
    b.shape([(z,w,d,s*x,0) for z,w,d,x in flutes],lambda i,j:
            ('802129' if j%4 else '63131d') if i>=2 else '661825',28,warp=p)
    for k in (-1,1):
        for a in (.3,1.29):
            line=[(s*(x+(w+6)*sin(a)),k*(d+6)*cos(a)-min(12,max(0,(z-305)/6)),z)
                  for z,w,d,x in flutes[2:-1]]
            b.pipe(line,4,gold,5)


def mantle(gold):
    section('Right trailing mantle')
    # A ruffled outside edge dips almost to the quay, a shorter inside edge
    # falls behind the brush. Keep the lowermost folds behind the stocking.
    guide=[
        (0,(-176,123,24),(-277,138,20),(-156,188,51),(-51,163,130)),
        (.18,(-212,99,166),(-270,133,159),(-158,178,195),(-68,155,217)),
        (.32,(-246,53,290),(-274,99,295),(-143,163,320),(-56,150,342)),
        (.53,(-276,-40,443),(-277,52,459),(-143,162,474),(-34,153,487)),
        (.67,(-248,-64,540),(-267,15,559),(-180,140,586),(-27,154,603)),
        (.82,(-187,-88,637),(-249,-20,663),(-196,109,709),(-26,140,677)),
        (.93,(-114,-97,708),(-210,-41,746),(-152,94,764),(-59,114,744)),
        (1,(-75,-96,750),(-107,-49,781),(-101,36,786),(-85,71,764))]
    from mathutils import Vector
    def p(i,u):
        t,a,b1,c,d=guide[i]
        j=min(int(u*3),2)
        r=(a,b1,c,d)
        v=Vector(r[j]).lerp(Vector(r[j+1]),u*3-j)
        wave=(14-11*t)*cos(11*pi*u+5*t)+6*sin(6*pi*u-8*t)
        return v.x-wave*cos(1.7*u),v.y+wave*sin(2.4*u),v.z+wave*.54
    rows=[[p(i,j/36) for j in range(37)] for i in range(len(guide))]
    patch(rows,lambda i,j:'fbedd6' if j%7!=4 else 'ead6bb')
    for line in (rows[0],[r[0] for r in rows],[r[-1] for r in rows]):
        b.pipe(line,3.8,gold,5)
        for a,c in zip(line,line[1:]):
            a,c=Vector(a),Vector(c)
            n=max(1,int((c-a).length/17))
            for j in range(n):
                b.orb(a.lerp(c,(j+.5)/n),5.4,'fff0d3',5,3)
    section('Mantle clasp')
    b.orb((-77,-94,741),(16,14,16),gold)
    b.orb((-77,-105,741),9,'fff6dd',7,4)


def wheat(at,gold,height,width,back=False):
    """Etched ears of grain on the coat."""
    def stem(t):
        return width*.37*sin(5*t),height*t
    b.pipe([at(*stem(i/7)) for i in range(8)],2.3,gold,4)
    for j in range(17):
        t=.04+j*.05
        x,z=stem(t)
        wing=width*(1 if j%2 else -1)*(1-.55*t)
        leaf(at(x,z),at(x+wing,z+height*(.13-.064*t)),5.6,gold,(0,1 if back else -1,0))


def build():
    b.scale(2.22,900)
    fur,light='edcb9e','fae3c3'
    gold=mat('Gold cord','f5c168',.54,.35)
    bronze=mat('Satin gold','ce883a',.43,.45)
    jade=mat('Jade','5b7731',.22,.21)
    b.portrait(fur,light,'977052','e1b992','c58761','382620',1.09,.92,57,-4,beard=17)
    tilt_head(-.29)
    ear_rings(jade)
    section('Breeches seat')
    b.shape([(256,31,55),(292,69,93),(387,119,109),(454,108,93)],'67161d',18)
    body=[(388,158,153,0,-22),(394,160,155,0,-22),(461,166,168,0,-32),
          (520,158,168,0,-34),(577,149,158,0,-29),(641,143,147,0,-24),
          (692,151,121,0,-13),(736,150,108,0,-2),(763,103,88,0,1)]
    section('Fitted coat')
    b.shape(body,lambda i,j:gold if not i else 'ac652b',32,warp=lambda i,a,x,y,z:
            (x,y,z-24*max(0,cos(a))**3 if i<=1 else z))
    section('Standing collar')
    b.shape([(725,82,88),(776,88,94),(782,88,95),(783,83,89)],lambda i,j:bronze if i==0 else gold,
            24,warp=lambda i,a,x,y,z:(x,y,z-35*max(0,cos(a))**4),cap=False)
    section('Braided closures')
    b.pipe([b.on(body,0,z,4) for z in range(390,736,15)],5,gold)
    for z in range(420,735,58):
        for x in (-11,0,11):
            b.orb(b.on(body,x,z,9),(7,9,7),gold,7,4)
    tail(121,381,fur,light)
    for s,side in b.SIDES:
        court_dress(s,side,gold)
        section(side+'grain embroidery')
        for back in (False,True):
            for x,z,h in ((55,390,168),(111,426,151),(42,568,143),(99,592,139)):
                if back and s<0 and x>90:
                    continue
                wheat(lambda u,v:b.on(body,s*(x+u),z+v,6,back),gold,h,30,back)
        sleeve(s,side,[(436,37,43,211,-35),(453,39,47,209,-31),(499,41,51,204,-24),
                        (515,45,56,202,-14),(535,44,55,199,-11),(556,51,60,194,-6),(584,53,64,185,-2),
                        (649,49,65,166,1),(699,49,63,149,1),(731,40,52,135,2),(750,24,33,111,2)],
               'b77632',fur,'765236',gold)
        section(side+'braided cuffs')
        wheat(lambda u,v:(s*(191+u-.25*v),-68,536+v),gold,153,22)
        for i in range(3):
            b.orb((s*(222-3*i),-78+3*i,460+i*22),6.7,gold,7,4)
    mantle(gold)
