"""Signal Light Operator. Radial left elbow with a replaceable split gauntlet.
The Dry Nave male face follows the socket construction of 412.
"""
from form import *
import form
from m412 import body, point, bead, cord, panel, profile, U
from fox_men import stripe, ring, ellipse, patch, grid, SIDES, metres


MILK='fff5df'
BONE='eadcc6'
SEAM='b79c7c'
WELT='79614d'
HIDE='654a3a'
DARK='231d2b'
SKIN='32253c'
INK='211d25'
HIDE='453539'
TAPE='8b6a58'
RUST='a33f16'
CITRUS='ec6921'
GOLD=mat('Brass lead ferrules','b98452',.61,.39)
ALLOY=mat('Nickel scales','dbcebf',.48,.41)
STEEL=mat('Gudgeon steel','857972',.69,.34)
def portrait():
    """Reuse 412 cranium rings with a single horizontal viewing aperture."""

    rng=random.Random(121)
    skin=mat('Spangled amethyst','392942',.03,.59)
    night='271d30'
    shade='140e1d'
    star=mat('Mica fleck','f7cd8b',.26,.4)
    gold=mat('Aged bronze','b7783a',.58,.38)
    light=mat('Pin highlights','f2b368',.56,.31)
    bone=mat('Chalk bone','eed4af',.0,.41)
    edge='fff0d6'
    ochre='b48b60'
    def dust(f,z0,z1,count):
        for j in range(count):
            a=rng.random()*tau
            z=rng.uniform(z0,z1)
            bead(f(a,z,.07),rng.choice((.28,.33,.41,.62,.77)),star if j%4 else 'a18cac',5,3)

    section('Nape and speckled head')
    head=body([(6,4,5,0,1),(9,14,17,0,2),(17,24,26,0,1),(29,30,33),
      (42,31,34,0,-1),(55,29,30,0,-5),(70,25,26,0,-8),(85,20,20,0,-12),
      (96,12,16,0,-16),(101,5,7,0,-21)],skin,44)
    neck=body([(53,19,17),(68,22,22),(88,21,23,0,-1),(109,22,23),(128,32,28)],skin)
    dust(head,8,90,266)
    dust(neck,71,109,64)
    for s in (-1,1):
        ear=[(s*27,1,69),(s*30,2,63),(s*32,1,51),(s*30,-4,49),(s*27,-7,54),(s*28,-6,60)]
        bead((s*28,-3,58),(5,7,12),skin,14,9,(-.13,-s*.2,0))
        bead((s*31,-3,57),(3,4,8),night,10,8)
        cord(ear,[2.1,2,1.8,1.6,1.3,1.1],'594052',7,False,4)
        bead(ear[0],1.8,star)

    for pts,*_ in form._parts.values():
        pts[:]=[(x/U*1.14,y/U*1.25,901-(716-z/U)*1.20) for x,y,z in pts]
    section('Visor gasket')
    loft([(779,8,7,0,-38),(793,19,16,0,-37),(844,35,20,0,-31),
          (872,30,18,0,-27),(890,13,9,0,-22)],DARK,32)
    section('Ivory shell')
    rim=[(781,3,5,0,-44),(790,13,9,0,-43),(809,22,16,0,-42),
         (836,30,22,0,-38),(856,29,21,0,-36),(880,20,15,0,-29),(889,5,4,0,-25)]
    for za,zb in [(781,826),(841,889)]:
        patch([[ellipse(rim,-1.62+3.24*j/28,za+(zb-za)*i/16)
                for j in range(29)] for i in range(17)],MILK)
        for z in [za,zb]:stripe([ellipse(rim,-1.62+3.24*j/28,z) for j in range(29)],2,SEAM)
    for s,side in SIDES:
        stripe([ellipse(rim,s*1.62,z) for z in range(781,890,3)],3.3,HIDE)
    for z in (849,860,870):
        stripe([ellipse(rim,j*.071,z-j*j*.031,1) for j in range(-14,15)],2.1,SEAM)
    section('Sight strip')
    patch([[ellipse(rim,-1.62+3.24*j/28,z,-2) for j in range(29)] for z in (825,834,842)],'090a15')
    for s,side in SIDES:
        section(side+' lens')
        ball((s*14,-55,834),(4,4,4),mat('Azure crystal','24c7f5',.04,.2),12,8)
        ball((s*13,-58,835),1.87,'eafaff')
        ball((s*22,-51,832),1.1,'62c4ff')


VEST=[(524,68,54,0,1),(546,74,58,0,1),(569,68,54,0,0),(580,71,55,0,0),
      (600,68,53,0,0),(612,71,56,0,0),(640,73,58,0,-2),(660,80,61,0,-3),
      (690,84,59,0,-2),(717,90,54,0,0),(733,69,46,0,0),(751,36,32,0,0)]


def tunic():
    section('Rib knit')
    loft(VEST,'34292c',48)
    for k in range(68):
        stripe([ellipse(VEST,k*tau/68+.0022*(z-600)+.029*sin(z/12),z,.9)
                for z in range(537,749,6)],1.26,'483c3c')
    section('Reinforced crossing')
    for j in range(2):
        for i in range(2):
            stripe([ellipse(VEST,pi*i+(t/18-1)*(1-2*j)*1.29,578+132*t/36,4.2)
                    for t in range(37)],3.7,HIDE)
            stripe([ellipse(VEST,pi*i+(t/18-1)*(1-2*j)*1.29,578+132*t/36,7.2)
                    for t in range(37)],1.15,TAPE)
    section('Cowl')
    def edge(t,a):
        r=50+29*t+13*sin(3*pi*t)
        return r*sin(a),-(r-2)*cos(a),721+91*t-(14+36*t)*cos(a)+11*sin(a*2+5*t)
    patch([[edge(t/27,.45+(tau-.90)*j/46) for j in range(47)] for t in range(28)],
          lambda i,j:'837067' if i in (0,1,25,26) else '675653')
    for s,side in SIDES:
        stripe([edge(i/27,s*.45) for i in range(28)],3,TAPE)
        def flap(t,u):
            a=s*(1.75*t-.47)
            return (60+12*u)*sin(a),-(67+9*u)*cos(a),661+24*(s+1)+48*t+43*u
        rows=[[flap(i/21,j/9) for j in range(10)] for i in range(22)]
        patch(rows,'76625a')
        for path in [rows[0],rows[-1],[r[0] for r in rows],[r[-1] for r in rows]]:
            stripe(path,2.4,TAPE)
        ball(flap(.13,.21),5,GOLD)
        ball(flap(.78,.32),5,GOLD)
    stripe([edge(1,.45+(tau-.90)*j/46) for j in range(47)],3.8,TAPE)
    section('Lead coil')
    for j in range(3):
        def at(a):
            r=79+3*sin(a*2+j*2)
            return r*sin(a),-(r-9)*cos(a),522+j*17+10*sin(2*a+j*2)
        stripe([at(i*tau/68) for i in range(68)],9,INK,9,True)
        for i in range(42):
            a=i*tau/42
            stripe([at(a-.014),at(a+.014)],9.45,HIDE,8)
        for a in ((.8+j,3+j*1.26)):
            stripe([at(a-.068),at(a+.065)],10,GOLD,10)
    box((-18,-73,538),(33,25,33),STEEL,4,(0,.24,0))
    for x in (-29,-9):box((x,-74,538),(6,26,34),TAPE,1)
    curve([(-29,-73,529),(-32,-73,482),(-23,-78,466),(-15,-79,487),(-11,-75,533)],5,HIDE)


def arms():
    for s,side in SIDES:
        section(side+' shoulder')
        rows=[(568,18,20,s*120,0),(601,20,23,s*117,1),(639,24,28,s*106,1),
              (667,24,27,s*99,1),(691,30,31,s*89,0),(716,26,26,s*84,0),(733,8,12,s*75,0)]
        loft(rows,SKIN,22)
        for i in range(108):
            ball(ellipse(rows,tau*i*.618,575+i*1.34,.08),.86,'846777',5,4)
        section(side+' forearm')
        data=[(448,14,16,s*158,-35),(469,15,17,s*154,-31),(493,17,20,s*148,-25),
              (526,22,24,s*139,-15),(548,23,25,s*130,-9),(562,20,23,s*124,-4),(578,17,19,s*120,0)]
        if s<0:
            loft(data,SKIN,20)
        else:
            loft(data,STEEL,20)
            for k in range(3):
                patch([[ellipse(data,k*tau/3+j*.19,458+t*5+5*sin(j*.3+k),2)
                     for j in range(11)] for t in range(20)],ALLOY)
            for z in [456,474,546]:
                ring(data,z,3.8,STEEL,24)
            stripe([ellipse(data,1.8,z,4) for z in range(466,545,5)],3.4,ALLOY)
            section('Elbow pivot')
            ball((121,-1,576),(21,23,23),HIDE)
            loft([(578,24,25,120,0),(603,25,29,116,0),(619,27,30,112,0)],ALLOY,22)
            stripe([(110,-7,574),(149,-7,574)],16,STEEL,14)
            stripe([(144,-7,574),(151,-7,574)],10,ALLOY,16)
            ball((151,-7,574),6,GOLD)
            for z in (588,617):ring(rows,z,5,STEEL,20)
        section(side+' palm')
        tone=SKIN if s<0 else ALLOY
        loft([(397,19,13,s*162,-40),(419,22,15,s*162,-40),(443,17,14,s*158,-36),
              (455,14,15,s*158,-35)],tone,16)
        if s>0:
            stripe([(158,-35,444),(158,-35,456)],17,STEEL,14)
        else:
            stripe([(-167,-53,426),(-161,-56,418),(-152,-55,421),(-149,-52,429)],3,GOLD)
        section(side+' digits')
        for j in range(5):
            x=s*(147+j*10)
            z=363+abs(j-1)*5
            path=[(x,-41,408),(x+s,-45,388),(x,-52,z+7),(x-4*s,-58,z)] if j!=4 else [
                 (s*147,-39,430),(s*138,-50,415),(s*136,-59,403),(s*136,-63,395)]
            if s<0:
                stripe(path,[6,5,4,3],SKIN,8)
            else:
                for i in range(3):
                    ball(path[i],5.8,STEEL,9,6)
                    stripe(path[i:i+2],[5.3,4],ALLOY,8)
                if j<4:stripe([(x,-54,423),path[0]],3,STEEL)


def trousers():
    section('Seat')
    loft([(404,74,60),(439,91,67),(481,89,63),(526,74,56)],CITRUS,32,8,.04)
    for s,side in SIDES:
        section('Seat')
        stripe([(s*12,-68,400),(s*18,-69,455),(s*43,-60,507)],2,RUST)
        stripe([(0,67,449),(s*44,65,461),(s*78,34,472)],2,RUST)
        section(side+' culotte')
        data=[(226,61,65,68,1),(248,60,67,67,1),(293,55,64,62,1),(344,52,61,59,0),
              (395,49,60,53,0),(442,51,60,48,0),(473,48,58,43,0),(503,39,48,39,0)]
        def cloth(a,z,d=0):
            x,y,z=ellipse(data,a,z,d+3*sin(a*7+.02*z))
            return s*x,y,z+6*sin(3*a+z*.02)
        grid([[cloth(a*tau/32,z) for a in range(32)] for z in range(226,506,9)],CITRUS)
        for z in (229,238):
            stripe([cloth(i*tau/32,z) for i in range(32)],2.2,RUST,6,True)
        stripe([cloth((z-338)*.014,z,3) for z in range(230,488,5)],2,RUST)
        for j in (0,1):
            section(side+(' lower pocket' if j==0 else ' upper pocket'))
            centre=(s*(97 if j==0 else 86),-41,314+j*104)
            rot=(.11,-s*.18,s*(.63+j*.14))
            def at(x,y,z):
                return form._place([(s*x,y,z)],centre,rot)[0]
            box(centre,(80,24,76),HIDE,4,rot)
            box(at(0,-14,23),(84,9,38),'584842',3,rot)
            stripe([at(x,-16,z) for x,z in [(-40,11),(0,1),(40,11)]],2,TAPE)
            ball(at(12,-19,11),4,GOLD)
            stripe([at(-37,-11,11),at(-37,-11,-34),at(37,-11,-34)],1.9,INK)
        section(side+' stocking')
        rows=[(63,17,20,s*68,1),(115,18,23,s*68,0),(143,20,24,s*68,1),(200,27,32,s*65,3),
              (229,25,30,s*64,1),(287,26,32,s*61,-1)]
        loft(rows,'513d42',20)
        ring(rows,156,4.5,INK,22)
        for k in range(2):
            for i in range(12):
                stripe([ellipse(rows,i*tau/12+z*.021*(1-2*k),z,.24) for z in range(91,240,6)],.91,'715851')
        section(side+' boot')
        def foot(x,y,z):
            return s*(68+x-y*.17),y,z
        data=[(0,27,64,-32),(7,32,68,-32),(15,32,67,-32),(21,30,66,-31),
              (31,30,61,-27),(38,28,47,-15),(57,26,34,-8),(81,26,26,0),(98,27,27,0)]
        grid([[foot(w*sin(j*tau/20),y-d*cos(j*tau/20),z) for j in range(20)] for z,w,d,y in data],
             lambda i,j:WELT if i<1 else SEAM if i in (1,3) or j in (4,5,7,13,15,16) else BONE)
        for k in range(6):
            y=-81+k*18
            box(foot(0,y,5),(56 if k>0 else 47,11,10),WELT,2,(0,0,s*.17))
        for i in range(4):
            stripe([foot(-21,-63+11*i,29+i*6),foot(0,-62+11*i,39+10*i),
                    foot(22,-49+11*i,32+i*8)],3.3,MILK,7)
        stripe([foot(26*sin(tau*i/20),-27*cos(tau*i/20),86+5*sin(tau*i/20)) for i in range(20)],6,TAPE,7,True)
        box(foot(20,-19,90),(17,8,16),STEEL,2,(0,0,s*.79))
        box(foot(0,25,49),(39,10,26),SEAM,3)
        for t in [-1,1]:
            stripe([foot(t*28,-31,17),foot(t*27,-10,28),foot(t*23,18,70)],5,SEAM)
            stripe([foot(0,-29,72),foot(t*16,-44,80),foot(t*21,-47,64),
                    foot(t*4,-31,66),foot(t*16,-45,42)],2.3,TAPE)
        stripe([foot(28*sin(i*tau/24),-31-64*cos(i*tau/24),17) for i in range(24)],3,TAPE,7,True)


def build():
    portrait()
    tunic()
    arms()
    trousers()
    metres(1.91)
