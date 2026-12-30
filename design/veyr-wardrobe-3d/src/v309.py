"""V309. The Tightrope Walker on the Brewery Roof."""
from elf_men import *

INDIGO='24375d'
PEAT='332222'
TAN='dba771'
DARK='624123'


def topknot():
    section('Pearl crown')
    orb((0,5,852),(47,56,40),'cca783',14,7)
    for s,side in SIDES:
        for i in range(7):
            x=s*(4+i*6)
            pipe([(x,-45+i*2,866),(x,-22,886-i*3),(x,16,892-i*3),
                  (s*27,45,881),(s*20,53,869)],[4,6,6,6,4],LOCKS[2] if i%2 else TAN,6)
    section('Topknot')
    orb((0,50,887),(32,34,32),LOCKS[2],14,8)
    for i in range(7):
        a=tau*i/7
        pipe([((25+6*sin(3*t+a))*sin(t),55+19*cos(a)+6*sin(4*t),887+(25+6*sin(3*t+a))*cos(t))
              for t in [tau*j/18 for j in range(18)]],5,CREAM if i%2 else 'b0805a',6,True)
    section('Red wrap')
    shape([(858,55,65,0,-1),(866,56,68,0,-1),(872,56,68,0,-1),(880,52,66,0,-1)],
          lambda i,j:WINE if i==1 else RED,24,warp=lambda i,a,x,y,z:(x,y,z+.26*x+.06*y))
    section('Head tails')
    for s in (-1,1):
        def edge(t,u):
            return (-17-63*t+9*sin(2*pi*t)+u*18+s*12,56+25*t+11*sin(t*7)+4*sin(7*u),
                    876-t*(146+s*23)+6*u*t)
        sheet(edge,10,5,lambda i,j:RED if j%2 else SCARLET)


def jacket():
    section('Blue jacket')
    def edge(t,u):
        a=.37+(tau-.74)*u
        z=626+111*t+32*max(0,-cos(a))**4*(1-t)-17*cos(a)*(1-t)
        r,d=b.sample(TORSO,z)
        return (r+10)*sin(a),-(d+12)*cos(a),z
    sheet(edge,10,42,lambda i,j:FLAX if not i or j in (0,41) else INDIGO)
    for u in (0,1):cord(lambda t:edge(t,u),10,2.4,GOLD)
    section('Shoulder flowers')
    for s in (-1,1):
        for back in (False,True):
            x=s*(48 if back else 54)
            y=92 if back else -92
            bloom((x,y,692),18,RED,back,8)
            for i in range(5):petal((x,y,643+8*i),s*17*(-1)**i,15,4,GOLD,back)
    press('Shoulder flowers','Blue jacket',2.4)
    section('Back ribbon')
    band([on(TORSO,0,z,4,True) for z in range(557,673,11)],18,4,CREAM,out=(0,1,0))
    for i in range(7):
        p=on(TORSO,0,571+13*i,8,True)
        petal(p,7*(-1)**i,11,3,SCARLET,True)


def cloth():
    section('Waist wrap')
    shape([(536,74,57),(542,73,58),(550,69,55),(560,67,55),(568,70,53),(578,67,54)],
          lambda i,j:TAN if i%2 else CREAM,24,warp=lambda i,a,x,y,z:(x,y,z+6*sin(a+i*.52)))
    orb((-34,-61,551),(21,14,20),TAN,9,5)
    section('Hip fringe')
    def carpet(t,u):
        return (-88+u*75-7*t,-75-19*t-4*sin(4*u),538-142*t+25*u*t)
    sheet(carpet,13,16,lambda i,j:INDIGO if i%4==0 else GOLD if i%4==1 else SCARLET if (i+j)%3 else CREAM)
    for i in range(12):
        p=V(carpet(1,i/11))
        pipe([p,p+V((0,-2,-7)),p+V((-3,-3,-26))],[2,2,4],GOLD,5)
    section('Cream hip cloth')
    def folds(t,u):
        a=-.44+t*.38+u*(tau-1-t*.37)
        drape=abs(sin(a-.37))
        z=545-t*(181-77*drape+7*sin(8*a))
        r=84+24*t+6*sin(6*a+8*t)
        return r*sin(a),-(80+38*t+5*sin(6*a+8*t))*cos(a),z
    sheet(folds,12,48,lambda i,j:TAN if i%4==0 else CREAM)
    cord(lambda u:folds(1,u),48,3,RUST)
    for u in (0,1):cord(lambda t:folds(t,u),12,2.6,RUST)
    section('Apron bouquet')
    bloom((44,-124,472),25,RED,n=8)
    pipe([(32,-138,405),(53,-114,447),(44,-124,472)],2.3,GREEN)
    for s in (-1,1):
        bloom((40+s*19,-130,429+s*7),14,INDIGO,n=6)
        petal((45,-125,442),s*23,14,7,JADE)
    press('Apron bouquet','Cream hip cloth')


def build():
    start(2)
    topknot()
    sleeves(2,INDIGO)
    body(2)
    jacket()
    yoke(PEAT,535)
    cloth()
    rows=[(31,15,18,49),(42,15,19,49),(53,16,20,49),(78,16,21,49),
          (125,22,27,48),(167,26,34,46),(198,24,31,44),(235,20,25,42),
          (251,21,27,41),(270,23,29,41),(289,22,30,40),(315,26,34,39),
          (370,35,46,38),(422,38,53,37),(483,37,48,35),(529,31,43,33)]
    for s,side in SIDES:
        section(side+' leg')
        shape([(z,r,d,x*s) for z,r,d,x in rows],
              lambda i,j:GOLD if j%5==0 else PEAT,40)
        shoes(2,s,side)
        section(side+' shoe flower')
        bloom((s*49,-80,25),11,CREAM,n=7)
        press(side+' shoe flower',side+' shoe')
        section(side+' sleeve embroidery')
        for z,x in ((650,112),(598,115)):
            bloom((x*s,-80,z),16,RED if z>600 else CREAM,n=7)
            for i in (-1,1):petal((x*s,-80,z-27),i*19,15,5,GOLD)
        press(side+' sleeve embroidery',side+' sleeve')
        section(side+' wrist cuff')
        shape([(456,16,20,129*s,-36),(462,17,21,128*s,-34),(477,18,22,126*s,-31)],
              lambda i,j:b.brass if not i else FLAX,14,cap=False)
