"""V310. The Button Caster on His Day Off, Hearthbound in Kharoven."""
from knyt_men import *

MOSS_WOOL='4c5520'
PIPING='cc7461'
PETALS='d8886c'
ROWS=[(339,155,140,0,-13),(380,155,143,0,-18),(424,149,147,0,-19),
      (468,133,141,0,-19),(515,126,126,0,-11),(555,128,112,0,-7),
      (605,132,100,0,0),(634,103,84,0,0),(643,80,74,0,0)]
BUTTONS=[370,413,456,499,542,585]


def samples():
    # Moulds are cast with relief. Each disc has a distinct motif.
    for j,z in enumerate(BUTTONS):
        section('Sample '+str(j+1))
        x,y,z=on(ROWS,0,z,9)
        p=V((x,y,z))
        orb(p,(21,12,20),b.brass,14,6)
        orb((0,y-6,z),(19,9,18),BONE,14,5)
        pipe([(-13,y+1,z),(-25,y+3,z),(-33,y+10,z)],4,PIPING,6)
        c=['714632','47607a','ae583f','395342','c36250','4f5180'][j]
        if j==0:
            for i in (-1,1):
                for h in (-1,1):
                    orb((5*i,y-15,z+5*h),3,c,7,3)
        elif j==1:
            for i in range(6):
                a=tau*i/6
                orb((10*sin(a),y-14,z+10*cos(a)),3.7,c,7,3)
            orb((0,y-15,z),4,b.brass,7,3)
        elif j==2:
            pipe([(u,y-15,z+v) for u,v in [(0,13),(-10,0),(0,-13),(10,0)]],2.5,c,5,True)
            orb((0,y-15,z),4,c,7,4)
        elif j==3:
            bloom((0,y-14,z),14,c,n=8)
        elif j==4:
            petal((0,y-15,z-8),-10,15,4,c)
            petal((0,y-15,z-8),10,15,4,c)
            orb((0,y-15,z-7),3,c,6,3)
        else:
            bloom((0,y-15,z),14,c,n=5)


def pinny():
    section('Bird apron')
    def edge(t,u):
        x=(u-.5)*(173+14*t)
        return x,-155-10*t+21*(1-t)**3*(x/86)**2+3*cos(t*4+u*5*pi),353-(182-58*abs(2*u-1))*t
    sheet(edge,8,12,lambda i,j:PALE if j in (0,11) else BONE)
    cord(lambda u:edge(.89,u),14,2.2,ROSE)
    for i in range(19):
        x,y,z=edge(1,i/18)
        pipe([(x,y,z+1),(x,y-3,z-18+3*sin(i))],[4,2],PALE,5)
    section('Apron embroidery')
    for s,side in SIDES:
        # Two blue birds face the central tulip.
        blue='586379'
        orb((s*46,-168,262),(20,6,10),blue,9,4)
        orb((s*31,-169,272),9,blue,7,4)
        orb((s*28,-177,274),2,DARK,5,3)
        petal((s*26,-174,271),-11*s,-2,3,FLAX)
        petal((s*51,-172,263),s*24,9,6,'464157')
        petal((s*37,-174,261),s*19,6,5,'99a8af')
        sprig((s*53,-164,317),16,ROSE)
    sprig((0,-169,238),17,ROSE)


def build():
    start()
    head(3)
    tail(3)
    breeches(3)
    jacket(ROWS,MOSS_WOOL,PIPING,101,side=42)
    samples()
    pinny()
    section('Standing collar')
    shape([(597,99,94,0,-7),(610,111,102,0,-5),(649,106,98),
           (662,112,101),(669,111,100)],lambda i,j:MOSS_WOOL if i<2 else PIPING if i==2 else BONE,26,
          warp=lambda i,a,x,y,z:(x,y,z-55*max(0,cos(a))**4))
    section('Button loops')
    cord(lambda t:on(ROWS,-21,355+t*244,3),18,2.8,PIPING)
    for x,z in [(0,584),(-24,536),(24,536)]:
        sprig(on(ROWS,x,z,2,True),29,PETALS,True)
    for s,side in SIDES:
        section(side+' piping')
        for back in (False,True):
            def seam(t):
                return on(ROWS,s*(58+51*abs(2*t-1)),384+219*t,1,back)
            cord(seam,15,3.8,PIPING)
            for x,z,r in [(71,572,20),(91,454,24)]:
                sprig(on(ROWS,s*x,z,4,back),r,PETALS,back)
        section(side+' sleeve')
        shape([(464,41,46,s*174,1),(476,45,46,s*172,1),(505,28,32,s*168,1),
               (513,51,55,s*162,2),(536,60,65,s*157,2),(571,58,57,s*146,0),
               (604,45,46,s*132,0),(626,28,32,s*116,1),(633,19,24,s*103,1)],
              lambda i,j:BONE if j%4 else 'edc999',20,warp=wave)
        section(side+' sleeve tulips')
        for x,y,z,r in [(159,-62,568,24),(185,-53,547,15),(145,58,565,24)]:
            sprig((s*x,y,z),r,ROSE,y>0)
        section(side+' forearm')
        shape([(363,17,20,s*189,-17),(381,22,23,s*189,-14),(413,26,28,s*187,-8),
               (448,29,30,s*182,-2),(474,28,31,s*176,1),(506,26,29,s*169,1)],
              lambda i,j:LEAF if (i+j)%3 else '9b9d35',14)
        hand(s,side,189,-17,364)
        section(side+' gaiter')
        shape([(52,48,53,s*68,-6),(58,48,49,s*68,-5),(75,40,43,s*68),
               (117,39,42,s*68),(130,42,45,s*68),(136,43,46,s*68)],
              lambda i,j:PALE if i in (0,4) else BONE,14)
        for z in (73,96,118):
            orb((s*101,-25,z),7,b.brass,7,4)
        press(side+' sleeve tulips',side+' sleeve')
        press(side+' piping','Jacket body')
    press('Button loops','Jacket body')
    press('Apron embroidery','Bird apron')
