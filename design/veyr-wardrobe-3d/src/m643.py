"""643. Bare ankles and spreading webs below a split oilskin shell."""
from form import *
from fox_men import SIDES, grid, stripe, patch, ellipse, metres
from rook_child import bird

def build():
    bird(643)
    feet,reed,blue,amber,rope='ac5536','e5995d','314b75','e6981c','edcf98'
    coat=mat('Waxed cloth','f8b92f',0,.34)
    section('Seat')
    loft([(362,75,60),(421,90,68),(482,81,62)],blue)
    for s,side in SIDES:
        x=52*s
        section(side+' rolled knicker')
        loft([(159,34,32,x,0),(182,35,38,x,0),(201,47,45,x,0),
              (231,50,54,x,-4),(258,48,57,x,-4),(284,51,60,x,1),
              (335,51,63,x,0),(370,49,60,x,0),(402,44,55,x,0)],blue,28,7,.068)
        loft([(154,35,36,x,0),(161,40,40,x,0),(181,41,43,x,0),(185,36,37,x,0)],rope,24,7,.037)
        section(side+' ankle')
        loft([(10,13,16,x,1),(24,17,18,x,0),(45,11,13,x,3),(105,10,12,x,1),
              (133,13,14,x,-3),(149,18,19,x,0),(168,17,18,x,0)],feet,14)
        for j in range(13):
            ring((x,1,39+j*7.9),12+2*cos(j*.53),13,1.3,reed,14)
        section(side+' web')
        def foot(t,u):
            return x+s*t*(42*u+9),3-t*(87-16*u*u-11*sin(pi*u)**2),1+16*(1-t)**3+4*t*cos(u*pi)**2
        grid([[foot(.04+.96*i/14,j/10-1) for j in range(21)] for i in range(15)],feet,closed=False,cap=False)
        for j in [-1,0,1]:
            stripe([foot(i/8,j) for i in range(9)],[7,7,6,6,5,5,5,5,3],reed,9)
        ball((x,2,9),(16,19,9),feet,16,8)
    section('Oilskin')
    body=[(450,100,78,0,0),(498,91,73,0,0),(561,87,68,0,0),(602,95,71,0,0),
          (667,100,65,0,0),(688,98,61,0,0),(701,73,51,0,0),(715,44,45,0,0)]
    loft(body,coat,36,6,.037)
    section('Neck wrap')
    for j in range(3):
        stripe([(49*sin(a),-48*cos(a),706+8*j-9*cos(a+1.4*j)) for a in [tau*i/36 for i in range(36)]],7,rope,8,True)
    for j,tag in enumerate(['Front','Back']):
        section(tag+' vented hem')
        def skirt(t,u):
            a=pi*j+u*(1.46+.109*t)
            z=313+(151*max(0,1-abs(u)**3)**2 if j else 20*cos(a))
            w=99+27*(1-t)+3*sin(7*a)
            return w*sin(a),-.81*w*cos(a),z*(1-t)+t*501
        patch([[skirt(i/14,k/20-1) for k in range(41)] for i in range(15)],coat)
        for f in [0,.072]:
            stripe([skirt(f,k/20-1) for k in range(41)],2,amber if not f else rope)
        for u in (-1,1):
            stripe([skirt(i/14,u) for i in range(15)],2.5,amber)
    section('Reef knot')
    for j in range(5):
        stripe([ellipse(body,a,475+j*10+12*sin(a+.4*j),10) for a in [tau*i/38 for i in range(38)]],8,rope if j%2 else 'b48158',8,True)
    ball((62,-77,501),(24,19,24),blue)
    for j in range(2):
        patch([[(62+19*sin(3*t)+u*(12+t*8)-21*j,-90-19*t-8*j+3*cos(6*u),494-t*(174-33*j))
                for u in [i/6-1 for i in range(13)]] for t in [k/18 for k in range(19)]],
              lambda i,k:'ba4831' if i in (15,16) else blue if j else rope)
    section('Quay flap')
    def cover(t,u):
        a=u*1.52
        return -(37+175*t)*cos(a),-(46+120*t)*sin(a),716-t**3.25*(103-26*u*u)
    patch([[cover(i/16,j/16-1) for j in range(33)] for i in range(17)],blue)
    stripe([cover(1,j/16-1) for j in range(33)],3,rope)
    for j in range(15):
        u=(j-7)/8
        stripe([cover(.95,u-.04),cover(.918,u),cover(.95,u+.04)],[1,3,1],rope)
    section('Shoulder pin')
    ball(cover(.18,1),(14,10,14),mat('Brass','c88e37',.64,.3))
    metres(1.09)
