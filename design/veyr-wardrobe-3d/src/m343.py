"""Off the quay in Merefolk oilcloth. The half cape drains to the right."""
from orchard_child import *
from elf_children import upper
from fox_men import patch


def build():
    skin=portrait(343)
    ochre,ochshade,hem='cc8027','955126','efb14a'
    sea,foam,storm='367275','edcf89','435777'
    leather,sole,denim='62402e','342a26','50566a'
    metal=mat('Bronze anchors','bd814b',.64,.36)
    section('Seat')
    loft([(359,83,60),(414,91,69),(490,84,66)],denim)
    upper(113,skin,ochre,ochshade)
    # Narrow the liner beneath the gathered outer storm cuff.
    import form
    vs=form._parts['Joined shoulders sleeves wrists and palms'][0]
    for i,(x,y,z) in enumerate(vs):
        if 425<z<530 and abs(x)>97:
            cx=copysign(151-.16*(z-425),x)
            cy=-(565-z)*.13
            k=1-.29*min(1,(530-z)/24,(z-425)/10)
            vs[i]=(cx+k*(x-cx),cy+k*(y-cy),z)
    for s,side in SIDES:
        section(side+' storm cuff')
        loft([(425,20,23,s*152,-18),(436,26,25,s*151,-17),(445,25,26,s*150,-16),
              (461,40,41,s*147,-15),(476,41,43,s*141,-10),(508,37,42,s*137,-7),
              (533,31,34,s*135,-5)],ochre,32,8,.05)
        for z in [429,443]:ring((s*151,-18,z),25,26,2,hem)
        section(side+' rolled trouser')
        x=s*56
        loft([(155,35,36,x,0),(179,36,37,x,1),(190,43,43,x,0),
              (211,53,49,x,0),(230,49,47,x,0),(251,45,46,x,0),
              (307,51,53,x,-7),(380,49,51,x,0),(420,41,46,x,0)],denim,28,8,.048)
        loft([(158,38,38,x,0),(164,43,43,x,0),(187,45,46,x,0),(192,42,45,x,0)],'777988',24,9,.028)
        section(side+' ribbed sock')
        loft([(102,24,27,x,0),(120,26,29,x,0),(139,28,28,x,0),(167,30,29,x,0)],'ac8666',36,12,.06)
        section(side+' deck boot')
        loft([(0,33,71,x+s*7,-35),(7,38,75,x+s*7,-35),(15,38,75,x+s*7,-35)],sole)
        loft([(11,36,73,x+s*7,-35),(22,37,74,x+s*7,-35),(38,34,65,x+s*5,-29),
              (46,31,53,x+s*4,-21),(62,29,37,x,-6),(78,29,33,x,-2),
              (105,32,36,x,0),(125,38,40,x,0),(134,37,39,x,0)],leather)
        for z in [119,132]:ring((x,0,z),37,40,3,'94613b')
        for k in (-1,1):
            stripe([(x+34*sin(a),-37*cos(a),76+k*17*cos(a)) for a in [i*tau/32 for i in range(32)]],4,'af733c',7,True)
        ball((x,-39,77),8,metal)
        for i in (-1,1):
            curve([(x,-39,76),(x+i*23,-44,85),(x+i*17,-49,71),(x,-42,76),(x+i*13,-56,52)],2.3,'dbac69')
    section('Split rain skirt')
    def panel(a,t,d=0):
        fold=t*4*sin(11*a+t*3)+d
        return ((84+47*t+fold)*sin(a),-(74+25*t+fold)*cos(a),566-t*(241+10*cos(6*a)+10*cos(a)))
    for s in (-1,1):
        def half(u,t,d=0):return panel(s*(u*pi+.01*t*(1-u)),t,d)
        patch([[half(i/48,j/22) for i in range(49)] for j in range(23)],ochre)
        for t in (.956,.985):
            stripe([half(i/48,t,1) for i in range(49)],2,hem)
        stripe([half(0,i/22,1) for i in range(23)],2,ochshade)
    section('Side closures')
    for s in (-1,1):
        for z in [402,466,578,628]:
            t=(566-z)/241
            p=Vector(panel(s*.92,t,6))
            for k in (-1,1):
                q=p+Vector((k*12,s*k*13,1))
                ball(q,(9,6,9),leather,12,7,(0,0,s*.92))
                stripe([q,p+Vector((s*6,-6,3))],3,foam)
            ball(p+Vector((s*9,-9,0)),(5,5,14),metal)
            stripe([p+Vector((s*9,-9,-11)),p+Vector((s*12,-12,0)),p+Vector((s*9,-9,11))],2.4,foam)
    section('Twisted sash')
    for j in range(4):
        stripe([((98+3*sin(a*5))*sin(a),-(84+4*cos(3*a))*cos(a),514+8*j+6*sin(3*a+.7*j))
                for a in [i*tau/48 for i in range(48)]],9,sea if j%2 else '457e7d',9,True)
    section('Sash knot and tails')
    ball((64,-76,518),(22,22,23),sea)
    for j in [-1,1]:
        curve([(63,-93,518),(64+j*21,-102,534),(67+j*24,-106,520),(64,-98,515)],6,'528789')
    for k in range(2):
        def tie(u,t):
            return (61+t*(24 if k else -8)+u*16,-88-25*t+6*k+3*sin(6*u+t*4),515-(218-38*k)*t+u*5)
        patch([[tie(i/6-1,j/30) for i in range(13)] for j in range(31)],sea if k else '396263')
        for t in (.87,.95):stripe([tie(i/6-1,t) for i in range(13)],1.9,foam)
        for i in range(9):
            p=Vector(tie(i/4-1,1))
            stripe([p,p+Vector((i-4,2,-13-i%3*3))],1.6,foam)
    section('Dropped hood')
    loft([(678,16,13,0,95),(695,58,27,0,86),(720,85,41,0,72),
          (746,88,39,0,68),(762,75,31,0,65)],ochre,36,7,.034)
    for j in range(3):
        curve([((76+5*j)*sin(a),-(71+4*j)*cos(a),718+9*j-24*cos(a)+6*sin(3*a))
               for a in [i*tau/36 for i in range(36)]],11,ochre if j!=2 else hem,9,2,True)
    section('Storm flap')
    def cape(u,t):
        a=.15-u*3.06
        k=sin(u*pi)
        return ((74+106*t**.57)*sin(a),-(78+34*t)*cos(a),718-25*cos(a)+18*k-t*(31+71*k+19*cos(a)))
    patch([[cape(i/48,j/16) for i in range(49)] for j in range(17)],storm)
    for t in (.95,1):stripe([cape(i/56,t) for i in range(57)],2,foam)
    stripe([cape(i/90,.82+.038*sin(.42*i)) for i in range(91)],1.8,foam)
    for i in range(3,87,4):
        stripe([cape(i/90,.82+.038*sin(.42*i)),cape((i+2)/90,.74),cape((i+3)/90,.63)],[1,4,1],foam,7)
    for i in range(16):
        stripe([cape((i+.15)/16,.91),cape((i+.62)/16,.91)],1.1,'d99647')
    section('Tide brooch')
    ball((4,-87,693),(19,10,17),metal)
    ellipse((4,-95,693),16,14,2.1,foam)
    ball((4,-98,693),7,sea)
    wings(343,56,642)
