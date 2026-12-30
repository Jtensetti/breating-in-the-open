"""The first three adult Knytling silhouettes. X points to the wearer's left."""
from knyt_women import *
import knyt_women as w

SCARLET='c63728'
OXBLOOD='741e22'
WINE='521826'
SATIN='eeaf53'
PEACH='ffdaa2'
LEATHER='543424'
CLOUD='fff0cf'
TEAL='2c6978'
DYED='344575'
JET='261b1a'
TAIL_SHAPE={1:(379,236,362,49,-18),2:(372,232,306,54,10),4:(239,279,220,53,42)}


def stage(k):
    start(k)
    prior=w.TAIL[k]
    try:
        w.TAIL[k]=TAIL_SHAPE[k]
        tail(k)
    finally:
        w.TAIL[k]=prior
    for s,side in SIDES:
        if k==4:m.hand(s,side,210,-28,505)
        else:hands(k,s,side)
        section(side+' leg')
        x=s*{1:70,2:58,4:55}[k]
        if k==4:
            shape([(48,30,31,x),(102,35,37,x),(229,32,32,x),
                   (289,36,37,x),(337,39,41,x),(476,46,43,x)],WINE,12)
        else:
            c=DYED if k==1 else OXBLOOD
            def dye(i,j):
                if i<2:return '8f9c45' if k==1 else LEATHER
                if i in (2,3):return '1c2746' if k==1 else WINE
                return c if j%4 else ('273052' if k==1 else '8d2a29')
            y=34 if k==1 else 0
            shape([(45,24,28,x),(115+y,23,26,x),(145+y,23,28,x),
                   (148+y,37,44,x),(164+y,39,46,x),(185+y,52,55,x),
                   (214+y,55,64,x),(247+y,55,65,x),(301,54,64,x),
                   (350,56,66,x),(424,50,59,x*.81),(448,41,46,x*.76)],
                  dye,16,warp=m.wave)
            if k==2:
                section(side+' boot shaft')
                shape([(39,33,40,x),(58,29,39,x),(100,31,34,x),(137,35,37,x),
                       (149,36,39,x),(158,39,41,x)],lambda i,j:LEATHER if i<4 else b.brass,14)
            if k==1:
                section(side+' trouser inset')
                for i,c in enumerate(('ef9741','9bdce3','c7a6cb')):
                    band([(x+s*(32+5*i),-39,364),(x+s*(25+5*i),-56,315),
                          (x+s*(20+5*i),-60,272)],6,4,c)
        if k!=4:shoes(k,s,side)
        else:
            section(side+' shoe')
            shape([(0,33,69,x,-29),(7,37,73,x,-28),(26,35,71,x,-28),
                   (42,31,55,x,-15),(67,32,37,x,1)],
                  lambda i,j:BRONZE if i==0 else b.brass,14,.86)
    section('Seat')
    shape([(351 if k!=4 else 393,63,49),(398,90,72),(453,83,70),(489,65,58)],
          {1:DYED,2:OXBLOOD,4:WINE}[k],16)


def sprout(origin,scale,sign=1,back=False):
    x,y,z=origin
    f=sign*scale
    pipe([(x,y,z),(x+10*f,y,z+22*scale),(x+6*f,y,z+52*scale)],
         [2.4*scale,2.1*scale,.9*scale],SATIN,4)
    for j in range(4):
        petal((x+7*f,y,z+10*j*scale),f*(14 if j%2 else -18),14*scale,4.7*scale,
              PEACH if j==3 else SATIN,back)
    petal((x+6*f,y,z+40*scale),3*f,23*scale,5*scale,SATIN,back)
