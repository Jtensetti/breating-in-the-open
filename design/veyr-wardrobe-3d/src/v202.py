"""V202. The Wedding on the Plain, Stormkin."""
from knyt_women import *

BLUE='132c55'
VELVET='273d62'
SILK='d69234'
SPARK='ffd989'
PANEL='355374'
ROWS=[(438,91,78),(473,85,75),(505,85,77),(542,95,89,0,-6),
      (578,105,98,0,-8),(608,103,87,0,-5),(627,84,78),(637,61,64)]


def crown():
    section('Bridal cap')
    def high(i,a,x,y,z):
        return x,y,z+max(0,cos(a))*max(812-z,0)*.91
    shape([(701,89,82),(734,111,113),(777,112,112),(814,108,109),(856,92,92),
           (888,67,61),(902,26,28)],lambda i,j:SILK if i else HONEY,24,warp=high)
    pipe([high(0,a,109*sin(a),-109*cos(a),722) for a in [tau*i/30 for i in range(30)]],
         7,HONEY,6,True)
    for s,side in SIDES:
        section(side+' cap spiral')
        coil=[]
        for i in range(29):
            a=2.91-i*.29
            r=72*exp(-i*.066)
            coil.append(V((s*(93+r*cos(a)),6+28*cos(a),883+r*sin(a))))
        pipe([(s*24,9,823),(s*26,7,865)]+coil,
             [37,31]+[26*exp(-i*.054)+2 for i in range(29)],SILK,11)
        pipe([p+V((0,-29*exp(-i*.054),0)) for i,p in enumerate(coil)],2.6,HONEY,5)
        section(side+' pearls')
        for d in (-1,1):
            def hang(i):
                return V((s*(99+9*d+.63*i),-74+19*d-3*i,770-15*i))
            pipe([hang(i) for i in range(10)],2,BRONZE,4)
            for i in range(10):
                orb(hang(i),6 if i<9 else 8,WHITE,6,3)
    section('Cap embroidery')
    for back in (False,True):
        sign=1 if back else -1
        z=790 if back else 847
        p=(0,109*sign,z)
        for s in (-1,1):
            for i in range(3):
                petal((0,109*sign,z-32+16*i),s*(51-7*i),24,9,BLUE if i==0 else SPARK,back)
    m.press('Cap embroidery','Bridal cap')


def skirt():
    section('Wedding skirts')
    def curve(t,a):
        gap=abs(cos(a))**11
        scallop=(.5+.5*cos(a*14))*max(-cos(a),0)
        lower=268+167*gap-12*scallop
        u=1-t
        width=87+84*(u**.8)
        depth=79+62*(u**.8)
        return (width*sin(a),-depth*cos(a)*(1-.18*gap),lower+(461-lower)*t)
    skin([[curve(i/8,j*tau/56) for j in range(56)] for i in range(9)],
         lambda i,j:BLUE if i else VELVET,cap=False)
    section('Scalloped edge')
    pipe([curve(0,j*tau/56) for j in range(56)],4,HONEY,5,True)
    section('Side medallions')
    for s,side in SIDES:
        def panel_point(i,u):
            a=.57+.32*sin(u)
            return curve(.48+.4*cos(u),s*a)
        pipe([panel_point(i,tau*i/22) for i in range(22)],4.2,HONEY,5,True)
        reed((s*80,-124,402),27,CREAM)
        for i in range(3):
            petal((s*85,-119,318+i*15),s*29,28,8,PEARL)
        reed((s*88,125,381),26,HONEY,True)
    m.press('Side medallions','Wedding skirts')


def build():
    start(2)
    crown()
    tail(2)
    section('Jacket body')
    shape(ROWS,BLUE,24)
    section('Standing collar')
    shape([(570,64,63),(614,60,55),(641,57,51),(652,53,49)],CREAM,18)
    shape([(578,66,73),(614,67,70),(651,74,75),(669,81,78),(675,81,79)],
          lambda i,j:HONEY if i==3 else BLUE,22,
          warp=lambda i,a,x,y,z:(x,y,z-81*max(0,cos(a))**7))
    section('Embroidered bodice')
    for back in (False,True):
        for s,side in SIDES:
            reed(on(ROWS,s*58,592,3,back),24,PEARL,back)
            for i in range(3):
                petal(on(ROWS,s*(14+5*i),513+i*17,2,back),s*28,22,6,HONEY,back)
    m.press('Embroidered bodice','Jacket body')
    section('Gold clasps')
    for z in (413,541,593):
        x,y,z=on(ROWS,0,z,9)
        if z<440:y=-130
        pipe([(-36,y+7,z),(0,y,z),(36,y+7,z)],5,b.brass,6)
        for s in (-1,1):
            orb((s*28,y+3,z),9,b.brass,7,4)
    shape([(468,93,85),(473,94,86),(493,91,83),(498,91,83)],
          lambda i,j:b.brass if i!=1 else BLUE,22)
    orb((0,-84,483),(25,12,25),b.brass,11,6)
    bloom((0,-96,483),18,SPARK,n=7)
    skirt()
    section('Seat')
    shape([(324,10,7,0,-94),(358,28,12,0,-93),(408,29,14,0,-89),(440,17,13,0,-84)],CREAM,12)
    shape([(322,27,42),(357,79,80),(393,94,86),(427,87,78),(460,76,71)],CREAM,18)
    for s,side in SIDES:
        x=58*s
        section(side+' leg')
        shape([(87,28,37,x),(124,36,39,x),(149,42,45,x),(181,41,46,x),
               (201,36,40,x),(221,39,43,x),(250,45,56,x),(319,56,71,x),
               (367,57,72,x),(411,47,63,x*.9),(446,37,48,x*.82)],
              lambda i,j:CREAM if j%4 else 'efca8c',18,warp=m.wave)
        shoes(2,s,side)
        section(side+' boot shaft')
        shape([(47,31,37,x),(59,34,41,x),(69,29,36,x),(132,43,47,x),(143,46,49,x)],
              lambda i,j:BROWN if i in (0,2) else HONEY,16)
        section(side+' boot inlay')
        reed((x,-49,119),16,PEARL)
        m.press(side+' boot inlay',side+' boot shaft')
        section(side+' sleeve')
        shape([(414,25,25,s*193,-13),(426,26,27,s*188,-11),(460,31,34,s*169,-4),
               (491,34,36,s*154,1),(504,30,31,s*147,2),(518,34,35,s*141,2),
               (546,35,39,s*129,2),(582,37,41,s*117),(611,31,36,s*106),(627,22,24,s*94)],
              lambda i,j:HONEY if i in (0,3) else BLUE,16)
        section(side+' sleeve lily')
        reed((s*126,-44,579),24,PEARL)
        reed((s*166,-41,467),15,HONEY)
        m.press(side+' sleeve lily',side+' sleeve')
        hands(2,s,side)
