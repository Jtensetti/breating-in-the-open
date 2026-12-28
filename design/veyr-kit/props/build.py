"""Tools, furniture and goods of Veyr. Blender 4.3.2, metres.

In source coordinates x is forward, y is left and z is up. Joints and
mesh vertices are specified in the same frame and baked relative to parents.
The prop and creature kits share a single GLB exporter and mesh builder.
"""
from math import cos, sin, tau, pi, sqrt
from pathlib import Path
import importlib.util
import sys
from mathutils import Vector as V

OUT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('veyr_geometry', OUT.parent/'fauna'/'build.py')
geo = importlib.util.module_from_spec(spec)
old_flag = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    spec.loader.exec_module(geo)
finally:
    sys.dont_write_bytecode = old_flag
geo.OUT = OUT
SIDES = ((1,'L'),(-1,'R'))
OAK, BEAM, SAWN, MAPLE, WICKER = '894634','59313a','c87946','e7a25b','a75a34'
IRON, BLUE, TIDE, GREEN, GLASS = '30283b','263f66','145366','2a938a','53cfca'
STONE, HEMP, CLOTH, BONE, WHITE = '9c8375','d6a168','e8bf85','f2dfb6','fff8e4'
WINE, TILE, RED, PEACH, SUN = '68283a','c54227','a42d30','f37c4a','f8bb37'
AGED, BRASS, GOLD, EDGE = '774729','bb6a38','efb85b','ffe9a4'


def box(part, col, p, size, bevel=0):
    x,y,z = p
    a,b,c = (q/2 for q in size)
    assert min(a,b,c)>bevel>=0
    rows=[(-c,0),(c,0)]
    if bevel:
        rows=[(-c,bevel),(-c+bevel,0),(c-bevel,0),(c,bevel)]
    part.form(col, [(x,y,z+h,sqrt(2)*(a-s),sqrt(2)*(b-s)) for h,s in rows],4,phase=pi/4)


def turn(part, col, xy, profile, n=16, squash=1):
    part.form(col, [(*xy,z,r,r*squash) for z,r in profile],n)


def trim(part, col, points, radius, sides=6, ratio=1):
    part.tube(col,points,radius,sides,ratio)


def ring(part, col, center, axis, radius, width, n=16):
    # Closed polygonal ring, outward and inner return. Overlap the end caps
    # slightly so the joint sits under the binding or a rivet.
    a,b = [(V((0,1,0)),V((0,0,1))), (V((1,0,0)),V((0,0,1))),
           (V((1,0,0)),V((0,1,0)))][axis]
    p=V(center)
    part.loft([[p+(a*cos(t)+b*sin(t))*(radius+width*cos(u))+a.cross(b)*width*sin(u)
                for u in (tau*j/6 for j in range(6))]
               for t in (tau*i/n-.008 if i==0 else tau*i/n for i in range(n+1))],col)


def fork(part,p,h,col=GOLD,w=.018):
    x,y,z=p
    trim(part,col,[(x,y,z),(x,y,z+.48*h)],w)
    for s,_ in SIDES:
        trim(part,col,[(x,y,z+.43*h),(x,y+.24*h*s,z+.68*h),
                       (x,y+.24*h*s,z+h)],w)


def bread(parent, name, center, scale=1):
    x,y,z=center
    part=parent.joint(name,center)
    def pt(i,j,k):
        return (x+i*scale,y+j*scale,z+k*scale)
    part.form(['9e4228','bc582c','da7c35',MAPLE],[
        (*pt(0,0,h),a*scale,b*scale)
        for h,a,b in [(0,.069,.118),(.023,.1,.152),(.075,.104,.159),
                      (.121,.071,.121),(.137,.03,.072)]],10)
    for i in [-.062,0,.062]:
        trim(part,'ffda89',[pt(-.059,i-.011,.114),pt(-.018,i,.137),
                            pt(.022,i+.012,.137),pt(.059,i+.024,.106)],
             [0,.011*scale,.009*scale,0],5)


def SkyBell(body):
    # Inverted inner skirt. The inspection point belongs to the struck rim.
    turn(body,[GOLD,AGED,TIDE,BLUE,GREEN,TIDE,BLUE,BRASS,GOLD,EDGE,
               GOLD,BLUE,BRASS,GOLD,BLUE,TIDE,'20637d','297b91',
               GREEN,AGED,GOLD,TIDE,'2d6982',BLUE,BRASS,GOLD],(0,0),[
        (.805,0),(.805,.113),(.742,.197),(.642,.235),(.326,.292),
        (.217,.341),(.145,.409),(.104,.469),(.082,.478),(.062,.476),
        (.065,.501),(.101,.501),(.153,.441),(.159,.452),(.179,.45),
        (.187,.414),(.275,.358),(.445,.311),(.679,.28),(.7,.288),
        (.727,.285),(.735,.264),(.82,.211),(.869,.131),(.881,.095),
        (.91,.094),(.91,0)],24)
    ring(body,BRASS,(0,0,.974),0,.113,.034)
    body.joint('Suspension',(0,0,1.05))
    body.joint('Strike',(.454,0,.111))
    for i in range(12):
        t=tau*i/12
        def at(r,h): return r*cos(t),r*sin(t),h
        trim(body,BRASS,[at(.346,.306),at(.312,.44),at(.286,.62)],[0,.012,0],5)
        body.egg(GOLD,at(.314,.44),(.018,.018,.02),6,4)
        body.egg(GOLD,at(.451,.163),(.015,.015,.013),6,4)
    fork(body,(.298,0,.367),.24,GOLD,.016)
    clapper=body.joint('Clapper',(0,0,.795))
    turn(clapper,[IRON,AGED,GOLD,IRON,BRASS],(0,0),
         [(-.096,.033),(-.052,.051),(.01,.082),(.087,.067),(.162,.03),
          (.735,.019),(.746,.052),(.814,.045)],12)
    clapper.joint('Pull',(0,0,-.074))


def FlourSack(body):
    # The upper folds fall out on opposite sides of the binding.
    rings=[]
    for z,a,b in [(0,.118,.181),(.026,.162,.204),(.13,.177,.218),
                    (.36,.151,.199),(.445,.138,.178),(.537,.055,.098),
                    (.556,.044,.085),(.644,.115,.164),(.652,.092,.146),
                    (.58,.028,.052)]:
        row=[]
        for i in range(16):
            t=tau*i/16
            r=1+(.09 if z>.49 else .023)*cos(6*t)
            row.append((a*r*cos(t)-.043*z,b*r*sin(t)+.031*z,
                        z+(.022*sin(3*t) if z>.61 else 0)))
        rings.append(row)
    body.loft(rings,['a15b3d','d6925c','dfaa72','e9bc83',CLOTH,
                     HEMP,CLOTH,WHITE,BEAM])
    for s,_ in SIDES:
        trim(body,WHITE,[(0,s*.188,.014),(-.008,s*.221+.004,.132),
                         (-.014,s*.202+.009,.36),(-.018,s*.178+.014,.445),
                         (-.022,s*.09+.017,.543)],.008)
    turn(body,[WINE,RED,WINE],(-.024,.017),
         [(.524,.069),(.539,.073),(.552,.068),(.56,.061)],12,1.65)
    for s,_ in SIDES:
        trim(body,RED,[(.041,0,.54),(.066,s*.072,.583),(.067,s*.108,.551),
                       (.058,s*.076,.527),(.048,0,.54),(.11,s*.04,.48),
                       (.141,s*.066,.411)],.012)
    body.egg(TILE,(.057,0,.54),(.019,.024,.021))
    # Grain stamp follows the slope of the flour under the linen.
    trim(body,WINE,[(.174,0,.088),(.155,.006,.26),(.14,.011,.384)],.009)
    for i in range(4):
        for s,_ in SIDES:
            z=.14+i*.047
            body.blade('a84932',(.17-i*.006,.006,z),(.149-i*.006,.061*s,z+.069),
                       .019,.49,(1,0,0))
    body.joint('Tie',(-.024,.017,.54))
    body.joint('Spill',(-.025,.018,.651))


def CopperBasin(body):
    turn(body,[AGED,BRASS,GOLD,BRASS,'a34d2c','cd6838','e19048',TIDE,BRASS,
               GOLD,EDGE,GOLD,BRASS,AGED,'a34d2c','984229'],(0,0),
         [(0,.114),(.017,.132),(.03,.132),(.038,.114),(.051,.165),(.083,.218),
          (.167,.276),(.184,.283),(.194,.293),(.206,.294),(.219,.314),(.23,.317),
          (.232,.295),(.218,.279),(.171,.258),(.073,.168),(.034,.083)],20)
    for s,side in SIDES:
        trim(body,AGED,[(.12,s*.224,.137),(.112,s*.312,.209),
                         (.073,s*.363,.242),(-.073,s*.363,.242),
                         (-.112,s*.312,.209),(-.12,s*.224,.137)],.018,8)
        trim(body,GOLD,[(.072,s*.363,.242),(-.072,s*.363,.242)],.019,8)
        for u,_ in SIDES:
            body.egg(GOLD,(u*.12,s*.238,.15),(.023,.021,.029))
        body.joint('Grip'+side,(0,s*.363,.242))
    for i in range(20):
        t=tau*i/20
        body.egg(AGED,(.282*cos(t),.282*sin(t),.185),(.01,.01,.01),5,4)
    water=body.joint('Water',(0,0,.143))
    turn(water,[TIDE,'29888d',GLASS,'54c3bb'],(0,0),
         [(.08,.159),(.157,.247),(.159,.207),(.16,.18),(.159,.122)],20)
    body.joint('Fill',(0,0,.224))


def RoadBasket(body):
    turn(body,[BEAM,WICKER,SAWN,WICKER],(0,0),
         [(0,.128),(.031,.153),(.235,.191),(.247,.176),(.034,.138)],16,1.52)
    for i in range(7):
        z=.045+.028*i
        r=.157+.005*i
        turn(body,[OAK,SAWN if i%2 else MAPLE,HEMP],(0,0),
             [(z-.014,r-.007),(z-.008,r+.003),(z+.009,r+.003),(z+.012,r-.004)],16,1.52)
    for i in range(16):
        t=tau*i/16
        trim(body,IRON if i==2 else WICKER,[(r*cos(t),1.52*r*sin(t),z)
             for r,z in [(.15,.021),(.193,.238)]],.009,5)
    turn(body,[OAK,HEMP,MAPLE],(0,0),
         [(.226,.188),(.231,.205),(.253,.202),(.259,.177)],16,1.52)
    trim(body,BEAM,[(0,.288*cos(t),.226+.291*sin(t)) for t in (i*pi/12 for i in range(13))],.018)
    trim(body,HEMP,[(0,-.074,.506),(0,0,.517),(0,.074,.506)],.021)
    for s,side in SIDES:
        ring(body,AGED,(0,s*.286,.216),1,.034,.008,10)
        body.joint('Cord'+side,(0,s*.286,.216))
    rope=body.joint('Line',(0,.286,.216))
    for i in range(4):
        ring(rope,CLOTH,(.013*i,.309,.139),0,.085,.009,12)
    trim(rope,RED,[(-.015,.277,.225),(.055,.302,.227),(.059,.341,.203)],.014)
    cloth=body.joint('Lining',(.198,0,.247))
    cloth.loft([[(x,y+w,z),(x+d,y+w,z+h),(x+d,y-w,z+h),(x,y-w,z)]
           for x,y,z,d,h,w in [(.075,0,.198,0,.01,.079),(.191,0,.258,.003,.006,.094),
                               (.211,0,.23,.007,0,.099),(.213,.006,.15,.007,0,.093),
                               (.204,.011,.141,.007,0,.089),(.195,.019,.106,.007,0,.081)]],
                [BONE,WHITE,BONE,RED,BONE])
    box(cloth,CLOTH,(0,0,.206),(.243,.363,.04),.015)
    for s,side in SIDES:
        bread(cloth,'Loaf'+side,(.019*s,s*.107,.221),.78)
    body.joint('Carry',(0,0,.518))


def RedLantern(body):
    turn(body,[IRON,AGED,GOLD,WINE,TILE,RED,BRASS,IRON],(0,0),[
        (0,.081),(.017,.094),(.029,.092),(.036,.088),(.058,.067),
        (.074,.063),(.088,.077),(.098,.079),(.101,.051)],12)
    for i in range(4):
        t=tau*(i+.5)/4
        trim(body,AGED,[(r*cos(t),r*sin(t),z)
             for z,r in [(.086,.069),(.129,.099),(.251,.099),(.301,.072)]],.007)
    for z in [.134,.249]:
        ring(body,GOLD,(0,0,z),2,.096,.006,12)
    turn(body,[IRON,BRASS,GOLD,WINE,TILE,RED,TILE,GOLD,IRON,BRASS,RED],(0,0),
         [(.276,.05),(.263,.126),(.273,.123),(.278,.115),(.285,.098),
          (.328,.065),(.337,.046),(.341,.051),(.347,.051),(.372,.036),
          (.376,.048),(.392,.027)],12)
    handle=body.joint('Handle',(0,0,.309))
    for s,side in SIDES:
        trim(handle,GOLD,[(0,.063*s,.309),(0,.104*s,.309)],.016,8)
    trim(handle,IRON,[(0,y,z) for y,z in [(-.095,.309),(-.109,.418),(-.082,.484),
           (-.039,.503),(.039,.503),(.082,.484),(.109,.418),(.095,.309)]],.009)
    trim(handle,SAWN,[(0,-.044,.503),(0,.044,.503)],.013,10)
    turn(body,[BRASS,GOLD,IRON],(0,0),[(.096,.037),(.12,.022),(.127,.019),(.146,.008)])
    flame=body.joint('Flame',(0,0,.137))
    flame.form(['ec4d19','ff9630','ffbd2c','ff7f0c'],[(0,0,.135,.011,.009),
               (0,.003,.153,.032,.031),(0,.001,.184,.04,.034),
               (0,-.01,.203,.027,.02),(0,.006,.251,0,0)],8)
    flame.egg('fff2ab',(.024,0,.169),(.02,.019,.031))
    handle.joint('Grip',(0,0,.503))
    body.joint('Wick',(0,0,.139))


def FerryChair(body):
    for s,side in SIDES:
        for i,col in enumerate([TIDE,'245779',BLUE]):
            y=s*(.057+.114*i)
            box(body,col,(0,y,.453),(.538,.112,.046),.006)
        for k in (-1,1):
            x=k*.205
            y=s*.286
            box(body,BLUE,(x,y,.218),(.061,.062,.436),.005)
            box(body,[AGED,BRASS,GOLD],(x,y,.034),(.068,.073,.068),.007)
            if s==1:
                box(body,SAWN,(x,0,.386),(.047,.646,.085),.004)
        box(body,TIDE,(0,y,.168),(.427,.045,.045),.004)
        box(body,BLUE,(-.229,y,.742),(.057,.066,.562),.008)
        box(body,GOLD,(-.229,y,1.008),(.061,.07,.044),.006)
        body.joint('Carry'+side,(.097,s*.333,.456))
        for z in [.93,.74]:
            body.egg(GOLD,(-.183,y,z),(.009,.013,.013))
    for i in range(-2,3):
        box(body,['215472',BLUE,TIDE][abs(i)],(-.239,.104*i,.706),(.03,.092,.475),.007)
    for z in [.93,.74]:
        box(body,GREEN,(-.207,0,z),(.036,.667,.089),.008)
    box(body,AGED,(-.174,0,.849),(.041,.125,.211),.01)
    fork(body,(-.154,0,.774),.157,GOLD,.012)
    # Salvaged oarlock visible on the left side.
    lock=body.joint('Oarlock',(-.195,.35,.431))
    box(lock,BRASS,(-.195,.34,.422),(.098,.104,.105),.008)
    ring(lock,GOLD,(-.195,.368,.518),1,.057,.014,12)
    lock.joint('Pin',(-.195,.368,.518))
    body.joint('Seat',(.032,0,.476))


def SealedCrate(body):
    for i in range(-2,3):
        for s,_ in SIDES:
            box(body,[MAPLE,SAWN,WICKER][abs(i)],(s*.231,i*.141,.245),(.041,.139,.413),.005)
            box(body,[SAWN,WICKER,MAPLE][abs(i)],(i*.087,s*.347,.245),(.084,.04,.415),.004)
    for s,side in SIDES:
        for x in [-.226,.226]:
            box(body,OAK,(x,s*.341,.244),(.08,.078,.488),.007)
        box(body,AGED,(0,s*.374,.302),(.218,.027,.087),.007)
        trim(body,CLOTH,[(-.08,s*.381,.302),(-.078,s*.441,.266),
                          (.078,s*.441,.266),(.08,s*.381,.302)],.014)
        body.joint('Grip'+side,(0,s*.441,.266))
    box(body,BEAM,(0,0,.04),(.537,.765,.08),.006)
    box(body,OAK,(0,0,.422),(.537,.765,.061),.006)
    lid=body.joint('Lid',(-.259,0,.47))
    for i in range(-2,3):
        box(lid,MAPLE if i%2 else SAWN,(i*.106,0,.491),(.104,.765,.071),.005)
    for s,_ in SIDES:
        box(lid,TIDE,(0,s*.234,.53),(.554,.052,.022),.005)
        box(body,TIDE,(.269,s*.234,.241),(.029,.052,.463),.005)
        for z in [.047,.414]:
            body.egg(GOLD,(.283,s*.234,z),(.009,.014,.014),6,4)
        trim(body,HEMP,[(.257,s*.254,.079),(.28,0,.35),(.274,-s*.246,.474)],.01)
    seal=body.joint('Seal',(.287,0,.35))
    for s,_ in SIDES:
        seal.blade(RED,(.282,0,.34),(.291,s*.058,.186),.023,.21,(1,0,0))
    seal.form([WINE,RED,TILE,RED],[(.266,0,.35,.086,.084),(.295,0,.35,.095,.089),
              (.307,0,.35,.085,.083),(.308,0,.35,.07,.065),(.3,0,.35,.064,.06)],11,'x')
    fork(seal,(.301,0,.308),.085,GOLD,.008)
    seal.joint('BreakPoint',(.308,0,.35))
    body.joint('Cargo',(0,0,.08))


def WindSail(body):
    # A scythe-shaped tensioned kite with a lower clew and hanging telltale.
    turn(body,[AGED,BRASS,IRON,GOLD],(0,0),[(0,.102),(.041,.125),
          (.059,.124),(.088,.064),(.15,.041)],12)
    trim(body,[OAK,SAWN,OAK],[(0,0,.131),(0,0,.89),(0,-.061,1.72),
                             (0,-.234,2.38),(0,-.443,2.764)],[.044,.04,.031,.023,.009])
    edges=[(.361,0,.181),(.528,0,.565),(.762,0,1.017),(1.116,-.021,1.32),
           (1.481,-.049,1.407),(1.803,-.083,1.288),(2.14,-.17,1.081),
           (2.426,-.258,.661),(2.611,-.36,.213),(2.74,-.43,-.311)]
    def at(i,q,offset=0):
        z,a,b=edges[i]
        return (.162*(b-a)*sin(pi*q)+offset,a+(b-a)*q,z)
    sail=body.joint('Canvas',(0,0,.89))
    for k,color in enumerate([RED,SUN,'f3a133',BONE,'ed9a2c',TILE]):
        a,b=k/6,(k+1)/6
        sail.loft([[at(i,a),at(i,b),at(i,b,-.012),at(i,a,-.012)]
                   for i in range(len(edges))],color)
    for k in [0,1,3,5,6]:
        trim(sail,BRASS if k in [0,6] else GOLD,[at(i,k/6) for i in range(len(edges))],.012)
    for i in [3,6]:
        trim(sail,AGED,[at(i,k/6,.006) for k in range(7)],.014)
        sail.egg(GOLD,at(i,1),(.025,.027,.028))
    trim(body,HEMP,[(0,0,.164),at(0,1),at(1,1)],.014)
    trim(body,BRASS,[at(4,1),(0,1.548,1.48),(0,1.594,1.60)],[.024,.018,0])
    trim(body,HEMP,[at(4,1),(0,1.428,.992),(0,1.352,.693)],.009)
    turn(body,[AGED,GOLD,BRASS],(0,1.352),[(.531,0),(.62,.067),(.653,.064),(.705,.017)],8)
    trim(body,TIDE,[(0,-.433,2.742),(-.073,-.692,2.68),(-.041,-.853,2.699),
                   (-.088,-1.123,2.593)],[.024,.058,.042,0],4,.33)
    body.joint('Bearing',(0,0,.105))
    body.joint('Tether',(0,1.352,.53))
    sail.joint('Clamp',at(0,1))


def SurveyPipes(body):
    turn(body,[STONE,'c4a684',BONE,GOLD,AGED,BONE],(0,0),
         [(0,1.13),(.092,1.23),(.164,1.225),(.215,1.183),(.24,1.173),
          (.25,1.112),(.265,1.073)],24)
    ring(body,BRASS,(0,0,.263),2,.917,.019,24)
    ring(body,AGED,(0,0,.265),2,.196,.012,16)
    for j in range(8):
        t=tau*j/8
        k=.918 if j%2==0 else .649
        body.blade(TIDE if j%2==0 else GREEN,(0,0,.264),(k*cos(t),k*sin(t),.265),.082,.27)
        if j%2==0:
            body.egg(BRASS,(cos(t),sin(t),.263),(.043,.043,.012))
    for j,(y,h) in enumerate([(-.696,1.12),(-.224,1.768),(.247,1.526),(.689,.988)]):
        x=-.82+.732*y*y
        pipe=body.joint('Pipe'+str(j+1),(x,y,.265))
        turn(pipe,[STONE,BONE,AGED,GOLD,BRASS,AGED,TIDE,GREEN,TIDE,AGED,
                   'c4773e',BRASS,GOLD,EDGE,AGED,IRON],(x,y),
             [(.255,.193),(.327,.184),(.403,.149),(.431,.134),(.467,.132),
              (.49,.096),(.542,.091),(h-.311,.093),(h-.296,.102),(h-.27,.101),
              (h-.262,.093),(h-.124,.116),(h-.045,.162),(h-.03,.165),
              (h-.02,.184),(h,.176),(h,.129),(h-.266,.052)],12)
        for k in range(j+1):
            ring(pipe,GOLD,(x,y,.566+.032*k),2,.092,.008,12)
        pipe.joint('Mouth'+str(j+1),(x,y,h))
    body.joint('Dial',(0,0,.29))


def AppleStall(body):
    for s,side in SIDES:
        for x in [-.356,.362]:
            box(body,BEAM,(x,s*1.033,.438),(.098,.091,.876),.007)
            box(body,BRASS,(x,s*1.033,.104),(.11,.105,.093),.009)
        box(body,OAK,(-.161,s*1.052,1.499),(.084,.098,2.069),.008)
        trim(body,OAK,[(-.16,s*1.05,1.729),(.483,s*1.05,2.116)],.039)
        body.egg(GOLD,(-.16,s*1.052,2.533),(.065,.065,.09))
        box(body,SAWN,(0,s*1.04,.521),(.739,.069,.132),.009)
    for i in range(7):
        box(body,SAWN if i%2 else WICKER,(.392,-.864+.288*i,.478),(.046,.28,.758),.012)
    box(body,OAK,(0,0,.843),(.939,2.288,.097),.012)
    box(body,BEAM,(.392,0,.157),(.102,2.224,.101),.008)
    canopy=body.joint('Awning',(-.16,0,2.436))
    for i in range(9):
        y=(i-4)*.269
        col=BONE if i%2 else TILE
        canopy.loft([[(x,y+w,z),(x+d,y+w,z-h),(x+d,y-w,z-h),(x,y-w,z)]
                     for x,z,d,h,w in [(-.856,2.058,0,.03,.135),(-.421,2.24,0,.03,.135),
                     (-.162,2.491,0,.034,.135),(.223,2.251,0,.029,.135),
                     (.744,2.112,0,.03,.135),(.779,2.093,-.018,.013,.135),
                     (.783,1.987,-.021,0,.129),(.779,1.92,-.021,0,.09),
                     (.774,1.899,-.021,0,.047)]],col)
        canopy.egg(GOLD,(.783,y,1.966),(.011,.026,.026),6,4)
    for x,z in [(-.16,2.453),(.714,2.078),(-.817,2.029)]:
        trim(body,AGED,[(x,-1.267,z),(x,1.267,z)],.036)
    for i,c in enumerate([RED,'9db740','dd4a23']):
        y=.638*(i-1)
        tray=body.joint('Tray'+str(i+1),(0,y,.891))
        box(tray,BEAM,(.047,y,.908),(.684,.599,.046),.007)
        for s,_ in SIDES:
            box(tray,MAPLE,(.043,y+s*.29,.97),(.671,.034,.128),.006)
            box(tray,SAWN,(.377*s+.043,y,.97),(.091,.596,.116),.004)
        for j in range(12):
            x=.185*(j%3-1)+.047
            yy=y+(.131*(j//3-1.5))
            fruit=tray.joint('Apple'+str(i*12+j+1),(x,yy,.984))
            fruit.form([WINE if i!=1 else '8e9127',c,c],[(x,yy,.926,.032,.029),
                       (x,yy,.982,.061,.063),(x,yy,1.024,.059,.054),
                       (x,yy,1.046,.028,.027)],7)
            if j%2==0:
                fruit.blade('487e48',(x,yy,1.038),(x+.054,yy+.035,1.092),.022,.49)
    for s,side in SIDES:
        body.joint('Hook'+side,(.717,s*1.233,2.079))
    body.joint('Counter',(.456,0,.892))


def BrokenCart(body):
    for i in range(-2,3):
        box(body,SAWN if i%2 else WICKER,(0,i*.207,.621),(1.592,.203,.081),.011)
    for s,side in SIDES:
        y=s*.481
        for z in [.741,.927,1.083]:
            box(body,SAWN if z==.927 else WICKER,(0,y,z),(1.612,.069,.136),.011)
        for x in [-.708,.672]:
            box(body,OAK,(x,y+.043*s,.856),(.088,.082,.644),.007)
            box(body,AGED,(x,y+.043*s,1.137),(.095,.09,.078),.008)
            for z in [.741,1.082]:
                body.egg(GOLD,(x,y+.086*s,z),(.017,.014,.017),6,4)
        trim(body,BEAM,[(-.804,s*.353,.553),(.783,s*.353,.553),
                        (1.533,s*.362,.631),(1.903,s*.308,.689)],[.064,.062,.047,.039])
        trim(body,HEMP,[(1.697,s*.338,.657),(1.873,s*.312,.683)],.046)
        body.joint('Shaft'+side,(1.824,s*.316,.672))
    for z in [.741,.927,1.083]:
        box(body,OAK,(-.732,0,z),(.073,.945,.138),.011)
    trim(body,IRON,[(-.14,-.764,.473),(-.14,.554,.473)],.093,10)
    for i in range(3):
        trim(body,SAWN,[(-.12-.053*i,.518,.478),(-.12-.065*i,.687-i*.036,.514)],
             [.038,0],5)
    box(body,OAK,(-.14,0,.563),(.132,.99,.088),.006)
    body.joint('Axle',(-.14,.677,.473))
    body.joint('Bed',(0,0,.662))
    # A stone, roughly squared, braces the carriage after the break.
    turn(body,[STONE,'a58176','ca9a7e'],(.133,.345),
         [(0,.18),(.247,.163),(.529,.142),(.566,.08)],6)
    for broken in (False,True):
        def p(x,y,z):
            return (.573+x,1.013+z,.108+y) if broken else (-.14+x,-.684+y,.473+z)
        wheel=body.joint('LooseWheel' if broken else 'Wheel',p(0,0,0))
        for col,r,w in [(OAK,.405,.056),(IRON,.458,.019)]:
            ring(wheel,col,p(0,0,0),2 if broken else 1,r,w,16)
        trim(wheel,[AGED,BRASS,BEAM,BRASS], [p(0,y,0) for y in [-.104,-.083,.059,.089,.111]],
             [.085,.119,.105,.076,.073],10)
        for i in range(10):
            t=tau*i/10
            if broken and i==5: continue
            trim(wheel,MAPLE,[p(.064*cos(t),0,.064*sin(t)),
                              p(.395*cos(t),0,.395*sin(t))],[.038,.021])
        if broken: wheel.joint('Hub',p(0,0,.0))


def LongTable(body):
    for i in range(-2,3):
        box(body,[SAWN,WICKER,SAWN][abs(i)],(.183*i,0,.799),(.179,2.875,.084),.009)
    for s,side in SIDES:
        y=.991*s
        box(body,BEAM,(0,y,.702),(.847,.118,.123),.013)
        for u,_ in SIDES:
            box(body,OAK,(u*.308,y,.34),(.126,.126,.68),.009)
            box(body,AGED,(u*.308,y,.053),(.153,.146,.086),.007)
            trim(body,OAK,[(u*.308,y,.332),(u*.311,.533*s,.722)],[.055,.046])
        box(body,BEAM,(0,y,.188),(.782,.102,.107),.01)
        box(body,OAK,(.358*s,0,.723),(.085,2.531,.078),.009)
        body.joint('Carry'+side,(0,s*1.415,.767))
    box(body,BEAM,(0,0,.189),(.081,2.232,.101),.007)
    strip=body.joint('Runner',(0,0,.842))
    strip.loft([[(-w,y,z),(w,y,z),(w,y-d,z-h),(-w,y-d,z-h)]
                for y,z,d,h,w in [(-1.459,.454,-.009,0,.161),(-1.459,.529,-.009,0,.161),
                (-1.459,.566,-.009,0,.161),(-1.459,.81,-.009,0,.161),
                (-1.433,.853,0,.014,.161),(1.433,.853,0,.014,.161),
                (1.459,.81,.009,0,.161),(1.459,.566,.009,0,.161),
                (1.459,.529,.009,0,.161),(1.459,.454,.009,0,.161)]],
               [RED,SUN,TILE,RED,TILE,RED,TILE,SUN,RED])
    for s,_ in SIDES:
        for i in range(-1,2):
            x,y=s*.301,i*.852
            plate=body.joint('Bowl'+str(i+2+(3 if s<0 else 0)),(x,y,.841))
            turn(plate,[AGED,'2d817e',GOLD,BONE],(x,y),[(.839,.055),(.854,.074),
                 (.917,.124),(.921,.114),(.861,.047)],10)
    bread(strip,'Loaf',(0,-.372,.851),1.25)
    jug=strip.joint('Pitcher',(0,.511,.852))
    turn(jug,[TIDE,GREEN,TIDE,BRASS,GOLD,TIDE,'386883',BLUE],(0,.511),
         [(.85,.091),(.903,.125),(1.002,.117),(1.048,.069),
          (1.09,.057),(1.124,.068),(1.149,.066),(1.146,.053),(1.024,.045)],12)
    trim(jug,AGED,[(0,.556,1.088),(0,.676,1.08),(0,.68,.982),(0,.605,.941)],.018)
    body.joint('Serve',(0,0,.854))


if __name__ == '__main__':
    props = [AppleStall, SkyBell, WindSail, RoadBasket, FlourSack, BrokenCart,
             FerryChair, RedLantern, SealedCrate, SurveyPipes, CopperBasin, LongTable]
    selected=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
    names={f.__name__ for f in props}
    if selected-names:
        raise ValueError(f'Unknown props: {sorted(selected-names)}')
    for item in props:
        if not selected or item.__name__ in selected:
            geo.export(item)
