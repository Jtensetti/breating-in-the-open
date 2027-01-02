"""Tailoring tools and adult Bearfolk anatomy for the four men of Rimewake.

Coordinates are in drawing units. The last conversion to metres is common to
all parts in a plate. X points to the wearer's left, Y towards his back.
"""
from math import cos, sin, pi, tau, sqrt, copysign
from mathutils import Vector, Euler
import form
from form import section, mat

SIDES = ((-1, 'Right '), (1, 'Left '))


def scale(height, top):
    global unit, brass, iron
    unit = height / top
    brass = mat('Cast yellow brass', 'd4a044', .64, .38)
    iron = mat('Blued iron', '5a5450', .63, .42)


def xyz(p):
    return Vector(p)*unit


def orb(p, radii, dye, n=10, m=6, rot=None):
    form.ball(xyz(p), tuple(xyz(radii)) if isinstance(radii, tuple) else radii*unit, dye, n, m, rot)


def pipe(points, radii, dye, n=5, closed=False):
    radius = [r*unit for r in radii] if isinstance(radii, (list, tuple)) else radii*unit
    form.tube([xyz(p) for p in points], radius, dye, n, closed=closed)


def band(points, width, thickness, dye, out=(0,-1,0)):
    pts = list(map(Vector, points))
    rows = []
    for i, p in enumerate(pts):
        tangent = (pts[min(i+1, len(pts)-1)] - pts[max(0, i-1)]).normalized()
        across = tangent.cross(Vector(out)).normalized()
        normal = across.cross(tangent)
        rows.append([p + across*(x*width/2) + normal*(y*thickness/2)
                     for x,y in ((1,1),(-1,1),(-1,-1),(1,-1))])
    skin(rows, dye, smooth=False)


def buckle(p, w, h, wire, yaw=0, dye=None):
    turn = Euler((0,0,yaw)).to_matrix()
    def point(x,y,z):
        return Vector(p) + turn @ Vector((x,y,z))
    pipe([point(x*w/2,0,z*h/2) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]],
         wire, dye or brass, 6, True)
    pipe([point(-.5*w,0,0),point(.09*w,-wire,0)],wire*.68,dye or brass,5)


def skin(rows, dye, smooth=True, cap=True):
    """Connect section rings without adding hidden geometry at internal joints."""
    n = len(rows[0])
    faces = form._skin(len(rows), n, cap=cap)
    if callable(dye):
        colors = [dye(i, j) for i in range(len(rows)-1) for j in range(n)]
        if cap:
            colors += [colors[0],colors[-1]]
    else:
        colors = dye
    form.mesh([xyz(p) for ring in rows for p in ring], faces, colors, smooth)


def spow(v, exponent):
    return copysign(abs(v)**exponent, v)


def shape(rows, dye, n=16, power=1, warp=None, cap=True):
    def point(i, j):
        angle = j*tau/n
        z,w,d,x,y = (*rows[i],0,0)[:5]
        p = x+w*spow(sin(angle),power), y-d*spow(cos(angle),power), z
        return warp(i,angle,*p) if warp else p
    skin([[point(i,j) for j in range(n)] for i in range(len(rows))],dye,cap=cap)


def sample(rows,z):
    for a,b in zip(rows,rows[1:]):
        if z <= b[0]:
            f = max(0,(z-a[0])/(b[0]-a[0]))
            return [x+f*(y-x) for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]


def on(rows,x,z,extra=0,back=False):
    """Position decoration on the interpolated surface of an elliptical jacket."""
    w,d,cx,cy = (*sample(rows,z),0,0)[:4]
    y = (d*sqrt(max(0,1-((x-cx)/w)**2)) + extra) * (1 if back else -1)
    return (x,cy+y,z)


def panel(rows, dye, depth=2):
    """An open-ended fabric panel with a returned rim and a lining."""
    def lining(p):
        return p[0],p[1]+depth,p[2]
    skin([row + list(map(lining, reversed(row))) for row in rows],dye)


def portrait(pelt, light, shadow, muzzle, ear, nose, breadth=1, snout=1,
             ear_span=53, brow=0, drop=0, beard=0):
    """Single nape-to-crown surface. Lower rings form the long tips of the ruff."""
    section('Nape and cheek ruff')
    def form_ruff(i,a,x,y,z):
        tuft = (1+cos(14*a))*.5
        q = [0,0,.7,1,.48,.2,0,0,0,0,0,0,0][i]*tuft
        return (x*breadth+q*7*sin(a), y-q*6*cos(a), z-drop-q*(11+beard*max(0,cos(a))))
    rows = [(708,59,61,0,3),(744,66,69,0,4),(760,77,80,0,4),(783,77,79,0,3),
            (801,74,78),(822,71,76,0,-2),(842,67,72,0,-3),(855,62,68,0,-3),
            (867,58,60,0,-1),(881,49,49),(891,35,34),(896,19,21),(898,7,9)]
    shape(rows,lambda i,j: shadow if i<=1 else light if i in (2,3) and j%2 else pelt,28,warp=form_ruff)
    # Small silhouette clumps fall from a single closed ruff. The night
    # watchman's high fleece collar encloses this part of his pelt.
    if not drop:
        for i in range(28):
            a = tau*(i+.33)/28
            depth = 14+6*sin(8*a)
            def wisp(w,d,h):
                return (w*breadth*sin(a),-d*cos(a),h)
            pipe([wisp(60,67,844),wisp(72,77,820),wisp(79,81,802),
                  wisp(86,85,792-depth)],[3.5,8,7.4,.25],light if i%4==0 else pelt,5)
    section('Muzzle and lips')
    def face(x,y,z):
        return (x*breadth, y if y>-72 else -72+(y+72)*snout, z-drop)
    def snub(y,z,w,h,j):
        a = j*tau/16
        return face(w*sin(a),y,z+h*cos(a))
    snout_rings = [(-50,823,39,41),(-72,825,35,33),(-91,823,32,28),
                   (-110,822,27,24),(-122,822,21,19),(-128,824,14,13),(-130,826,7,9)]
    skin([[snub(*row,j) for j in range(16)] for row in snout_rings],
         lambda i,j: light if j in range(6,10) else muzzle)
    for s,side in SIDES:
        orb(face(s*11,-115,818),(15*breadth,15*snout,11),muzzle,10,6)
        pipe([face(0,-129,814),face(s*10,-127,809),face(s*22,-115,807),
              face(s*28,-100,811),face(s*32,-86,815)],[1.6,2,1.9,1.8,.4],'291b19')
    section('Nose')
    shape([(z-drop,w*breadth,h*snout,0,face(0,-129,z)[1])
           for z,w,h in [(819,3,4),(825,11,8),(835,17,11),(842,16,10),(845,10,7),(846,5,4)]],
          nose,12,.87)
    for s,side in SIDES:
        orb(face(s*8,-138,836),(4,2.1,4.6),'161113',7,4,(.1,s*.57,0))
    pipe([face(0,-134,826),face(0,-130,818),face(0,-129,813)],1.5,'241818')
    section('Eyes and brows')
    for s,side in SIDES:
        corner = Euler((0,0,s*.32)).to_matrix()
        def eye(x,y,z):
            return Vector(face(s*26,-64,852)) + corner @ Vector((s*x,y,z))
        orb(eye(0,0,0),(15,8,11),shadow,10,6,(0,0,s*.32))
        orb(eye(-1,-6,0),(8.2,6.1,7.5),'1f1817',10,6)
        orb(eye(-2,-10,0),(5.5,3.8,5.3),'82472a',9,5)
        orb(eye(-2,-12,0),(3.8,3,4.5),'190f11',8,5)
        orb(eye(-3,-14,2),1.6,'fff7e2',6,4)
        pipe([eye(-11,-9,-1),eye(-6,-11,5),eye(0,-11,7),eye(7,-10,6),eye(14,-7,0)],
             [.4,2.1,2.7,2.1,.5],nose,5)
        pipe([eye(-14,-3,6+brow),eye(-8,-5,9+brow),eye(1,-5,14),eye(12,-2,11),eye(24,7,3)],
             [1.5,3.6,4.5,4.2,.25],light,6)
        section(side+'round ear')
        turn = Euler((0,s*.19,s*.47)).to_matrix()
        def cup(w,h,y,j):
            a = tau*j/14
            return Vector((s*ear_span,-9,876-drop)) + turn @ Vector((w*cos(a),y,h*sin(a)))
        rim = [(7,9,13),(16,17,10),(21,23,2),(22,24,-6),(19,21,-12),
               (15,17,-14),(13,15,-11),(10,12,-7),(4,5,-5)]
        skin([[cup(*row,j) for j in range(14)] for row in rim],
             lambda i,j: pelt if i<4 else light if i<6 else ear if i==6 else shadow)
        section('Eyes and brows')


def paw(s, x, y, z, pelt, claws, width=1):
    """Wrist, palm, four curved fingers and opposing thumb below the cuff."""
    def at(u,v,h):
        return (s*(x+width*u),y+width*v,z+h)
    shape([(z+h,w*width,d*width,*at(u,v,h)[:2]) for h,w,d,u,v in [
        (-64,22,25,-1,-5),(-57,29,30,0,-5),(-42,34,32,1,-4),(-26,34,32,1,-3),
        (-13,32,31,0,-2),(0,31,30,0,0),(10,33,32,-1,0),(23,34,34,-2,1)]],pelt,12)
    for u,h in [(-21,-79),(-7,-87),(7,-85),(21,-76)]:
        pipe([at(u,-7,-43),at(u,-14,-56),at(u-1,-11,h+8),at(u-2,-4,h)],
             [8.6,10.8,9.3,6.6],pelt,7)
        pipe([at(u-2,-4,h+4),at(u-3,0,h-4),at(u-5,10,h-10)],[6,4,.45],claws)
    pipe([at(-18,-8,-19),at(-32,-13,-31),at(-37,-18,-47),at(-35,-17,-56)],
         [13,13,11,7],pelt,8)
    pipe([at(-35,-18,-51),at(-33,-19,-61),at(-27,-18,-66)],[6.5,5,.35],claws,6)


def legs(cloth, shoe, trim, gaiter, top, stance, heel, guard=False, strapped=False, skirt=False):
    """Gathered trousers and a one-piece boot with rings around the ankle."""
    section('Seat')
    shape([(345,65,56),(385,110,85),(446,112,89),(490,100,77),(503,96,70)],cloth,16)
    for s, side in SIDES:
        section(side+'trousers')
        def wrinkle(i,a,x,y,z):
            amount = [0,.5,1,1,.6,.35,.3,.2,0,0][i]
            q = amount*(sin(4*a+2*i)*4+sin(7*a+.9*i)*2)
            w = (1-.24*min(1,max(0,(z-160)/215)) if skirt else 1)
            return w*(x+q*sin(a)),y-q*cos(a),z+amount*(8*sin(2*a+i)+3*sin(5*a))
        shape([(top-14,42,45,s*stance,1),(top+3,53,56,s*stance,0),
               (top+18,66,69,s*(stance+3),-5),(top+45,70,72,s*(stance-3),-3),
               (top+66,62,70,s*(stance-9),-8),
               (max(top+72,260),69,76,s*(stance-9),-11),
               (max(top+84,282),72,77,s*(stance-13),-9),
               (310,74,78,s*(stance-17),-4),
               (392,75,82,s*75,1),(459,64,78,s*65,1)],cloth,14,warp=wrinkle)
        section(side+'welted boot')
        # Heel and toe share the sole. The upper turns up into the shin.
        def welt(i,a,x,y,z):
            toe = max(0,cos(a))
            shaft = max(0,min(i-4,5))
            return (x+s*toe*max(0,17-3*shaft),y,
                    z+(8*max(0,1-abs(y)/27) if i==0 else -toe*[0,0,0,0,0,14,21,15,7,0,0,0,0][i]))
        boot = [(0,45,91,-35),(15,46,92,-35),(19,47,94,-35),(24,45,92,-35),
                (36,44,90,-34),(58,44,85,-30),(76,42,67,-13),(84,39,51,-3),
                (91,41,48,1),(102,39,45,1),(top-14,49,56,1),(top-3,51,57,1),(top,50,56,1)]
        def hide(i,j):
            if i==0: return heel
            if i in (1,2,11): return trim
            if guard and i in (3,4,5) and j in [13,14,15,0,1,2]: return iron
            return gaiter if i>=6 else shoe
        shape([(z,w,h,s*stance,y) for z,w,h,y in boot],hide,16,.79,welt)
        section(side+'boot fastenings')
        for z in ([top-34] if guard else [top-23,top-66 if top>145 else top-55]):
            w,d = (48,56) if z>top-41 else (43,49)
            if strapped:
                for v in [-12,12]:
                    orb((s*(stance+w),v,z),(4,9,10),brass,8,4)
                pipe([(s*(stance+w+3),-13,z),(s*(stance+w+3),13,z)],4,brass,6)
            else:
                shape([(z+dz,w+3,d+4,s*stance,1) for dz in (-8,8)],trim,16,.8,cap=False)
                buckle((s*(stance+w*.83+4),-d*.72,z),23,18,3,.94*s)



def sash(colors, x, z, width, end1, end2, fringe, wool, deep=104, curve=0):
    """Slant the wraps in opposite directions and offset the two woven falls."""
    section('Wound belt')
    n = len(colors)
    for i in range(3):
        def wrap(j,a,px,py,pz):
            return px,py,pz+(-1)**i*(sin(a)*10+cos(a+1.3)*5)
        shape([(z+dz+20*(i-1),width+dw,deep+dw)
               for dz,dw in [(-16,-1),(-9,2),(-2,3),(5,3),(11,2),(16,-1)]],
              lambda j,k:colors[(i+j)%n],24,warp=wrap,cap=False)
    for i,(length,delta) in enumerate(((end1,-24),(end2,23))):
        section(('Short' if not i else 'Long')+' sash fall')
        def fall(u,t):
            px = x+t*delta+u*(11+12*t)
            y = -deep-13-16*sin(t*pi/1.5)-i*6+curve*(px**2/245-9)
            return px,y,z-t*length-6*u
        rows = [[fall(j/3,t) for j in range(-3,4)] for t in (0,.25,.55,.79,.84,.9,.95,1)]
        panel(rows,lambda j,k: colors[(j if j in (3,5) else k)%n],4)
        for k in range(-3,4):
            px,py,pz=fall(k/3,1)
            pipe([(px,py+1,pz+1),(px+delta*.14,py,pz-14),
                  (px+delta*.16,py+3,pz-fringe+3*sin(k))],[3,2.7,1.8],wool,4)
    section('Belt knot')
    # Return the tied fabric through the wraps. The fall starts in front of
    # the curved waist, so the knot needs a real bridge behind it.
    pipe([(x-2,-deep-14,z),(x,-deep-3,z),(x-4,-deep+15,z),
          (x-11,-deep+28,z)],[15,15,14,12],colors[0],9)
    orb((x,-deep-18,z),(24,17,22),colors[0],12,7)
    for k in range(-1,2):
        pipe([(x-14+k*7,-deep-21,z+15),(x-7+k*7,-deep-34,z+6),
              (x+3+k*7,-deep-35,z-5),(x+12+k*7,-deep-22,z-18)],5,colors[(k+1)%n],6)


def skirt(side, widths, edges, dye, lining, trim, cut=0, quilt=False):
    """One side of a coat skirt. Its two vents are explicit bounded edges.

    Widths lists section heights and radii. Edges lists the front and back
    vent angles. The lining returns in the opposite direction along each row.
    """
    s = side
    n = 18 if quilt else 16
    def vertex(i,k,inner=False):
        z,w,d = widths[i]
        a,b = edges[i]
        angle = a+(pi-b-a)*k/n
        q = (-4 if inner else 0)
        if quilt and 0<k<n and not inner:
            q += ((k+i)%2)*5
        return s*(w+q)*sin(angle),-(d+q)*cos(angle),z+cut*abs(sin(angle))
    rows = [[vertex(i,k) for k in range(n+1)]+[vertex(i,k,True) for k in range(n,-1,-1)]
            for i in range(len(widths))]
    skin(rows,lambda j,k: lining if k>n else dye, smooth=not quilt)
    for line in (rows[0][:n+1],[r[0] for r in rows],[r[n] for r in rows]):
        pipe(line,4 if quilt else 2,trim,5)
