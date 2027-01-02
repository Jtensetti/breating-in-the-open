"""Memory Weaver. The tapestry hangs from two rings, one behind the right hip."""
from fox_womenswear import *


def build():
    navy,cord,ink,linen,rose='24273f','ba5952','211e22','dbbca0','ca5144'
    gilt=mat('Filigree gold','edbb78',.61,.36)
    face(46,56,95,763,'d9a14d',1)
    brush(82,198,49,-2)
    tights(navy,58,PAW,63,PAW,skin='59352a')
    swell=[1,1.05,.96,.96,.95,1.03,1.05,1.24,1.29,1.32,1.12,.8,.68,.67,.67,.65,.82,.83,.83]
    def dye(i,j,s,c):
        if i>=13:return PAW
        if i==12:return HIDE
        return c
    body,seam=bodice(navy,navy,navy,164,swell,dye)
    section('Porcelain forelock')
    for j in range(6):
        x=j*4
        stripe([(x-3,30,848),(x-3,2,871+j),(x-5,-31,863+j),
                (-23-j*3,-51,852-j*2),(-39-j*4,-53,835-j*3),
                (-57-j*2,-45,809-4*j),(-55-j*3,-36,789-5*j)],
               [3,9,10,9,7,5,.25],CREAM if j%2 else IVORY,5)
    section('Black collar')
    collar(ink,cord)
    section('Six hooked clasps')
    foil([ellipse(body,0,z,2) for z,*_ in body],2.2,cord)
    for z in range(575,741,30):
        x,y,_=ellipse(body,0,z,4)
        for s,side in SIDES:
            stripe([(s*(6+4*cos(i*tau/6)),y,z+3.3*sin(i*tau/6)) for i in range(6)],
                   1.53,gilt,4,True)
        foil([(-6,y,z),(0,y-3,z),(6,y,z)],1.9,gilt)
    section('Apron belt')
    belt(549,66,59,'74432a',HIDE,14)
    for s,side in SIDES:
        section('Coat braid')
        for a in (.72,2.38):
            foil([ellipse(body,s*(a+.06*cos(.05*z)),z,3) for z,*_ in body],2,cord)
        section(side+' blossom sleeve')
        foil([seam(s,j,2,2) for j in range(1,10)],1.56,'a98049')
        for k in (3,6):
            blossom(seam(s,k,2,4),rose,HONEY,10,s*.77)
        section(side+' linen underdress')
        def under(u,t):
            a=u*(pi-.55*min(1,4*t)**.62)
            r=5*sin(16*a+t)*t
            return (s*(76+53*t**.62+r)*sin(a),4-(66+40*t**.62+r)*cos(a),
                    535-t*(260+58*sin(a)**2-48*cos(a))+13*t*sin(11*a))
        patch([[under(i/15,j/8) for i in range(16)] for j in range(9)],
              lambda i,j:LINEN if i==7 else linen)
        section(side+' indigo riding skirt')
        def coat(u,t,bias=0):
            a=.21+.63*t+u*(pi-.21-.63*t-.57*min(1,4*t)**.63)
            w=80+63*t**.62+bias
            d=73+53*t**.62+bias
            return s*w*sin(a),4-d*cos(a),548-(275+46*u)*t+62*t*t*cos(2.5*a-1.6)+7*t*sin(9*a)
        panel(coat,navy,cord,14,7)
        bosses(lambda r,h:coat(.91+.052*r,.95-.48*h,4),HIDE)
        # Second, shorter scalloped fall above the flared lower coat.
        rows=[[coat(i/12,(.33+.18*sin(i*pi/12))*j/5,6) for i in range(13)] for j in range(6)]
        patch(rows,'30314d')
        foil(rows[-1],1.9,cord)
    section('Memory apron')
    def at(u,t,d=0):
        # The right attachment wraps past the side seam into the rear view.
        a=-2.13+(u+1)*1.13+1.32*t*t
        a-=1.52*t*t*(u+1)*.5
        w=92+57*t**.56+d
        r=88+62*t**.55+d
        return (w*sin(a),3-r*cos(a),540-206*t+20*u*t-15*cos(u*pi/2)+4*sin(2*t*pi))
    rows=[[at(i/8-1,t/11) for i in range(17)] for t in range(12)]
    patch(rows,lambda i,j:navy if i in (8,10) else CREAM if j not in (0,15) else HIDE)
    for j in range(8):
        u=-.78+.22*j
        foil([at(u+x,.86+h,2) for x,h in ((0,-.045),(-.088,0),(0,.045),(.088,0),(0,-.045))],
             1.38,navy)
    for u in (-1,1):
        p=Vector(at(u,0,2))
        stripe([p+Vector((7*sin(tau*i/9),0,8*cos(tau*i/9))) for i in range(9)],2,gilt,5,True)
    bosses(lambda r,h:at(.37+.22*r,.716-.59*h,4),'5b582c',1.8)
    for u,t in ((.53,.32),(.19,.57),(.36,.14)):
        blossom(at(u,t,6),rose,HONEY,15,-.5)
    metres(1.759)
