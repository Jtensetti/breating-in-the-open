"""Signal in the Fog. Split-back smoke oilcloth, box folds and a dropped hood."""
from math import *
import shadow_interim as nave
from fox_men import stripe, ring, ellipse, patch, grid, SIDES, metres
import form
from form import section, loft, ball, curve, box, mat
import elf_women as e

MULBERRY='94234e'
SHOCK='df1753'
PINK='bb1248'
SKIN='392e4e'
INK='201827'
TAPE='46363e'
EDGE='98694a'
RED='c93924'
TIN=mat('Brushed aluminium','cfbfb0',.83,.41)
PATINA=mat('Weathered silver','938376',.68,.56)
IVORY=mat('Pale silver','f1e3cc',.54,.4)
RAIN=mat('Smoke oilcloth','392d39',.03,.39,.45)
FOLD=mat('Smoke crease','563e46',.08,.44,.60)
LINER=mat('Smoke hood binding','3c3042',.08,.55,.72)


def portrait():
    nave.portrait(1)
    del form._parts['Right small ear'],form._parts['Left small ear']
    for p,*_ in form._parts.values():
        p[:]=[tuple(q/nave.b.unit for q in v) for v in p]
    for s,side in SIDES:
        section(side+' lens')
        ball((16*s,-55,830),(4,7,3),INK,9,6)
        ball((16*s,-62,830),2.2,'41d1d1',9,6)
    section('Cheek flashes')
    for s,side in SIDES:
        curve([(s*x,y,z) for x,y,z in [(25,-48,820),(21,-52,815),(18,-53,805),
              (11,-54,801),(14,-51,793),(8,-50,783)]],[.5,2.1,2.2,2,1.3,.32],RED,6)
    section('Headset')
    for s,side in SIDES:
        ball((s*39,-3,832),(10,22,22),TAPE)
        for x,w,c in [(46,20,PATINA),(50,16,TIN),(54,12,PATINA),(56,8,IVORY)]:
            ball((s*x,-3,832),(5,w,w),c,14,8)
        stripe([(s*55,-3+14*sin(i*tau/20),832+14*cos(i*tau/20)) for i in range(20)],1.9,INK,6,True)
        stripe([(s*50,0,842),(s*61,2,846),(s*62,2,856)],[6,4,3],PATINA,8)
    for y,c in [(-2,TIN),(5,PATINA)]:
        stripe([(63*cos(i*pi/30),y,854+49*sin(i*pi/30)) for i in range(31)],3.3,c,8)


BODY=[(448,94,77,0,3),(462,93,76,0,3),(494,88,71,0,1),(526,79,66,0,0),
      (554,68,57,0,0),(576,58,50,0,0),(603,57,51,0,0),(641,69,76,0,-10),
      (670,75,78,0,-10),(689,79,66,0,-5),(714,83,52,0,0),(728,59,39,0,0),(739,39,35,0,0)]


def underlayer():
    e.feet(2,INK,INK,INK)
    p=form._parts['Joined seat and folded trousers'][0]
    for i,(x,y,z) in enumerate(p):
        p[i]=(x*.87,y*.87,145+(z-40)*.31 if z<192 else z)
    section('Cerise dress')
    grid([[ellipse(BODY,tau*j/36,z) for j in range(36)] for z,*_ in BODY],
         lambda i,j: MULBERRY if not i or j in (2,33,15,20) else PINK if j in range(3,34) else SHOCK)
    for a in [-2.64,-.39,.39,2.64]:
        stripe([ellipse(BODY,a,z,1.1) for z,*_ in BODY],1.3,MULBERRY)
    for z in [454,553,609]:ring(BODY,z,1.9,MULBERRY)
    for j in range(3):
        stripe([ellipse(BODY,i/20,542+61*j+(1-2*(j%2))*i*.93,2)
                for i in range(-24,25)],2.8,MULBERRY)
    for s,side in SIDES:
        del form._parts[side+' shoe']
        section(side+' long glove')
        loft([(408,10,12,s*137,-38),(425,14,16,s*136,-38),(450,12,15,s*134,-36),
              (481,12,14,s*130,-31),(543,20,23,s*113,-14),(569,19,21,s*111,-5),
              (611,22,24,s*103,1),(664,24,28,s*94,1),(689,27,29,s*82,0),
              (708,22,24,s*77,0),(717,12,14,s*67,0)],SKIN,16)
        for i in range(4):
            x=s*(126+7*i)
            curve([(x,-42,424),(x,-41,408),(x,-45,396),(x+s,-51,384+4*abs(i-1))],
                  [4,4.2,3.8,2.3],SKIN,7)
        stripe([(s*127,-42,435),(s*118,-53,424),(s*117,-55,410)],[7,6,3],SKIN,7)
        section(side+' crescent')
        stripe([(s*(136+9*cos(t)),-52,442+9*sin(t)) for t in [2+i*.27 for i in range(21)]],
               [1+2.6*sin(i*pi/20) for i in range(21)],IVORY,7)


def boots():
    rows=[(0,27,66,-31),(5,30,69,-32),(12,30,68,-31),(25,29,60,-26),
          (42,23,48,-17),(60,20,32,-6),(80,20,24,0),(98,23,27,0),
          (111,20,23,0),(152,24,28,0),(199,30,35,0),(238,31,37,0),(251,30,36,0)]
    for s,side in SIDES:
        section(side+' silver boot')
        def foot(a,i,d=0):
            z,w,r,cy=rows[i]
            y=cy-(r+d)*cos(a)
            if z<32:z+=(1-z/32)*min(37,max(0,(y+57)*1.21))
            if i>=11:z+=13*sin(a)+7*cos(a)
            return s*(42+(w+d)*sin(a)-y*.085),y,z
        grid([[foot(j*tau/24,i) for j in range(24)] for i in range(len(rows))],
             lambda i,j:INK if i==0 else PATINA if i in (1,6,9) else TIN)
        loft([(0,17,19,s*42,13),(6,19,21,s*42,13),(44,21,24,s*42,9)],PATINA,14)
        stripe([foot(0,i,1.2) for i in range(5)],2.6,TAPE)
        for i in [8,12]:
            stripe([foot(j*tau/24,i,0) for j in range(24)],2.4,IVORY,6,True)
        for i in [9,10,11]:
            path=[]
            for j in range(28):
                a=tau*j/28
                x,y,z=foot(a,i,1)
                path.append((x,y,z-15+(9 if s<0 else 21)*sin(a+.6)))
            stripe(path,6 if s<0 else 10,PATINA,7,True)
            stripe([(x,y,z+6) for x,y,z in path],1.6,IVORY,5,True)
            if s<0:
                x,y,z=path[1]
                box((x,y-3,z),(18,8,17),IVORY,2)
                box((x,y-7,z),(10,5,9),TAPE,1)
            else:
                ball(path[4],4.3,INK)


def hood():
    section('Smoke collar')
    def edge(a,t):
        r=44+35*sin(t*1.91)+5*sin(5*a+2*t)
        z=700+75*t-22*cos(a)+8*sin(2*a+t)
        return r*sin(a),-(r+6)*cos(a),z
    rows=[[edge(a*tau/56,t/10) for a in range(56)] for t in range(11)]
    grid(rows,lambda i,j:LINER if i in (0,8,9) else FOLD,cap=False)
    for k in (0,10):
        stripe(rows[k],3,TAPE,7,True)
        stripe([(x,y,z+1.5) for x,y,z in rows[k]],1.3,EDGE,6,True)
    for j in (0,1):
        stripe([edge(i*tau/56,.3+j*.26+.13*sin(i*tau/28)) for i in range(56)],2.3,TAPE,6,True)
    section('Smoke folded hood')
    def tail(u,t):
        return 73*u*(1-.18*t),56+38*t-42*u*u+10*sin(t*pi),756-(44+38*(1-abs(u)))*t
    patch([[tail(i/12-1,t/12) for i in range(25)] for t in range(13)],FOLD)
    for t in [0,.9,1]:
        stripe([tail(i/12-1,t) for i in range(25)],2,TAPE)
    stripe([tail(0,t/10) for t in range(11)],2.2,EDGE)


def shell():
    for s,side in SIDES:
        section(side+' smoke oversleeve')
        # A dropped sleeve over the glove. The bellow has a deliberately stiff rim.
        rows=[(557,28,34,s*111,-5),(575,36,39,s*111,-4),(594,29,30,s*111,-2),
              (620,36,40,s*106,0),(665,31,34,s*96,0),(690,33,36,s*85,0),
              (707,29,30,s*78,0),(719,16,19,s*68,0)]
        loft(rows,RAIN,18,6,.06,cap=False)
        for z in [557,578,620]:ring(rows,z,2.4,TAPE,24)
        stripe([ellipse(rows,s*1.6,z,3) for z,*_ in rows],2,EDGE)
        section(side+' smoke yoke')
        def yoke(u,t):
            a=s*(.25+(pi-.25)*u)
            return (54+73*t)*sin(a),-(55+53*t)*cos(a),734-(70+33*abs(sin(a)))*t
        patch([[yoke(j/32,i/10) for j in range(33)] for i in range(11)],LINER)
        stripe([yoke(i/32,1) for i in range(33)],2.6,TAPE)
        section(side+' smoke shell')
        # At elbow height the side slit leads from the front flap to the back panel.
        def panel(u,t):
            low=186+105*(1-abs(2*u-1))+15*sin(pi*u*1.5)+10*u
            z=703-t*(703-low)
            a=s*((.17+.29*t)*(1-u)+pi*u)
            fan=max(0,(556-z)/355)
            rx=96+141*fan+19*abs(sin(4*a))*fan
            ry=90+95*fan+22*abs(sin(4*a))*fan+22*max(0,(z-575)/128)
            return rx*sin(a),-ry*cos(a)+15*t,z
        # The sleeve emerges through a continuous open dart above hip height.
        for start,end in [(0,6),(19,32)]:
            grid([[panel(j/32,i/30) for j in range(start,end+1)] for i in range(31)],
                 lambda i,j:FOLD if j+start in (0,8,16,24,25) else RAIN,closed=False,cap=False,smooth=False)
        patch([[panel(j/32,i/30) for j in range(6,20)] for i in range(25,31)],RAIN)
        for j in [0,6,19,25]:
            stripe([panel(j/32,i/30) for i in range(31)],2.4 if j!=25 else 4,TAPE,6)
        for j in [0,25]:
            stripe([panel(j/32+.014,i/30) for i in range(31)],1.2,EDGE,5)
        for j in range(42):
            stripe([panel(.768,j/42),panel(.795,j/42)],1.25,PATINA,5)
        stripe([panel(j/32,1) for j in range(33)],3,TAPE)
        section(side+' chrome shoulder')
        a=yoke(.41,.996)
        ball(a,(5,10,12),TIN,10,6,(0,s*.45,0))
    section('Storm overlap')
    corners=[(54,-86,731),(-65,-76,674),(-92,-76,448),(-22,-104,570)]
    def flap(t,u):
        p,q,r,w=[form.Vector(c) for c in corners]
        a=p.lerp(q,u).lerp(w.lerp(r,u),t)
        a.y-=23*sin(pi*u)
        return a
    patch([[flap(i/12,j/12) for j in range(13)] for i in range(13)],TAPE)
    for k in [0,1]:
        stripe([flap(i/12,k) for i in range(13)],1.7,EDGE)
    for i,j in [(.09,.18),(.37,.84),(.74,.27)]:
        x,y,z=flap(i,j)
        box((x,y-2,z),(34,9,15),PATINA,2,(0,-.24,0))
        box((x,y-8,z),(9,6,20),IVORY,2)


def build():
    portrait()
    underlayer()
    boots()
    hood()
    shell()
    metres(1.76)
