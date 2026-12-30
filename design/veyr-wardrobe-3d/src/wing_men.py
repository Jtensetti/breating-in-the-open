"""Cloud Orchard men. Male facial planes, fitted shoulder seams and swept temples."""
from wing_work import *
SIZES.update({'V111':(1.775,158,49),'V211':(1.857,185,63),'V311':(1.843,208,55),'V411':(1.879,161,49)})
WING_HUES.update({'V111':COPPER,'V211':BRASS,'V311':BARK,'V411':INDIGO})
FLINT='34313a'
SILVER='d5c6b7'
HAZE='91766a'
SAGE='3f5436'
NAVY='21213c'
PLUM='886567'


def portrait(code,skin,hair):
    face(skin,hair,male=True)
    survey=code=='V111'
    section('Profile')
    loft([(806,8,7,0,-52),(810,11,12,0,-56),(815,10,14,0,-65 if survey else -54),
          (834,5,8,0,-52),(841,4,4,0,-46)],skin,10)
    if code!='V411':
        for s,side in SIDES:
            stripe([(s*1,-61,800),(s*10,-60,800),(s*19,-56,798),(s*28,-46,793),
                    (s*32,-40,789)],[3,6,6,3,.6],hair,7)
    for s,side in SIDES:
        section('Side locks')
        for k in range(4):
            stripe([(s*17,-28+12*k,876),(s*40,-36+10*k,861),(s*49,-24+9*k,844),
                    (s*47,8+7*k,838),(s*38,36,835-11*k)],
                   [6,12,13,9,3],hair if k%2 else ('39314b' if code=='V411' else HAZE),7)


def cut(code,skin,shirt,sleeve,trousers,boot,welt,width=1.07,arm=None,leg=0):
    portrait(code,skin,NAVY if code=='V411' else SILVER)
    rows,seam=body(code,skin,shirt,sleeve,trousers,boot,welt,arm,width,leg)
    def chest(z):
        return 1-.17*ease((z-580)/90)
    p,f,c,_=form._parts[UPPER]
    for i,(x,y,z) in enumerate(p):
        if i<294 and y<0:p[i]=x,y*chest(z),z
    rows=[(z,w,d*chest(z),x,y*chest(z)) for z,w,d,x,y in rows]
    return rows,seam


def buckles(rows,s,x,z,iron):
    for k in range(3):
        h=z+21*k
        path=[ellipse(rows,s*a,h,7) for a in (x,x+.29,x+.52,x+.79)]
        stripe(path,5,BARK,5)
        ball(path[1],(7,6,7),iron,7,4)
        foil([path[1],path[2]],2.5,iron)
