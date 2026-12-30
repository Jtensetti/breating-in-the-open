"""Water Court. Right hanging sleeve, silver back fan and left walking slit."""
from elf_women import *


def build():
    k=3
    face(k)
    grape,shade,silk='62234e','3a1c37','8b3876'
    satin,pale='ac9295','e4caba'
    metal=mat('Water silver','dbc8bb',.73,.34)
    gold=mat('Chain gold','bc894e',.69,.32)
    def shade_torso(x,y,z):
        if y<0 and abs(x)<(z-520)*.19:return SKIN[k]
        if x>38 and z>687:return SKIN[k]
        return grape
    body,seam=blouse(k,grape,pattern=shade_torso)
    feet(k,SKIN[k],metal,metal)
    for s,side in SIDES:
        section(side+' long earring')
        stripe([(s*48,-10,805),(s*48,-12,791),(s*48,-13,775),(s*48,-14,762)],
               [2,3,5,.3],metal,8)
        pip((s*48,-12,795),4.4,gold)
    section('Channel pendant')
    for j in (0,1):
        stripe([(-28,-26,766-j*8),(-20,-42,745-j*8),(0,-51,735-j*7),
                (20,-42,745-j*8),(28,-26,766-j*8)],2.3,gold,5)
    ball((0,-54,732),(11,6,11),JADE,11,7)
    for s in (-1,1):
        foil([ellipse(body,s*(.064+.018*cos(z*.16)),z,8) for z in range(609,737,6)],2.2,gold)
        stripe([(s*7,-61,613),(s*7,-61,601),(s*7,-61,594)],[1,4,1],gold,6)
    section('Standing silver fan')
    def fan(u,t):
        x=u*(20+65*t**2)
        y=64+16*t-49*(u*t)**2-14*sin(pi*t)+3.5*t*cos(11*pi*u)
        z=551+218*t+13*t*(1-u*u)
        return x,y,z
    rows=[[fan(j/10,i/8) for j in range(-10,11)] for i in range(9)]
    patch(rows,lambda i,j:metal if j%3!=1 else satin)
    for j in range(0,21,4):
        foil([r[j] for r in rows],1.6,pale)
    foil(rows[-1],2,metal)
    for s,side in SIDES:
        section(side+' silver lapel')
        def lapel(t,u):
            a=s*(.05+t*(.49+.50*u)+.05*u)
            x,y,z=ellipse(body,a,520+218*t,5+2*cos(tau*u*4))
            return x+11*s*t**4,y-8*t**3,z+16*u*t
        rows=[[lapel(i/12,j/7) for j in range(8)] for i in range(13)]
        patch(rows,lambda i,j:metal if j%2 else satin)
        for j in (0,4,7):foil([r[j] for r in rows],1.8,pale)
        for j in (0,1):
            foil([ellipse(body,s*(2.89-.51*t/13-.23*j),534+11*t,3) for t in range(14)],1.9,metal)
        stripe([(s*65,-19,742),(s*72,5,755),(s*81,31,768)],[12,14,7],metal,7)
    section('Plum train')
    def gown(u,t,r=0):
        gap=.05+.21*min(1,t*3)**.5
        a=.41+gap+(tau-2*gap)*u
        fold=8*sin(16*a+9*t)*sin(t*pi)+13*t**4*sin(17*a)
        w=72+47*min(1,t*3)**.6+75*t**6+fold
        d=63+38*min(1,t*3)**.6+100*t**7+fold
        z=537-528*t+25*sin(pi*t)*cos(3*a+5*t)+6*t**6*cos(18*a)
        return (w+r)*sin(a),4-(d+r)*cos(a)+57*t**5,z
    rows=[[gown(j/48,t) for j in range(49)] for t in
          (0,.05,.11,.17,.22,.3,.39,.45,.56,.67,.77,.85,.9,.95,.98,1)]
    patch(rows,lambda i,j:silk if j%8==4 else shade if j%8==2 else grape)
    for j in (0,-1):
        stripe([r[j] for r in rows],3.1,metal,5)
    for s in (-1,1):
        section('Branches in the train')
        for n in range(3):
            pts=[]
            for j in range(13):
                t=.05+.92*j/12
                sway=(.018+.016*n)*sin(11*t+2*n)*t
                u=.433+s*(.012+(.049+.046*n)*t**1.4+sway)
                pts.append(gown(u,t,3))
            stripe(pts,[1.6+2.7*j/12 for j in range(13)],pale,5)
    section('Gathered hip')
    for j in range(4):
        stripe([gown(.74+i*.235/12,.086+.055*j+.09*sin(pi*i/12),4) for i in range(13)],
               [2+6*sin(pi*i/12) for i in range(13)],silk if j%2 else grape,6)
    section('Right bell sleeve')
    def sleeve(t,a):
        x=-91-83*t
        r=20+42*t**.82+8*sin(6*a+t*7)*t
        z=718-234*t+14*sin(5*a+4*t)*t
        return x-r*sin(a),-16*t-r*cos(a),z
    rows=[[sleeve(i/10,tau*j/18) for j in range(18)] for i in range(11)]
    grid(rows,lambda i,j:pale if i==9 else silk if j%4==0 else grape,cap=False)
    stripe(rows[-1],3,pale,6,True)
    section('Right trailing sleeve')
    def fall(t,u,d=0):
        phi=.33+1.9*u+3.1*t
        x=-144-25*t-73*u+14*sin(t*6*pi+u*4)
        y=26+104*t-115*u+9*sin(4*pi*t+2*u)
        z=603-548*t-28*u+9*sin(phi*2)
        return x+d,y,z
    for inner in (False,True):
        rows=[[fall(i/20,j/8,3*inner) for j in range(9)] for i in range(21)]
        patch(rows,lambda i,j:pale if inner else silk if j%4==3 else grape)
    for j in (0,-1):stripe([r[j] for r in rows],3.8,metal,5)
    metres(k)
