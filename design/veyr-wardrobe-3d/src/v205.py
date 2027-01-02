"""The Lasso Thrower. Striped feathers stay behind her left horn."""
from horn_shift import *


GRIP=(-164,-34,418)


def plume():
    section('Left feather fan')
    for j in range(5):
        def at(t,u):
            w=(u-.5)*18*(.06+sin(pi*t)**.7)
            x=62+t*(59+4*j)+w
            y=34+t*(121-9*j)-w
            z=833+92*t-62*j*t/4-(41+87*j/4)*t*t+.6*w
            return x,y,z
        sheet(at,14,2,lambda i,k:COAL if i%3==1 else STRAW if j%2 else 'b56935')
        cord(lambda t:at(t,.5),8,1.1,OCHRE)
    section('Left feather ferrule')
    band([(62,17,834),(62,36,835),(73,54,845)],15,8,LINEN)
    orb((72,43,842),7,b.brass,6,4)


def boot(s,side):
    section(side+' shoe')
    sole=[(0,30,47,65,-47),(8,31,52,65,-44),(18,30,70,65,-24),
          (23,29,69,65,-24),(36,28,57,65,-15),(48,25,42,65,-5),
          (64,24,30,65,0),(88,24,29,65,2),(126,31,39,64,5),
          (168,38,43,62,6),(189,40,47,62,6),(214,41,48,61,5),
          (220,41,48,61,5)]
    rows=[(z,w,d,s*x,y) for z,w,d,x,y in sole]
    def cut(i,a,x,y,z):
        if i>=11:z+=24*abs(sin(a))
        return x,y,z
    shape(rows,lambda i,j:COAL if i==0 else OCHRE if i in (1,11) else RUST,
          16,.88,cut)
    section(side+' heel')
    shape([(0,23,19,s*65,18),(10,22,19,s*65,18),(20,21,19,s*65,16)],BARK,9,.69)
    section(side+' boot wheat')
    vine(lambda x,z:on(rows,s*(64+x),96+z,2),19,91,'af7539',STRAW)


def rodeo():
    section('Lariat')
    pipe([GRIP,(-174,-72,410),(-186,-113,418)],3.3,STRAW,6)
    pipe([(-186-11*sin(a),-194+81*cos(a),418+81*sin(a)) for a in
          [tau*j/36 for j in range(36)]],3.2,STRAW,6,True)
    orb((-186,-113,418),6,BARK,7,4)


def build():
    k=1
    portrait(k)
    plume()
    rows=body(k,lambda i,j:COAL if i<5 else CREAM)
    section('High collar')
    shape([(705,43,41),(721,42,39),(749,40,37),(752,40,37)],
          lambda i,j:OCHRE if i==2 else CREAM,18,warp=lambda i,a,x,y,z:
          (x,y,z-15*max(0,cos(a))**4))
    section('Button stand')
    for z in range(568,724,24):
        orb(on(rows,0,z,2),5,b.brass,7,4)
    for s,side in SIDES:
        section('Button stand')
        pipe([on(rows,s*10,z,2) for z in range(563,732,12)],1.3,STRAW,4)
        section('Shoulder roses')
        for back in (False,True):
            def get(x,z):
                return on(rows,s*x,z,3,back)
            pipe([get(x,(617 if back else 654)+34*sin(x/48)) for x in range(5,73,9)],2,RUST,4)
            bloom(get(36,682),15,RUST,back)
            bloom(get(56,701),11,RED,back)
            leaf(get(19,692),get(29,711),5,PINE,(0,1 if back else -1,0))
        forearm=arms(k,s,side,lambda i,j:LINEN if i in (0,2) else CREAM,
              [1.32,1.29,1.45,2,1.75,1.42,1.25,1.22,1.29,1.22,1.21,1.2,1.18,1.17,1.14,1])
        section(side+' sleeve roses')
        def pt(x,z):
            w,d,c,_=b.sample(forearm,z)
            return on(forearm,c+s*(w*.35+x),z,2)
        bloom(pt(0,671),17,RUST,n=7)
        bloom(pt(0,521),12,RUST,n=6)
        vine(lambda x,z:pt(x,531+z),16,112,PINE,RED)
        leg=legs(k,s,side)
        boot(s,side)
        section(side+' seat seams')
        def seam(z,t):
            w,d,c,y=b.sample(leg,z)
            return c+s*(w+1)*sin(t),y+(d+1)*cos(t),z
        pipe([seam(z,a) for z,a in [(440,.08),(425,.46),(413,.81),
              (388,1.12),(372,1.36),(350,1.57),(327,1.74),(301,1.92),
              (272,1.91),(241,1.87)]],1.6,OCHRE,4)
        section('Seat yoke')
        pipe([on(rows,s*x,z,2,True) for x,z in [(0,482),(21,496),(42,498),(67,490)]],
             1.8,OCHRE,4)
    section('Riding belt')
    shape([(524,89,66),(536,85,64),(550,81,60),(555,78,59)],BARK,24)
    orb((0,-66,541),(20,6,14),b.brass,12,6)
    rodeo()
