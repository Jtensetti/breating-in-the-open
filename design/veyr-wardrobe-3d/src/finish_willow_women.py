"""Re-cut the original Willowmere women's patterns on the joined adult anatomy.

    blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/finish_willow_women.py -- 111 121 131 141

No study or source scene is saved. The original patterns supply the pack,
hat, coat, gathered skirt, wading wrap and mantle grids below.
"""
from pathlib import Path
from math import *
import importlib
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

sys.path.insert(0,str(Path(__file__).resolve().parent))
import form
import surface
import elf_women as adult
from elf_women import (section, stripe, ball, loft, box, grid, patch, foil, ellipse, pip,
                         belt, buckle, concho, leaf, petals, FLAX, MILK, JADE, INK, HIDE)
from finish_fox import Fox, SIDES, ROOT, rot, ease, mix, chain
from finish_elf_women import FRAME, Elf
from check_elf_women import UPPER, LOWER

VERBS=['ascent','mounted_dance','harvest_spin','reap']
SCALE=[1.78/906,1.82/916,.00196,.002]
FLESH=['995335','b36a42','d69065','955337']
HAIR=['e3d6c6','29191b','97391b','f2e5d6']
TINT=['ada094','46322a','b6532b','c8ac92']
RED='972e24'
GOLD='dba452'
TEAL='2c4232'
WINE='842631'
FLAXEN='efc899'
MOSS='454621'
INDIGO='302f57'
SAFFRON='ef9524'
SLATE='667786'
LINEN='efdbb8'
STEEL=''

def study(name,width,offset=0):
    """Resample the source garment by its construction loops."""
    vs=patterns[name][0]
    return lambda i,j: V(vs[offset+i*width+j])/unit


def braid(path,radii,twists,dark,pale,count=3):
    for j in range(count):
        strand=[]
        for i,p in enumerate(path):
            a=tau*(j/count+twists*i/(len(path)-1))
            strand.append(V(p)+V((radii[i]*sin(a),.62*radii[i]*cos(2*a),0)))
        stripe(strand,[r*.89 for r in radii],pale if j!=1 else dark,5)


def figure(k):
    skin,hair=FLESH[k],HAIR[k]
    adult.face(2)
    del form._parts['Crown']
    for name,(vs,fs,col,sm) in form._parts.items():
        col[:]=[{adult.SKIN[2]:skin,adult.HAIR[2]:hair,adult.DARK[2]:'8c4c30'}.get(c,c) for c in col]
        if name.endswith('long ear'):
            vs[:]=[(x,y*.68,816+(z-816)*.83) for x,y,z in vs]
    section('Crown locks')
    for s,side in adult.SIDES:
        for i in range(5 if k!=1 else 2):
            t=i/5
            path=[(s*2,-43+32*t,874+10*t),(s*19,-44+33*t,875+12*t),
                  (s*42,-27+35*t,857+20*t),(s*45,6+31*t,843+16*t),
                  (s*31,47+11*t,826+20*t),(s*9,58,806+17*t)]
            stripe(path,[5,9,10,9,8,2],hair if i%2 else TINT[k],6)
        if k:
            stripe([(s*29,-41,861),(s*44,-35,836),(s*42,-33,811),(s*48,-30,791),
                    (s*44,-26,768)],[6,5,4,3,.43],hair,5)
    section('Hair knot')
    ball((0,48,808),(42,28,34),hair,11,7)
    if k==1:ball((0,71,807),(36,33,30),hair,10,6)
    bodycol=[RED,TEAL,MOSS,SLATE][k]
    def shade(x,y,z):
        if k==1 and y<0 and abs(x)<.32*(z-614):return skin
        if k==2 and z>651:return skin
        if k==3 and (z<611 or abs(x)<.31*(z-634) and y<0):return skin
        return bodycol
    size=(3,1,2,2)[k]
    swell=[[1.04,1.08,1.13,1.10,1.15,1.22,1.12,1.11,1.19,1.06,1.1,1.18,1.19,1.13,.91,.74,.72,.72,.74],
           [1,.95,1.02,1.06,1.11,1.26,1.18,1.02,1.,1.04,.81,.82,.62,.56,.58,.57,.7,.7,.7],
           [1,1.04,1.56,1.72,1.66,1.52,1.72,1.45,.99,1.04,.69,.79,.60,.59,.56,.55,.7,.7,.7],
           [1.01,1.11,.89,.76,.71,.76,.71,.78,.70,.78,.71,.78,.68,.67,.67,.67,.81,.82,.83]][k]
    rows,seam=adult.blouse(size,bodycol,swell,shade)
    vs,fs,col,_=form._parts[UPPER]
    for n,f in enumerate(fs):
        if max(f)<294:continue
        row=((max(f)-294)//16)%19
        col[n]=[RED,TEAL if row<10 else skin,FLAXEN if 2<=row<=9 else skin,
                SLATE if row<2 else skin][k]
    for s,side in adult.SIDES:
        a=form._parts[side+' hand']
        a[2][:]=[skin]*len(a[2])
    foot=(0,1,2,2)[k]
    legs=adult.feet(foot,RED if not k else skin,('563726','643623','68351c',SLATE)[k],HIDE)
    if k==0:
        vs,fs,col,_=form._parts[LOWER]
        for j,(x,y,z) in enumerate(vs):
            a=ease((161-z)/50)
            vs[j]=(x*(1-.53*a)+copysign(66*.53*a,x),y*(1-.56*a),z)
        for n,f in enumerate(fs):
            x,y,z=sum((V(vs[j]) for j in f),V())/len(f)
            pad=min(f)>=147 and 3<=((max(f)-147)//16)%16<=8 and (f[0]-147)%16 in (15,0,1,2,3,4)
            if pad or (y>24 and z>421):col[n]='433735'
            if z<138:col[n]='8c603c'
    if k in (1,3):
        vs,fs,col,_=form._parts[LOWER]
        if k==1:
            for i,(x,y,z) in enumerate(vs):
                vs[i]=(x,y*(1-.18*ease((z-472)/48)),z)
        for n,f in enumerate(fs):
            if sum(vs[j][2] for j in f)/len(f)>(356 if k==1 else 385):col[n]='54352b' if k==1 else SLATE
    if k>=2:
        for s,side in adult.SIDES:
            section(side+' foot binding')
            for n in (-1,1):
                stripe([(s*(48+20*sin(i*.88*n)),-23*cos(i*.88*n),33+3.46*i)
                        for i in range(18)],2.55,HIDE if k==2 else GOLD,4)
            for i in range(2):
                stripe([(s*32,-36-15*i,29-5*i),(s*52,-41-15*i,43-6*i),
                        (s*78,-42-15*i,25-4*i)],4,HIDE if k==2 else FLAX,5)
            if k==2:
                vs,fs,col,_=form._parts[side+' shoe']
                for n,f in enumerate(fs):
                    x,y,z=sum((V(vs[j]) for j in f),V())/len(f)
                    if y<-27 and z>21:col[n]=skin
    return rows,seam,legs


def runner(body,seam,legs):
    # The pack keeps the eleven canvas rings and six folded flap rings
    # from m111. The high-density cord and stitch detail is redrawn.
    section('Canvas pack')
    faces=patterns['Canvas pack and drawcord'][1]
    start=next(f[0] for f in faces if len(f)==4 and f[2]-f[0]==33 and f[1]-f[0]==1)
    point=study('Canvas pack and drawcord',32,start)
    def adjust(p):
        return p+V((0,1,-9))
    grid([[adjust(point(i,j)) for j in range(0,32,2)] for i in range(11)],'bd905e')
    section('Top flap')
    grid([[adjust(point(i,j)) for j in range(0,32,2)] for i in range(11,17)],'d6b17e')
    for i in (3,11):
        stripe([adjust(point(i,j)) for j in range(0,32,2)],2.9,'925d32',5,True)
    section('Harness Y')
    stripe([(0,141,548),(0,144,607),(0,145,651)],9,'cf8e35',5)
    for s,side in adult.SIDES:
        section('Harness Y')
        stripe([(s*54,39,728),(s*65,91,722),(s*64,124,700),
                (s*44,141,689),(s*8,146,651)],9,'d19539',5)
        stripe([(s*56,137,567),(s*54,139,607),(s*55,137,694)],2,'69482d',5)
        section('Shoulder straps')
        stripe([(s*43,-43,575),(s*51,-53,620),(s*56,-63,662),(s*58,-53,697),
                (s*59,-35,728),(s*58,0,746),(s*53,43,731)],9,'cd8e36',6)
        buckle((s*57,-65,692),16,17,STEEL)
        section(side+' field pocket')
        box((s*93,-28,379),(33,68,94),'8d2a21',7,(.08,s*.07,0))
        box((s*102,-29,411),(21,73,23),'ae3a25',4,(.08,s*.1,.01))
        section(side+' calf wraps')
        stripe([(s*(66+22*sin(i*.81)),-25*cos(i*.81),65+2.6*i)
                for i in range(32)],5.4,'bea076',5)
        section(side+' cuffs')
        for q in (14,16):
            stripe([seam(s,q,j,2) for j in range(16)],3,'673521',5,True)
    section('Chest tie')
    stripe([(-59,-60,693),(0,-79,693),(59,-60,693)],6,'c69859',6)
    for s in (-1,1):
        stripe([(s*40,-50,760),(s*19,-78,696),(0,-95,661)],3,FLAX,5)
    ball((0,-94,663),(12,9,13),JADE,9,6)
    stripe([(0,-95,653),(0,-92,629),(0,-74,603)],[3,7,10],FLAX,7)
    section('Field belt')
    belt(557,69,60,HIDE,GOLD,28)
    buckle((0,-63,557),22,20,STEEL)
    section('Jacket skirt')
    grid([[(w*sin(tau*j/24),-d*cos(tau*j/24),z+8*cos(j*.9))
           for j in range(24)] for z,w,d in ((542,66,59),(519,88,77),(481,109,91),(462,112,95))],
          lambda i,j:'772520' if j%4==0 else RED,cap=False)
    section('Storm collar')
    loft([(721,55,50),(742,61,57),(751,64,61),(762,68,60),(775,66,61),(786,66,62)],RED,24,5,.026)
    for h in (748,775):
        stripe([(65*sin(tau*j/20),-63*cos(tau*j/20),h+5*cos(j*.96)) for j in range(20)],3,'6b2318',5,True)
        for s in (-1,1):pip((s*17,-62,h),4,STEEL)
    section('Silver braid')
    points=[(0,51,838),(0,65,813),(0,87,795),(0,108,783),(0,134,772),
            (0,150,760),(0,154,746),(0,157,727),(0,163,708),(0,168,687),(0,171,664),(0,171,644)]
    braid(points,[13,15,12,11,10,10,10,9,8,7,6,3],2.65,TINT[0],HAIR[0])
    stripe([(0,171,665),(0,172,659)],9,HIDE,6)


def rider(body,seam,legs):
    # Keep both sloping brim surfaces of the study, including the raised front.
    section('Flax hat')
    sample=study('Flax sun hat',64)
    rows=[[sample(i,j)+V((0,0,9)) for j in range(0,64,2)] for i in (0,2,4,6,7,8,10,12,14,15)]
    grid(rows,lambda i,j:'b88147' if i<4 else 'dfbc76',cap=False)
    stripe(rows[5],3,'7c3d20',5,True)
    loft([(871,55,57,0,7),(896,56,56,0,7),(917,39,42,0,6),(924,9,10,0,7)],'dbb874',20)
    section('Ribbon knot')
    for j in (0,1):
        stripe([(58*sin(a),7-59*cos(a),893+8*j+14*cos(a))
                for a in [tau*i/20 for i in range(20)]],6,RED if j else WINE,5,True)
    ball((20,65,880),(13,14,12),RED,8,5)
    section('Rust ribbons')
    for i in (0,1):
        def ribbon(t,u):
            return (20+14*t+8*sin(t*7+i)+u*(9+3*i),66+78*sin(min(1,t*3.4)*pi/2)+4*sin(t*12+u*2)+7*i,
                    884-(209-34*i)*t+(6*u+2*sin(13*u))*t**6)
        rows=[[ribbon(j/14,u) for u in (-1,-.63,.65,1)] for j in range(15)]
        patch(rows,lambda a,b:RED if b==1 else WINE)
        foil([row[-1] for row in rows],1.45,'d36344')
    section('Crossed lapels')
    for s,side in adult.SIDES:
        path=[ellipse(body,s*(-.21+.014*i+.0019*i*i),548+10*i,6) for i in range(20)]
        stripe(path,4,'a87c3b',5)
        for i in (6,9,12):
            leaf(path[i],(s*10,3,14),GOLD)
        section(side+' sleeve braid')
        for q in (6,9):
            stripe([seam(s,q,j,2) for j in range(16)],3,RED if q==9 else GOLD,5,True)
        section(side+' boot straps')
        for z in (65,88,189):
            stripe([(s*(56+(25 if z<98 else 38)*sin(a)),6-(31 if z<98 else 41)*cos(a),z+8*sin(a))
                    for a in [tau*j/14 for j in range(14)]],4,HIDE,5,True)
        buckle((s*73,-22,69),8,7,STEEL)
        section('Crossed lapels')
    section('Riding belt')
    belt(549,73,62,'783928',GOLD,33)
    ball((1,-68,550),(25,9,17),STEEL,14,6)
    pip((1,-76,550),7,HIDE)
    section('Green stone')
    stripe([(-28,-28,755),(0,-63,703),(28,-28,755)],3,HIDE,5)
    ball((0,-69,701),(8,7,12),JADE,8,5)
    # The first short grid in the original coat is its vent lining.
    # Take the 57-column panels from the original split coat, keeping both slits.
    fs=patterns['Split dance coat'][1]
    matches=[f[0] for f in fs if len(f)==4 and f[2]-f[0]==58 and f[1]-f[0]==1]
    starts=[i for i in matches if i-1 not in matches and i-2 not in matches]
    assert len(starts)==2,starts
    for (s,side),start in zip(adult.SIDES,starts):
        section(side+' dance coat')
        original=study('Split dance coat',57,start)
        def cloth(i,j):
            x,y,z=original(i,j)
            f=ease((552-z)/106)
            return V((x*(1+.14*f),y*(1+.25*f),z))
        rows=[[cloth(i,j) for j in range(0,57,4)] for i in (0,1,2,4,6,8,11,14,16,18,19,20,21,22,23)]
        patch(rows,lambda i,j:'293b27' if j%5==1 else TEAL)
        for j in (0,14):foil([r[j] for r in rows],2.65,GOLD)
        foil(rows[0],2.5,GOLD)
        def embroidery(i,j):
            return cloth(i,j)+V((s*2.6,11,0))
        foil([embroidery(i,50) for i in range(1,17)],1.9,GOLD)
        for i in (2,4,6,8):leaf(embroidery(i,50),(s*16,0,23),GOLD)
        petals(embroidery(11,50),25,'c74628',True,6)
        petals(embroidery(14,47),11,RED,True,4)
        section(side+' hip cord')
        stripe([(s*25,-63,549),(s*63,-77,493),(s*74,-109,422),(s*81,-125,374)],
               [3,5,3,8],GOLD,5)


def harvest(body,seam,legs):
    # The static skirt's local gather at 0.69 radians stays in the cut.
    section('Wine skirt')
    skirt=study('Wine skirt',126)
    def fit(p):
        x,y,z=p
        f=ease((580-z)/114)
        return V((x*(1+.18*f),y*(1+.21*f),z-35*ease((z-345)/245)))
    rows=[[fit(skirt(i,j)) for j in range(0,126,3)] for i in (0,2,5,8,10,13,16,19,22,26,30,34,38,42,44)]
    grid(rows,lambda i,j:'74232a' if j%5==2 else WINE,cap=False)
    stripe(rows[-1],2,'611a25',4,True)
    section('Left hip knot')
    knot=fit(skirt(19,14))+V((18,-23,0))
    ball(knot,(13,11,12),HIDE,8,5)
    for i in (-1,0,1):
        stripe([knot+V((i*5,-11,6)),knot+V((i*3,-12,-14)),knot+V((i*7,-18,-65))],[3,2,4],GOLD,5)
    section('Harvest apron')
    original=study('Ochre striped apron',57)
    rows=[]
    for i in range(0,31,3):
        row=[]
        for j in range(0,57,2):
            x,y,z=fit(original(i,j))
            row.append((x*1.07,y*1.09-10,z-11*ease((z-491)/58)))
        rows.append(row)
    patch(rows,lambda i,j:'d98b32' if j//2%2 else 'a63829')
    for j in range(28):
        p=V(rows[-1][j])
        foil([p,p+V((sin(j*3),-2,-8))],1.65,GOLD)
    section('Moss binding')
    belt(549,83,74,MOSS,'655636',28)
    for s,side in adult.SIDES:
        for i in range(5):
            z=558+18*i
            foil([ellipse(body,s*.26,z,6),ellipse(body,0,z+8,7),ellipse(body,-s*.26,z+16,6)],2,GOLD)
        for i in range(3):leaf(ellipse(body,s*.62,568+23*i,5),(s*8,2,11),'807038')
        stripe([(s*51,-57,638),(s*51,-57,656),(s*50,-46,701),(s*56,-8,738),
                (s*54,28,728),(s*49,43,680),(s*49,48,641)],6.5,MOSS,6)
        section(side+' gathered cuff')
        for q in (2,9):
            stripe([seam(s,q,j,2) for j in range(16)],5,FLAXEN,6,True)
        section('Moss binding')
    section('Copper fall')
    for j in range(-4,5):
        path=[]
        for i in range(15):
            t=i/14
            path.append((j*(9+7*sin(pi*t))+9*sin(17*t+j*1.64),48+54*sin(pi*t*.68)+10*cos(j*2.7+t*16),
                         862-289*t+13*abs(j)*t))
        stripe(path,[15-13*(i/14)**3 for i in range(15)],HAIR[2] if j%2 else TINT[2],6)
    ball((0,97,777),(9,9,9),JADE,8,5)


def cutter(body,seam,legs):
    section('White plaits')
    for j in (-2,-1,0,1,2):
        ps=[(j*(8+10*sin(t*2.7))+6*sin(t*8+j*2),72+8*cos(j*2)+84*sin(t*pi*.8),
             841-(271-28*abs(j))*t) for t in [i/14 for i in range(15)]]
        braid(ps,[6*(1-.83*(i/14)**3) for i in range(15)],2.8,TINT[3],HAIR[3],2)
    section('Blouse tie')
    for s in (-1,1):
        stripe([(0,-76,630),(s*38,-58,622),(s*60,-17,610)],7,SLATE,6)
        foil([(0,-76,631),(s*24,-81,673),(s*36,-51,717),(s*36,-29,740)],2,FLAX)
        stripe([(0,-70,628),(s*12,-67,612),(s*7,-61,584)],[9,7,1],SLATE,6)
    ball((0,-73,632),(10,9,11),SLATE,8,5)
    stripe([(-32,-26,752),(0,-68,708),(32,-26,752)],3,STEEL,5)
    ball((0,-72,708),(9,7,11),JADE,7,5)
    section('Wading wrap')
    sample=study('Open wading wrap',121)
    rows=[]
    for i in (0,1,3,5,8,11,14,16,18,20,21,22,23):
        row=[]
        for j in range(0,121,3):
            x,y,z=sample(i,j)
            a=ease((534-z)/109)
            row.append((x*(1.09+.13*a),y*(1.15+.28*a),z))
        rows.append(row)
    patch(rows,lambda i,j:'d6c5a5' if j%8==0 else LINEN)
    for j in (0,40):
        stripe([r[j] for r in rows],3,HIDE,5)
        foil([r[j+1 if j==0 else j-1] for r in rows],1.96,'c36529')
    section('Saffron waist')
    loft([(485,94,77),(503,96,78),(534,83,70),(551,75,60)],'cf7221',24,cap=False)
    for n in range(3):
        def weave(i,j):
            a=tau*j/24
            w=98-6*n-6*i
            return (w*sin(a),-.84*w*cos(a),485+23*n+18*i+19*sin(a)*(-1)**n)
        grid([[weave(i,j) for j in range(24)] for i in range(3)],
             lambda i,j:SAFFRON if i else 'd88224',cap=False)
    ball((55,-68,511),(24,17,21),SAFFRON,10,6)
    section('Sash ends')
    for n in range(2):
        def sash(i,j):
            t=i/10
            return (55+19*n+18*t+7*j,-82-55*t-12*sin(pi*t)+4*sin(j*4+t),
                    511-(193-54*n)*t-4*j)
        patch([[sash(i,j) for j in range(-2,3)] for i in range(11)],lambda i,j:GOLD if j==0 else SAFFRON)
    section('Indigo mantle')
    mantle=study('Indigo mantle',41)
    def drape(i,j):
        x,y,z=mantle(i,j)
        f=ease((765-z)/170)
        return V((x*(1+.18*f),y+17*ease((i-12)/9),z))
    rows=[[drape(i,j) for j in range(0,41,4)] for i in range(0,37,2)]
    patch(rows,INDIGO)
    for j in (0,-1):foil([r[j] for r in rows],2.25,FLAX)
    foil(rows[-1],2,FLAX)
    path=[drape(i,34)+V((3,-4 if i<12 else 4,0)) for i in range(0,37,2)]
    foil(path,1.3,FLAX)
    for i in range(2,18):leaf(path[i],(-8 if i%2 else 7,3,12),FLAX,.67)
    # The drawing shows an open hand. The motion brief requires a tool.
    # Curl this working copy round a wooden grip and forge a curved hook.
    hand=form._parts['Right hand'][0]
    for j,(x,y,z) in enumerate(hand):
        if z<410:
            f=ease((410-z)/29)
            hand[j]=(x+14*f,y,410+(z-410)*.24)
    section('Reed sickle')
    stripe([(-155,18,411),(-155,-34,411),(-155,-95,411)],6,HIDE,8)
    stripe([(-155,-82,411),(-155,-101,411)],7,STEEL,8)
    rows=[]
    for i in range(17):
        a=i*2.67/16
        width=9*(1-(i/16)**4)+.4
        rows.append([(-155+s,-98-(61+w)*sin(a),472-(61+w)*cos(a))
                     for w,s in [(width,0),(0,3),(-width,0),(0,-3)]])
    grid(rows,STEEL)


def load(code,k):
    global unit,patterns,STEEL
    unit=SCALE[k]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    importlib.import_module('m'+code).build()
    patterns=form._parts.copy()
    form._parts.clear()
    STEEL=form.mat('Brass and steel','d0ad73',.72,.38)
    (runner,rider,harvest,cutter)[k](*figure(k))
    print('CUT',code,{name:sum(len(f)-2 for f in fs) for name,(_,fs,*_) in form._parts.items()},flush=True)
    for vs,*_ in form._parts.values():
        vs[:]=[tuple(V(p)*unit) for p in vs]
    group=bpy.data.collections.new(code)
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    print('BUDGET',code,sum(len(o.data.loop_triangles) for o in parts),flush=True)
    surface.prepare(parts)
    root=bpy.data.objects.new(code,None)
    root['plate']=code
    from build import names
    root['title']=names[code]
    group.objects.link(root)
    for o in parts:o.parent=root
    bpy.context.view_layer.update()
    return root,parts


class Willow(Elf):
    def __init__(self,code):
        self.plate=code
        k=self.k=int(code[1])-1
        self.unit=SCALE[k]
        self.reach=(140,132,162,162)[k]
        self.stance=(66,56,48,48)[k]
        self.verb=VERBS[k]
        self.root,self.parts=load(code,k)
        data=bpy.data.armatures.new('Willowmere')
        self.rig=bpy.data.objects.new('Willowmere',data)
        self.rig['motion_owner']='baked'
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(key,parent,a,b):
            j=data.edit_bones.new(key)
            j.head,j.tail=V(a)*self.unit,V(b)*self.unit
            if parent:j.parent=data.edit_bones[parent]
            self.points[key]=V(a)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,2,469),(0,0,545))
        bone('spine','hips',(0,0,545),(0,-3,620))
        bone('chest','spine',(0,-3,620),(0,0,721))
        bone('neck','chest',(0,0,721),(0,-4,783))
        bone('head','neck',(0,-4,783),(0,0,863))
        bone('Seat','hips',(0,41,437),(0,41,457))
        for s,d in SIDES:
            shoulder=(s*76,0,702)
            elbow=(s*110,4,596)
            wrist=(s*self.reach,-19,461)
            knee=(s*self.stance,-6,273)
            ankle=(s*self.stance,0,57)
            toe=(s*(self.stance+10),-66,16)
            bone('shoulder'+d,'chest',(s*24,0,710),shoulder)
            bone('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            bone('forearm'+d,'upper_arm'+d,elbow,wrist)
            bone('hand'+d,'forearm'+d,wrist,(s*self.reach,-25,395))
            bone('Grip'+d[1:],'hand'+d,(s*(self.reach-9),-30,413),(s*(self.reach-9),-54,413))
            bone('thigh'+d,'hips',(s*49,2,465),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,toe)
            bone('toe'+d,'foot'+d,toe,(s*(self.stance+16),-94,13))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*40,1,812),(s*67,11,819))
            bone('ear_tip'+d,'ear'+d,(s*67,11,819),(s*105,33,824))

            if k:
                bone('front'+d,'hips',(s*54,-64,540),(s*68,-105,330))
                bone('lower'+d,'front'+d,(s*68,-105,330),(s*78,-132,135))
                bone('back'+d,'hips',(s*43,60,540),(s*68,90,330))
                bone('fall'+d,'back'+d,(s*68,90,330),(s*78,118,135))
        if k==0:
            bone('pack','chest',(0,55,696),(0,91,556))
            bone('jacket','hips',(0,-59,552),(0,-86,462))
        if k==1:
            bone('ribbon','head',(20,66,883),(21,140,782))
            bone('tail','ribbon',(21,140,782),(31,140,668))
        else:
            levels=[(0,53,838),(0,91,783),(0,152,744),(0,161,698),(0,162,641)] if not k else [
                    (0,61,838),(0,97,778),(0,109,709),(0,114,648),(0,119,577)]
            for j in range(4):
                bone('hair%d'%j,'head' if not j else 'hair%d'%(j-1),levels[j],levels[j+1])
        if k==2:bone('pin','hips',(87,-94,415),(87,-94,374))
        if k==3:
            bone('sickle','hand.R',(-155,-34,411),(-155,-98,411))
            bone('mantle','chest',(75,51,707),(81,77,534))
            bone('drape','mantle',(81,77,534),(99,89,372))
            bone('sash','hips',(62,-74,516),(65,-117,304))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={j.name:j.matrix_local.to_quaternion() for j in data.bones}
        Fox.bind(self)
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or (not name.startswith('Right ') and x>=0) else '.R'
        if name in ('Hair knot','Crown locks','Flax hat','Ribbon knot'):return {'head':1}
        if name in ('Canvas pack','Top flap','Harness Y'):return {'pack':1}
        if name=='Storm collar':return {'chest':1}
        if name=='Silver braid':return chain(['head','hair0','hair1','hair2','hair3'],(844-z)/47+.4)
        if name in ('Copper fall','White plaits'):
            return chain(['head','hair0','hair1','hair2','hair3'],(854-z)/69+.2)
        if name.endswith('field pocket'):return {'thigh'+d:1}
        if name.endswith(('boot straps','calf wraps','foot binding')):
            return mix('foot'+d,'shin'+d,ease((z-46)/45))
        if name.endswith('shoe'):
            return mix('foot'+d,'shin'+d,ease((z-50)/46))
        if name.endswith(('cuffs','gathered cuff','sleeve braid')):
            return mix('forearm'+d,'upper_arm'+d,ease((z-564)/64))
        if name=='Jacket skirt':return mix('hips','jacket',ease((558-z)/61)*ease((45-y)/76))
        if name in ('Field belt','Riding belt','Saffron waist'):return {'hips':1}
        if name=='Rust ribbons':return chain(['head','ribbon','tail'],(882-z)/92+.31)
        if name=='Left hip knot':return {'pin':1}
        if name=='Reed sickle':return {'sickle':1}
        if name=='Indigo mantle':
            if y<29 and z>610:return mix('chest','upper_arm.L',ease((x-55)/59))
            return chain(['chest','mantle','drape'],(742-z)/151)
        if name=='Sash ends':return mix('hips','sash',ease((518-z)/62))
        if name in ('Wine skirt','Harvest apron','Wading wrap') or name.endswith(('dance coat','hip cord')):
            rear=ease((y+64)/116)
            drop=ease((400-z)/157)
            f=ease((548-z)/79)
            if self.k==2:
                hold=1-ease((V((x,y,z))-V((112,-120,410))).length/49)
                f*=1-hold
            row=[('hips',1-f),('front'+d,f*(1-rear)*(1-drop)),('lower'+d,f*(1-rear)*drop),
                 ('back'+d,f*rear*(1-drop)),('fall'+d,f*rear*drop)]
            weights=sorted([(key,w) for key,w in row if w>0],key=lambda item:-item[1])[:4]
            return {key:w/sum(v for n,v in weights) for key,w in weights}
        return super().weights(name,p)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        self.frame=round(FRAME.get(clip,64)*t)
        phase=t*tau
        push=sin(pi*t)**2 if work else 0
        delta,m=Fox.motion(self,'idle-loop' if work else clip,t)
        k=self.k
        mount=spin=0
        if work and k in (1,2):
            # Two movements share a hem. Fold over the saddle before turning.
            mount=(1-ease((t-.18)/.21)) if k==1 else 0
            spin=max(0,(t-.39)/.61) if k==1 else t
            q=min(3,int(spin*4))
            delta,m=Fox.motion(self,'turn',spin*4-q)
            m['hips']=rot(z=90*q)@m['hips']
            delta.z-=121*mount
            m['spine']=rot(11*mount,0,9*sin(phase))
            m['chest']=rot(8*mount,0,8*sin(phase))
            m['head']=rot(-9*mount,0,13*sin(phase-.1))
        if work and k==0:
            delta=V((11*push,-55*push,-9-20*push))
            m.update(spine=rot(13*push),chest=rot(14*push,0,11*push),
                     neck=rot(-5*push),head=rot(-3*push,0,-13*push))
        if work and k==3:
            delta=V((9*push,-44*push,-8-30*push))
            m.update(spine=rot(6*push,0,-9*sin(phase)),chest=rot(4*push,0,-12*sin(phase)),
                     head=rot(4*push,0,-19*sin(phase)))
        for s,d in SIDES:
            q=phase+(pi if s<0 else 0)
            m['ear'+d]=rot(1.7*sin(q-.53),s*2.7*sin(phase-.24))
            m['ear_tip'+d]=rot(2*sin(q-.91),s*3*sin(phase-.7))
            if work and (k==0 or k==3 or mount):
                end=self.points['foot'+d].copy()
                if k==0 and s==1:end+=V((21,-213,164))*push
                if k==1:end+=V((s*110,-105,33))*mount
                if k==3 and s==-1:end+=V((-32,-179,107))*push
                pole=V((s*(1.34 if k==1 else .27),-1,0))
                a,b,c=self.leg(d,delta,end,pole)
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            if k==0 and work:
                m['upper_arm'+d]=rot(32*s*push,-s*16)
                m['forearm'+d]=rot(-13-(27-12*s)*push)
            if k in (1,2):
                spread=sin(pi*spin)**2
                if work:
                    m['upper_arm'+d]=rot(-44*mount+7*sin(q),-s*(13+44*spread))
                    m['forearm'+d]=rot(-13-31*mount)
                else:m['upper_arm'+d]=rot(0,-s*5)@m['upper_arm'+d]
            if k==3:
                m['upper_arm'+d]=rot(9*sin(q),-s*14)
                m['forearm'+d]=rot(-10)
        lead=min(0,*[degrees(m['thigh'+d].to_euler().x) for s,d in SIDES])
        if not k:
            m['jacket']=rot(lead*.72-6)
            m['hair0']=(m['neck']@m['head']).inverted()@rot(3+2*sin(phase-.16),1*sin(phase))
            for j in range(1,4):m['hair%d'%j]=rot(1.6*sin(phase-j*.44),4*sin(phase-.45*j)-4*push)
        elif k==1:
            m['ribbon']=rot(6+3*sin(phase-.32),7*sin(phase-.47))
            m['tail']=rot(6*sin(phase-.76),13*sin(phase-.79))
        else:
            for j in range(4):
                # Clear the left shawl when the head comes back across it.
                kick=0
                if k==3 and j<2 and clip in ('walk-loop','run-loop','turn'):
                    kick=(7.1 if clip=='run-loop' else 4.9)*ease((-sin(phase)+.08)/.63)
                m['hair%d'%j]=rot(2+kick+1.6*sin(phase-j*.51),2.6*sin(phase-.52*j))
        if k:
            swing=sin(pi*spin)**2
            for s,d in SIDES:
                follow=(.79,.8,.81)[k-1]
                front=lead*follow-5
                spread=(8*swing+43*mount) if k==1 else 0
                m['front'+d]=rot(front,-s*spread,-5*swing)
                if k==1:
                    # Take up the lower panel when the centre of mass drops at a run.
                    tuck=17 if clip=='run-loop' else 9
                    self.move('lower'+d,(0,0,tuck))
                    self.move('fall'+d,(0,0,tuck))
                if k==1 and work:
                    self.move('front'+d,(s*60*mount,-20*mount,-13*mount))
                    self.move('back'+d,(s*63*mount,0,-13*mount))
                m['lower'+d]=rot(-2-.42*lead+1.4*sin(phase-.72),-s*4*swing if k==1 else 0,-6*swing)
                m['back'+d]=rot(6+2*sin(phase-.54),-s*(spread*.36+27*mount),-3*swing)
                m['fall'+d]=rot(2*sin(phase-.95)+6*swing,-s*3*swing if k==1 else 0,-7*swing)
        if k==3:
            m['sash']=rot(lead*.82-10,2*sin(phase))
            m['mantle']=rot(6+3*sin(phase-.4),-4+2*sin(phase-.74))
            m['drape']=rot(5*sin(phase-.88),3*sin(phase-1.07))
            if work:
                reach=ease(t/.28)*(1-ease((t-.74)/.26))
                sweep=9+93*ease((t-.27)/.45)
                start=self.point('upper_arm.R',delta,m)
                end=start+rot(z=sweep)@V((-222,-17,0))
                self.reach_to('.R',delta,m,end,rot(0,84,sweep),reach)
                m['sickle']=rot(0,-78*reach,0)
        return delta,{k:r for k,r in m.items() if k in self.points}


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Willow(plate)
        rig.animate()
        rig.save()
