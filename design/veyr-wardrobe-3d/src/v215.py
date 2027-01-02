"""Head Coachman. The two maroon points are extensions of his riding breeches."""
from fox_tailoring import *


def build():
    gold=mat('Antique gold','f6b54d',.73,.34)
    mustard,jet,navy,wine,russet='e39b34','251a1a','202238','6d3034','4d3128'
    tan,cord='bd7849','eabc71'
    portrait(52,55,96,734)
    brush(112,185,51,3)
    breeches(wine,russet,68,-7,222,HIDE)
    body,seam=tailoring(jet,mustard,'cb8131',1,159,
        [1.01,1.02,1.14,1.22,1.24,1.38,1.36,1.62,1.68,1.84,1.65,1.53,.85,.82,.83,.83,1,1,1],pleat=.092)
    section('Coach belt')
    belt(532,83,70,russet,HIDE,24)
    ball((0,-75,532),(24,7,17),gold,12,5)
    ball((0,-79,532),(19,5,12),HIDE,10,5)
    for s,side in SIDES:
        foil([(0,-85,532),(s*8,-85,539),(s*13,-83,533),(s*7,-85,526),(0,-86,532)],1.9,gold)
        section(side+' ear hoops')
        for z,r in ((858,6),(875,7)):
            stripe([(s*(58+r*sin(tau*j/10)),4-5*cos(tau*j/10),z+r*cos(tau*j/10)) for j in range(10)],
                   1.94,gold,5,True)
        section(side+' breeches point')
        def tab(t,u):
            a=.21+.29*t+u*(.87-.68*t)
            r=90+26*t+3*sin(pi*t)
            return s*r*sin(a),3+(75+24*t)*cos(a),518-135*t+65*t*u
        rows=[[tab(j/8,u/5) for u in range(6)] for j in range(9)]
        patch(rows,wine)
        foil([row[0] for row in rows]+rows[-1][1:],2,cord)
        bosses(lambda r,h:tab(.73-.6*h,.20+.16*r),HONEY,.9)
        section(side+' sleeve flowers')
        def at(r,h):
            k=min(10,max(1,10-8*h))
            i=int(k)
            return Vector(seam(s,i,2,3)).lerp(Vector(seam(s,i+1,2,3)),k-i)+Vector((s*r*11,9*r,0))
        bosses(at,'783f24',1.8)
        for k in (3,6,9):
            pip(seam(s,k,3,3),4,CREAM)
        for k in (14,17):
            pip(seam(s,k,4,2),4,gold)
        section('Coach braces')
        def front(t,u):
            return ellipse(body,s*(.64+.062*sin(t*pi*.82)+u*.090),547+t*180,6)
        def rear(t,u):
            return ellipse(body,pi+s*(.45-1.15*t+u*.098),545+180*t,8+2*s)
        for fn in (front,rear):
            ribbon([lambda u,k=k:fn(k/14,u) for k in range(15)],tan,cord)
        patch([[front(1,u) for u in (-1,1)],
               [(s*(59+u*7),0,742) for u in (-1,1)],
               [rear(1,u) for u in (1,-1)]],tan)
        for fn in (front,rear):
            pip(fn(.03,0),6,gold)
        p=Vector(front(.62,0))
        buckle((p.x,p.y-4,p.z),8,9,gold)
        section('Waistcoat embroidery')
        for a in (0,pi):
            bosses(lambda q,h:ellipse(body,a+s*(.42+.135*q),565+118*h,3),HONEY,1.22)
        section(side+' trousers stitching')
        # The braid follows the silhouette through each raised trouser pleat.
        lower=form._parts['Joined seat and folded trousers'][0]
        start=147+(11*16 if s>0 else 0)
        def braid(r,t):
            k=8-8*t
            i=int(k)
            p=Vector(lower[start+16*i+4]).lerp(Vector(lower[start+16*(i+1)+4]),k-i)
            return p+Vector((s*(r*9+1.5),r*9-1.5,0))
        bosses(braid,cord,1.15)
        bosses(lambda r,h: (s*(67+8*r-14*h),-54+9*r-3*h,410+h*79),HONEY)
        section(side+' boot rowel')
        x=s*68
        stripe([(x+27*sin(tau*j/12),-30*cos(tau*j/12),68+4*cos(tau*j/12)) for j in range(12)],
               4,HIDE,5,True)
        foil([(x,25,66),(x,45,73)],4,gold)
        for j in range(4):
            a=pi*j/4
            foil([(x,45+12*k*sin(a),73+12*k*cos(a)) for k in (-1,0,1)],[1,3.8,1],gold)
        bosses(lambda r,t:(x+s*(12+r*8),-30+r*3-5*t,129+78*t),HIDE)
    section('Coach braces')
    pip((0,72,616),(10,4,9),gold)
    foil([ellipse(body,0,z,2) for z in range(545,710,12)],1.8,HIDE)
    for z in (561,596,626,661):
        pip(ellipse(body,.048,z,4),4,gold)
    section('Knotted neckerchief')
    for j in range(2):
        stripe([(51*sin(a),-48*cos(a)-4,729+14*j-12*cos(a)+6*sin(2*a+j)) for a in [tau*i/20 for i in range(20)]],
               12,navy,7,True)
    ball((0,-62,719),(16,16,19),navy,10,5)
    for s,side in SIDES:
        def scarf(t,r):
            return (s*(4+17*sin(t*2.7)+r*15*(1-t**4)),-73-35*t-6*cos(r*3.1),722-(84+s*19)*t+4*r)
        patch([[scarf(i/8,r/3) for r in range(-3,4)] for i in range(9)],navy)
        bosses(lambda r,t:scarf(.33+.47*t,.6*r),HONEY,.7)
    metres(1.909)
