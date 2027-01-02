"""V218 · The Moonlight Ride."""
from elf_river import *


def fan():
    section('Navy fan')
    def edge(t,u):
        a=(u-.5)*3.36
        r=44+89*t+2.6*cos(14*tau*u)
        return r*sin(a),66+19*t+7*sin(14*tau*u)*t,834+r*cos(a)
    sheet(edge,8,56,lambda i,j:CREAM if 16<=j<40 and (j//4)%2==0 else SKY)
    for t in (0,1):cord(lambda u:edge(t,u),43,2.4,FLAX)
    for u in (0,1):cord(lambda t:edge(t,u),7,2.4,FLAX)
    for s,side in SIDES:
        section('Fan leaves')
        for q in (-1,1):
            for i in range(6):
                p=V(edge(.33+.085*i,.5+s*(.458-.035*i)))
                p.y+=10*q
                petal(p,s*(10 if i%2 else -9),15,4,FLAX,q>0)
        section(side+' garnets')
        for j in (0,1):
            cord(lambda t:(s*(38+j*12+16*t),-26-26*t-13*t*t,835-130*t+15*j*t),10,1.8,WINE)
            for i in (0,1,2):
                orb((s*(38+j*12+16-i),-66+6*i,705+15*j+13*i),4,WINE,6,3)


def cape():
    section('Shoulder cape')
    def fall(t,u):
        a=.49+.43*t+u*(tau-.98-.86*t)
        r=34+96*(1-(1-t)**6)+21*t
        z=745-t*(117+25*cos(a)**2)
        return (r*sin(a),-(33+38*(1-(1-t)**5)+14*t)*cos(a),z+2*sin(9*a)*t)
    sheet(fall,9,38,lambda i,j:FLAX if i==8 or j in (0,37) else SKY)
    section('Cape vines')
    for s,side in SIDES:
        for q in (-1,1):
            for i in range(6):
                p=V(fall(.3+i*.11,.5+s*(.21+i*.023) if q>0 else (.964 if s>0 else .036)))
                p.y+=q*3
                petal(p,s*(-13 if i%2 else 13),-12,5,FLAX,q>0)
        section(side+' train')
        def panel(t,u):
            a=u*3.86+t*5.2
            wave=16+23*t
            x=107+61*sin(t*2.7)+15*t+wave*sin(a)
            y=41+146*t+wave*(cos(a)-.18)+18*t*sin(11*t)
            z=703-448*t+37*t*sin(pi*u)+52*t*u
            return (s*x,y,z)
        sheet(panel,25,15,lambda i,j:FLAX if j in (0,14) else WINE if j>=9 or i<12 else CREAM)
        section(side+' lining vines')
        for i in range(3):
            for j in range(6):
                t=.55+j*.06
                p=V(panel(t,.23+i*.11))
                p.y+=2
                petal(p,s*(9 if j%2 else -8),-17,4,SKY,True)


def bodice():
    section('Jacket body')
    shape(TORSO,lambda i,j:WINE if 4<=i<10 else SKIN[1],28)
    section('Gorget')
    for j in range(2):
        cord(lambda t:on(TORSO,86*t-43,716-18*sin(pi*t)+8*j,6),17,3,b.brass)
    orb((0,-57,702),(11,6,10),JADE)
    section('Bodice edge')
    for s,side in SIDES:
        cord(lambda t:on(TORSO,s*67*t,631+47*t**.75,4),13,2.6,FLAX)
        for i in range(5):petal((s*(20+6*i),-77,597+9*i),s*(12 if i%2 else -9),11,3.8,FLAX)
    press('Bodice edge','Jacket body')
    section('Riding belt')
    shape([(494,80,66),(500,81,68),(523,73,61),(529,70,60)],
          lambda i,j:BRASS if i==0 else NAVY,24,warp=lambda i,a,x,y,z:(x,y,z-15*max(cos(a),0)**12))
    for j in (-1,0,1):orb((j*31,-67,495+9*abs(j)),5,b.brass,7,4)


def build():
    start(1)
    fan()
    hair_plait(1)
    arms(1)
    legs(1)
    footwear(1)
    bodice()
    cape()
    for s,side in SIDES:
        section(side+' leg embroidery')
        for base,x,n in ((137,62,4),(313,67,9)):
            cord(lambda t:(s*(x+6*sin(4*t)),-88,base+16*n*t),n,2,FLAX)
            for j in range(n):
                petal((s*(x+6*sin(4*j/n)),-95,base+16*j),s*(12 if j%2 else -13),19,4,FLAX)
        press(side+' leg embroidery',side+' leg')
