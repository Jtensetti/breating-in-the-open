"""Fitted adult Foxfolk variations. Local drawing coordinates before metres()."""
from fox_tailoring import *
from math import exp

IVORY='f4dfbb'
RIM='a07752'
BLUE='25cbe9'


def face(width,ear,length,chin,iris,notch=0):
    portrait(width,ear,length,chin)
    for name,(points,faces,cols,smooth) in form._parts.items():
        if 'amber gaze' in name:
            cols[:]=[iris if c==HONEY else c for c in cols]
        if name.startswith('White jaw'):
            points[:]=[(x*.91,y*.96,z+3) for x,y,z in points]
        if name=='Guard hair and throat':
            for i,(x,y,z) in enumerate(points):
                # Tuck low guard hairs into the raised rear collar.
                nape=min(1,max(0,(800-z)/23)) if y>0 else 0
                points[i]=(x*(.971-.12*nape),y*(.953-.235*nape),z)
        if 'cupped ear' in name:
            for i,(x,y,z) in enumerate(points):
                if notch*x>53 and 875<z<881:
                    x-=notch*10
                points[i]=(x,y,z)
    for s,side in SIDES:
        section(side+' amber gaze')
        for k in (0,1):
            foil([(s*25,-53,825+k*2),(s*32,-48,827+k*3),(s*37,-44,829+5*k)],
                 [1.5,1.3,.24],INK)


def bodice(col,arm,cuff,reach,swell=None,dye=None,gloves=None):
    """Reuse the joined armhole pattern. Recut the trunk, shoulders, sleeves and palms."""
    if swell is None:
        swell=[1,.94,.87,.80,.71,.76,.69,.78,.70,.78,.71,.78,.68,.67,.67,.67,.81,.82,.83]
    old,seam=tailoring(col,arm,cuff,-11,reach,swell,dye,.036)
    points=form._parts['Shoulders and continuous sleeves'][0]
    new=[(522,68,58,0,1),(546,61,51,0,1),(558,57,49,0,1),
         (569,55,47,0,0),(595,51,46,0,0),(622,55,51,0,-1),
         (641,63,59,0,-7),(661,69,67,0,-12),(685,73,62,0,-9),
         (705,75,53,0,-5),(724,70,44,0,0),(739,50,37,0,0),(746,33,32,0,-1)]
    for i,(x,y,z) in enumerate(points[:294]):
        ax,ay,_,oy=profile(old,z)
        bx,by,_,ny=profile(new,z)
        points[i]=(x*bx/ax,ny+(y-oy)*by/ay,z)
    for s,side in SIDES:
        pts,faces,cols,_=form._parts[side+' working paw']
        pts[:]=[(s*reach+.89*(x-s*reach),-19+.88*(y+19),461+.91*(z-461)) for x,y,z in pts]
        if gloves:cols[:]=[gloves if c==PAW else c for c in cols]
    return new,seam


def tights(col,stance,boot,top,welt,skin=None):
    """Fit the joined seat over articulated knees and meet the top of each boot."""
    breeches(col,boot,stance,-9,top,welt)
    points=form._parts['Joined seat and folded trousers'][0]
    shape=[(0,20,20,stance,0),(70,20,22,stance,0),(115,22,25,stance,0),
           (172,29,33,stance,1),(230,26,28,stance-2,-2),(270,31,34,stance-4,-6),
           (293,32,35,stance-4,-6),(325,37,42,stance-6,-2),(376,42,49,stance-8,0),
           (401,44,54,45,2)]
    for i,(x,y,z) in enumerate(points):
        if i<147:
            points[i]=(x*.95,y*.93,z)
        else:
            s=-1 if x<0 else 1
            a=tau*((i-147)%16-2)/16
            u,v,_=ellipse(shape,a,z,.6*cos(6*a+z*.131))
            points[i]=(s*max(2,u),v,z)
    for s,side in SIDES:
        name=side+' heeled boot'
        if skin:
            del form._parts[name]
            section(side+' bare treadle paw')
            rows=[(0,18,40,-15),(6,23,48,-18),(16,25,49,-18),
                  (27,20,39,-10),(42,18,24,1),(60,18,20,3),(72,17,17,3)]
            loft([(z,w,d,s*stance,y) for z,w,d,y in rows],skin,12)
            for i in range(4):
                x=s*(stance-17+12*i)
                length=17+4*sin(i)
                ball((x,-62,9),(7.5,length,9),skin,8,4)
                foil([(x,-68,12),(x,-62-length,11),(x,-66-length,5)],[3.3,2.7,.3],'ba895d')
        else:
            pts,_,_,_=form._parts[name]
            pts[:]=[(s*stance+(x-s*stance)*.86,y*.917,z) for x,y,z in pts]
    return shape


def collar(col,trim):
    def at(a,t):
        r=44-5*sin(t*pi)
        return r*sin(a),-3-(r+4)*cos(a),724+45*t-16*cos(a)
    rows=[[at(.21+i*(tau-.42)/22,t) for i in range(23)] for t in (0,.28,.84,1)]
    patch(rows,col)
    foil(rows[-1],2,trim)
    for k in (0,-1):
        foil([row[k] for row in rows],2,trim)


def blossom(p,col,core,span=12,orientation=0):
    x,y,z=p
    for i in range(5):
        a=tau*i/5
        foil([(x+span*t*sin(a)*cos(orientation),y+span*t*sin(a)*sin(orientation),z+span*t*cos(a))
              for t in (0,.66,1)], [1,span*.38,.7],col)
    pip(p,span*.22,core)
