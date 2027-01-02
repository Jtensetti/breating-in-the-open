"""Anatomy for the interim rescue study and the adult women of the first collection."""
from math import *
from mathutils import Vector as V
import form
import bird_women as f
import bear_men as b
from bear_men import shape, pipe, orb, on, section
from bear_dress import SIDES, sheet, petal, cord, bloom
from fox_men import Panels
from bird_women import box,spot,stroke,feather,TOES,STEP,UPPER,LOWER,NECK,GAZE,BILL
from bird_men import barred

IDS=('S106','611','621','631','641')
HIP=(475,472,476,472,470)
KNEE=(294,259,283,249,295)
ANKLE=(159,83,166,96,185)
STANCE=(66,63,69,67,54)
EYE=(830,829,823,835,839)
WAIST=(548,)*5
UNIT=tuple(h/892 for h in (1.989,1.871,1.931,1.724,1.999))
GOLD='e2ab52'
STRAW='ffce73'
INK='1f1923'
INDIGO='212645'
CREAM='fff1d2'
IVORY='f8e6d3'
FLAX='ceb095'
RUST='9e4023'
COPPER='cc7440'
RUBY='ac1721'
PLUM='522942'
COAL='373139'
SLATE='564f57'
AUBURN='844121'
LEATHER='754b31'
CHAR='413035'
SCARLET='b4201e'
DARK_RED='811b18'
PEACH='dc9275'
BLUE='1f5ab5'
MOSS='315544'
WHEAT='d49730'
TEAL='2c7378'
NAVY='24263d'
TAIL=['Tail fan '+str(j) for j in (-1,0,1)]
FANS=['fan '+str(j) for j in range(5)]
FLIGHT=[
    ('413439','7f6d63',IVORY,'fbe9d8','edd9c4','fff0d9'),
    ('393344','61576a','867988','a0969f','564f65','696479'),
    ('302b32','42353b','cdafa2','e6c6b0','b3a19b','d7bfb4'),
    ('453231','70513c','ad9e2f','e3ba32','938824','cdbb31'),
    ('2c2b36','585766','bea49b','e9cdae','827887','b7a29e')]


def body(k):
    jacket=f.body(0)
    dye=(COAL,SCARLET,MOSS,'464322',NAVY)[k]
    base=(IVORY,'bb9171',FLAX,'fbdfad',IVORY)[k]
    paint={'43383c':dye,'30272d':dye,f.INK:base,'935d31':(PEACH,FLAX,GOLD,RUST,FLAX)[k]}
    verts,faces,colors,_=form._parts[UPPER]
    for i,c in enumerate(colors):
        colors[i]=paint.get(c,c)
        if k==1 and i<240 and i%2==i//24%2:colors[i]='9e241c'
    return jacket


def toes(k):
    scale=('745549','ce7820','af7951','875538','56403a')[k]
    shade=('907769','ffc559','d4a47f','b48c69','81675a')[k]
    for s,side in SIDES:
        stance=STANCE[k]
        for j,(dx,y) in enumerate(STEP):
            section(side+' '+TOES[j])
            p=V((s*stance,4,21))
            v=V((s*dx,y,0))
            path=[p+a*v+V((0,0,h)) for a,h in ((0,0),(.23,-4),(.42,-10),(.62,-11),
                                               (.74,-11),(.84,-8),(1,-11))]
            pipe(path,[10,9,8,7,8,7,5],scale,7)
            pipe([p+.84*v+V((0,0,-6)),p+v+V((0,0,-8)),p+1.09*v+V((0,0,-12)),
                  p+1.14*v+V((0,0,-20.56))],[5,5,3,.48],INK,6)
            for t in (.52,):
                pipe([p+t*v+V((0,0,-8)),p+(t+.034)*v+V((0,0,-8))],7.83,shade,5)
    return scale,shade


def lower(k):
    scale,shade=toes(k)
    shell=Panels()
    hip,knee,ankle,stance=HIP[k],KNEE[k],ANKLE[k],STANCE[k]
    pants=('443235','493831','70462e','946b36','3e3236')[k]
    width=(88,106,92,104,89)[k]
    inner=hip-65
    prev=None
    for z,w,d in [(hip-44,width,64),(hip-22,width*.98,66),(hip+8,width*.9,61),
                  (hip+26,width*.82,52),(WAIST[k]-11,55,46)]:
        row=shell.loop(b.xyz((w*sin(tau*j/24),3-d*cos(tau*j/24),z)) for j in range(24))
        if prev is None:hem=row
        else:shell.join(prev,row,pants)
        prev=row
    shell.face(row,pants)
    inseam=shell.loop(map(b.xyz,[(0,40,inner+4),(0,0,inner),(0,-38,inner+4)]))
    profile=[
        [(169,17,18),(190,20,20),(225,24,26),(260,25,26),(282,26,28),(294,27,30),
         (306,28,30),(326,31,34),(353,37,42),(379,40,47),(405,42,52)],
        [(103,21,24),(147,24,27),(159,35,38),(183,48,53),(213,45,46),(245,39,42),
         (259,42,45),(273,45,51),(299,56,60),(325,58,66),(366,57,65),(403,50,59)],
        [(161,17,19),(177,22,22),(197,24,26),(235,28,31),(269,29,30),(283,30,30),
         (295,29,32),(333,33,36),(362,38,44),(407,43,51)],
        [(113,22,26),(128,34,36),(151,58,63),(177,65,68),(207,67,69),(236,66,71),
         (249,67,72),(262,67,72),(291,68,70),(327,67,69),(357,60,65),(404,50,59)],
        [(184,22,23),(197,28,28),(213,31,33),(237,34,36),(279,35,38),(295,36,37),
         (309,36,41),(334,35,40),(366,35,40),(403,40,48)]
    ][k]
    for s,side in SIDES:
        prev=[hem[s*j] for j in range(13)]+inseam
        rows=[(10,11,14),(21,17,19),(32,13,16),(40,11,13)]
        rows+=[(h,10+1.5*cos(h*.064),12+1.5*cos(h*.064)) for h in range(50,ankle-17,9)]
        rows+=[(ankle-14,12,15),(ankle-5,15,17),(ankle+3,16,18),(ankle+13,13,16)]
        rows=[r for r in rows if r[0]<profile[0][0]]+profile
        rows.sort()
        for i in reversed(range(len(rows))):
            z,w,d=rows[i]
            bag=k in (1,3) and z>=profile[0][0]
            x=stance+(40-stance)*min(1,max(0,(z-knee)/(hip-knee)))
            y=4+9*exp(-((z-ankle)/32)**2)-11*exp(-((z-knee)/58)**2)
            def point(a):
                r=1+(.091 if bag else .015)*sin(6*a+z*.059)
                return b.xyz((s*max(1.5,x+w*r*sin(a)),y-d*r*cos(a),z))
            row=shell.loop(point(tau*(j-2)/16) for j in range(16))
            shell.join(prev,row,pants if z>=profile[0][0] else scale if i%2 else shade)
            prev=row
        shell.face(row,scale)
    section(LOWER)
    shell.emit()


def wings(k):
    z=WAIST[k]
    dark,base,vanes,tip,coat,warm=FLIGHT[k]
    for s,side in SIDES:
        section(side+' coverts')
        for j in range(3):
            for i in range(6):
                a=i/5
                x=84+32*a+j*13
                y=-23+a*47
                feather((s*x,y*.74,z+142-j*30-7*a),(s*(x+34+13*a),y*1.56,z+54-j*33-19*a),
                        16,coat if (j+i)%2==0 else warm,tip if j==0 and k<2 else warm,
                        (.7*s,1,0),(s*11,-6,7))
        for j in range(3):
            for i in range(5):
                x=84+19*j+i*8
                y=27+8*cos(.65*i)+4*j
                feather((s*x,y*.72,z+132-41*j-7*i),(s*(x+30),y+9,z+25-61*j-9*i),
                        17,coat if j==0 else warm if j==1 else vanes,base if j==2 and k else None,
                        (s*1,-.28,0),(s*4,11,0))
        for i in range(5):
            section(side+' fan '+str(i))
            a=i/4
            x=164+44*a+(14 if k==3 else 0)
            y=-37+75*a
            for j in range(2):
                start=(s*(134+14*a+10*j),y*.55,z-6-j*12)
                end=(s*(x+7*j),y+9*j,z-206-64*a+12*j+7*sin(13*a))
                axis=(s*.89,1,0)
                bow=(s*(13+5*a),1,0)
                if k in (1,3):
                    barred(start,end,21,axis,bow,[base,dark,FLAX,base,FLAX,base,dark] if k==3 or i==0
                           else [vanes,base,dark,base],3*i)
                else:
                    feather(start,end,22,IVORY if k==0 else base if j else dark,dark,axis,bow)
                feather((s*(111+27*a+12*j),y*.65,z+73-j*31),
                        (s*(x-3+9*j),y+5*j,z-64-46*a-j*17),
                        18,vanes if j else coat,tip if j else vanes,(s*.75,1,0),(s*9,0,0))
    for j in (-1,0,1):
        section(TAIL[j+1])
        for i in range(4):
            a=j+(i-1.5)*.24
            for layer in range(3):
                y=(139,137,198,168,132)[k]+layer*8
                root=(a*18,64+4*layer,z-10)
                length=(302,271,379,409,343)[k]-layer*(44,36,56,59,46)[k]
                end=(a*(52,54,49,46,43)[k],y,z-length+abs(a)*(42,39,52,68,39)[k])
                if k in (1,3):
                    bands=[base,FLAX,dark,FLAX,base,FLAX,dark,FLAX,base]
                    if k==3 and layer==2:bands=[coat,warm,coat,warm,coat]
                    barred(root,end,19,(1,0,0),(4*a,21,8),bands[:9-2*layer])
                else:
                    tones=(dark,IVORY,CREAM) if k!=4 else ('a99791','dabfab',CREAM)
                    peak=(dark if layer==0 and k!=4 else FLAX if k==2 else CREAM)
                    feather(root,end,19,tones[layer],peak,(1,0,0),(4*a,21,8))


def face(k):
    z=EYE[k]
    waist=WAIST[k]
    scale=(.95,1.22,1.08,1.19,1.01)[k]
    dye=(COAL,'383441',IVORY,'907917','373845')[k]
    plumage=(IVORY,'efc491',CREAM,'f1cc86','d1baaa')[k]
    section(NECK)
    rows=[(waist+144,29,30,0,-1),(waist+166,32,31,0,1),(waist+184,29,30,0,1),
          (waist+202,24,25,0,3),(z-68,22,25,0,4),(z-46,23,26,0,4),(z-33,29,35,0,-2)]
    rows+=[(z+h,w*scale,d*scale,0,y) for h,w,d,y in
           [(-21,37,42,-5),(-8,39,44,-6),(3,39,45,-6),(15,37,42,-4),
            (25,34,37,-3),(34,27,28,-1),(40,16,19,1),(42,6,9,3)]]
    shape(rows,lambda i,j:dye if i>8 or i>5 and min(j,21-j)>6 else
          IVORY if i>5 and min(j,21-j)<5 else plumage,22)
    section('Nape feathers')
    for s,side in SIDES:
        for i in range(7):
            a=s*(.25+.41*i)
            feather(spot(rows,a,z-11),spot(rows,a,z-54+8*cos(i),7),
                    10,plumage if i<3 and k!=1 else RUBY if k==3 and i in (2,3) else dye,
                    None,(cos(a),sin(a),0),(.9*sin(a),-6*cos(a),0))
            feather(spot(rows,a,z-53),spot(rows,a,z-102+4*sin(3*i),5),8,
                    plumage if i%2 else (CREAM,'cf9765',IVORY,'eed3a5','b0978c')[k],
                    None,(cos(a),sin(a),0),(4*sin(a),-4*cos(a),2))
    section(BILL)
    beak=[
        [(30,15,-9,10),(47,15,-7,11),(66,12,-10,8),(89,10,-16,7),(109,7,-24,5),(122,4,-33,3),(130,.4,-41,.4)],
        [(35,18,-7,16),(50,20,-8,17),(64,17,-10,15),(75,14,-16,13),(81,10,-23,10),(82,5,-32,7),(78,1,-41,1)],
        [(30,16,-7,15),(47,17,-9,16),(61,15,-11,15),(74,12,-15,11),(82,8,-22,9),(84,4,-30,6),(81,1,-38,1)],
        [(32,15,-10,12),(48,16,-11,11),(68,13,-12,9),(94,9,-14,8),(119,6,-17,5),(137,4,-21,3),(148,.5,-25,.5)],
        [(31,14,-8,13),(48,14,-11,11),(71,11,-14,10),(98,10,-18,8),(127,7,-24,6),(150,4,-30,4),(167,.4,-35,.5)]
    ][k]
    bills=('97745c','463b3b','53464a','67534b','d87a1e')
    b.skin([[(w*sin(tau*j/14),-y,z+h+d*cos(tau*j/14)) for j in range(14)]
             for y,w,h,d in beak],lambda i,j:INK if j in (3,10) else
             (GOLD if k in (1,2,4) else '573833') if j in (4,5,6,7,8,9) else bills[k])
    for s,side in SIDES:
        section(BILL)
        orb((s*9,-59,z+(1,4,3,-2,-4)[k]),(2,5,1.8),INK,7,4,(.2,0,0))
        section(GAZE)
        x=24*scale
        y=-4-35*scale
        for dx,dy,dz,r,c,n,m in [(0,1,1,12,'d44416' if k==2 else '412d25',10,6),
                (.3,-4,.3,10,INK,9,5),(1,-7,0,7.8,('e58321','ffbf18','f77d16','efac32','dd7917')[k],10,5),
                (1,-10,0,5,'17111e',8,5),(.1,-14,3,1.8,CREAM,6,4)]:
            orb((s*(x+dx),y+dy*.69,z+dz),(r,r*.61,r),c,n,m,(0,0,s*.48))
        pipe([(s*9,y-6,z+6),(s*(x-3),y-3,z+11),(s*(x+9),y+4,z+17),
              (s*(x+15),y+17,z+16)],[2.5,5,4,.9],IVORY if k in (0,2,4) else dye,6)
        for i in range(3):
            feather((s*(x-8+i*5),y-5+i,z+8+i*2),
                    (s*(x+22+i*6),y+15+i*8,z+15+i*3),4,
                    (IVORY,SLATE,COPPER,INK,CREAM)[k],None,(.33*s,0,1),(0,-5,2))


def crest(k):
    section('Crown feathers')
    z=EYE[k]
    for i in range(-5,6):
        x=i*3.1
        feather((x,-36,z+2),(2*x,19,z+50-abs(i)*2),8,
                (SCARLET,SLATE,IVORY,SCARLET,COAL)[k],None,(1,0,0),(0,-15,14))
    for s,side in SIDES:
        for i in range(14):
            h=i/13
            p=V((s*(3+30*h),-16+20*h,z+36-31*h))
            end=V((s*((66,49,83,43,54)[k]*h+8),[108,93,119,76,125][k]+20*sin(h*9),
                   z+(57,36,62,37,43)[k]-(115,59,151,78,143)[k]*h+12*sin(h*25)))
            if k in (2,4) and i%2==0:
                pipe([p.lerp(end,t)+V((s*12,18,40))*sin(pi*t) for t in (0,.25,.5,.75,.9,1)],
                     [2,6,6,4,2,.34],INK,5)
            else:
                feather(p,end,10 if k!=1 else 14,(IVORY,SLATE,CREAM,SCARLET,INK)[k],
                        (CHAR,COAL,SLATE,SCARLET,COAL)[k],(s*(1-h),-.4*h,h),(s*14,4,32))


def start(k):
    b.scale(UNIT[k],1)
    face(k)
    crest(k)
    lower(k)
    wings(k)
    return body(k)
