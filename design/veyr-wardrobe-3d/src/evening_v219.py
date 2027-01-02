"""The Noonday Ride. Fan on the wearer's left, gold clasps below both armholes."""
from wing_evening import *


def build():
    code='V219'
    skin='b8754e'
    saddle='70412c'
    rows=halter(code,skin,'381f1d',TEAL,558,saddle,'952e23',brass())
    fasteners(rows,3,BARK,569,24)
    section('Brim')
    loft([(870,62,64,0,9),(885,62,61,0,9),(908,48,53,0,8),
          (915,34,32,0,8)],AWNING,21)
    ring_at(0,8,887,62,62,6,TEAL)
    def brim(a,t):
        x=(59+88*t)*sin(a)
        y=7-(60+70*t)*cos(a)
        return x,y,876-25*t**1.6+.18*x-.16*y+4*sin(5*a)*t
    for v in (.12,.81,.97):stripe([brim(j*tau/44,v) for j in range(44)],1.9,'82542b',4,True)
    grid([[brim(j*tau/44,t) for j in range(44)] for t in (0,.12,.19,.53,.78,.85,.98,1)],
         lambda i,j:'875633' if i in (0,6) else 'b67938' if i==4 else STRAW,cap=False)
    for j in range(16):
        a=tau*j/16
        seq=[]
        for i in range(5):
            x,y,z=brim(a+.22*i/4,.34+i*.113)
            seq.append((x,y,z+1))
        foil(seq,[.9,3.8,5,3.8,.7],TEAL)
    section('Sun fan')
    def fan(j,t):
        a=-1.24+4.07*j/32
        r=(89+3*cos(j*pi))*t+7
        return (72+r*cos(a),38+t*(41+18*cos(j*pi)-21*cos(a)),875+1.08*r*sin(a))
    patch([[fan(j,t) for j in range(33)] for t in (0,.26,.81,.89,.98,1)],
          lambda i,j:'bc7636' if i in (0,3) or j%4==0 else AWNING)
    for j in range(0,33,4):
        foil([fan(j,t) for t in (0,.35,.77,1)],1.6,STRAW)
    ball((72,38,877),12,brass(),7,4)
    for s,side in SIDES:
        pts=form._parts[side+' feelers'][0]
        pts[:]=[(x*.73,y-5,z+99*ease((abs(x)-32)/43)) for x,y,z in pts]
    section('Teal knot')
    ball((0,-58,557),(13,12,16),TEAL,8,5)
    for s,side in SIDES:
        section('Teal knot')
        stripe([(0,-58,559),(s*20,-63,568),(s*27,-66,556),(s*18,-69,546),
                (s*5,-69,553)],6,TEAL,6)
        patch([[(s*x+v*w,y-3*cos(v*pi),z+6*v) for v in (-1,-.5,0,.5,1)]
               for x,y,z,w in ((6,-64,553,5),(11,-76,535,13),(9,-82,498,12),
                                 (15,-85,481,14),(12,-85,450+9*s,3))],
              lambda i,j:GOLD if j==3 else TEAL)
        section('Gilt sprig')
        for z in (631,664,692):
            at=V(ellipse(rows,s*.77,z,8))
            leaf(at,(s*10,8,16),GOLD)
            leaf(at,(-s*8,-3,13),GOLD)
        section('Hip seam')
        pocket=[(s*x,y,z) for x,y,z in [(24,-65,515),(39,-63,494),(63,-60,485),(89,-31,477)]]
        foil(pocket,3,TEAL)
        section(side+' riding boot')
        x=s*49
        def row(z,w,d,yo,rise):
            return [(x+w*sin(a),yo-d*cos(a),z+rise*abs(sin(a)))
                    for a in [tau*j/16 for j in range(16)]]
        grid([row(*r) for r in [(32,25,27,0,0),(62,25,27,0,0),(79,23,26,0,6),
              (95,26,29,1,1),(129,27,32,5,0),(169,32,39,5,2),
              (193,34,39,2,16),(203,35,41,1,22)]],
             lambda i,j:'ac3c2b' if i in (2,5) else '93291e',cap=False)
        stripe(row(203,35,41,1,22),2.3,GOLD,4,True)
        foil([(x,-31,118),(x+s*7,-35,153),(x-s*2,-40,182)],2.3,GOLD)
        for i in range(4):
            leaf((x,-36,131+12*i),((-1)**i*15,2,18),GOLD,1.3)
    section('Waist oval')
    ring_at(0,1,518,76,61,8,BARK)
    form.box((26,-61,520),(28,7,18),brass(),2)
    back_stem(GOLD)
    finish(code)
