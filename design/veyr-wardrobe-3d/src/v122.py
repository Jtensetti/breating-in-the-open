"""The Seed Bank. Utility layers open below the belt on three sides."""
from horn_seeds import *


def build():
    k=0
    portrait(k)
    section('Seed goggles')
    def lenses(t,u):
        a=(u-.5)*2.21
        return 48*sin(a),-59*cos(a),841+16*exp_tip(a)+t*(31+3*cos(a))
    def exp_tip(a):
        return max(0,1-abs(a)/.46)
    sheet(lenses,4,14,lambda i,j:'574e50' if j not in (4,5,8) else '746568')
    for t in (0,1):
        pipe([lenses(t,i/14) for i in range(15)],3,BRANCH,5)
    for s,side in SIDES:
        band([lenses(.5,(s+1)/2),(s*49,4,843),(s*33,54,818),(0,72,811)],11,4,LINEN)
    for s,side in SIDES:
        section(side+' seed drops')
        for d in (0,1):
            p=(s*(46+9*d),-12+8*d,778-15*d)
            pipe([(s*43,-9,809),p],1.45,b.brass,4)
            orb(p,(4,4,9),GILT,6,4)
    section('Hair ties')
    for s,side in SIDES:
        pipe([(0,71,823),(s*24,90,794),(s*11,108,762),(s*38,119,722),
              (s*42,124,679),(s*36,116,653)],[4,4,3,3,2,1],CREAM)
    rows=jacket(lambda i,j:'44352a' if i<4 else '574f2c' if i>=10 and min(j,31-j)<4 else CREAM)
    section('Folded scarf')
    shape([(653,22,32,0,-44),(678,36,49,0,-23),(718,42,45),(735,40,44),(743,38,38)],
          lambda i,j:'6f6131' if i%2 else '4a4620',18,warp=lambda i,a,x,y,z:
          (x,y,z+6*sin(3*a+.9*i)),cap=False)
    section('Pointed lapels')
    for s,side in SIDES:
        def collar(t,u):
            a=s*(.38+2.55*u)
            w=31+t*(65+28*sin(a)**4)
            return w*sin(a),-w*.83*cos(a),705+29*t+13*sin(3*a)-26*cos(a)
        sheet(collar,4,13,CREAM)
        pipe([collar(1,i/13) for i in range(14)],2.1,LINEN,4)
        lapel=[on(rows,-21,555,6),on(rows,-9,626,6),on(rows,s*77,692,15),
               (s*59,-64,721),on(rows,-6,658,8)]
        plate(lapel,(0,-1,0),3,4,CREAM,LINEN)
    section('Belt')
    shape([(556,66,54),(562,63,53),(579,63,52),(584,62,52)],LOAM,21)
    for s,side in SIDES:
        b.buckle((s*45,-38,568),20,22,3,s*.65,dye=b.iron)
    section('Front tails')
    def front(t,u):
        return -55+u*111+11*sin(pi*t),-48-60*sin(1.75*t)-7*u,562-t*(251+42*u)
    sheet(front,10,9,lambda i,j:LINEN if j==0 else CREAM)
    sheet(lambda t,u:(-57+114*u,-51-67*sin(t*1.78),562-t*(131+82*u)),7,6,'e9c79d')
    for s,side in SIDES:
        section(side+' rear tail')
        def rear(t,u):
            return s*(3+5*t+u*(52+97*t**.8)),49+62*sin(1.85*t)-31*u**2,562-t*(282-13*u)
        sheet(rear,10,10,lambda i,j:LINEN if j==9 else CREAM)
        sheet(lambda t,u: (s*(1+u*(49+76*t**.8)),51+65*sin(1.87*t)-26*u*u,
                           562-t*(212-73*u)),7,8,'e8c799')
        sleeve(k,s,side,lambda i,j:LOAM if i<3 or (s<0 and i>8) else CREAM,
               [1.32,1.34,1.33,1.52,1.33,1.18,1.35,1.2,1.37,1.23,1.08,1.22,1.14,1.2,1,1])
        section(side+' shoulder')
        sheet(lambda t,u:(s*(59+72*t),44*sin(pi*(u-.5)),
              715-52*t-33*abs(2*u-1)+13*sin(pi*t)),6,10,LOAM if s<0 else CREAM)
        if s<0:
            band([(-110,-21,693),(-123,-26,677),(-134,-25,652)],33,15,'7a5a34')
            b.buckle((-123,-34,675),15,14,2)
            band([(-122,-22,633),(-131,-27,619),(-140,-26,598)],34,17,LINEN)
            b.buckle((-134,-36,617),16,10,2)
        legs(k,s,side)
        section(side+' suspension')
        band([(s*57,-26,568),(s*96,-27,510),(s*132,-28,391)],10,4,LOAM)
        section(side+' amber vial')
        tiers=[(291,12),(295,17),(300,17),(364,17),(369,19),(373,19),(390,18),(394,15)]
        shape([(z,r,r,s*132,-28) for z,r in tiers],
              lambda i,j:b.brass if i in (0,1,3,6) else 'b75a0a' if i==2 else
              INK if i==4 else LINEN,12,.87)
        b.buckle((s*132,-47,385),11,9,2)
        pipe([(s*132,-45,306),(s*132,-48,324),(s*132,-46,350)],2.3,AMBER,4)
        leaf((s*132,-47,327),(s*145,-45,338),4,AMBER)
        leaf((s*132,-47,335),(s*122,-45,344),4,AMBER)
