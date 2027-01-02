"""V210. The Herd's Bellman, Stormkin in Tavara."""
from knyt_men import *

BELLS=[(-1,-18,148),(-1,15,125),(1,-18,149),(1,15,122),(0,-44,108)]


def fur_cap():
    section('Russet cap')
    def pile(i,a,x,y,z):
        f=1+.037*sin(13*a+i*.47)+.023*sin(5*a-i*.4)
        return x*f,y*f,z+max(0,cos(a))*max(806-z,0)*.95+5*cos(a*7+i)
    cap=[(698,104,97,0,15),(732,141,136,0,17),(794,163,158,0,10),
         (833,159,153,0,10),(873,145,137,0,5),(904,107,105,0,4),
         (925,67,61,0,4),(931,26,24,0,4)]
    shape(cap,lambda i,j:['8e3219','ac421a','a93d19','8c2f19'][(i+j*3)%4],36,warp=pile)
    for i in range(30):
        a=tau*i/30
        p=[pile(j,a,w*sin(a),y-d*cos(a),z) for j,(z,w,d,x,y) in enumerate(cap)]
        pipe([p[5],p[4],p[3],p[2],p[1]],[3,12,16,15,.3],'a43813' if i%4==0 else '8e2c13',5)
    section('Cap studs')
    for i in range(-2,3):
        orb((21*i,3,934-i*i*3),10 if i else 13,b.brass,8,4)
    for s,side in SIDES:
        section(side+' earflap')
        shape([(569,9,13,s*176,-75),(585,37,35,s*162,-68),(617,47,45,s*152,-63),
               (680,41,46,s*137,-54),(742,35,43,s*121,-44),(788,29,37,s*115,-47)],
              '9e3819',16,warp=wave)
        stem=[(s*x,y,z) for x,y,z in [(174,-103,592),(146,-113,629),(156,-102,670),(125,-107,703),(122,-97,748)]]
        pipe(stem,3.8,FLAX,5)
        for i,p in enumerate(stem[1:4]):
            petal(p,s*(-1 if i%2 else 1)*26,27,9,'8c994e')
            petal(p,s*(1 if i%2 else -1)*20,22,6,BONE)
        section(side+' hat tassel')
        pipe([(s*176,-75,579),(s*185,-89,562),(s*188,-99,539)],[9,7,9],BRICK,7)
        orb((s*188,-99,538),13,b.brass,8,4)
        for j in range(9):
            a=tau*j/9
            pipe([(s*188,-99,537),(s*193+11*sin(a),-100-12*cos(a),515),
                  (s*196+24*sin(a),-103-22*cos(a),483+4*cos(2*a))],[5,7,6],
                 [TOBACCO,BRICK,PALE][j%3],5)


def wrap():
    jacket([(336,137,123,0,0),(370,122,110,0,0),(419,98,97,0,-1),
            (467,98,89,0,-5),(518,102,84,0,-3),(569,105,81,0,0),
            (610,96,79,0,3),(627,74,69,0,0)],TOBACCO,FLAX,81,39)
    section('Waist belt')
    shape([(399,105,103),(403,107,105),(426,105,102),(432,102,100)],
          lambda i,j:'613322' if i==1 else FLAX,24)
    b.buckle((18,-107,414),36,23,3)
    section('Fleece wrap')
    # A crossing shearling layer with its own floating lower edge.
    def layer(t,u):
        a=t*tau
        lo=446+23*sin(a)-22*cos(a)
        return (109*sin(a),-5-101*cos(a),(1-u)*lo+u*(608+21*cos(a)))
    skin([[layer(i/28,u) for i in range(28)] for u in [0,.17,.46,.74,.94,1]],
         lambda i,j:'874222' if i else '763618',cap=False)
    pipe([layer(i/28,0) for i in range(28)],3,FLAX,5,True)
    diagonal=[(-90,-67,451),(-66,-88,484),(-29,-106,512),(10,-108,541),
              (54,-94,580),(81,-72,613),(91,-42,631),(88,14,633),
              (72,70,611),(34,95,570),(-13,99,538),(-61,86,504),(-93,57,466)]
    pipe(diagonal,11,PALE,8)
    for p,q in zip(diagonal,diagonal[1:]):
        for j in (0,.5):
            orb(V(p).lerp(V(q),j),12,BONE,6,4)
    for s,side in SIDES:
        pipe([(0,-108,567),(s*38,-103,586),(s*66,-90,613),(s*82,-62,634)],
             8,BONE,6)
    b.buckle((-46,-107,564),29,19,3.2,-.33)
    sprig((26,-108,489),20,'9ba35e')
    sprig((0,100,494),21,PALE,True)
    for s,side in SIDES:
        petal((s*18,98,466),s*35,18,8,'8f953f',True)
        section(side+' sleeve')
        shape([(352,23,23,s*155,-12),(368,24,26,s*154,-8),(390,22,23,s*151,-5),
               (398,41,41,s*150,-2),(421,54,51,s*146,0),(448,47,47,s*142,3),
               (474,41,44,s*136,4),(531,36,39,s*121,0),(573,36,40,s*106,0),
               (597,29,34,s*97,0),(607,15,19,s*87,0)],
              lambda i,j:TOBACCO if i<2 else BONE if j%5 else 'ecd09e',16,warp=wave)
        section(side+' cuff')
        for z in (354,386):
            pipe([(s*155+24*sin(a),-8-27*cos(a),z) for a in [tau*i/14 for i in range(14)]],
                 3,PALE,5,True)
        bloom((s*155,-36,370),13,BONE,n=5)
        hand(s,side,156,-12,353)


def build():
    start()
    head(2)
    fur_cap()
    wrap()
    breeches(2)
    tail(2)
    for s,side in SIDES:
        section(side+' boot shaft')
        shape([(48,30,34,68*s),(58,34,37,68*s),(68,31,34,68*s),
               (75,26,32,68*s),(128,34,39,68*s),(174,42,45,68*s),(183,43,46,68*s)],
              lambda i,j:TOBACCO if i not in (1,5) else DARK,16)
        sprig((s*68,-46,151),14,'a7a95e')
        for j,(k,y,z) in enumerate(BELLS):
            section(side+' bell '+str(j+1))
            x=68*s+s*k*44
            pipe([(68*s+s*k*30,y*.91,z+31),(x,y,z+22),(x,y,z+7)],2.8,b.brass,5)
            shape([(h+z,w,w,x,y) for h,w in [(-9,6),(-4,11),(-1,12),(1,12),(8,9),(12,4)]],
                  lambda i,j:DARK if i==2 else b.brass,8)
            orb((x,y,z-9),4,b.brass,6,3)
