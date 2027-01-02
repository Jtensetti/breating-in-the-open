"""Last Guest at the Dawn Ball. An older dancer in pearl net and two coral falls."""
from form import *
import form,elf_women as adult
from wing_cuts import face
from orchard_flight import wings
from fox_men import stripe,ellipse,profile,grid,patch,SIDES,metres

SKIN='905033'
MILK='fff0ce'
GOLD=mat('Antique gold','e6ad58',.66,.35)
SCARLET=mat('Deep silk','a52c20',.09,.39)
CORAL=mat('Coral tissue','db6348',.09,.46)
CLAY=mat('Light fold','e67f59',.07,.42)

def beads(points,r):
    stripe(points,r*.32,GOLD,6)
    for i,p in enumerate(points):
        ball(p,r*(1 if i%5 else 1.3),MILK,8,5)

def portrait():
    face(SKIN,'cfad82')
    section('Cropped silver')
    for j in range(98):
        a=j*2.399
        t=.11+sqrt((j+.2)/98)*(1.55-.61*cos(a))
        p=Vector((49*sin(a)*sin(t),11-52*cos(a)*sin(t),834+53*cos(t)))
        n=(p-Vector((0,11,834))).normalized()
        u=Vector((cos(a),sin(a),0))
        v=n.cross(u)
        ball(p,10,'dcb482' if j%3 else 'edd6b4',10,7)
        stripe([p+8*n+7*sin(i*.66)*u+7*cos(i*.66)*v for i in range(12)],
               [1,2,2,2,2,2,2,2,2,2,2,.4],MILK,6)
    section('Pearl torque')
    for k in range(3):
        beads([((32+k*3)*sin(a),-(35+8*k)*cos(a),764-6*k-(6+11*k)*cos(a))
               for a in [tau*i/38 for i in range(39)]],2.65)
    for s,side in SIDES:
        section(side+' long drop')
        stripe([(s*44,-8,811),(s*48,-10,792),(s*46,-10,774)],1.9,GOLD)
        ball((s*46,-10,786),(4,4,10),GOLD)
        ball((s*46,-10,774),4,MILK)
        section('Smile folds')
        stripe([(s*23,-44,815),(s*32,-39,818),(s*35,-36,822)],[.45,1,.1],'743b29')

def bodice(rows):
    section('Pearl backed silk')
    for s,side in SIDES:
        def panel(u,v):
            z=603+v*141
            a=.025+.49*v+u*(1.56-.95*v)-.045*(1-u)*sin(pi*v)
            a=max(.014,a)
            r=7+3*sin(13*u+v*4)+3*sin(5*u+v)
            x,y,z=ellipse(rows,s*a,z,r)
            return x,y,z-15*(1-u)*(1-v)**6
        patch([[panel(j/26,i/26) for j in range(27)] for i in range(27)],SCARLET)
        for u in (0,.09,.91,1):
            stripe([panel(u,i/28) for i in range(29)],1.35,GOLD)
        for j in range(4):
            path=[panel(1,.12+j*.132),ellipse(rows,s*2.4,619+18*j,5),ellipse(rows,s*2.92,620+17*j,5)]
            stripe(path,2.7,'772321')
            ball(path[0],4,GOLD)
        curve([panel(.53,1),(s*46,-22,747),(s*45,15,743),(s*45,37,701)],7,SCARLET)
        beads([(s*(49+5*sin(pi*t)),31+13*t,728-t*82) for t in [i/13 for i in range(14)]],2.7)
    def back(u,t):
        x=u*(20+25*t)
        z=603+t*140
        return x,ellipse(rows,pi-asin(x/profile(rows,z)[0]*.86),z,4)[1],z
    patch([[back(j/18-1,i/24) for j in range(37)] for i in range(25)],SCARLET)
    for j in range(10):
        for s in (-1,1):
            stripe([back(0,j/11),back(.47*s,j/11+.049),back(.70*s,j/11+.071)],[.8,2,.1],GOLD)
    ball((0,-61,603),(15,11,14),SCARLET)
    ball((0,-71,603),8,GOLD)
    ball((0,-78,603),4,MILK)

def skirt():
    section('Coral wrap')
    loft([(390,99,77,0,3),(437,100,79,0,2),(470,93,76),(507,83,66),(519,78,62)],SCARLET,48,9,.012,cap=False)
    def edge(u,t):
        # The opening tracks her right thigh. Gather at a single gold clasp.
        a=-.36+.352*min(1,t*3)+(tau-.22-.69*min(1,t*2.7))*u
        a-=.05*sin(pi*u)
        rear=(1-cos(a))/2
        w=78+37*min(1,t*5)+t*13
        rip=4*sin(11*a-4*t)+3*cos(18*a+5*t)+4*t*cos(a*7)
        height=517+23*cos(a+.83)-43*(1-rear)*sin(pi*u)
        drape=(24*sin(2*a+1.6)+22*sin(4*a-3*t))*sin(pi*t)
        z=height-t*(height-54-78*(1-rear)**6)+drape+14*t*sin(7*a)
        d=69+17*min(1,t*4)+21*t
        arc=9*sin((z-74*cos(a+.85))/15)*sin(pi*t)
        return (w+rip+arc)*sin(a),-(d+rip+arc)*cos(a),z
    patch([[edge(j/108,i/90) for j in range(109)] for i in range(91)],
          lambda i,j: CLAY if (i+j//4)%17 in (1,2) else CORAL)
    for u in (0,1,.013,.987):
        stripe([edge(u,i/90) for i in range(91)],2 if u in (0,1) else 1,GOLD)
    for t in (0,1,.038):
        stripe([edge(i/108,t) for i in range(109)],2,GOLD)
    section('Hip rosette')
    x,y,z=edge(0,0)
    for j in range(7):
        a=j*tau/7
        ball((x+13*sin(a),y-6,z+12*cos(a)),(6,6,13),GOLD,10,6,(0,a,0))
    ball((x,y-11,z),11,MILK)
    section('Right spiral')
    def winding(t):
        z=96+342*t
        a=tau*(4.4*t-.13)
        r=profile([(78,18,19,0,0),(95,17,20,0,0),(143,24,29,0,0),(181,29,34,0,0),(212,30,34,0,0),(243,24,29,0,0),(270,25,30,0,0),(309,30,36,0,0),(352,38,44,0,0),(380,42,49,0,0),(399,44,56,0,0),(440,45,58,0,0)],z)[0]+2
        return -46+r*sin(a),-6*cos((z-274)*.023)-(r+4+5*t)*cos(a),z
    beads([winding(i/147) for i in range(148)],3.3)

def build():
    portrait()
    rows,_=adult.blouse(2,SKIN)
    colors=form._parts['Shoulders and continuous sleeves'][2]
    colors[:]=[SKIN]*len(colors)
    adult.feet(3,SKIN,GOLD,'895028')
    for s,side in SIDES:
        colors=form._parts[side+' hand'][2]
        colors[:]=[SKIN]*len(colors)
        section(side+' cuffs')
        for z in (455,465,476,493):
            ring((s*(162-.17*(z-455)),-20,z),16,19,3,GOLD)
        section(side+' ankle')
        for z in (82,91):
            ring((s*46,1,z),22,24,3,GOLD)
    bodice(rows)
    skirt()
    wings('V419',35,47,693,1)
    metres(1.685)

