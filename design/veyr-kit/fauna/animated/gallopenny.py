"""Gallopenny • a small landing-meadow horse, docs/BESTIARY.md and M-04.

Run python3 gallopenny.py alongside forms.py and skin.py. All lengths are
metres. Seat1 is a bareback attachment. The parent supplies forward travel.
"""
from math import sin, cos, pi, tau, atan2, acos, hypot
import numpy as np
from skin import Rig, Pose, linear
from forms import surface, loft, oval

CHESTNUT, COPPER, HONEY = "b9552e", "db7739", "f9b763"
RUSSET, DARK, PLUM = "82312b", "251936", "4d2742"
LINEN, CREAM, ROSE = "f7d8a2", "fff0c8", "c17b60"
HOOF, INK = "473141", "191326"
MANE = ("21182e", "382039", "672c40", "9e3b32", "df793d")
SIDES = ((1, "L"), (-1, "R"))
STRIDE, PERIOD, STANCE = 1.14, 1.0, .60


def sections(r, bone, rows, axis="z", n=16, shade=.0):
    """Fixed section planes retain the shoulder line and flat hoof soles.

    Each row specifies centre, radii, colour and an optional neighbouring
    joint and blend. Use an inclined profile plane for the face.
    """
    pts, colours, binds, tri = [], [], [], []
    up = np.array({"z": (0,1,0), "y": (0,0,-1), "face": (0,.786,.618)}[axis])
    for j, (x, y, z, width, depth, colour, *link) in enumerate(rows):
        for i in range(n):
            angle = tau*i/n
            a, b = cos(angle), sin(angle)
            point = np.array([x + width*a, y, z]) + up*(b*depth)
            tint = linear(colour)
            if axis == "z":
                if b > .63:
                    tint = tint*(1.-.61*(b-.63))
                if b < -.68:
                    tint = tint*(1.+(b+.68)*1.95) + linear("f4b770")*(-.68-b)*1.55
            elif axis == "face" and j < 6 and b > .84:
                # A slightly off-centre white blaze recedes above the muzzle.
                if abs(a - .075) < (.21 if j in (2,3) else .33):
                    tint = linear(LINEN)
            pts.append(point)
            colours.append(tint * (1.-.33*shade + .33*shade*b))
            binds.append(link)
            if j:
                k = n*(j-1) + i
                nxt = n*(j-1) + (i+1)%n
                tri.extend(((k,nxt,nxt+n), (k,nxt+n,k+n)))
    end = n*(len(rows)-1)
    for i in range(1,n-1):
        tri.extend(((0,i+1,i), (end,end+i,end+i+1)))
    surface(r, bone, pts, tri, np.array(colours))
    # Smooth hand-painted skin weights around each joint. Different rows can
    # blend with different neighbours in a single uninterrupted mesh.
    _, _, _, joints, weights, _ = r.parts["Pigment"][-1]
    ids = list(r.bind)
    for i, link in enumerate(binds):
        if link:
            if len(link) == 3:
                owner, other, w = link
                joints[i,0] = ids.index(owner)
            else:
                other, w = link
            joints[i,1] = ids.index(other)
            weights[i,:2] = 1.-w,w


def skeleton(r):
    r.joint("Body", (0,1.005,0))
    r.joint("Neck", (0,1.098,.386), "Body")
    r.joint("Head", (0,1.606,.829), "Neck")
    r.joint("Crest", (0,1.489,.527), "Neck")
    r.joint("Forelock", (0,1.748,.91), "Head")
    r.joint("Tail", (0,1.178,-.733), "Body")
    r.joint("Brush", (0,.85,-.968), "Tail")
    for s, suffix in SIDES:
        r.joint("Ear"+suffix, (s*.079,1.713,.86), "Head")
        for front in (True,False):
            k = ("Fore" if front else "Hind")+suffix
            x = s*(.173 if front else .178)
            r.joint(k, (x,1.032,.45) if front else (x,1.065,-.518), "Body")
            r.joint(k+"Knee", (x,.51,.51) if front else (x,.515,-.692), k)
            r.joint(k+"Hoof", (x,.165,.424) if front else (x,.165,-.595), k+"Knee")
    r.sockets["Seat1"] = ("Body",np.array((0,1.281,-.033)))


def torso(r):
    sections(r, "Body", [
        (0,1.036,-.803,.073,.102,RUSSET),
        (0,1.014,-.752,.178,.211,CHESTNUT),
        (0,1.012,-.649,.263,.277,COPPER),
        (0,1.008,-.504,.313,.309,COPPER),
        (0,1.005,-.398,.313,.294,CHESTNUT),
        (0,.982,-.275,.301,.286,CHESTNUT),
        (0,.949,-.12,.314,.303,COPPER),
        (0,.943,.015,.327,.321,COPPER),
        (0,.955,.178,.332,.338,COPPER),
        (0,.982,.32,.308,.342,CHESTNUT),
        (0,.981,.445,.284,.329,CHESTNUT),
        (0,.980,.553,.25,.286,CHESTNUT),
        (0,.991,.64,.193,.206,CHESTNUT),
        (0,.999,.701,.080,.110,RUSSET),
    ],n=28,shade=.56)
    sections(r, "Neck", [
        (0,.873,.464,.154,.139,RUSSET,"Body",1.),
        (0,1.005,.452,.204,.241,CHESTNUT,"Body",.92),
        (0,1.123,.463,.222,.264,CHESTNUT,"Body",.68),
        (0,1.249,.476,.211,.251,COPPER,"Body",.31),
        (0,1.347,.530,.177,.234,COPPER),
        (0,1.456,.601,.159,.219,COPPER),
        (0,1.566,.695,.143,.186,CHESTNUT),
        (0,1.643,.766,.130,.156,CHESTNUT,"Head",.2),
        (0,1.69,.815,.112,.121,CHESTNUT,"Head",.6),
        (0,1.714,.846,.084,.085,RUSSET,"Head",1.),
    ], "y",24,.35)


def face(r):
    sections(r, "Head", [
        (0,1.661,.817,.092,.057,RUSSET),
        (0,1.653,.879,.145,.116,CHESTNUT),
        (0,1.592,.913,.171,.179,COPPER),
        (0,1.534,.970,.178,.189,COPPER),
        (0,1.476,1.037,.156,.153,COPPER),
        (0,1.441,1.108,.122,.115,CHESTNUT),
        (0,1.398,1.168,.109,.098,LINEN),
        (0,1.359,1.227,.123,.119,CREAM),
        (0,1.321,1.278,.121,.112,LINEN),
        (0,1.300,1.309,.098,.086,ROSE),
        (0,1.290,1.319,.072,.054,"a75f55"),
    ], "face",24,.55)
    for s, k in SIDES:
        # Rounded masseter, high brow and dark almond eye, amber iris and glint.
        oval(r,"Head",(s*.093,1.477,.943),(.086,.126,.112),CHESTNUT,12)
        oval(r,"Head",(s*.117,1.583,1.040),(.046,.055,.051),CHESTNUT,12)
        oval(r,"Head",(s*.136,1.580,1.051),(.031,.040,.038),INK,14,mat="Glass")
        oval(r,"Head",(s*.156,1.576,1.063),(.013,.029,.026),"975128",12,mat="Glass")
        oval(r,"Head",(s*.160,1.581,1.069),(.011,.026,.021),"1c1323",12,mat="Glass")
        oval(r,"Head",(s*.167,1.594,1.076),(.005,.007,.007),"fff3d4",8)
        loft(r,"Head",[(s*.147,1.617,1.091,.006,.003),
                       (s*.149,1.625,1.058,.014,.010),
                       (s*.163,1.616,1.021,.009,.007),
                       (s*.161,1.599,.992,.002,.003)], [HONEY,COPPER,RUSSET,RUSSET],8)
        loft(r,"Head",[(s*.073,1.346,1.317,.009,.009),
                       (s*.082,1.361,1.307,.030,.023),
                       (s*.090,1.379,1.298,.028,.021),
                       (s*.100,1.398,1.276,.009,.008)], [ROSE,INK,INK,"632f32"],10)
        # Follow the angled muzzle planes around to the lower lip.
        lip = []
        for y,z,w,h,ang,rad in ((1.359,1.227,.123,.119,-.52,.002),
                                (1.321,1.278,.121,.112,-.69,.0045),
                                (1.300,1.309,.098,.086,-.71,.0055),
                                (1.290,1.319,.072,.054,-.62,.005),
                                (1.290,1.319,0,.054,-.62,.004)):
            lip.append((s*w*cos(ang), y+.786*h*sin(ang),z+.618*h*sin(ang),rad,rad))
        loft(r,"Head",lip, "6c3540",8,axis=(0,1,0))
        for j in range(3):
            oval(r,"Head",(s*(.164-.005*j),1.526-.010*j,1.036-.018*j),
                 (.008,.006,.009),LINEN,6)
        ear="Ear"+k
        sections(r,ear,[
            (s*.079,1.674,.854,.034,.035,RUSSET),
            (s*.092,1.734,.851,.048,.048,CHESTNUT),
            (s*.106,1.809,.864,.053,.045,COPPER),
            (s*.119,1.873,.896,.034,.028,PLUM),
            (s*.122,1.915,.913,.009,.008,DARK)],"y",12)
        sections(r,ear,[
            (s*.100,1.755,.896,.015,.006,PLUM),
            (s*.106,1.809,.905,.036,.012,ROSE),
            (s*.119,1.873,.921,.020,.008,PLUM),
            (s*.121,1.899,.926,.004,.003,DARK)],"y",9)


def legs(r):
    for s, suffix in SIDES:
        for front in (True,False):
            k = ("Fore" if front else "Hind")+suffix
            knee, hoof = k+"Knee", k+"Hoof"
            x, _, f = r.bind[hoof]
            # The coronet slopes into the toe. Soles lie on one ground plane.
            sections(r,hoof,[
                (x,.00,f+.031,.069,.089,INK),
                (x,.018,f+.031,.073,.092,HOOF),
                (x,.087,f+.017,.063,.071,"67515a"),
                (x,.094,f+.011,.063,.069,INK),
                (x,.114,f+.009,.067,.072,LINEN),
                (x,.145,f-.003,.053,.054,CREAM),
                (x,.177,f-.007,.049,.051,LINEN,knee,.4),
                (x,.192,f+.003,.029,.037,LINEN,knee,.74),
            ],"y",14,.38)
            blaze = .115 if (s==1)==front else .025
            upper = ([
                (.595,.499,.049,.058,PLUM,.079),
                (.663,.481,.062,.075,RUSSET,.02),
                (.767,.430,.081,.106,CHESTNUT,.0),
                (.822,.404,.103,.155,CHESTNUT,.0),
                (.928,.424,.128,.202,CHESTNUT,-.24),
                (1.061,.446,.120,.195,COPPER,-.57),
                (1.178,.418,.090,.145,CHESTNUT,-.92),
                (1.225,.392,.044,.058,CHESTNUT,-1.)
            ] if front else [
                (.595,-.640,.066,.094,PLUM,.073),
                (.681,-.555,.088,.155,RUSSET,.02),
                (.777,-.493,.126,.216,CHESTNUT,.0),
                (.877,-.513,.139,.242,CHESTNUT,-.11),
                (1.005,-.541,.149,.246,COPPER,-.33),
                (1.106,-.543,.136,.217,COPPER,-.65),
                (1.222,-.535,.087,.164,COPPER,-.93),
                (1.266,-.524,.043,.09,CHESTNUT,-1.)])
            shin = .502 if front else -.692
            row = [(x,.137,f,.036,.035,LINEN,hoof,1.),
                   (x,.172,f-.009,.061,.071,LINEN,knee,hoof,.57),
                   (x,.214,f+.011*(1 if front else -1),.052,.054,LINEN,knee,hoof,.16),
                   (x,.24+blaze,f+(.24+blaze-.165)*(shin-f)/.34,.038,.046,CREAM,knee,1.),
                   (x,.261+blaze,f+(.261+blaze-.165)*(shin-f)/.34,.039,.044,PLUM,knee,1.),
                   (x,.434,shin,.044,.051,PLUM,knee,.96),
                   (x,.503,shin,.060,.072,PLUM,knee,.56),
                   (x,.55,shin,.056,.073,PLUM,knee,.23)]
            for y,z,w,h,col,amt in upper:
                row.append((x,y,z,w,h,col,"Body" if amt < 0 else knee,abs(amt)))
            sections(r,k,row,"y",14,.20)


def hair(r):
    # Fall to the animal's left at the poll. Alternate with cropped right
    # tufts around the withers. No symmetry modifier on the crest.
    for j in range(13):
        t = j/12
        h = 1.286 + .473*sin(t*pi/2)
        f = .257 + .594*t
        side = -1 if j in (0,1,4,8) else 1
        length = (.193+.122*(j % 4)/3) * (1 if side==1 else .81)
        breadth = .219 - .091*t
        sweep = -.063 + .043*sin(1.71*j)
        mid = MANE[1+(j % 4 == 2)]
        end = MANE[2+(j % 4 == 2)]
        loft(r,"Crest",[
            (0,h-.091,f+.068,.048,.045),
            (side*.022,h-.026,f+.026,.092,.073),
            (side*.048,h+.028,f-.023,.078,.068),
            (side*breadth*.70,h-.009,f-.014,.073,.051),
            (side*breadth*1.02,h-length*.36,f+.005,.059,.046),
            (side*breadth*1.21,h-length*.74,f+.5*sweep,.042,.030),
            (side*breadth*1.37,h-length,f+1.6*sweep,.003,.003)],
            [DARK,DARK,mid,mid,end,mid,DARK],9,axis=(0,0,1),
            blend=("Neck",[1.,.95,.87,.66,.42,.18,0]),bevel=.12)
        # Fine flyaways follow the dominant crest, tracing its silhouette.
        if j in (2,3,5,7,9,10,12):
            loft(r,"Crest",[
                (side*.037,h+.042,f-.021,.011,.014),
                (side*breadth*.64,h+.039,f-.006,.029,.014),
                (side*breadth*.98,h-length*.12,f+.020,.027,.014),
                (side*breadth*1.24,h-length*.49,f+.030,.023,.013),
                (side*breadth*1.45,h-length*.82,f,.015,.010),
                (side*breadth*1.44,h-length*1.11,f-.063,.003,.002)],
                [MANE[1],MANE[2],MANE[3],MANE[2],MANE[1],MANE[0]],7,axis=(0,0,1),
                blend=("Neck",[1.,.87,.60,.36,.19,0]))
    for j, s in enumerate((1,-1,1,-1,1)):
        x = -.04 + .024*j
        length = .119+.025*(j%3)
        loft(r,"Forelock",[
            (x,1.685,.851,.025,.030),
            (x,1.745,.904,.052,.050),
            (x+s*.015,1.746,.974,.044,.046),
            (x+s*.034,1.718,1.028,.045,.026),
            (x+s*.056,1.744-length*.73,1.093,.025,.020),
            (x+s*.013,1.744-length,1.133,.004,.004)],
            [DARK,MANE[j%3],MANE[(j%2)+1],MANE[(j%3)+1],MANE[2],DARK],8,
            blend=("Head",[1,.86,.54,.32,.11,0]))
    # Full tail, with a second hinge for the trailing brush.
    for j in range(9):
        a = tau*j/9
        x, f = .101*cos(a), .10*sin(a)
        h = .173+.13*(j%4)/3
        loft(r, "Tail", [
            (0,1.155,-.661,.055,.064),
            (x*.46,1.193,-.775+f*.43,.065,.060),
            (x*.68,1.129,-.883+f*.57,.074,.068),
            (x*.71,.993,-.949+f*.72,.069,.074),
            (x*.79,.768,-.971+f*.84,.074,.071),
            (x*.89,.570,-1.041+f*.91,.068,.071),
            (x*1.1,.414,-1.14+f,.050,.054),
            (x*1.19,h+.061,-1.211+f,.028,.030),
            (x*1.14,h,-1.224+f,.004,.004)],
            [RUSSET,MANE[0],MANE[1],MANE[j%2],MANE[1+j%2],MANE[1+j%3],
             MANE[1+j%3],MANE[2+j%3],MANE[1+j%2]],9,bevel=.16,
            blend=("Brush",[0,0,.03,.18,.51,.85,1,1,1]))


def walk(r, u, p):
    # Lateral sequence, with overlapping support. Each shoulder and hip
    # follows the hoof slightly, then the knee or hock solves the remainder.
    sink = .046 + .005*cos(2*tau*u)
    p.shift("Body",0,-sink,0)
    for k, phase in (("HindL",0.),("ForeL",.25),("HindR",.50),("ForeR",.75)):
        t = (u-phase)%1
        swing = max(0.,(t-STANCE)/(1-STANCE))
        reach = STRIDE*(.5*STANCE-t+swing**2*(3.-2*swing))
        lift = (.102 if k.startswith("Hind") else .131)*sin(pi*swing)**2
        slide = .27*reach
        p.shift(k,0,0,slide)
        y1,z1 = r.local(k+"Knee")[1:]
        y2,z2 = r.local(k+"Hoof")[1:]
        a, b = hypot(y1,z1), hypot(y2,z2)
        y, z = y1+y2+sink+lift, z1+z2+reach-slide
        c = (y*y+z*z-a*a-b*b)/(2*a*b)
        assert abs(c) < 1., (k,t,c)
        flex = acos(c) * (-1 if k.startswith("Fore") else 1)
        slope = atan2(z,-y) - atan2(b*sin(flex), a+b*cos(flex))
        high = atan2(z1,-y1)-slope
        low = atan2(z2,-y2)-slope-flex
        toe = .20*sin(tau*swing)*sin(pi*swing)
        p.turn(k,high)
        p.turn(k+"Knee",low-high)
        p.turn(k+"Hoof",toe-low)


def pose(r,u,action):
    p = Pose()
    t = tau*u
    listen = sin(pi*u)**4 if action=="Listen" else 0
    moving = 1 if action=="Walk" else 0
    startle = max(0.,sin(t-.46))**6
    p.turn("Neck",.022*sin(t)+.066*moving*sin(2*t-.3)-.14*listen,
           .032*sin(t-.3)+.196*listen)
    p.turn("Head",.047*sin(2*t-.3)-.023*moving*sin(2*t)+.087*listen,
           .029*cos(t)+.29*listen,-.038*sin(t)-.132*listen)
    p.turn("Crest",.040*sin(2*t-.71),.024*sin(t),.086*sin(t+.52))
    p.turn("Forelock",.066*sin(2*t-.92),.031*cos(t),.092*cos(t-.26))
    release = max(0.,sin(t-.89))**6
    p.turn("Tail",-.054+.051*cos(2*t-.56),.086*sin(t),.131*cos(t)+.158*startle)
    p.turn("Brush",.093*cos(2*t-1.42),.155*sin(t-.61),.155*cos(t-.79)+.139*release)
    for s,k in SIDES:
        flick = max(0.,sin(t+s*.88))**18
        p.turn("Ear"+k,.06*sin(2*t+s) - .32*flick,
               .46*s*flick + .5*listen, -.26*s*flick+s*.17*listen)
    if action=="Walk":
        walk(r,u,p)
    return p


def build():
    r=Rig("Gallopenny")
    skeleton(r)
    torso(r)
    face(r)
    legs(r)
    hair(r)
    r.clip("Idle",4.,lambda u:pose(r,u,"Idle"))
    r.clip("Listen",2.5,lambda u:pose(r,u,"Listen"))
    r.clip("Walk",PERIOD,lambda u:pose(r,u,"Walk"),
           rate=60,stride_m=STRIDE,stance_fraction=STANCE)
    r.save()


if __name__=="__main__":
    build()
