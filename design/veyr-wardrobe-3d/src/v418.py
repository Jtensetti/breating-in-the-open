"""V418 · The Widow in the Market Square."""
from elf_river import *


def disc():
    section('Pleated brim')
    def edge(t,u):
        a=u*tau
        r=9+184*t
        z=914-45*t-43*t*cos(-a+pi)+(5*t+1)*cos(a*46)
        return (r*sin(a),-r*cos(a),z)
    sheet(edge,3,138,lambda i,j:IVORY if j%3 else 'ddc59e')
    orb((0,0,916),(20,21,6),IVORY,12,4)
    for s,side in SIDES:
        section(side+' earring')
        pipe([(s*48,-10,815),(s*48,-18,790),(s*52,-22,760)],2,b.brass,5)
        orb((s*52,-22,758),(5,5,9),JADE,7,4)


def corsage():
    section('Jacket body')
    shape(TORSO+[(752,28,30),(767,29,30)],IVORY,32)
    section('Apron front')
    def front(t,u):
        z=559+112*t-7*cos(pi*u)
        a=(u-.5)*1.8
        w,d,x,y=(*b.sample(TORSO,z),0,0)[:4]
        return (w+6)*sin(a),y-(d+6)*cos(a),z
    sheet(front,9,18,BLACK)
    for s,side in SIDES:
        band([(s*45,-63,618),(s*53,-66,659),(s*59,-52,696),
              (s*58,-26,719),(s*53,11,726),(s*53,43,710),
              (s*51,58,669),(s*45,52,607)],19,5,BLACK)
        section(side+' sleeve buttons')
        for j in range(4):orb((s*(181-j*4),-38+4*j,465+j*16),4,b.brass,7,4)
    section('Pearl buttons')
    for j in range(6):
        z=687+14*j
        orb(on(TORSO,0,z,4),5,b.iron,8,4)
    section('Emerald sash')
    shape([(549,69,55),(555,68,56),(561,69,56),(575,66,55),
           (584,65,56),(594,66,56),(602,65,55)],lambda i,j:EMERALD if i%2 else '193425',32,
          warp=lambda i,a,x,y,z:(x+3*cos(i+6*a),y,z+3*sin(i+a*5)))
    section('Skirt pins')
    for s in (-1,1):
        for j in range(2):
            orb((s*46,48,562+20*j),(8,7,8),b.brass,8,4)
            orb((s*46,53,562+20*j),(6,6,6),JADE,7,4)


def skirts():
    section('Gathered silk')
    def drop(t,a):
        f=sin(min(1,t*1.52)*pi/2)
        r=12*f*cos(13*a+2*t)+7*f*sin(23*a+3*t)+6*cos(9*a+2*t)
        x=(59+118*f+r)*sin(a)
        y=-(50+93*f+r)*cos(a)+13*t
        z=568-535*t+7*t*sin(12*a)
        return V((x,y,z))
    sheet(lambda t,u:drop(t,tau*u),14,64,IVORY)
    for s,side in SIDES:
        section(side+' swags')
        for tier in range(3):
            def fold(t,u):
                a=s*(1.17+1.92*u)
                h=(.08+.22*tier)+(.19+.067*t)*sin(pi*u)+.094*t
                x,y,z=drop(h,a)
                r=(4+17*t)*sin(pi*u)**.7
                return (x+r*sin(a),y-r*cos(a),z)
            sheet(fold,3,18,lambda i,j:IVORY if i!=3 else 'f2ddba')
    section('Black overskirt')
    def apron(t,u):
        a=(u-.5)*1.86
        t*=(.73+.254*(1-2*abs(.5-u)))
        x,y,z=drop(t,a)
        f=min(1.,t*6)
        return x+6*sin(12*a+2*t),y-8-19*f-6*f*cos(6*a),z+17*f*abs(sin(a))
    sheet(apron,12,24,BLACK)
    section('Apron return')
    def flap(t,u):
        x,y,z=apron(t*(.66-.34*u),u)
        return x,y-13*t-4,z+14*t*cos(6*u)
    sheet(flap,6,18,lambda i,j:'41353c' if i==6 else '2b2229')


def build():
    start(3)
    disc()
    hair_plait(3)
    arms(3)
    corsage()
    legs(3)
    footwear(3)
    skirts()
