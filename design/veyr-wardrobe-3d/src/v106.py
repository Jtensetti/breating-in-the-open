"""The Thermal Camera. Optical axis over the left eye, along the upper bill."""
from bird_women import *

BORE=V((0,-34,-12)).normalized()
LENS=V((35,-57,835))


def build():
    k=0
    body_rows=start(k)
    section('Swept copper crest')
    for s,side in SIDES:
        for i in range(13):
            h=i/12
            for j in range(2):
                start_pos=(s*(4+32*h),-34+38*h+j*15,855-34*h)
                end=(s*(18+66*h),93+38*sin(pi*h)-42*h+j*19,900-117*h+16*sin(24*h+j)+4*j)
                feather(start_pos,end,10+4*j,COAL if i%2 else INK,
                        COPPER if j else SLATE,(s*(1-h),-.4*h,h),(s*12,6,25))
    section('Thermal camera')
    for u,v,r,c in [(-14,-3,15,b.iron),(-6,1,16,b.brass),(1,12,13,COAL),
                     (11,15,14,b.brass),(15,29,11,b.iron),(28,33,12,b.brass),(33,34,10,INK)]:
        pipe([LENS+u*BORE,LENS+v*BORE],r,c,16)
    orb(LENS+BORE*34,(8,2,8),'234155',12,6,(.34,0,0))
    orb(LENS+BORE*36+V((3,0,3)),(2,1,2),CREAM,6,4)
    pipe([(44,-11,821),(43,-35,821),(40,-56,829)],4,b.brass,6)
    box((46,-21,805),(14,26,22),b.iron,3)
    box((46,-35,805),(13,4,16),INK,1)
    orb((46,-38,805),4,'326890',8,5)
    section('Beak rim')
    pipe([(s*18,-48,811+12*cos(pi*s/2)) for s in (-1,-.66,-.32,0,.32,.66,1)],
         [2,3,3,4,3,3,2],b.brass,6)
    section('Plum storm collar')
    for s,side in SIDES:
        def flap(t,q):
            a=s*(pi*q+.14*t*(1-q))
            z=678+34*q+t*(5+76*sin(2.26*q))
            return (38+t*36)*sin(a),-(63-21*q+13*t)*cos(a),z
        sheet(flap,8,15,lambda i,j:('793b55' if i==7 else PLUM) if i else '362133')
        cord(lambda q:flap(1,q),12,2.2,'a76272')
    section('Downy throat')
    shape([(691,7,9,0,-58),(721,20,19,0,-43),(750,26,23,0,-33),
           (775,30,20,0,-26),(796,28,21,0,-18)],IVORY,12)
    for j in range(4):
        for i in range(-4+j,5-j):
            a=i*.26
            feather((32*sin(a),-36*cos(a)-6-6*j,797-23*j),
                    (48*sin(a),-45*cos(a)-8-6*j,750-22*j+7*abs(i)),
                    12,IVORY,CREAM,(cos(a),sin(a),0),(0,-6,0))
    section('Cropped vest')
    def edge(t,u,s):
        a=.064+u*1.72+(1-u)*.74*t**4
        z=591+117*t+9*u+5*(1-t)*sin(pi*u)
        return spot(body_rows,s*a,z,5)
    for s,side in SIDES:
        sheet(lambda t,u:edge(t,u,s),11,9,lambda i,j:('9c6a45' if j==8 or i==0 else
             '51414b' if j<3 else '382d33'))
        for u in (0,.29,.85):cord(lambda t:edge(t,u,s),11,1.3,'93817b')
        cord(lambda t:spot(body_rows,s*(1.9+1.24*t),591+10*t,4),8,2.1,LEATHER)
        section('Hip harness')
        path=[(s*98,-6,466),(s*93,-48,480),(s*59,-58,530),(s*48,-53,547),
              (s*66,-28,548),(s*70,0,546),(s*63,35,546),(s*47,55,549)]
        b.band(path,19,4,LEATHER)
        pipe(path,2.4,b.brass,5)
        for pos in (path[1],path[2],path[6]):
            orb(pos,(7,5,7),b.brass,8,5)
        section('Cropped vest')
        path=[spot(body_rows,s*(pi-.12-.88*j/8),589+14*j,3) for j in range(9)]
        stroke(path,1.9,'937364',(0,1,0))
    for i in range(8):
        x=4
        z=601+i*8
        pipe([on(body_rows,-x,z,6),on(body_rows,x,z,6)],2,b.brass,5)
    sheet(lambda t,u:spot(body_rows,(1.1-.98*t),647+24*t+33*u,8),8,3,
          lambda i,j:'91746c' if j!=1 else '725d58')
    for x,z in [(8,676),(54,688)]:orb(on(body_rows,x,z,10),4,b.brass,6,4)
    section('Hip harness')
    shape([(523,79,67),(535,78,67),(548,73,62),(553,71,60)],
          lambda i,j:LEATHER if i==1 else 'be8556',24,cap=False)
    for s,side in SIDES:
        section(side+' cargo pocket')
        color='866034' if s<0 else '766461'
        box((s*101,-62,350),(64,44,96),color,6,(.05,-s*.27,s*.22))
        box((s*96,-80,377),(66,12,36),'a47743' if s<0 else '8b7871',4,(0,-s*.27,s*.22))
        if s<0:
            b.buckle((-99,-94,365),16,21,2.8)
            box((-98,-83,342),(15,7,49),LEATHER,2,(0,.28,-.2))
            box((-79,-52,427),(49,41,37),LEATHER,5,(.12,.35,-.3))
        else:
            for j in range(3):box((117,-82,329+j*11),(31,3,4),INK,0,(0,-.27,.22))
        section(side+' ankle armour')
        rows=[(65,13,17,s*78,10),(77,18,19,s*78,12),(94,16,19,s*78,11),
              (113,18,24,s*78,7),(151,28,30,s*78,3),(171,29,31,s*78,3),(183,32,34,s*78,3)]
        shape(rows,lambda i,j:b.brass if i in (0,5) else b.iron,12)
        pipe([on(rows,s*78,z,2) for z in (74,98,118,153,176)],[3,4,5,8,7],'544849',5)
        orb((s*96,13,78),(5,11,11),b.brass,9,5)
