"""Cut the four original Willowmere men's patterns onto articulated bodies.

    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/finish_willow_men.py -- 112 122 132 142

Read the original study patterns in memory. Never save a study or a source scene.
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
                         belt, buckle, leaf, FLAX, MILK, JADE, INK, HIDE)
from finish_fox import Fox, SIDES, ROOT, rot, ease, mix, chain
from finish_elf_women import FRAME, Elf
from check_elf_women import UPPER, LOWER


from fox_tailoring import tailoring
from finish_willow_women import braid

VERBS=['unwrap','headwind','lift','memorial_bow']
SCALE=[1.91/910,1.948/925,1.921/923,.0021]
WRIST=[141,157,154,141]
STANCE=[58,56,62,54]
FLESH=['ad633b','ae613d','a4562d','874b35']
HAIR=['dfcdb9','64534a','2e1d1b','e9d9c4']
TINT=['ab998d','a98c77','54372d','bea286']
RUST='9d3722'
SAND='cc965c'
INDIGO='302f4d'
WINE='7c2631'
GRAIN='edb763'
LINEN='efd4ac'
MIDNIGHT='263757'
BLUE='344b73'

def study(name,width,offset=0):
    """Resample the source garment by its construction loops."""
    vs=patterns[name][0]
    return lambda i,j: V(vs[offset+i*width+j])/unit



def portrait(k):
    skin,hair=FLESH[k],HAIR[k]
    adult.face(2)
    del form._parts['Crown']
    for name,(vs,fs,col,sm) in form._parts.items():
        col[:]=[{adult.SKIN[2]:skin,adult.HAIR[2]:hair,adult.DARK[2]:'773519',
                 '8f362e':'763329'}.get(c,c) for c in col]
        if name.endswith('long ear'):
            vs[:]=[(x*(1+.11*(k==2)),y*.52,814+(z-816)*.73) for x,y,z in vs]
        else:
            vs[:]=[(x*(1.07+.19*ease((809-z)/39)),y*1.03,z-3*ease((810-z)/43)) for x,y,z in vs]
    section('Crown locks')
    for s,side in adult.SIDES:
        for i in range(1 if k==1 else 5):
            a=s*(i*.27+.058)
            stripe([(s*7,-44+31*abs(a),862+10*abs(a)),(s*21,-47+32*abs(a),877+8*abs(a)),
                    (s*42,-32+31*abs(a),862+12*abs(a)),(s*46,-10+29*abs(a),842+8*abs(a)),
                    (s*35,39,831+9*abs(a)),(s*11,59,817+6*abs(a))],
                   [5,11,11,9,10,5],hair if i%2 else TINT[k],6)
        if k!=1:
            stripe([(s*41,-29,849),(s*49,-22,833),(s*42,-26,808),(s*49,-19,793),
                    (s*48,-17,781)],[7,6,5,4,.34],hair,5)
    section('Moustache and chin')
    color='803015' if k==2 else hair
    for s,side in adult.SIDES:
        stripe([(0,-57,796),(s*11,-56,794),(s*20,-54,789),(s*26,-49,781)],
               [3,5,3.8,1],color,6)
        stripe([(s*36,-25,795),(s*26,-42,778),(s*15,-49,773),(0,-51,767)],
               [2,6,9,8],color,6)
    if k!=2:
        stripe([(0,-47,775),(0,-45,764),(0,-44,757 if k!=3 else 750)],
               [11,10,2],hair,7)
    if k!=1:
        section('Gathered hair')
        ball((0,53,815),(37,31,34),hair,10,6)
        stripe([(-28,58,810),(0,82,815),(28,58,810)],4,SAND,5)


def figure(k):
    portrait(k)
    skin=FLESH[k]
    colors=[skin,INDIGO,LINEN,MIDNIGHT]
    swell=[[1,.91,.86,.84,.73,.77,.68,.77,.73,.8,.71,.76,.61,.59,.56,.58,.67,.74,.72],
           [1,1.13,1.22,1.11,1.12,1.17,1.25,1.16,1.22,1.16,1.07,1.06,1.21,1.14,1.13,1.18,1,1,1.1],
           [1,1.09,1.09,1.13,1.23,1.31,1.34,1.36,1.23,.86,.8,.83,.62,.62,.59,.62,.69,.76,.75],
           [1,1,.97,.94,.87,.94,.94,.99,.92,.99,.88,.84,.86,.82,.83,.86,.87,.89,.92]][k]
    def dye(i,j,s,c):
        if k==1:
            if i>=17:return LINEN
            if i in (12,16):return SAND
            if i>=13:return RUST
        if k==2 and i>=9:return skin
        if k==3 and i in (14,17):return FLAX
        return colors[k]
    # The adult hand includes all four digits and a thumb with staggered tips.
    adult.blouse(2,skin)
    del form._parts[UPPER]
    for s,side in adult.SIDES:
        vs,_,col,_=form._parts[side+' hand']
        vs[:]=[(s*WRIST[k]+1.05*(x-s*162),1.04*y,z) for x,y,z in vs]
        col[:]=[skin]*len(col)
    body,seam=tailoring(colors[k],colors[k],colors[k],0,WRIST[k],swell,dye,.012 if k==0 else .06)
    for s,side in adult.SIDES:del form._parts[side+' working paw']
    if k==2:
        vs,fs,col,_=form._parts[UPPER]
        for j,f in enumerate(fs):
            if max(f)>=294:continue
            x,y,z=sum((V(vs[i]) for i in f),V())/len(f)
            if y<-12 and abs(x)<(z-556)*.25:col[j]=skin
            elif (y>0 or abs(x)>43) and z>613:col[j]=WINE
    # Change leg length and fit below the knee while retaining the shared fork.
    foot=[0,1,0,1][k]
    step=adult.STANCE[foot]
    adult.feet(foot,['453734','a47645','603844',MIDNIGHT][k],[skin,'543120','905527','362624'][k],HIDE)
    vs,fs,col,_=form._parts[LOWER]
    for j,(x,y,z) in enumerate(vs):
        if j<147:continue
        sign=copysign(1,x)
        x+=sign*(STANCE[k]-step)*(1-ease((z-259)/141))
        if k in (0,2):
            h=ease((z-(168 if not k else 146))/63)
            w=(.32+.67*h) if not k else (.46+.55*h+.22*(1-ease((z-77)/47)))
            x=sign*max(2,STANCE[k]+(abs(x)-STANCE[k])*w)
            y*=w
        vs[j]=(x,y,z)
    for j,f in enumerate(fs):
        z=sum(vs[i][2] for i in f)/len(f)
        if k==0 and z<206:col[j]='c19465' if z>87 else skin
        if k==2 and z<158:col[j]=skin
    for s,side in adult.SIDES:
        name=side+' shoe'
        pts,faces,dye,_=form._parts[name]
        for i,(x,y,z) in enumerate(pts):
            x+=s*(STANCE[k]-step)
            if k in (1,2):
                f=ease((-y-64)/30)
                y-=12*f
                z+=(22 if k==1 else 12)*f*f
            pts[i]=(x,y,z)
        if k==2:
            section(name)
            for j,f in enumerate(faces):
                y=sum(pts[i][1] for i in f)/len(f)
                z=sum(pts[i][2] for i in f)/len(f)
                if z>36 and y>-43:dye[j]=skin
            for i,(x,y,z) in enumerate(pts):
                if z>34 and y>-39:
                    f=ease((z-34)/27)
                    pts[i]=(s*62+(x-s*62)*(1-.32*f),y*(1-.34*f),z)
                elif z<11:
                    pts[i]=(x,y,6+z*.45)
            loft([(0,23,54,s*67,-29),(7,26,57,s*67,-29),(11,27,57,s*67,-29)],
                 '754422',14)
            stripe([(s*39,-29,21),(s*49,-31,39),(s*72,-31,44),(s*90,-29,22)],5,HIDE,6)
        if not k:
            # Original metatarsal grid, retaining the arch and adding distinct toes.
            del form._parts[name]
            section(name)
            vs,fs,*_=patterns[side+' ankle arch and heel']
            base=next(f[0] for f in fs if len(f)==4 and f[2]-f[0]==29 and f[1]-f[0]==1)
            arch=study(side+' ankle arch and heel',28,base)
            grid([[arch(i,j) for j in range(0,28,2)] for i in range(0,27,2)],skin)
            loft([(5,13,16,s*58,6),(26,16,24,s*58,0),(53,18,21,s*58,2),(84,15,17,s*58,3)],skin,12)
            for i,(x,y,w) in enumerate([(-17,-113,8),(-3,-114,6.6),(8,-108,5.7),(17,-101,5),(23,-92,4.7)]):
                stripe([(s*(58+x*.8+16),-78,12),(s*(58+x-y*.2),y+9,w),(s*(58+x-y*.2),y,w)],
                       [w,w,.76*w],skin,7)
    return body,seam


def bather(body,seam):
    # Reshape the low armhole, shoulder and gathered fronts together. Both
    # sides return to the same fastening just above the trouser waistband.
    for s,side in adult.SIDES:
        for rear in (False,True):
            name=side+(' back waistcoat' if rear else ' front waistcoat')
            section(name)
            sample=study(name,25)
            rows=[]
            for i in (0,2,4,7,10,14,18,21,23,25,27,29,31,34,36,38):
                row=[]
                for j in range(0,25,3):
                    x,y,z=sample(i,j)
                    z-=17*ease((z-710)/48)
                    if z>=569:
                        a=atan2(x,-y)
                        p=V(ellipse(body,a,z,10+1.6*cos(j*2.7)))
                    else:
                        p=V((x*1.14,y*1.2,z))
                    if not rear and i in (25,27) and j==0:p=V((s*6,-75,574 if i==25 else 556))
                    row.append(p)
                rows.append(row)
            patch(rows,lambda i,j:'84311c' if j in (0,3,7) else RUST)
            for j in (0,8):foil([r[j] for r in rows],2.65,SAND)
            foil(rows[-1],1.8,SAND)
            if not rear:front=rows[0]
            else:back=rows[0]
        section(side+' shoulder join')
        rows=[[a.lerp(b,t)+V((s*11,0,9))*sin(pi*t) for a,b in zip(front,back)] for t in (0,.25,.5,.75,1)]
        patch(rows,RUST)
        for j in (0,8):foil([r[j] for r in rows],2.6,SAND)
        section('Woven Y')
        stripe([(s*58,27,731),(s*48,65,694),(0,84,634),(0,78,561)],6.6,FLAX,5)
        section('Reed knot')
        stripe([(s*75,-29,568),(s*45,-63,561),(s*8,-76,558),(s*17,-91,547),
                (s*3,-94,542),(0,-86,559)],4.7,FLAX,6)
        section(side+' bellows pocket')
        box((s*94,-14,357),(35,61,83),'574135',6)
        box((s*99,-17,390),(34,64,28),'6f5240',5)
        stripe([(s*113,-21,402),(s*119,-21,380),(s*113,-21,331)],4,HIDE,5)
        section(side+' calf wraps')
        def turn(a,z):
            w=17+.132*(z-88)
            return (s*(58+w*sin(a)),2-(w+3)*cos(a),z+2*sin(3*a+z*.14))
        grid([[turn(tau*j/12,z) for j in range(12)] for z in range(85,209,10)],
             lambda i,j:'c19567' if i%2 else 'b17d50')
        for q in (-1,1):
            stripe([V(turn(q*i*.68,94+4.1*i))+V((5*s*sin(q*i*.68),-5*cos(q*i*.68),0))
                    for i in range(25)],3.7,RUST,5)
    section('Reed knot')
    belt(557,89,76,'b87f4c',FLAX,21)
    ball((0,-81,557),(13,11,12),FLAX,8,5)
    section('Reed ends')
    for s in (-1,1):
        stripe([(0,-88,554),(s*12,-91,531),(s*14,-107,477),(s*17,-109,457+s*19)],
               [3,4,4,7],FLAX,6)
    section('Left loose cord')
    stripe([(82,-26,153),(89,-30,151),(95,-33,142),(103,-33,132),(113,-33,122)],
           [4,3.8,3,3,4],RUST,6)
    section('Left rope coil')
    for j in (0,1):
        stripe([(78+13*sin(i*tau/15)+j*4,-77-6*sin(i*tau/15)-j*5,
                 475+47*cos(i*tau/15)) for i in range(15)],4.8,SAND if j else FLAX,6,True)
    stripe([(66,-53,551),(76,-73,522)],6,FLAX,6)
    section('Lake stone')
    stripe([(-28,-20,759),(-24,-79,693),(0,-93,671),(24,-79,693),(28,-20,759)],2.6,HIDE,5)
    ball((0,-95,668),(9,6,12),JADE,8,5)
    section('Loose silver hair')
    for j in range(-4,5):
        path=[(j*(5+7*sin(pi*t))+5*cos(j*3+t*12),58+50*sin(t*2.4)+7*sin(j+t*9),
               821-t*(197-13*abs(j))) for t in [i/12 for i in range(13)]]
        stripe(path,[11-10*(i/12)**3 for i in range(13)],TINT[0] if j%2 else HAIR[0],5)


def windward(body,seam):
    section('Peaked cap')
    cap=study('Peaked cap',42)
    rows=[[cap(i,j)+V((0,0,20)) for j in range(0,42,2)] for i in (16,14,12,9,6,4,2,0)]
    grid(rows,INDIGO)
    stripe(rows[0],12,'bf9872',7,True)
    for i in range(0,21,3):
        foil([rows[1][i],rows[3][i+1],rows[2][i+2],rows[4][i+2]],2.6,'cb693e')
    section('Fleece')
    wool=study('Storm cape of cream fleece',49)
    def fold(i,j):
        x,y,z=wool(i,j)
        return V((x*1.04,y,735+.86*(z-735)))
    rows=[[fold(i,j) for j in range(0,49,2)] for i in (0,2,4,6,8,10)]
    patch(rows,LINEN)
    stripe(rows[-1],9,'e4c09a',5)
    for j in range(24):
        p=rows[2][j]
        ball(p,(11,13,16+6*sin(8*j)),LINEN if j%2 else 'edc59c',5,3)
    section('Fleece collar')
    loft([(713,51,48),(737,48,53),(751,47,49)],RUST,18)
    section('Diagonal overlap')
    sample=study('Diagonal overlap',21)
    rows=[]
    for i in range(0,36,5):
        row=[]
        for j in (0,1,2,5,8,12,16,20):
            x,y,z=sample(i,j)
            a=atan2(x,-y)
            a-=.69*(j/20)**2
            row.append(V(ellipse(body,a,z,10)))
        rows.append(row)
    patch(rows,lambda i,j:RUST if j<2 else INDIGO)
    for j in (0,2):foil([r[j] for r in rows],2,SAND)
    section('Chest toggles')
    for i in (2,4,6):
        x,y,z=rows[i][1]
        stripe([(x-21,y-6,z),(x+18,y-6,z)],4,STEEL,6)
    section('Riding belt')
    belt(540,89,77,RUST,SAND,45)
    belt(540,92,79,HIDE,SAND,22)
    buckle((1,-81,540),19,11,STEEL)
    section('Sash ends')
    for i in (0,1):
        path=[[(69+u*12+15*t,-71-50*t-6*i+2*sin(u*3),551-t*(174+45*i))
              for u in (-1,-.8,0,.8,1)] for t in [j/9 for j in range(10)]]
        patch(path,lambda a,b:RUST if b in (1,2) else 'c86335')
    ball((69,-68,542),(18,13,17),RUST,8,5)
    stripe([(58,-78,545),(55,-106,480),(52,-116,450)],[4,2,6],GRAIN)
    ball((55,-107,479),(7,6,10),JADE,7,5)
    opening={}
    for s,side in adult.SIDES:
        section(side+' felt scroll')
        for i in (13,16):stripe([seam(s,i,j) for j in range(16)],2.6,SAND,5,True)
        section(side+' boot piping')
        for index in (8,13):
            sole=form._parts[side+' shoe'][0]
            stripe(sole[16*index:16*(index+1)],2.8,SAND,5,True)
        for back in (False,True):
            section(side+(' rear plait' if back else ' shoulder plait'))
            pts=[]
            for i in range(13):
                t=i/12
                if back:p=V((s*(18+5*sin(pi*t)),58+85*sin(t*2.24),814-254*t))
                else:
                    front=-22-104*sin(t*2.05)-39*sin(min(1,3.8*t)*pi/2)*cos(pi*t/2)
                    p=V((s*(32+39*sin(t*2.05)),front,797-224*t))
                pts.append(p)
            braid(pts,[10-5*(i/12)**2 for i in range(13)],2.5,TINT[1],HAIR[1],2)
            stripe([pts[-3],pts[-2]],9,SAND,6)
        section(side+' storm coat')
        sample=study(side+' independent coat skirt',34)
        def panel(i,j):
            x,y,z=sample(i,j)
            f=ease((525-z)/92)
            return V((x*(1+.11*f),y*(1+.24*f),z+16*(1-f)))
        rows=[[panel(i,j) for j in range(0,34,3)] for i in (0,1,3,6,9,12,15,18,21,24,26,27)]
        opening[s]=[r[0] for r in rows]
        patch(rows,lambda i,j:RUST if i==10 else INDIGO)
        for j in (0,-1):foil([r[j] for r in rows],3,RUST)
        foil(rows[-1],2.9,SAND)
        # Reconstruct the mounted embroidery on the fitted panel itself.
        section(side+' rearing horse')
        from mathutils.bvhtree import BVHTree
        vs,fs,*_=form._parts[side+' storm coat']
        cloth=BVHTree.FromPolygons(vs,fs)
        def place(i,j):
            k=int(i)
            l=int(j)
            return panel(k,l).lerp(panel(k+1,l),i-k).lerp(
                panel(k,l+1).lerp(panel(k+1,l+1),i-k),j-l)+V((4*s,5,0))
        def thread(points,r,c=MILK):
            # Flatten each stitch onto the actual sampled facets.
            path=[place(i,j) for i,j in points]
            bands=[]
            for n,p in enumerate(path):
                q=path[min(n+1,len(path)-1)]-path[max(0,n-1)]
                sideway=V((q.z,0,-q.x)).normalized()*r[n]
                row=[]
                for u in (-1,0,1):
                    pt=p+sideway*u
                    hit=cloth.ray_cast((pt.x,250,pt.z),(0,-1,0))[0]
                    if hit:pt=hit+V((0,2.4+.98*(1-abs(u)),0))
                    row.append(pt)
                bands.append(row)
            patch(bands,c)
        thread([(16,31),(15,30),(19,29),(21,27)],[5,11,15,13])
        thread([(18,29),(19,31),(18,31.8),(20,31.6)],[5,4,3,2])
        thread([(19,29),(20,30),(19.5,31),(21,30.5)],[5,4,3,2])
        thread([(21,27),(22.5,26.5),(24,26),(24.5,25)],[7,5,3,2])
        thread([(21,27),(23,27),(24.4,26.7),(25,26.3)],[6,5,3,2])
        thread([(20,27),(20,25),(22,24),(21,23)],[5,6,4,.5],RUST)
        thread([(15,30),(15.4,29),(16,28),(15.6,27)],[2,5,4,.5],RUST)
        thread([(24,30),(23,29),(24,28.5),(24,28)],[3,4,3,.6],SAND)
    section('Inner robe')
    rows=[[a.lerp(b,t)+V((0,2*sin(pi*t),12*sin(pi*t)*i/10))
           for t in (0,.18,.47,.74,1)] for i,(a,b) in enumerate(zip(opening[-1],opening[1]))]
    patch(rows,LINEN)


def brewer(body,seam):
    section('Rolled collar')
    for s,side in adult.SIDES:
        stripe([ellipse(body,s*(.04+.48*i/11),560+16*i,5) for i in range(12)],
               5,LINEN,6)
        stripe([(s*29,-24,751),(s*41,-28,738),(s*48,-32,722)],7,LINEN,6)
        section(side+' rolled cuff')
        for q in (6,8):stripe([seam(s,q,j) for j in range(16)],5,LINEN,6,True)
        section('Rolled collar')
    section('Barley stitching')
    for a in (-.77,.77,pi-.6,pi,pi+.6):
        path=[V(ellipse(body,a+.04*sin(i*.68),619+10*i,5)) for i in range(11)]
        foil(path,1.8,GRAIN)
        for i in range(1,9):
            sign=1 if i%2 else -1
            leaf(path[i],(sign*12*cos(a),sign*12*sin(a),14),GRAIN,.91)
    section('Linen tails')
    rows=[[(w*sin(a),-d*cos(a),z+sin(11*a)*wrinkle) for a in [tau*i/30 for i in range(30)]]
          for z,w,d,wrinkle in [(413,127,99,11),(461,116,94,5),(488,97,82,2),(518,89,80,0)]]
    grid(rows,lambda i,j:'e2bf9a' if j%4 else LINEN,cap=False)
    for rear in (False,True):
        name=('Back' if rear else 'Front')+' malt apron'
        section(name)
        sample=study(name,113)
        rows=[]
        for i in range(11):
            row=[]
            for j in range(0,113,4):
                x,y,z=sample(i,j)
                row.append((x*.92,y*(1.025+.21*ease((548-z)/104)),z+8*ease((z-489)/42)))
            rows.append(row)
        patch(rows,lambda i,j:GRAIN if j in (0,2,3,9,11,16,18,24,25,27) else 'b55030')
        foil(rows[-1],1.9,SAND)
        for j in range(28):
            p=V(rows[-1][j])
            foil([p,p+V((sin(j*3),-2,-10))],1.6,GRAIN)
    section('Brewer sash')
    grid([[(w*sin(a),-d*cos(a),z) for a in [tau*i/24 for i in range(24)]]
          for z,w,d in [(510,91,81),(514,93,83),(566,93,83),(570,91,81)]],WINE,cap=False)
    for i in range(3):
        stripe([(94*sin(a),-86*cos(a),522+17*i+9*sin(2*a+.94*i))
                for a in [tau*j/22 for j in range(22)]],7,'8b3439' if i!=1 else WINE,5,True)
    ball((-61,-72,534),(21,15,20),WINE,8,5)
    section('Crimson ends')
    for i in (0,1):
        path=[[(-60-u*12-18*t-5*i,-74-67*t-8*i+2*sin(u*3),537-t*(186+42*i))
              for u in (-1,-.8,0,.8,1)] for t in [j/10 for j in range(11)]]
        patch(path,lambda a,b:WINE if b in (1,2) else '913035')
    section('Dark ringlets')
    for j in range(-5,6):
        path=[]
        for i in range(14):
            t=i/13
            path.append((j*(9+6*sin(2.51*t))+9*sin(20*t+j),48+49*sin(pi*t*.68)+10*cos(j*2.7+t*16),
                         843-t*(184-7*abs(j))))
        stripe(path,[15-13*(i/13)**3 for i in range(14)],HAIR[2] if j%2 else TINT[2],6)
    section('Braided beard')
    for s in (-1,1):
        for j in (0,1,2):
            path=[(s*(31-10*j),-44-j*4,780),(s*(28-8*j),-66-j*4,766),
                  (s*(20-6*j),-83-j*3,744),(s*(9-3*j),-99,723)]
            stripe(path,[9,13,9,4],'83391a' if j%2 else '743116',6)
    braid([(0,-99-2*i,728-i*7) for i in range(10)],
          [8,8,7,7,7,6,5,5,4,1],1.9,'682312','933619')
    ball((0,-102,719),(12,11,13),JADE,9,5)
    stripe([(0,-101,724),(0,-102,720)],12,STEEL,8)


def mourner(body,seam):
    import court
    section('Standing collar')
    loft([(721,48,48),(739,48,44),(751,46,43),(764,48,44)],MIDNIGHT,22)
    for z in (740,764):
        stripe([(48*sin(a),-45*cos(a),z) for a in [tau*j/18 for j in range(18)]],2,FLAX,5,True)
    section('Memorial clasps')
    for z in (584,619,654,689,721):
        p=V(ellipse(body,0,z,3))
        stripe([p+V((-29,0,0)),p+V((29,0,0))],3,STEEL,6)
        for s in (-1,1):box(p+V((s*29,0,0)),(11,7,11),STEEL,0,(0,.78,0))
    section('Ivory piping')
    for s in (-1,1):
        foil([ellipse(body,s*.04,557+15*i,4) for i in range(13)],1.5,FLAX)
    section('Pale knot')
    belt(545,85,73,LINEN,FLAX,37)
    stripe([(86*sin(a),-73*cos(a),547+8*sin(a*2)) for a in [tau*j/22 for j in range(22)]],
           5,FLAX,5,True)
    ball((46,-71,542),(22,18,20),LINEN,9,5)
    fs=patterns['Double vent coat'][1]
    start=next(f[0] for f in fs if len(f)==4 and f[2]-f[0]==122 and f[1]-f[0]==1)
    skirt=study('Double vent coat',121,start)
    for s,side in adult.SIDES:
        # Weave the stripes, two light sash ends and the leaf motifs into
        # the coat. The crest of each leaf shares the seam's corner vertices.
        def panel(i,j):
            def row(k):
                sample=lambda t:skirt(k,t if s>0 else 120-t)
                return sample(int(j)).lerp(sample(ceil(j)),j-int(j))
            x,y,z=row(int(i)).lerp(row(ceil(i)),i-int(i))
            f=ease((553-z)/118)
            return V((x*1.16+s*(4+14*ease((548-z)/64)),y*(1.21+.11*f),z))
        stem=16 if s>0 else 8
        keys={0,.48,3.8,4.2,20,24,28,32,36,40,44,55.8,56.2,59.53,60}
        if s>0:keys.update([6.5,7,9.2,9.6,10.2,10.7,12.6,13])
        else:keys.update([12,16])
        for a in (stem,50):keys.update([a-2.5,a-.24,a+.24,a+2.5])
        cols=sorted(keys)
        levels=[0,.12]+list(range(1,15))
        vs=[panel(i,j) for i in levels for j in cols]
        panels={side+' lake coat':[]}
        if s>0:panels['Sash ends']=[]
        for r,i in enumerate(levels[:-1]):
            for h,j in enumerate(cols[:-1]):
                k=r*len(cols)+h
                a,b,c,d=k,k+1,k+len(cols)+1,k+len(cols)
                faces=panels[side+' lake coat']
                if s>0 and (6.5<=j<9.6 and i>=6 or 10.2<=j<13 and i>=8):
                    edge=j in (6.5,9.2,10.2,12.6)
                    panels['Sash ends'].append(((a,b,c,d),FLAX if edge else LINEN))
                    continue
                if i>=1 and i<=12:
                    left=i%2==0
                    if any(j==e-(2.5 if left else -.24) for e in (stem,50)):
                        if left:a,b,c,d=b,a,d,c
                        u,v=len(vs),len(vs)+1
                        vs.extend([vs[a]*.35+vs[b]*.2+vs[c]*.41+vs[d]*.04,
                                   vs[a]*.32+vs[b]*.04+vs[c]*.22+vs[d]*.42])
                        for tri in ((a,b,u),(u,b,c),(a,u,c),(a,c,v),(a,v,d),(v,c,d)):
                            faces.append((tri[::-1] if left else tri,FLAX if a in tri and c in tri else MIDNIGHT))
                        continue
                trim=i==0 or j in (0,3.8,55.8,59.53) or (1<=i<=12 and j in (stem-.24,49.76))
                faces.append(((a,b,c,d),FLAX if trim else MIDNIGHT))
        # Keep the named sash meshes for independent inspection. Every edge
        # has the same position and weights as the adjoining panel edge.
        for name,faces in panels.items():
            section(name)
            indices=sorted({n for face,col in faces for n in face})
            index={v:i for i,v in enumerate(indices)}
            form.mesh([vs[j] for j in indices],
                      [tuple(index[k] for k in face) for face,col in faces],[col for face,col in faces])
        section(side+' embroidered wrist')
        for i in (14,17):stripe([seam(s,i,j) for j in range(16)],1.9,FLAX,5,True)
    section('Single shoulder mantle')
    cape=study('Single shoulder mantle',49)
    def drape(i,j):
        x,y,z=cape(i,j)
        f=ease((i-3)/16)
        # Behind the elbow, open the free edge for the braid.
        crest=ease((z-454)/179)
        a=j*pi/48
        flare=(35+14*crest)*sin(a)
        return V((x-21*f*(1-j/48)+12*f*(j/48)**3-flare,
                  y+51*f+23*f*(1-j/48)-crest*(17*f+18*cos(a)),z+8+21*crest))
    rows=[[drape(i,j) for j in range(0,49,3)] for i in range(0,31,2)]
    patch(rows,BLUE)
    for j in (0,1,-2,-1):foil([r[j] for r in rows],1.9,FLAX)
    foil(rows[-1],2.45,FLAX)
    for j in (6,16,31,41):
        path=[drape(i,j)+V((-2,-4 if j<24 else 4,0)) for i in range(0,31,2)]
        foil(path,1.9,FLAX)
        for i in range(1,14):
            p=path[i]
            q=drape(2*i+2,j+(-3 if i%2 else 3))
            court.leaf(p,q,6,FLAX,(0,-1 if j<24 else 1,0))
    ball((-41,-73,752),(13,8,13),STEEL,8,5)
    section('Silver plait')
    path=[(-3-10*t,63+90*sin(1.71*t),832-228*t) for t in [j/18 for j in range(19)]]
    braid(path,[14-6*i/18 for i in range(19)],3,TINT[3],HAIR[3])
    stripe([(-13,151,616),(-13,151,598)],13,SAND,7)
    ball((-13,151,595),(15,12,16),JADE,9,6)
    for j in (-1,0,1):
        stripe([(-13+j*3,151,585),(-13+j*6,151,570),(-13+j*9,149,538)],[4,7,1],HAIR[3],6)




def load(code,k):
    global unit,patterns,STEEL
    unit=SCALE[k]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    importlib.import_module('m'+code).build()
    patterns=form._parts.copy()
    form._parts.clear()
    STEEL=form.mat('Brass and steel','d0ad73',.72,.38)
    (bather,windward,brewer,mourner)[k](*figure(k))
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


class WillowMan(Elf):
    girth=0

    def __init__(self,code):
        self.plate=code
        k=self.k=int(code[1])-1
        self.unit=SCALE[k]
        self.reach=WRIST[k]
        self.stance=STANCE[k]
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
            shoulder=(s*87,0,702)
            elbow=(s*121,4,596)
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


            if not k:
                bone('front'+d,'hips',(s*12,-78,556),(s*48,-70,463))
                bone('lapel'+d,'spine',(s*12,-78,556),(s*48,-65,703))
            if k==1:
                for part,side in [('plait',1),('lock',-1)]:
                    path=[(s*19,61,807),(s*20,111,751),(s*21,137,693),(s*23,141,630),(s*19,125,561)]
                    if side<0:path=[(s*41,1,803),(s*56,-63,746),(s*64,-105,688),
                                    (s*70,-124,632),(s*69,-108,573)]
                    for j in range(4):
                        bone(part+str(j)+d,'head' if not j else part+str(j-1)+d,path[j],path[j+1])
        if k!=1:
            path=[(0,55,825),(0,96,769),(0,106,713),(0,99,653),(0,94,596)]
            if k==3:path=[(0,65,834),(-6,103,774),(-11,141,702),(-13,151,616),(-13,151,540)]
            for j in range(4):
                bone('hair%d'%j,'head' if not j else 'hair%d'%(j-1),path[j],path[j+1])
        if not k:
            bone('knot','hips',(0,-80,556),(0,-94,452))
            bone('coil','hips',(68,-71,546),(78,-81,425))
            bone('cord','shin.L',(82,-26,153),(113,-33,122))
        if k==2:
            bone('beard','head',(0,-49,781),(0,-99,724))
            bone('slide','beard',(0,-99,724),(0,-116,664))
        if k==3:
            bone('cape','chest',(-79,39,723),(-109,106,507))
            bone('border','cape',(-109,106,507),(-144,154,219))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={j.name:j.matrix_local.to_quaternion() for j in data.bones}
        Fox.bind(self)
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or (not name.startswith('Right ') and x>=0) else '.R'
        if name in ('Crown locks','Gathered hair','Moustache and chin','Peaked cap'):return {'head':1}
        if name in ('Loose silver hair','Dark ringlets','Silver plait'):
            return chain(['head','hair0','hair1','hair2','hair3'],(839-z)/(70 if self.k==3 else 52)+.34)
        if name.endswith(('rear plait','shoulder plait')):
            part='plait' if 'rear' in name else 'lock'
            return chain(['head']+[part+str(j)+d for j in range(4)],(810-z)/60+.32)
        if name=='Braided beard':return chain(['head','beard','slide'],(783-z)/49+.17)
        if name.endswith(('shoe','boot piping')):return mix('foot'+d,'shin'+d,ease((z-50)/46))
        if name.endswith(('embroidered wrist','felt scroll','rolled cuff')):
            return mix('forearm'+d,'upper_arm'+d,ease((z-564)/64))
        if name.endswith('calf wraps'):return {'shin'+d:1}
        if name.endswith('bellows pocket'):return {'thigh'+d:1}
        if name=='Reed ends':return mix('hips','knot',ease((558-z)/45))
        if name=='Left rope coil':return mix('hips','coil',ease((556-z)/38))
        if name=='Left loose cord':return mix('shin.L','cord',ease((x-82)/13))
        if name.endswith('front waistcoat'):
            if z<556:return mix('hips','front'+d,ease((551-z)/56))
            f=ease((z-575)/55)*(1-ease((z-639)/77))
            p=chain(['hips','spine','chest'],(z-575)/56)
            return dict({j:w*(1-.55*f) for j,w in p.items()},**{'lapel'+d:.55*f})
        if name.endswith(('back waistcoat','shoulder join')) or name=='Woven Y':
            return chain(['hips','spine','chest'],(z-565)/63)
        if name in ('Reed knot','Brewer sash','Riding belt','Pale knot'):return {'hips':1}
        if name in ('Fleece collar','Standing collar'):return {'chest':1}
        if name=='Fleece':return mix('chest','upper_arm'+d,ease((abs(x)-78)/72)*.51)
        if name=='Single shoulder mantle':
            cover=ease((abs(x)-60)/77)*ease((z-459)/210)
            base=chain(['chest','cape','border'],(749-z)/211)
            return {**{j:w*(1-cover) for j,w in base.items()},'upper_arm.R':cover}
        if name in ('Inner robe','Sash ends','Crimson ends','Linen tails','Front malt apron','Back malt apron') or name.endswith(
                ('storm coat','lake coat','rearing horse')):
            rear=ease((y+64)/116)
            drop=ease((400-z)/157)
            f=ease((548-z)/79)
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
        if work:
            lean=[47,34,-9,58][k]*push
            delta=V(([-12,0,0,0][k]*push,[-30,-77,-5,18][k]*push,-6-[91,29,6,12][k]*push))
            m.update(spine=rot(lean*.53),chest=rot(lean*.47,0,[12,-4,0,-2][k]*push),
                     neck=rot([-1,-11,0,3][k]*push),head=rot([7,-12,-8,4][k]*push,0,[9,8,2,3][k]*push))
            for s,d in SIDES:
                end=self.points['foot'+d].copy()
                if not k and s==1:end+=V((49,-152,165))*push
                if k==1:end+=V((11*s,95*s,0))*push
                if k==2:end+=V((21*s,0,0))*push
                pole=V((s*(.55 if not k and s==1 else .13),-1,0))
                a,b,c=self.leg(d,delta,end,pole)
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
        lead=min(0,*[degrees(m['thigh'+d].to_euler().x) for s,d in SIDES])
        for s,d in SIDES:
            q=phase+(pi if s<0 else 0)
            m['ear'+d]=rot(1.7*sin(q-.53),s*2.7*sin(phase-.24))
            m['ear_tip'+d]=rot(2*sin(q-.91),s*3*sin(phase-.7))
            if k:
                flare=(10+3*s*sin(phase))*push if k==1 else 0
                m['front'+d]=rot(lead*.81-6,-s*flare if k!=1 else -2*push)
                m['lower'+d]=rot(-2-.42*lead+1.4*sin(phase-.72),-s*flare*.2)
                m['back'+d]=rot(6+2*sin(phase-.54)+flare,-s*flare*.5)
                m['fall'+d]=rot(2*sin(phase-.95)+flare*.48,-s*flare*.7)
            if k==0:
                m['front'+d]=rot(lead*.64*(1-(.63 if s<0 else 0)*push)-7,-3*s)
                m['lapel'+d]=rot(1.5*sin(q)+push*(17+9*s),s*push*7)
                if work:m['upper_arm'+d]=rot(-32*push,-s*22)
            if k==1:
                for part,side in [('plait',1),('lock',-1)]:
                    for j in range(4):
                        m[part+str(j)+d]=rot(side*2+1.4*sin(q-.65*j)+2.5*push,-s*(1+1.2*sin(phase-.34*j)))
                    m[part+'0'+d]=(m['neck']@m['head']).inverted()@m[part+'0'+d]
                if work:
                    m['upper_arm'+d]=rot(-14*push,-s*20)
                    m['forearm'+d]=rot(-36*push)
            if k==2 and work:
                # The hands converge below chest height, then rise together.
                grip=ease(t/.27)*(1-ease((t-.8)/.2))
                lift=ease((t-.2)/.3)*(1-ease((t-.57)/.23))
                goal=V((s*85,-190,572+211*lift))
                self.reach_to(d,delta,m,goal,rot(-87-16*lift),grip)
            if k==3:
                m['upper_arm'+d]=rot(8*sin(q)-lead*.15-35*push-6,-s*14)
                m['forearm'+d]=rot(-9-16*push)
        if k!=1:
            m['hair0']=(m['neck']@m['head']).inverted()@rot(3+2*sin(phase-.16),1*sin(phase))
            for j in range(1,4):
                m['hair%d'%j]=rot(1.6*sin(phase-j*.44)-(5*push if k==3 else 0),2*sin(phase-.45*j)+(1.7*push-2.6*sin(phase)*(1-ease(push)) if k==3 else push))
        if k==0:
            pull=ease((t-.42)/.17)*(1-ease((t-.59)/.13)) if work else 0
            m['coil']=rot(lead*.74-8,3*sin(phase)-25*push)
            m['knot']=rot(lead*.53-7,4*sin(phase)+13*push)
            m['cord']=rot(x=4*sin(phase),y=-51*pull)
            if work:
                reach=ease((t-.23)/.17)*(1-ease((t-.615)/.14))
                end=self.point('cord',delta,m,(113,-33,122))
                self.reach_to('.L',delta,m,end+V((7,13,51)),rot(4,8),reach)
                lift=sin(pi*reach)**2
                if .57<t<.695:lift+=.17*sin(pi*(t-.57)/.125)**2
                m['upper_arm.L']=rot(0,-24*lift)@m['upper_arm.L']
        if k==2:
            if work:
                # The load is centred. Mirror the elbow pole and grip exactly.
                for part in ('upper_arm','forearm','hand'):
                    q=m[part+'.R']
                    m[part+'.L']=Q((q.w,q.x,-q.y,-q.z))
            m['beard']=rot(-6+2*sin(phase-.3))
            m['slide']=rot(-6+4*sin(phase-.76),3*sin(phase-.56))
        if k==3:
            m['cape']=rot(7+2*sin(phase-.5)-24*push,1.8*sin(phase-.75))
            m['border']=rot(5*sin(phase-.97)-17*push,2*sin(phase-1.11))
        return delta,{k:r for k,r in m.items() if k in self.points}


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=WillowMan(plate)
        rig.animate()
        rig.save()
