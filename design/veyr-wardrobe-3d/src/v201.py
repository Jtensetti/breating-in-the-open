"""Race in Oruun. Side pockets and two independently trimmed points at the back."""
from elf_women import *


def build():
    k=1
    face(k)
    teal,denim,copper,gold,scarlet='1d4754','302c38','be6d28','eec17a','ae2a21'
    gilt=mat('Medallion','d69d51',.65,.3)
    def cut(x,y,z):
        if z<567:return denim
        if y<0 and abs(x)<(z-562)*.23:return SKIN[k]
        return teal
    sleeve=[1,.98,.84,.83,.76,.83,.76,.84,.85,.82,.87,.82,.84,.83,.91,.89,.82,.81,.82]
    body,seam=blouse(k,teal,sleeve,cut)
    legs=feet(k,denim,scarlet,HIDE)
    section('Ochre brim')
    def brim(u,t):
        a=tau*u
        d=53+67*t
        high=11*sin(a)-12*cos(a+2.25)
        z=867+t*high+23*sin(a-.12)*t*t+19*cos(a)*t+12*sin(3*a)*t*t
        return d*sin(a),4-(55+53*t)*cos(a),z
    rows=[[brim(j/42,t/7) for j in range(42)] for t in range(8)]
    grid(rows,lambda i,j:gold if i==6 else 'b7721f',cap=False)
    stripe(rows[-1],3.7,'cd8428',5,True)
    section('Creased crown')
    grid([[(w*sin(tau*j/24),3-d*cos(tau*j/24),z-6*sin(j*tau/24)-q*cos(j*tau/12)) for j in range(24)]
          for z,w,d,q in ((849,51,50,0),(865,54,54,0),(883,48,53,1),(908,41,43,5),
                          (915,34,34,6),(901,22,25,5))],
         lambda i,j:'952021' if i==1 else 'bb7722')
    for s,side in SIDES:
        section(side+' brim leaves')
        for j in range(2):
            a=s*(.13+.14*j)
            bosses(lambda x,t:Vector(brim(a+.07*t*s,.78+.096*x))+Vector((0,0,3)),gold if j!=1 else JADE)
        section(side+' streaming ribbon')
        def ribbon(j,t):
            return 15*s+j*11+23*sin(5*t+s)+s*25*t,103+68*t+25*sin(8*t),860-(217+21*s)*t+13*j*t
        patch([[ribbon(x,i/14) for x in (-1,-.77,.44,1)] for i in range(15)],
              lambda i,j:scarlet if j else '821715')
        stripe([(0,56,876),(s*10,82,875),ribbon(0,0)],[7,10,9],scarlet,6)
        for j in (-1,-.5,0,.5,1):
            foil([ribbon(j,1),ribbon(j,1.05),ribbon(j,1.095)],1.9,scarlet)
        section(side+' gold hoop')
        stripe([(s*(47+5*cos(tau*j/10)),-7,797+9*sin(tau*j/10)) for j in range(10)],
               1.27,gilt,4,True)
    section('Teal choker')
    collar=[(719,51,50,0,0),(733,46,41,0,0),(751,39,37,0,-1),(760,41,39,0,0)]
    rows=[[ellipse(collar,.33+i*(tau-.66)/21,z) for i in range(22)] for z,*_ in collar]
    patch(rows,teal)
    foil(rows[-1],1.6,gold)
    section('Jade clasp')
    stripe([(-25,-36,748),(0,-49,725),(25,-36,748)],2.3,gilt,5)
    ball((0,-54,723),(10,7,10),JADE,10,6)
    for s in (-1,1):
        foil([ellipse(body,s*.056,z,6) for z in range(630,718,10)],1.58,gilt)
    section('Racing belt')
    belt(549,70,62,HIDE,copper,25)
    concho((0,-65,550),gilt,16)
    section('Jacket point')
    def point(a,t):
        return ellipse(body,a,560+20*abs(sin(a))+t*96,2)
    rows=[[point(.2+j*(tau-.4)/30,h) for j in range(31)] for h in (0,.05,.18)]
    patch(rows,lambda i,j:gold if i==0 else teal)
    section('Scalloped yoke')
    def yoke(a,t):
        z=537-t*(27+21*(1-abs(sin(4*a)))**3+8*cos(a+pi))
        return (71+13*t)*sin(a),2-(60+9*t)*cos(a),z
    grid([[yoke(j*tau/48,t) for j in range(48)] for t in (0,.16,.85,.95,1)],
         lambda i,j:'aa5130' if i in (0,2) else FLAX,cap=False)
    for s,side in SIDES:
        section(side+' jacket braid')
        foil([ellipse(body,s*(.18+.36*t/12),563+14*t,5) for t in range(13)],1.7,gold)
        for a,b in ((.35,.86),(2.93,2.4)):
            def bloom_at(u,t):
                return ellipse(body,s*(a+(b-a)*t+.19*u),574+t*125,4)
            bosses(bloom_at,gold,1.36)
            if a<1:
                petals(bloom_at(0,1.02),12,'b14824')
        section(side+' gold sleeve')
        for i in (2,9):
            bosses(lambda r,t:seam(s,round(i+6-6*t),round(2+r*2),3),gold,1.15)
        petals(seam(s,1,1,6),12,copper)
        section(side+' side pocket')
        def pocket(t,u):
            a=1.36+u*.36
            return s*(86+11*t)*sin(a),3-(67+9*t)*cos(a),491-53*t+7*abs(u)*t
        rows=[[pocket(i/4,u/3) for u in range(-3,4)] for i in range(5)]
        patch(rows,'423944')
        foil(rows[-1],1.1,HIDE)
        for end in (0,-1):foil([r[end] for r in rows],1.14,HIDE)
        section(side+' breech seam')
        pts=[ellipse(legs,1.11,215+j*10,2) for j in range(19)]
        foil([(s*x,y,z) for x,y,z in pts],1.23,'926244')
        section(side+' boot stitching')
        for sign in (-1,1):
            bosses(lambda r,t:(s*56+sign*(6+12*t)+r*7,-31-3*t,84+111*t),gold,.86)
        stripe([(s*56+37*sin(a),6-42*cos(a),211+14*abs(sin(a)))
                for a in [tau*i/16 for i in range(16)]],1.6,gold,4,True)
    metres(k)
