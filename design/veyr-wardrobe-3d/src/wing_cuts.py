"""Cloud Orchard cuts in 900 portrait units. Front is -Y, left is +X."""
from math import *
from mathutils import Vector as V
import bpy
import form
import elf_women as adult
from elf_women import (ball,loft,section,grid,patch,foil,stripe,mesh,SIDES,
                       ellipse,profile,bosses,leaf,petals)
from check_elf_women import UPPER,LOWER
from finish_v303 import membranes,WING_LABELS,WINGS
from finish_fox import ease

SKIN='6f3927'
HAIR='281722'
MILK='ffe8c9'
PEARL='e5c4a4'
BRASS='dca658'
BARK='573026'
DARK='302530'
GREEN='303b28'
RUST='9e3024'
YELLOW='e8a437'
STRAW='f8c56d'
RED='c44125'
CYAN='46e1ef'
LIGHT='Cold light'
DIRECTIONS=tuple(SIDES)
SIZES={'S103':(1.772,166,48),'S303':(1.636,192,60)}
WING_HUES={'S103':BARK,'S303':RUST}


def bake(parts):
    membranes(parts)
    # Discard the temporary white grid material once its slot holds the atlas.
    for m in list(bpy.data.materials):
        if not m.users:bpy.data.materials.remove(m)
    lamps=[o for o in parts if o.name==LIGHT]
    if lamps:
        lamp=lamps[0].data.materials[0].copy()
        lamp.name='Watch light'
        bsdf=lamp.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Emission Color'].default_value=(.028,.77,.94,1)
        bsdf.inputs['Emission Strength'].default_value=1
        lamps[0].data.materials[0]=lamp


def face(skin,hair,bob=False,male=False):
    adult.face(2)
    for name in list(form._parts):
        if name not in ('Nape','Cheeks and nose bridge','Brows and mouth','Combed hair'):
            del form._parts[name]
            continue
        p,f,col,_=form._parts[name]
        for j,c in enumerate(col):
            if c==adult.SKIN[2]:col[j]=skin
            if name=='Combed hair' or c==adult.HAIR[2]:col[j]=hair
        if male:
            p[:]=[(x*(1.09+.13*ease((829-z)/47)),y,z) for x,y,z in p]
    section('Crown')
    ball((0,18,847),(50,43,44),hair,15,8)
    for s,side in SIDES:
        ball((s*43,-1,817),(8,7,14),skin,8,4)
        section('Pollen')
        for j in range(5):ball((s*(19+3.1*j),-47+j*2.7,808+3*sin(j)),1.6,STRAW,5,3)
        section(side+' feelers')
        for j in range(3 if not bob else 2):
            end=V((s*(79+5*j),-27-9*j,889-j*31))
            pts=[]
            for i in range(9):
                t=i/8
                pt=V((s*(29+j*5),-30,851-j*8)).lerp(end,t)
                pt.z+=sin(t*pi)*(22+j*2)
                pts.append(pt)
            stripe(pts,[1.45-i*.084 for i in range(9)],BRASS,4)
            ball(pts[-1],(2,2,4.7),YELLOW,6,3)
        section('Crown')
        if bob:
            for j in range(8):
                x=s*(23+4*j)
                stripe([(x*.4,-34+10*j,878),(x,-41+12*j,866),
                        (s*(49+j),-31+11*j,838),(s*(56+j),-14+8*j,809),
                        (s*(55+2*j),-12+9*j,781),(s*(45+2*j),-14+10*j,766)],
                       [9,15,14,13,12,4],hair if j%3 else 'dbbda4',6)
        else:
            for j in range(6):
                a=(j+.45)*pi/6
                ball((s*36*sin(a),14-39*cos(a),865+7*sin(a)),(15,15,15),hair,7,5)
    if bob:ball((0,34,806),(57,37,48),hair,12,6)


def body(code,skin,torso,sleeves,pants,shoe,welt,swell=None,width=1,fullness=0):
    _,reach,stance=SIZES[code]
    rows,seam=adult.blouse(2,torso,swell)
    p,f,col,_=form._parts[UPPER]
    for j,(x,y,z) in enumerate(p):
        if j<294:
            p[j]=(x*width,y*width,z)
        else:
            p[j]=(x+(1 if x>0 else -1)*((reach-162)*ease((737-z)/230)+
                       (width-1)*71*ease((z-489)/149)),y,z)
    rows=[(z,w*width,d*width,x,y*width) for z,w,d,x,y in rows]
    for j,face in enumerate(f):
        if max(face)>=294:
            i=((max(face)-294)//16)%19
            col[j]=sleeves(i,(max(face)-294)%16,1 if max(face)>=598 else -1)
    for s,side in SIDES:
        p,_,col,_=form._parts[side+' hand']
        p[:]=[(x+s*(reach-162),y,z) for x,y,z in p]
        col[:]=[skin]*len(col)
    adult.feet(2,pants,shoe,welt)
    p,fs,c,_=form._parts[LOWER]
    for j,(x,y,z) in enumerate(p):
        s=1 if x>0 else -1
        shift=s*(stance-48)*(1-ease((z-304)/99))
        q=fullness*ease((z-225)/34)*(1-ease((z-363)/49))
        if j<147:
            fit=1+fullness*.144
            p[j]=(x*fit,y*fit,z)
        else:
            p[j]=(s*max(2,abs(x)+s*shift+q*(abs(x)-44)),y*(1+q),z)
    for s,side in SIDES:
        p=form._parts[side+' shoe'][0]
        p[:]=[(x+s*(stance-48),y,z) for x,y,z in p]
    return rows,seam


def pivot(code,s,j,t):
    wave=sin(pi*t)
    wide=code=='S303'
    depth=(81 if wide else 83)+21*j
    return V((s*((44-18*j)+(58-19*j)*t+4*wave),
              depth+(166-22*j)*t+(29+28*j)*wave,715-15*j-(420-129*j)*t))


def finish(code):
    for s,side in SIDES:
        for j,name in enumerate(WINGS):
            section('Wing sockets')
            base=pivot(code,s,j,0)
            ball(base-V((0,20 if j else 13,0)),(10,27 if j else 18,13),WING_HUES[code],8,4)
            stripe([base+V((10*sin(tau*i/12),0,11*cos(tau*i/12))) for i in range(12)],
                   1.94,BRASS,4,True)
            section(side+' '+name)
            rows=[]
            for i in range(19):
                t=i/18
                wave=sin(t*pi)
                w=(28 if j else 39)*wave**.69*(.5+.87*t)+2.4*(1-t)+.56
                rows.append([pivot(code,s,j,t)+V((s*w*u,w*(.19*(1-u*u)-.22*u),6*u*wave))
                             for u in (-1,-.5,0,.5,1)])
            patch(rows,'ffffff')
    u=SIZES[code][0]/900
    for p,*rest in form._parts.values():
        p[:]=[tuple(V(q)*u) for q in p]


def ring_at(x,y,z,w,d,r,colour):
    stripe([(x+w*sin(tau*j/15),y-d*cos(tau*j/15),z) for j in range(15)],r,colour,5,True)
