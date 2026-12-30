"""V109. The Cable Dancer."""
from elf_men import *

TATTOO='524450'
DUST='976875'
MULBERRY='6b4751'
STEEL='a29489'


def hair():
    section('Red crest')
    orb((0,5,858),(47,53,40),'833123',16,8)
    for j in range(13):
        x=j*6-36
        pipe([(x,-46,867),(x-7+3*sin(j),-50+4*cos(j),891+8*cos(j)),(x+4+4*sin(2*j),-29,909-abs(x)*.25+9*cos(j*2.7)),
              (x+8+3*cos(j),4,914-.55*abs(x)+7*sin(j*2.7)),(x+1,43+5*sin(j),901-.6*abs(x)),
              (x-4,69,869),(x-6,75,846)],
             [7,10,12,11,11,7,.4],RED if j%3 else RUST,7)
    section('Red locks')
    for j in range(9):
        x=j*7-28
        pipe([(x,35,873),(x+4,56,855),(x+6+9*sin(j),63+4*cos(j),825),(x-8*cos(j),65,799+j),
              (x-7*sin(2*j),69+5*cos(2*j),750+abs(x)*1.3),(x,75,739+abs(x)*1.5)],
             [10,12,13,11,7,.6],RUST if j%2 else RED,6)


def body_art():
    section('Reed tattoos')
    for s,side in SIDES:
        for i in range(5):
            z=531+33*i
            for j in (0,1):
                def frond(t,u):
                    a=t*(51+5*j)+3
                    r=(.15+sin(t*pi))*4*(2*u-1)
                    x=s*(a+5*sin(2*t*pi)+11*j)
                    return (x,68,z+23*t+17*sin(t*3)+8*j+r)
                sheet(frond,8,1,TATTOO)
        for i in range(3):
            def whirl(t,u):
                x=29+30*t
                return (s*x,-79,552+i*48+13*sin(6*t)+19*t+5*u)
            sheet(whirl,10,1,TATTOO)
        section(side+' sleeve tattoo')
        for i in range(7):
            h=485+28*i
            x=143-(h-450)*.19
            for q in (-1,1):
                def flash(t,u):
                    return (s*(x-13+25*t),q*62,h+27*t+4*sin(8*t)+6*u)
                sheet(flash,8,1,TATTOO)
        press(side+' sleeve tattoo',side+' sleeve',1.25)
        section('Reed tattoos')
    sheet(lambda t,u:((u-.5)*5,64,521+193*t),20,1,TATTOO)
    press('Reed tattoos','Jacket body',1.1)


def harness():
    section('Harness')
    for q in (-1,1):
        for j in (0,1):
            def strap(t,u):
                x=-56+120*t
                z=559+153*t+(u-.5)*33
                if j==1:z=598-31*t+26*u
                return (x,q*90,z)
            sheet(strap,15,3,lambda i,k:WALNUT if k else INK)
        buckle((22,q*72,651),21,24,3,pi if q==1 else 0,b.iron)
    press('Harness','Jacket body',6)
    # Close both leather passes across the ribs. The front and rear
    # panels share these returned ends while the whole harness slips.
    for s in (-1,1):
        for j in (0,1):
            if s==1 and j==0:continue
            z=(559 if j==0 else 598) if s<0 else 567
            def return_edge(t,u):
                h=z+25*u
                w,d=b.sample(TORSO,h)
                a=asin(min(1,(51 if s<0 else 54)/w))
                a+=t*(pi-2*a)
                return s*(w+6)*sin(a),-(d+6)*cos(a),h
            sheet(return_edge,9,3,lambda i,k:WALNUT if k else INK)
    section('Riser')
    band([(62,-40,682),(63,-35,710),(62,-12,727),(61,19,729),(60,42,704),(56,48,680)],
         24,8,WALNUT)
    section('Shoulder shell')
    shell=form.mat('Nickel cap',STEEL,.73,.32)
    def plate(t,u):
        a=(u-.5)*pi*1.54
        d=1.42*t+.11
        return (84+48*sin(d)*cos(a)+17*t,50*sin(d)*sin(a),692+43*cos(d)-9*t)
    sheet(plate,7,18,shell)
    cord(lambda u:plate(1,u),18,4,b.iron)
    for j in (1,5,9,13,17):orb(plate(.9,j/18),4,b.brass,6,3)
    section('Neck band')
    shape([(734,33,38),(752,35,37)],WALNUT,20,cap=False)
    buckle((0,-40,742),19,15,2,dye=b.iron)


def build():
    start(0)
    hair()
    sleeves(0,SKIN[0])
    body(0)
    body_art()
    harness()
    yoke(DUST,519)
    section('Waistband')
    shape([(496,71,56),(507,71,55),(522,69,54)],lambda i,j:DUST if i else MULBERRY,22)
    buckle((0,-58,509),18,14,2,dye=b.iron)
    for s,side in SIDES:
        x=67*s
        section(side+' leg')
        rows=[(50,14,18,67),(74,15,19,67),(100,18,20,67),(144,22,27,67),
              (166,28,29,67),(178,34,41,67),(191,43,51,67),(217,53,61,67),(235,49,56,65),
              (249,50,59,64),(268,51,60,63),(285,50,59,61),(304,50,61,60),
              (338,50,63,56),(383,51,66,54),(432,50,63,48),(473,43,59,44),(505,35,47,38)]
        def fold(i,a,x,y,z):
            r=4*cos(8*a+.61*i) if 5<=i<=12 else 0
            return (x+r*sin(a),y-r*cos(a),z+r)
        shape([(z,r,d,c*s) for z,r,d,c in rows],
              lambda i,j:SKIN[0] if i<4 else MULBERRY if i==4 or j==5 else DUST,24,warp=fold)
        section('Gather ties')
        pipe([(x+s*29,-9,174),(x+s*34,-15,156),(x+s*40,-18,129),
              (x+s*34,-18,123),(x+s*28,-11,138),(x+s*29,-9,174)],2.3,WALNUT,6)
        shoes(0,s,side)
        section(side+' ankle bands')
        shape([(42,24,29,x,-5),(55,23,26,x,-4),(61,20,25,x,-1)],WALNUT,14,cap=False)
        section(side+' claws')
        for j in (-2,-1,0,1,2):
            xx=x+j*10
            pipe([(xx,-82,22),(xx,-93,25),(xx,-104,24),(xx,-111,20),
                  (xx,-115,13),(xx,-117,4)],[4,4.5,4.3,4,3.5,.9],b.iron,8)
    section('Thigh straps')
    for h in (383,427):
        shape([(h,59,72,-51),(h+16,59,72,-51)],WALNUT,20,cap=False,
              warp=lambda i,a,x,y,z:(x,y,z+(x+53)*.37))
        buckle((-61,-73,h+7),21,14,2,dye=b.iron)
    section('Cargo case')
    shape([(285,31,10,68,-57),(344,34,13,68,-59),(359,36,14,68,-59)],DUST,12,.54)
    band([(41,-73,341),(69,-78,346),(99,-73,355)],14,5,MULBERRY)
    for x in (45,93):orb((x,-76,345),4,b.iron,6,3)
