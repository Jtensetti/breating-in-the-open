"""Rebind the sixteen kit studies and Pibble without changing the gallery files."""
from math import sin, cos, pi, atan2, acos, hypot
import numpy as np
from skin import HERE, Rig, Pose, unpack
from forms import blade, oval

P = 2*pi
ACTIONS = {
    'Bellowram':('Rumble',2.4), 'Brindlehorn':('StormWarning',1.8),
    'Whifflet':('CatchUpdraft',1.65), 'Wickmoth':('SeekAir',1.2),
    'Copperjaw':('BiteOre',1.32), 'Mosswick':('BrushSeed',2.4),
    'Drellak':('TestGrip',2.1), 'Skerrick':('Spread',1.8),
    'Gullump':('FillPouch',1.65), 'Siltwhale':('Dive',3.6),
    'Orrumbel':('ShiftLoad',5.2), 'CradleRay':('Bank',4.8),
    'Vaskyr':('RaiseQuills',2), 'Snowmantle':('Scent',2.8),
    'Duneskip':('SandSweep',1.4), 'Ferryback':('Paddle',3.2),
    'Pibble':('SetDown',1.8)
}

def source(name):
    if name=='Pibble': return HERE.parents[2]/'veyr-study/Pibble.glb'
    return HERE.parent/(name+'.glb')

def rebind(name):
    d,read=unpack(source(name))
    rig=Rig(name)
    nodes=d['nodes']
    root=d['scenes'][0]['nodes'][0]
    def visit(i,origin,parent):
        obj=nodes[i]
        assert not (set(obj)&{'matrix','scale','rotation','skin'})
        key=obj['name']
        at=origin+obj.get('translation',np.zeros(3))
        if i==root:
            assert np.allclose(at,0)
            if name=='Pibble':
                parent='Base'
                rig.joint(parent,at)
        elif 'mesh' in obj or key=='Chest':
            joint=at
            if key=='Chest':joint=np.array([0,.09,0])
            if key.startswith('Ear') and name=='Pibble':
                joint=np.array([-.085 if key=='EarL' else .085,.262,.01])
            if key=='Stone':parent='Base'
            rig.joint(key,joint,parent)
            if 'mesh' in obj:
                for prim in d['meshes'][obj['mesh']]['primitives']:
                    a=prim['attributes']
                    p=read(a['POSITION'])
                    n=read(a['NORMAL'])
                    if 'COLOR_0' in a: c=read(a['COLOR_0'])
                    else: c=d['materials'][prim['material']]['pbrMetallicRoughness']['baseColorFactor'][:3]
                    blend=None
                    if parent and key.startswith(('Wing','Streamer','Tail','Ear','Herbs','Pouch','Bellows','Fin','Quills')):
                        dist=np.linalg.norm(p+at-joint,axis=1)
                        blend=(parent,.72*np.maximum(0,1-dist/(dist.max()*.64))**2)
                    if key=='Coat':blend=('Base',np.clip((.09-p[:,1])/.07,0,1))
                    mat='Glass' if key.startswith(('Eye','Nose')) else 'Pigment'
                    rig.add(key,p+at,n,c,read(prim['indices']),mat,blend)
            parent=key
        else:
            assert not obj.get('children')
            rig.sockets[key]=(parent,at)
        for child in obj.get('children',[]):visit(child,at,parent)
    visit(root,np.zeros(3),None)
    return rig

def fur(r):
    # Plate B1 has overlapping triangular locks on the flanks, bare oval eyes and a cream belly.
    for layer,(y,rx,rz,count) in enumerate(((.282,.094,.084,19),(.249,.126,.112,22),
            (.213,.148,.127,24),(.177,.163,.137,26),(.138,.171,.144,27),(.098,.17,.141,27),(.065,.147,.122,22))):
        for i in range(count):
            a=P*(i+.48*(layer%2))/count
            x,z=sin(a),cos(a)
            if z>(.5 if layer>1 else .36):continue
            noise=sin(i*31.7+layer*11)
            dx=.034 if layer<3 else .014 if layer<5 else -.003
            a0=(x*(rx-.008),y+.008,z*(rz-.008)+.009)
            b0=(x*(rx+dx+.011)+.006*z,y-.043-.009*noise,z*(rz+dx+.011)+.008-.006*x)
            blade(r,'Coat',a0,b0,(x,.18,z),.024+.003*noise,
                  ['BD4F22','CC622B','B4471F','D26B30','BF5826'][(layer*3+i*7)%5])
    for s,k in ((-1,'L'),(1,'R')):
        blade(r,'Ear'+k,(s*.106,.318,.023),(s*.08,.273,.046),(0,0,1),.012,'FFCA87')
        for i in range(3):
            oval(r,'Paw'+k,(s*(.047+i*.013),.141,.197-i*.001),(.009,.013,.008),'793C2B',7)
        for j in range(3):
            oval(r,'Muzzle',(s*(.025+j*.008),.217-(j%2)*.007,.155-j*.002),(.002,.002,.002),'8F4A2A',6)
    for i in range(-4,5):
        x=i*.019
        blade(r,'Bib',(x,.11,.147-4*x*x),(x*.95,.058+.013*abs(i%2),.154-4*x*x),(0,0,1),.017,'FFDB99')
    r.sockets['StoneGrip']=('Stone',r.bind['Stone'])

def pebble(u,release):
    o=Pose()
    wave=sin(P*u)
    # Look first. Carry the block in both hands until it touches down, then retract.
    def ease(a,b):
        x=min(1,max(0,(u-a)/(b-a)))
        return x*x*(3-2*x)
    down=ease(.17,.61) if release else 0
    away=ease(.64,.99) if release else 0
    nod=.19*(ease(0,.17)-ease(.49,.87)) if release else .031*wave
    up=.04*max(0,nod) if release else 0
    o.turn('Chest',nod)
    o.shift('Chest',0,up)
    o.turn('Tail',.1*wave,.22*wave)
    o.shift('Tail',.023*sin(P*3*u)*sin(pi*u)**2,.013*wave,0)
    stone=np.array([0,.145-.095*down,.18+.081*down])
    o.shift('Stone',*(stone-[0,.145,.18]))
    for s,k in [(-1,'L'),(1,'R')]:
        o.turn('Ear'+k,0,0,s*.22*sin(4*P*u)*max(0,wave)**3)
        delta=stone+np.array([s*(.068+.038*away),-.001+.065*away,-.006-.123*away])-[0,.09+up,0]
        x,y,z=delta
        o.shift('Paw'+k,*(np.array([x,y*cos(nod)+z*sin(nod),z*cos(nod)-y*sin(nod)])-
                           [s*.068,.054,.174]))
        o.scale('Eye'+k,1,1-.94*max(0,cos(P*(u-.63)))**120,1)
        o.scale('Light'+k,*([1-.95*max(0,cos(P*(u-.63)))**120]*3))
    return o

def pose(r,u,act):
    name=r.name
    if name=='Pibble':return pebble(u,act)
    o=Pose()
    t=P*u
    v=sin(t)
    b=sin(2*t)
    a=sin(pi*u)**2 if act else 0
    gain=1 if act else .25
    if 'Head' in r.bind:o.turn('Head',.035*b,.082*v,.021*v)
    if name=='Bellowram':
        o.turn('Head',.022*b-.15*a,.036*v,.022*v)
        o.scale('Bellows',1+.04*b+.31*a,1+.065*a,1+.045*b+.29*a)
    if name=='Brindlehorn':o.turn('Neck',.06*v-.2*a,.086*b)
    if name=='Mosswick':
        o.turn('Herbs',-.085*b,.11*a,.09*v+.24*a*sin(3*t))
        o.turn('Head',.24*a,.12*v)
    if name=='Gullump':
        o.turn('Head',-.17*a+.022*v,.022*b)
        o.scale('Pouch',1+.06*v+.35*a,1+.22*a,1+.045*v+.32*a)
    if name=='Orrumbel':
        o.turn('Head',.045*b-.11*a,.06*v+.17*a)
        o.shift('Body',.24*a)
        for key in ('RearL','RearR','ForeL','ForeR'):o.shift(key,-.24*a)
    if name=='Siltwhale':
        o.turn('Body',.28*a)
        o.turn('Tail',.22*v,.32*b*gain)
        o.turn('Dorsal',0,0,.056*v)
    if name=='Skerrick':
        o.turn('Neck',-.2*a+.032*b,.12*v)
        o.turn('Tail',-.23*a,.18*b)
    if name=='Vaskyr':o.turn('Quills',-.092*b-.62*a)
    if name=='Snowmantle':o.turn('Head',.065*v-.32*a,.1*v+.46*a,.07*b)
    if name=='CradleRay':o.turn('Body',.045*b,.18*a,.41*a)
    if name=='Duneskip':o.turn('Head',-.13*a,.22*v*gain,.04*b)
    for k,s in [('L',1),('R',-1)]:
        if name=='Brindlehorn':o.turn('Antler'+k,0,0,s*.049*a*sin(t*12))
        if name=='Whifflet':
            o.turn('Ear'+k,.16*b,s*.12*v,s*(.16*b+.51*a)+.125*a*v)
            o.shift('Body',0,.24*a)
        if name=='Copperjaw':
            o.turn('Mandible'+k,0,s*(.051+.05*v+.46*a-.38*a*max(0,-b)**4))
            o.turn('Head',.12*a,.05*v)
        if name=='Drellak':
            for j in (1,2,3):
                tag=k+str(j)
                curl=max(0,s*sin(t+j*P/3))**3*gain
                o.turn('Hip'+tag,0,.16*curl,s*.15*curl)
                o.turn('Knee'+tag,0,0,-s*.12*curl)
                o.turn('Palm'+tag,0,.32*curl,0)
        if name=='Skerrick':o.turn('Wing'+k,0,-s*.18*a,s*(.43*a+.053*b))
        if name=='Siltwhale':o.turn('Fin'+k,0,-s*.25*a,s*.15*v)
        if name=='Ferryback':
            for part,phase in [('Fore',t),('Hind',t+2.2)]:
                o.turn(part+k,0,s*.43*gain*sin(phase),s*.13*gain*cos(phase))
                o.turn(part+'Paddle'+k,.25*gain*cos(phase),s*.32*gain*sin(phase-.65))
        if name=='Wickmoth':
            o.turn('Wing'+k,0,0,s*(.16+(.78 if act else .41)*sin((5 if act else 8)*t)))
            o.turn('Feeler'+k,.16*b,s*.093*v)
            o.shift('Body',0,.068*a+.012*b)
        if name=='CradleRay':
            o.turn('Wing'+k,0,0,s*(.132*v+.195*a))
            o.turn('Streamer'+k,.18*sin(t-.4*s),-.29*a+.086*b)
        if name=='Vaskyr':
            o.turn('Wing'+k,0,0,s*(.21*b+.41*a))
            o.turn('Wrist'+k,0,0,s*(.18*sin(2*t-.84)-.23*a))
            o.turn('Tail'+k,.09*v,s*.21*a)
        if name=='Duneskip':
            o.turn('Fin'+k,0,s*.23*gain*b,s*.1*v)
            o.turn('Flipper'+k,0,s*.31*gain*v,s*.32*gain*max(0.,b))
    return o

def gait(r,u,stride):
    # Lateral sequence walk. A 60% stance with constant world speed, two-link
    # planar IK and level hoof soles. World +Z travel is supplied by the actor.
    o=Pose()
    ram=r.name=='Bellowram'
    sink=(.052 if ram else .048)+.009*cos(4*pi*u)
    o.shift('Body',0,-sink,0)
    o.turn('Head',.039*sin(4*pi*u),.031*sin(2*pi*u))
    if not ram:o.turn('Neck',.056*sin(4*pi*u-.4),.035*cos(2*pi*u))
    for k,offset in [('HindL',0),('ForeL',.25),('HindR',.5),('ForeR',.75)]:
        phase=(u-offset)%1
        swing=max(0,(phase-.60)/.4)
        reach=stride*(.30-phase+swing*swing*(3-2*swing))
        lift=(.16 if ram else .125)*sin(pi*swing)**2
        y1,z1=r.local(k+'Knee')[1:]
        y2,z2=r.local(k+'Hoof')[1:]
        a,b=hypot(y1,z1),hypot(y2,z2)
        y,z=y1+y2+sink+lift,reach
        angle=atan2(z,-y)
        c=(y*y+z*z-a*a-b*b)/(2*a*b)
        assert abs(c)<1, (k,u,c)
        elbow=acos(c)*(1 if k.startswith('Hind') else -1)
        top=angle-atan2(b*sin(elbow),a+b*cos(elbow))
        first=atan2(z1,-y1)-top
        second=atan2(z2,-y2)-top-elbow
        o.turn(k,first)
        o.turn(k+'Knee',second-first)
        o.turn(k+'Hoof',-second)
    return o

if __name__=='__main__':
    for name,(action,duration) in ACTIONS.items():
        r=rebind(name)
        if name=='Pibble':fur(r)
        r.clip('Idle',2.4 if name=='Wickmoth' else 3.6,lambda u:pose(r,u,False))
        r.clip(action,duration,lambda u:pose(r,u,True),loop=name!='Pibble')
        if name in ('Bellowram','Brindlehorn'):
            stride=1.05 if name=='Bellowram' else .89
            r.clip('Walk',1.20 if name=='Bellowram' else .96,lambda u:gait(r,u,stride),
                   rate=50 if name=='Bellowram' else 62.5,stride_m=stride,stance_fraction=.6)
        print(name,len(r.bind),list(r.anim))
        r.save()
