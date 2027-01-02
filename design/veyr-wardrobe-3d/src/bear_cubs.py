"""Child Bearfolk block and sewing patterns, in drawing units.

The cup ears, short muzzle, skull, wrist, palm, legs and boot lasts use the
children's own landmarks. Only the low-level surface builders are shared.
"""
from math import sin, cos, pi, tau, sqrt
from mathutils import Vector, Euler
import bear_men as b
from bear_men import SIDES, orb, pipe, panel, skin, shape, on, band
from form import section

WOOD = 'bb7737'
BARK = '673e24'
CREAM = 'f7d58d'


def head(pelt, light, shadow, snout, ear, brow, span=71, breadth=1, drop=0, smile=1):
    """A continuous short neck, broad cheeks and domed forehead."""
    section('Cheeks and crown')
    skull=[(654,58,50,0,6),(696,66,61,0,5),(714,78,73,0,4),
           (734,91,85,0,3),(756,100,95,0,2),(785,99,94,0,2),
           (809,94,88,0,3),(834,83,82,0,3),(852,75,72,0,4),
           (869,65,58,0,3),(881,47,45),(888,28,30),(892,11,15)]
    def tuft(i,a,x,y,z):
        q = (2+2*cos(14*a+.41*i))*(.8 if i<6 else .3)
        return x*breadth+q*sin(a),y-q*cos(a),z-drop-1.6*q
    shape(skull,pelt,32,warp=tuft)
    for k in range(24):
        a=tau*(k+.26)/24
        if cos(a)>.72: continue
        def at(w,d,z):
            return w*breadth*sin(a),-d*cos(a)+2,z-drop
        q=6*cos(13*a)
        pipe([at(87,78,824),at(96,92,795),at(102,96,773+q),
              at(107,99,755+q)],[3,9,7,.35],light if k%4==0 else pelt,5)
    for s,side in SIDES:
        section(side+'cup ear')
        turn = Euler((-.08,s*.26,s*.63)).to_matrix()
        def point(w,h,y,k):
            a=tau*k/16
            return Vector((s*span,-2,863-drop))+turn@Vector((w*cos(a),y,h*sin(a)))
        rim=[(10,9,19),(23,22,14),(31,28,6),(32,30,-5),(29,27,-15),
             (23,22,-18),(19,18,-15),(16,15,-9),(6,7,-4)]
        skin([[point(*row,k) for k in range(16)] for row in rim],
             lambda i,j: pelt if i<4 else light if i<6 else ear if i==6 else shadow)
        section('Gaze and brows')
        def eye(x,y,z):
            return Vector((s*35,-86,815-drop))+Euler((0,0,s*.34)).to_matrix()@Vector((s*x,y,z))
        orb(eye(0,0,0),(13,8,14),shadow,10,6,(0,0,s*.34))
        orb(eye(0,-6,0),(9,6.6,10),'1b1110',10,6)
        orb(eye(0,-10,-1),(7,4,7),'784532',9,5)
        orb(eye(-.4,-12,.5),(5.5,4,6.5),'1b1314',8,5)
        orb(eye(-2,-15,4),2.3,'ffffe5',6,4)
        pipe([eye(-11,-5,-1),eye(-6,-9,7),eye(0,-10,10),
              eye(7,-9,8),eye(11,-5,1)],[.4,1.9,2,2,.4],shadow)
        pipe([eye(-11,3,21),eye(-4,1,25),eye(4,1,26),eye(12,2,25),
              eye(22,5,16)],[1,4,5,4,.4],brow,6)
    section('Muzzle and smile')
    # Chin and upper lip enclose the curved, open mouth.
    def face(x,y,z):
        return x,y,z-drop
    def muzzle(w,h,y,z,k):
        a=tau*k/20
        return face(w*sin(a),y,z+h*cos(a))
    rows=[(48,50,-60,782),(46,42,-83,784),(42,30,-103,790),
          (35,24,-124,790),(28,19,-137,789),(17,13,-146,791),(9,8,-148,792)]
    skin([[muzzle(*row,k) for k in range(20)] for row in rows],snout)
    orb(face(0,-104,757),(36,25,22),snout,16,7,(.1,0,0))
    def smile_arc(a,d):
        return face(32*a,-131+21*a*a+d,767-17*smile*(1-a*a))
    lip=[smile_arc(k/8,-1) for k in range(-8,9)]
    upper=[face(32*a,-138+27*a*a,773+3*a*a) for a in [k/8 for k in range(-8,9)]]
    panel([lip,upper],'351a17',5)
    pipe(lip,2.1,shadow,5)
    orb(face(0,-133,755),(14,3,7),'c86558',10,5)
    for s,side in SIDES:
        orb(face(s*14,-130,780),(18,13,11),snout,10,6)
        pipe([face(s*18,-130,773),face(s*18,-130,767)],[2.5,.4],'ffebc5',6)
        pipe([face(0,-145,777),face(s*13,-143,773),face(s*23,-135,773),
              face(s*32,-115,777),face(s*37,-103,783)],[2,2,2,1.8,.5],shadow)
    section('Nose')
    shape([(z-drop,w,h,0,-144) for z,w,h in [(779,4,5),(784,12,9),(791,19,12),
          (799,20,11),(805,14,9),(808,7,5)]],'332527',14,.92)
    for s,side in SIDES:
        orb(face(s*9,-154,796),(5,2.6,5),'180f10',7,4,(0,s*.34,0))
    pipe([face(0,-151,787),face(0,-148,779),face(0,-145,775)],1.9,'271617')


def paw(s, x,y,z,pelt,claws='332323',size=1):
    """Compact palm, four short curled digits and a separate thumb."""
    def at(u,v,h):
        return (s*(x+size*u),y+size*v,z+size*h)
    shape([(z+h*size,w*size,d*size,s*x,y+v*size)
           for h,w,d,v in [(-59,21,19,-4),(-51,29,25,-4),(-37,33,26,-3),(-22,32,27,-1),
                           (-9,29,26,0),(2,29,26,0),(15,30,27,1),(24,30,26,3)]],pelt,12)
    for u,h in [(-19,-76),(-6,-82),(7,-81),(20,-74)]:
        pipe([at(u,-8,-38),at(u,-12,-53),at(u,-11,h+7),at(u-4,-6,h)],
             [size*r for r in (8,10,9,6)],pelt,7)
        pipe([at(u-4,-6,h+5),at(u-6,-4,h-2),at(u-11,4,h-6)],
             [size*r for r in (5,4,.4)],claws)
    pipe([at(-18,-6,-16),at(-28,-11,-27),at(-34,-12,-43),at(-32,-12,-50)],
         [size*r for r in (12,12,10,7)],pelt,7)
    pipe([at(-34,-12,-46),at(-31,-11,-54),at(-26,-11,-58)],[6,4,.3],claws)


def boot(s,side,stance,top,upper,heel,rim,foot,wide=1):
    section(side+'boot')
    # Two support rings above and below the ankle, with a continuous welt.
    rows=[(0,52,98,-42),(13,52,99,-42),(18,51,98,-42),(22,49,97,-42),
          (38,49,96,-42),(54,48,90,-37),(64,45,73,-25),(69,42,55,-7),
          (74,41,50,-3),(85,42,49,0),(top-15,47,54,1),(top-4,48,54,1),(top,46,53,1)]
    if top<104:
        rows=rows[:7]+[(67,44,65,-21),(70,42,57,-13),(75,43,56,-8),(78,45,57,-6),(83,43,55,-4)]
    def welt(i,a,x,y,z):
        front=max(0,cos(a))
        arch=(max(0,1-abs(y)/36)*7 if i==0 else 0)
        return (x+s*front*max(0,21-4*max(0,i-3)),y,z+arch-front*max(0,1-abs(i-6)/2)*10)
    shape([(z,w*wide,d,s*stance,y) for z,w,d,y in rows],
          lambda i,j: heel if i==0 else rim if i in (1,len(rows)-3) else foot if i<6 else upper,
          16,.81,welt)


def leg(s,side,dye,stance=87,top=128,wide=1,hidden=False,rolled=None):
    section(side+'trousers')
    knee=max(top+55,247)
    rows=[(top-12,44,49,stance),(top+2,57,62,stance),(top+15,63,64,stance+1),
          (top+32,77,75,stance+3),((knee+top+32)/2,80,81,stance+2),
          (knee-8,72,77,stance),(knee+7,72,77,stance-2),(knee+29,78,83,stance-2),
          (knee+54,85,87,stance-3),(365,77,84,stance-7),(418,71,81,73),(461,66,72,64)]
    def crease(i,a,x,y,z):
        f=[0,.2,.4,1,1,.6,.4,.7,1,.5,.1,0][i]
        q=f*(4*sin(5*a+2*i)+3*sin(7*a+.5*i))
        t=1-(.24 if hidden else .09)*min(1,max(0,(z-225)/145))
        return (x+q*sin(a))*t,(y-q*cos(a))*(t if hidden else 1),z+f*(6*sin(a*3+2*i)+2*cos(a*7))
    shape([(z,w*wide,d*wide,s*x,-4 if i<8 else 0) for i,(z,w,d,x) in enumerate(rows)],
          dye,16,warp=crease)
    if rolled:
        section(side+'rolled trouser cuff')
        shape([(top+h,w,w+3,s*stance,-4) for h,w in
               [(-22,60),(-16,66),(-6,66),(8,67),(18,65),(21,60)]],rolled,16,warp=
               lambda i,a,x,y,z:(x,y,z+s*7*sin(a)))
    return rows


def toggle(x,y,z,angle=.25,wood=WOOD,bark=BARK,length=77):
    # A turned spindle with two swelling ends and a cord in the neck.
    a=Euler((0,-angle,0)).to_matrix()
    def p(u,v,h):
        return Vector((x,y,z))+a@Vector((u*length/77,v,h))
    pipe([p(v,0,0) for v in (-38,-35,-28,-8,6,13,28,36,39)],
         [6,10,11,8,8,11,13,10,6],wood,10)
    for u in (-37,37):
        pipe([p(u,0,0),p(u+(4 if u>0 else -4),0,0)],[7,6],bark,8)
    for u in (-3,2):
        pipe([p(u,10*cos(a),10*sin(a)) for a in [j*tau/10 for j in range(10)]],2.7,bark,5,True)
    for d in (-1,1):
        pipe([p(d*46,21,3),p(d*47,8,4),p(d*39,5,9),p(d*33,6,8),p(d*30,14,2)],
             4.1,'ba8953',6)


def sleeves(s,side,rows,dye,lining,turned=0,puff=0,insert=False):
    section(side+'sleeve')
    def fold(i,a,x,y,z):
        amp=puff*max(0,min(i-1,len(rows)-2-i,2))*.5
        q=amp*(3*sin(6*a+i)+2*sin(3*a+2*i))
        return x+q*sin(a),y-q*cos(a),z+q+turned*s*sin(a)*max(0,1-i*.14)
    def tone(i,k):
        if insert and 4<=i<=8 and abs(k-7.5-s*4)<=1.5: return insert
        return lining if i in (0,2) else dye
    shape([(z,w,d,s*x,y) for z,w,d,x,y in rows],tone,16,warp=fold)


def disc(x,y,z,r,back=False):
    """A large sewn wooden button with crossing stitches."""
    sign=1 if back else -1
    orb((x,y,z),(r,5,r),WOOD,10,5)
    for d in (-1,1):
        pipe([(x-r*.36,y+sign*5,z+d*r*.36),(x+r*.36,y+sign*5,z-d*r*.36)],1.6,BARK)


def patch_pocket(x,y,z,w,h,depth,dye,trim,band_color=None):
    # Returned sides, bottom seam and a reinforced rim with a real open top.
    rows=[]
    for height,f,t in [(-h,.75,.18),(-h+5,.9,.42),(-h+17,1,.73),(-22,1,1),(-6,1,1),(0,1,.98)]:
        row=[]
        for j in range(16):
            a=tau*j/16
            row.append((x+w*.5*f*b.spow(sin(a),.34),
                        y-depth*t*(1+b.spow(cos(a),.34))*.5,z+height))
        rows.append(row)
    skin(rows,lambda i,k: (band_color or dye) if i==3 else trim if i==4 else dye,cap=False)
    skin([[(x+(u-x)*.99,v+1,h+1) for u,v,h in row] for row in rows[:1]]+
         [[(x+(u-x)*.9,v+2,h-1) for u,v,h in row] for row in rows[:1]],dye)
    pipe(rows[-1],2.4,trim,5,True)
    for j in [-3,3]:
        pipe([r[j] for r in rows],1.6,trim,5)


def sash(color,dark,bright,x,z,w,d,length=161,tied=True):
    section('Cloth girdle')
    def fold(i,a,u,v,h):
        return u,v,h+cos(a+1.2)*4+sin(2*a+.51*i)*6
    shape([(z+dz,w+q,d+q) for dz,q in [(-27,0),(-24,4),(-16,7),(-8,3),
          (-4,5),(5,7),(9,4),(17,7),(23,5),(26,1)]],
          lambda i,j: dark if i in (0,3,6,8) else bright if i in (2,7) else color,24,warp=fold,cap=False)
    if not tied: return
    section('Side knot')
    outward = 1 if x>0 else -1
    pipe([(x,-d-15,z),(x,-d-2,z),(x*.95,-d+18,z),(x*.78,-d+32,z)],
         [17,22,19,17],dark,9)
    orb((x,-d-18,z),(25,19,24),color,10,6)
    for k in (-1,0,1):
        pipe([(x-15+k*8,-d-23,z+16),(x-7+k*8,-d-34,z+6),
              (x+3+k*8,-d-36,z-8),(x+11+k*8,-d-21,z-18)],[4,6,6,4],bright if not k else color,6)
    for j in (0,1):
        section(('Long' if j else 'Short')+' tie')
        l=length*(1 if j else .68)
        def end(u,t):
            px=x+outward*(t*(31 if j else -28)+u*(12+11*t))
            y=-d-22-17*sin(pi*t*.6)-7*j+5*u*u
            return px,y,z-l*t+u*5
        rows=[[end(u/3,t) for u in range(-3,4)] for t in (0,.21,.53,.78,.86,.92,1)]
        panel(rows,lambda i,j: dark if i==4 else bright if j%3==1 else color,7)
        for u,v,h in rows[-1]:
            pipe([(u,v,h),(u+3,v,h-7),(u+2,v+2,h-12+2*sin(u))],[3,3,1.6],bright,4)
