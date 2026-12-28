"""Veyr animal studies. Run with Blender in background mode. See README.md.

All coordinates below are absolute authoring coordinates in metres.
The first axis goes forward, the second is the animal's left and Z goes up.
Local axes of the moving parts match the body at rest.
"""
import math
from math import sin, cos, pi, tau
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils import Vector as V

OUT = Path(__file__).resolve().parent
SIDES = ((-1, 'R'), (1, 'L'))
INK, BROWN, WARM, BONE, GOLD = '271d2d','553644','af5940','ffdfa8','f8ac38'
IVORY, BLUE, TEAL, MOSS, LEAF = 'fff4d8','234464','248e8e','396861','9aba4a'


def blender(v):
    return V((v[1], -v[0], v[2]))


def tint(hexcode):
    return [int(hexcode[k:k+2],16)/255 for k in (0,2,4)] + [1]


class Part:
    def __init__(self, name, pos=(0,0,0), parent=None):
        self.name = name
        self.p = V(pos)
        self.parent = parent
        self.children = []
        self.xyz, self.faces, self.paint = [], [], []
        if parent:
            parent.children.append(self)

    def joint(self, name, pos):
        return Part(name, pos, self)

    def loft(self, rings, col):
        # Quad strips and tapered tips. Faces are coloured independently.
        points = []
        spans = []
        for ring in rings:
            spans.append(range(len(points), len(points)+len(ring)))
            points.extend(ring)
        n = max(map(len, spans))
        palette = col if isinstance(col, list) else [col]
        base = len(self.xyz)
        self.xyz.extend(blender(V(q) - self.p) for q in points)
        for i, (a,b) in enumerate(zip(spans, spans[1:])):
            assert len(a) in (1,n) and len(b) in (1,n)
            for k in range(n):
                p,q = k, (k+1)%n
                face = (a[0],b[q],b[p]) if len(a)==1 else (
                    (a[p],a[q],b[0]) if len(b)==1 else (a[p],a[q],b[q],b[p]))
                self.faces.append(tuple(base+j for j in face))
                self.paint.append(palette[i % len(palette)])
        for end,c in [(spans[0],palette[0]),(spans[-1],palette[-1])]:
            if len(end)>1:
                self.faces.append(tuple(base+j for j in end))
                self.paint.append(c)

    def form(self, col, profile, n=10, axis='z', phase=0):
        # Swept torso or horizontal body. Each row is x, y, z, width radii.
        rings=[]
        for x,y,z,a,b in profile:
            ring=[]
            if a==0 or b==0:
                rings.append([(x,y,z)])
                continue
            for i in range(n):
                t=tau*i/n+phase
                r,h=a*cos(t),b*sin(t)
                ring.append((x+r,y+h,z) if axis=='z' else (x,y+r,z+h))
            rings.append(ring)
        self.loft(rings,col)

    def egg(self, col, at, size, n=8, m=5):
        x,y,z=at
        a,b,c=size
        rows=[]
        for k in range(m+1):
            t=pi*(k/m - .5)
            r=cos(t) if 0<k<m else 0
            rows.append((x,y,z+c*sin(t),a*r,b*r))
        self.form(col,rows,n)

    def tube(self, col, pts, radii, n=7, ratio=1):
        # Parallel transport prevents the cross section flipping near a pole.
        line = list(map(V,pts))
        if isinstance(radii,(float,int)):
            radii=[radii]*len(pts)
        assert len(line)==len(radii)
        rings=[]
        last=None
        for i,(p,r) in enumerate(zip(line,radii)):
            t=(line[min(i+1,len(line)-1)]-line[max(i-1,0)]).normalized()
            if last is None:
                u=t.orthogonal().normalized()
            else:
                u=(last-t.dot(last)*t).normalized()
                if u.length < .1:
                    u=t.orthogonal().normalized()
            last=u
            v=t.cross(u)
            rings.append([p] if not r else [
                p + u*(r*cos(tau*j/n)) + v*(r*ratio*sin(tau*j/n)) for j in range(n)])
        self.loft(rings,col)

    def blade(self, col, a,b,w,thickness=.23,up=(0,0,1),bend=0):
        # Tapered leaf or flight feather with a raised keel.
        start,end = V(a),V(b)
        d=end-start
        side=d.cross(V(up)).normalized()
        if side.length<.1:
            side=d.orthogonal().normalized()
        normal=side.cross(d).normalized()
        rings=[[start]]
        for k,r in ((.33,.79),(.62,1)):
            p=start+d*k+normal*bend
            rings.append([p+side*w*r,p+normal*w*thickness*r,p-side*w*r,p-normal*w*.55*thickness*r])
        self.loft(rings+[[end]],col)

    def build(self, mat, parent=None):
        mesh=None
        if self.xyz:
            mesh=bpy.data.meshes.new(self.name+'Mesh')
            mesh.from_pydata(self.xyz, [], self.faces)
            assert not mesh.validate(), self.name
            mesh.update()
            colors=mesh.color_attributes.new(name='Plumage', type='BYTE_COLOR', domain='CORNER')
            mesh.color_attributes.active_color=colors
            for f,c in zip(mesh.polygons,self.paint,strict=True):
                rgba=tint(c)
                for i in f.loop_indices:
                    colors.data[i].color_srgb=rgba
            bm=bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(mesh)
            bm.free()
            mesh.materials.append(mat)
        o=bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(o)
        o.parent=parent
        o.location=blender(self.p - self.parent.p if parent else self.p)
        for part in self.children:
            part.build(mat,o)


def eye(part,p,s,iris=GOLD,dir=(.69,.72,.05)):
    o,t = V(p),V(dir).normalized()
    for col,d,r in [(INK,0,1),(iris,.32,.82),(INK,.65,.59)]:
        part.egg(col,o+t*(s*d),(s*r,)*3,n=8,m=4)
    part.egg(IVORY,o+t*(s*1.14)+V((0,0,.26*s)),(s*.18,)*3,6,3)


def spots(part,col,pts):
    for x,y,z,r in pts:
        part.egg(col,(x,y,z),(r,r,r),6,3)


def ungulate(body,root,height,coat,sock,hoof,foot=.103):
    # Legs bend in opposite directions at the fore knee and hind hock.
    for sign, tag in SIDES:
        for i,ax in enumerate(root):
            h=height
            x,y,z=ax[0],ax[1]*sign,ax[2]
            bend=h*(.12 if i==0 else -.19)
            u=x+(.03 if sign==1 else -.07)*h
            elbow=(x-bend*.42,y,z*.76)
            mid=(u+bend,y*1.11,h*.61)
            ankle=(u-bend*.42,y*1.15,h*.22)
            name=('Fore' if i==0 else 'Hind')+tag
            top=body.joint(name,(x,y,z))
            top.tube(coat,[(x,y,z),elbow,mid],[h*.23,h*(.18 if i else .14),h*.085],8)
            top.egg(coat,elbow,(h*.17,h*.15,h*.22))
            lower=top.joint(name+'Knee',mid)
            lower.tube([coat,sock,sock],[mid,(mid[0],mid[1],mid[2]-.07*h),ankle,(u,y*1.15,.095*h)],
                       [h*.094,h*.1,h*.054,h*.068],7)
            toe=lower.joint(name+'Hoof',ankle)
            for side in (-1,1):
                y1=y*1.15+side*foot*.41
                toe.form(hoof,[(u+.06*h,y1,0,foot*1.22,foot*.49),
                                (u+.06*h,y1,.038*h,foot*1.19,foot*.49),
                                (u,y1,.137*h,foot*.69,foot*.36)],6)


def Bellowram(body):
    wool=['e2af77','f2ce90','ffdfac']
    dark='54343a'
    body.form(['cd9365','d8a470','e2af77','efc98b','e9b781','d7a169'],[
        (-1.68,0,1.71,0,0),(-1.43,0,1.69,.55,.5),(-1.05,0,1.7,.67,.61),
        (-.42,0,1.67,.66,.58),(.38,0,1.66,.68,.67),(.97,0,1.71,.78,.64),
        (1.45,0,1.75,.65,.58),(1.72,0,1.9,0,0)],12,'x')
    ungulate(body,[(.88,.45,1.58),(-1,.43,1.58)],1.32,dark,'42303a','352334',.137)
    body.tube(wool,[(-1.4,0,2),(-1.77,0,1.77),(-1.93,0,1.32)],[.12,.19,0])
    for s,k in SIDES:
        for i in range(8):
            x=-1.38+i*.36
            y=(.38+.12*cos(x))*s
            for j in range(2):
                start=(x,y+s*j*.12,2.18-j*.36)
                end=(x-.37,y+s*(.41-j*.06),1.6-.41*j-.125*sin(i*3))
                body.blade(wool[(i+j)%3],start,end,.25,.92,up=(0,s,0),bend=.09)
        for i in range(4):
            body.blade(wool[i%3],(1.58,s*.48,2.72-i*.24),(.89,s*.89,2.29-i*.31),.29,.94,up=(0,s,0),bend=.1)
    body.joint('Seat1',(.35,0,2.34))
    body.joint('Seat2',(-.58,0,2.27))
    body.tube('f2cc97',[(.8,0,1.84),(1.29,0,2.23),(1.7,0,2.68)],[.56,.72,.4],10)
    bellows=body.joint('Bellows',(1.55,0,2.61))
    bellows.form(['a12d28','ca4328','e05c31','c9442d','a63229'],[
        (1.34,0,1.06,0,0),(1.44,0,1.2,.46,.52),(1.59,0,1.57,.52,.56),
        (1.74,0,1.91,.37,.53),(1.84,0,2.35,.24,.35),(1.98,0,2.59,.19,.28)],12)
    for i in (-2,-1,0,1,2):
        bellows.tube('a3342b' if i%2 else 'ef6434',[
            (1.91,i*.109,2.52),(2.08-.03*abs(i),i*.169,1.92),
            (2.1-.049*abs(i),i*.177,1.55),(1.78-.05*abs(i),i*.157,1.19),
            (1.48,i*.085,1.1)],[.027,.049,.058,.035,.02],5)
    head=body.joint('Head',(1.44,0,2.49))
    head.form(['dfa66f','f5ca91',BONE,'ffe2ac','ffedc8','d6a36a'],[
        (1.23,0,2.66,.15,.13),(1.53,0,2.72,.47,.52),(1.83,0,2.77,.5,.5),
        (2.07,0,2.77,.388,.34),(2.26,0,2.65,.27,.25),(2.48,0,2.66,.25,.19),
        (2.57,0,2.68,.17,.11)],12,'x')
    head.egg(dark,(2.53,0,2.715),(.092,.187,.086))
    for s,k in SIDES:
        head.tube(BROWN,[(2.53,0,2.6),(2.43,s*.195,2.59),(2.3,s*.254,2.62)],.017,5)
        head.blade('f9d99d',(1.65,s*.29,2.96),(1.33,s*.9,2.71),.17,.5,(0,s,1),.01)
        head.blade('edb87c',(2.01,s*.315,2.72),(1.76,s*.49,2.13),.245,.72,(0,s,0),.06)
        head.blade('cf492d',(2.115,s*.327,2.799),(2.104,s*.233,2.485),.099,.58,(0,s,0),.036)
        eye(head,(2.078,s*.322,2.89),.099, 'ec8e2c',(.55,s*.86,.11))
        head.blade('e4a462',(1.81,s*.46,3.126),(2.23,s*.222,2.92),.09,1,(0,s,0),.04)
        horn=head.joint('Horn'+k,(1.59,s*.34,3))
        cur=[]
        # Heavy curl starts beside the skull. The final tube flares into a resonator.
        for j in range(18):
            t=pi*(.235+j*1.758/17)
            cur.append((1.38+.723*cos(t),s*(.272+.053*j),2.946+.598*sin(t)))
        cur.extend([(2.16,s*1.41,3.035),(2.34,s*1.75,3.18)])
        radii=[.275-i*.0053 for i in range(18)]+[.238,.396]
        horn.tube('844225',[(1.61,s*.23,2.911),cur[0],cur[1]],[.218,.27,.25],10)
        horn.tube(['87412a','ab5c2c','be6c31'],cur[:-1],radii[:-1],10)
        # Recessed mouth with lip and dark end.
        end=V(cur[-1])
        vec=V((.53,s*.91,.42)).normalized()
        u=vec.cross(V((0,0,1))).normalized()
        v=vec.cross(u).normalized()
        rings=[]
        for p,r in [(V(cur[-2]),.238),(end,.399),(end+vec*.019,.355),
                    (end-vec*.19,.206),(end-vec*.28,.104)]:
            rings.append([p+(u*cos(tau*j/10)+v*sin(tau*j/10))*r for j in range(10)])
        horn.loft(rings,['c77534','ffce66','f6a238','8a4224'])
        for j in (3,6,9,12,15):
            horn.tube('ed9f4d',[V(cur[j]).lerp(V(cur[j-1]),.086),
                                V(cur[j]).lerp(V(cur[j+1]),.086)],radii[j]+.007,10)
        horn.joint('Grip'+k,cur[14])


def Brindlehorn(body):
    coat='ae5932'
    body.form(['e5984e',coat,'cd6735','b34c29'],[
        (-1.24,0,1.24,0,0),(-.91,0,1.25,.408,.466),(-.44,0,1.27,.409,.388),
        (.13,0,1.26,.409,.42),(.57,0,1.265,.427,.47),(.92,0,1.33,.16,.22)],12,'x')
    ungulate(body,[(.607,.25,1.24),(-.825,.25,1.28)],1.13,coat,'713a35','392837',.095)
    body.joint('Seat1',(-.12,0,1.68))
    body.tube([coat,BONE],[(-.94,0,1.52),(-1.28,0,1.43),(-1.41,0,1.17)],[.092,.15,0])
    neck=body.joint('Neck',(.46,0,1.42))
    neck.form([coat,'e3924c','633332',BONE,'713535','c56d3a','773633','deb07a'],[
        (.53,0,1.22,.36,.33),(.60,0,1.51,.39,.33),(.65,0,1.62,.337,.301),
        (.69,0,1.72,.302,.272),(.73,0,1.77,.28,.259),(.77,0,1.85,.251,.235),
        (.84,0,1.96,.237,.212),(.92,0,2.025,.23,.197),(1.01,0,2.21,.183,.16)],10)
    for i in range(6):
        x=.32+i*.09
        neck.blade('633341', (x,0,1.59+.116*i),(x-.206,0,1.74+.118*i),.134,.93,(0,1,0))
    head=neck.joint('Head',(.96,0,2.14))
    head.form(['bd6533','d48942','db9152',BONE,'dd9c65'],[
        (.78,0,2.209,.09,.13),(1.03,0,2.22,.24,.264),(1.21,0,2.21,.223,.227),
        (1.36,0,2.11,.16,.158),(1.56,0,2.078,.14,.118),(1.608,0,2.078,.085,.081)],10,'x')
    head.egg(BROWN,(1.59,0,2.114),(.05,.13,.06))
    for s,k in SIDES:
        eye(head,(1.244,s*.179,2.257),.066,'64c6b6',(.51,s*.86,.03))
        head.blade(BONE,(1.09,s*.209,2.38),(1.362,s*.124,2.328),.05,.82,(0,s,0),.02)
        head.blade(coat,(.926,s*.116,2.29),(.558,s*.446,2.478),.119,.61,(1,0,.42),.065)
        head.blade('edb884',(.91,s*.165,2.31),(.59,s*.448,2.472),.06,.51,(1,0,.42),.087)
        antler=head.joint('Antler'+k,(1.036,s*.125,2.395))
        antler.tube([BROWN,'87472b',WARM,GOLD],[(1.036,s*.125,2.395),
                    (.931,s*.231,2.537),(.59,s*.307,2.667),(.407,s*.43,2.89),(.367,s*.42,3.015)],
                    [.08,.062,.047,.03,0])
        for i in range(3):
            x=.926-.144*i
            antler.tube(['995329',GOLD],[(x,s*(.23+.039*i),2.52+.063*i),
                         (x+.055,s*(.28+.058*i),2.71+.113*i),(x+.174,s*(.29+.078*i),2.793+.142*i)],
                        [.044,.03,0],6)
        for i in range(5):
            spots(body,BONE,[(-.874+i*.14,s*(.34+.009*i),1.485-.021*i,.049 if i<3 else .033)])


def Copperjaw(body):
    slate='314450'
    shell='355357'
    copper='cd6032'
    body.form([slate,shell,'3e6e66',shell],[
        (0,0,.305,.88,.419),(-.05,0,.56,1.36,.812),(-.105,0,.87,1.28,.813),
        (-.23,0,1.22,1.034,.692),(-.276,0,1.394,.362,.241)],12)
    body.joint('Seat1',(-.28,0,1.394))
    for s,k in SIDES:
        for i in range(3):
            x=.711-i*.75
            # Interleaved shoulder plates lift as the shell ventilates.
            body.blade([shell,'4b816f','356364'][i],(x+.21,s*.175,1.33-.061*abs(i-1)),
                       (x-.346,s*.909,.62),.436,.459,(0,s,.98),.115)
            shoulder=(x,s*.556,.747)
            leg=body.joint('Coxa'+k+str(i),shoulder)
            x+=.303*(1-i)
            knee=(x,s*1.092,1.015)
            leg.tube([slate,copper],[shoulder,(x,s*.98,.97),knee],[.2,.154,.201])
            shin=leg.joint('Shin'+k+str(i),knee)
            ankle=(x+.17*(1-i),s*1.339,.143)
            shin.tube([slate,'344c52',INK],[knee,(x,s*1.257,.747),ankle,(ankle[0],s*1.4,.08)],
                      [.179,.151,.078,.073])
            for j in [1,-1]:
                shin.tube(copper,[ankle,(ankle[0]+j*.11,s*1.435,.068),
                          (ankle[0]+j*.21,s*1.503,0)],[.09,.066,0])
        for x,y,z in [(-.41,.4,1.298),(-.56,.5,1.244),(.12,.536,1.231),(.5,.679,1.057)]:
            body.egg('9daa66',(x,s*y,z),(.165,.102,.068),7,4)
    head=body.joint('Head',(.83,0,.621))
    head.form(['542e33','702e28',copper,'ec8d47'],[(.874,0,.324,.337,.308),
        (1.16,0,.46,.527,.623),(1.234,0,.738,.552,.619),(1.182,0,1.074,.34,.467),
        (1.035,0,1.274,.235,.215)])
    for s,k in SIDES:
        eye(head,(1.615,s*.341,.744),.12,'75e3be',(.886,s*.46,.046))
        p=(1.433,s*.401,.523)
        jaw=head.joint('Mandible'+k,p)
        jaw.tube(['ac4b2d',copper,'ed8f42','ffbf61'],[p,(1.76,s*.527,.454),
                 (2.062,s*.426,.439),(2.268,s*.271,.602),(2.282,s*.042,.856)],
                 [.182,.209,.169,.108,0],8)
        for j in range(3):
            x=1.8+j*.123
            jaw.tube('f9b251',[(x,s*(.479-.04*j),.468),(x+.04,s*.161,.618)],[.097,0],6)
        head.tube([BROWN,copper],[(1.324,s*.187,1.067),(1.665,s*.307,1.182),
                  (1.936,s*.511,1.291)],[.05,.036,.023])
        head.egg(GOLD,(1.94,s*.51,1.291),(.083,.039,.043),6,4)
    body.joint('Tow',(-1.35,0,.687))


def pine(part,p,h):
    x,y,z=p
    part.tube(BROWN,[(x,y,z),(x,y,z+h*.82)],[.078*h,.023*h],6)
    for i,col in enumerate(('1a4546','295956','4a7c5c')):
        part.form(col,[(x,y,z+h*(.15+.22*i),h*(.31-.042*i),h*(.28-.038*i)),
                     (x,y,z+h*(.73+.14*i),0,0)],8)


def Orrumbel(body):
    granite='60545b'
    body.form(['45435a',granite,'796e68','828577','65824e'],[
        (0,0,2.73,2.32,1.5),(.1,0,3.8,4.14,2.73),(-.17,0,4.95,4.38,3),
        (-.22,0,5.51,4.23,2.93),(-.24,0,6.17,4.64,3.25),(-.24,0,6.5,4.49,3.07)],
        12, phase=pi/12)
    for s,k in SIDES:
        for d,t in [(-1,'Rear'),(1,'Fore')]:
            name=t+k
            knee=(2.76*d,s*1.973,2.135)
            upper=body.joint(name,(d*2.35,s*1.63,4.13))
            upper.form([granite,'948a7e','5b5958'],[(d*2.76,s*1.973,1.91,.714,.772),
                  (d*2.69,s*1.94,2.85,1.017,.98),(d*2.52,s*1.91,3.1,1.192,1.074),
                  (d*2.34,s*1.69,4.96,1.405,1.392)],8)
            lower=upper.joint(name+'Knee',knee)
            lower.form(['494757','686062','9a8474','63585d'],[(d*2.99,s*2.024,0,1.198,.984),
                   (d*2.99,s*2.024,.6,1.114,.95),(d*2.82,s*1.995,.95,.893,.875),
                   (d*2.752,s*1.976,1.35,.76,.811),(d*2.77,s*1.955,2.44,.937,.83)],8)
            for i in range(3):
                lower.form('514551',[(d*2.99+.953,s*(1.53+.434*i),0,.45,.273),
                      (d*2.99+.786,s*(1.53+.434*i),.509,.318,.261)],6)
        for i in range(6):
            x=-3.6+1.316*i
            y=s*(3.28-.098*x*x)
            body.tube([granite,'817973','5c7351'],[(x,y,4.34+.41*sin(3*i)),(x,y*.963,5.16),
                      (x,y*.91,6.04),(x,y*.919,6.37)],[.202,.657,.77,.641],6)
        for i in range(7):
            x=-3+i*.97
            body.blade('88a547',(x,s*(3.03-.07*x*x),6.408),
                     (x-.34,s*(3.41-.079*x*x),5.279+.41*cos(i)),.311,.41,(0,s,0))
    for i,(x,y) in enumerate([(2.56,.45),(1.08,-1.28),(-.31,-.61),(-1.77,-1),(-2.87,.81)]):
        body.joint('Perch'+str(i+1),(x,y,6.5))
    for i,(x,y,h) in enumerate([(-2.5,1.64,2.83),(-1.8,1.51,1.93),(-1.04,1.34,3.97),
                                   (.21,1.49,2.49),(2.66,-1.41,1.63)]):
        pine(body,(x,y,6.46),h)
        if i in (0,3):
            body.joint('Grip'+str(i//3+1),(x-.07,y-.15,7.36))
    for x,y,w in [(-2.9,-1.04,.61),(.418,1.44,.78),(-.544,2.24,.55)]:
        body.egg('8d8a78',(x,y,6.38),(w,w*.86,w),6,4)
    # A nest, three eggs and a small broken snag record the life on its back.
    body.egg('a67439',(-.5,1,6.519),(.396,.396,.095),10,4)
    body.tube('95512b',[(-.5+cos(i*tau/10)*.39,1+sin(i*tau/10)*.389,6.595) for i in range(11)],.109)
    spots(body,'c7ebcf',[(-.35,1,6.69,.13),(-.559,1.174,6.69,.11),(-.461,.84,6.694,.11)])
    head=body.joint('Head',(3.121,0,4.29))
    head.form([granite,'716663','86776c','a49a83','72834f'],[(4.743,0,2.714,.83,.814),
              (4.72,0,3.088,1.24,1.02),(4.451,0,3.517,1.45,1.195),
              (4.212,0,4.615,1.688,1.496),(4.314,0,5.056,1.631,1.543),
              (4.121,0,5.524,1.415,1.194)],10)
    for s,k in SIDES:
        eye(head,(5.461,s*.838,4.105),.302,'f6a228',(.68,s*.69,.03))
        head.blade('918377',(5.695,s*.106,4.623),(4.65,s*1.54,4.743),.395,.888,(.46,s*.384,.49),.229)
        head.blade('b7ba75',(5.053,s*.94,3.129),(5.09,s*1.029,1.868),.372,.88,(0,s,0))


def Skerrick(body):
    blue='295875'
    jade='44b49e'
    body.form([blue,'36888d',TEAL,blue],[
        (-1.6,0,1.64,.18,.157),(-.74,0,1.67,.334,.28),(-.12,0,1.6,.416,.417),
        (.57,0,1.636,.514,.543),(.905,0,1.71,.259,.356)],10,'x')
    tail=body.joint('Tail',(-1.35,0,1.64))
    for j in range(7):
        tail.blade([blue,jade,GOLD],(-1.26,0,1.7),(-2.78+.135*abs(j-3),.172*(j-3),1.186+.039*abs(j-3)),.164,.42,bend=.068)
    body.joint('Seat1',(-.295,0,2.006))
    for s,k in SIDES:
        knee=(.347,s*.398,1.149)
        hip=body.joint('Thigh'+k,(-.196,s*.261,1.68))
        hip.tube(TEAL,[hip.p,(.019,s*.366,1.447),knee],[.28,.302,.141])
        shin=hip.joint('Knee'+k,knee)
        ankle=(-.32,s*.469,.664)
        shin.tube([INK,BROWN],[knee,(.198,s*.44,1.006),ankle],[.156,.136,.092])
        leg=shin.joint('Ankle'+k,ankle)
        foot=(.03,s*.49,.106)
        leg.tube(['bd733d','e8973e','db7832'],[ankle,(-.221,s*.47,.49),
                 (-.172,s*.479,.41),foot],[.116,.065,.067,.088])
        for j in range(-1,2):
            end=(.409-.093*abs(j),s*.49+j*.149,.063)
            leg.tube(['b8763b',INK],[foot,end,(end[0]+.072,end[1],0)],[.078,.043,0])
        wing=body.joint('Wing'+k,(.567,.311*s,1.79))
        wing.tube('36888d',[wing.p,(.53,.61*s,1.63),(.14,s*1.024,1.515)],[.221,.177,.083])
        for i in range(8):
            x=.666-i*.082
            wing.blade([blue,INK,TEAL] if i%2 else [TEAL,blue,'9ca898'],
                       (x,.47*s,1.71),(.19-i*.235,s*(1.146+i*.076),.308-.03*i),
                       .22,.337,(0,s,.31),.238)
        for i in range(5):
            wing.blade([jade,TEAL,GOLD],(.63-i*.092,.476*s,1.731),
                       (.381-i*.162,s*(1.057+i*.084),1.013),.146,.372,(0,s,.33),.187)
    neck=body.joint('Neck',(.586,0,1.754))
    neck.tube([blue,TEAL,jade],[(.625,0,1.699),(.801,0,1.855),(.951,0,2.203),(1.21,0,2.305)],
              [.367,.297,.165,.162],10)
    head=neck.joint('Head',(1.08,0,2.327))
    head.egg(blue,(1.227,0,2.394),(.347,.23,.269),10,6)
    head.tube([GOLD,'ec8533',BROWN],[(1.36,0,2.338),(1.595,0,2.354),(1.83,0,2.316),(1.894,0,2.135)],
            [.191,.159,.079,0],7)
    for s,k in SIDES:
        eye(head,(1.41,s*.173,2.438),.093,GOLD,(.62,s*.83,.14))
        head.blade(BONE,(1.522,s*.14,2.499),(.927,s*.207,2.621),.092,.717,(0,s,0),.049)
        head.blade('d44724',(1.246,s*.107,2.593),(.617,s*.238,2.924),.133,.613,(0,s,0),.04)
        for i in range(4):
            neck.blade([BONE,GOLD,'ef772b'],(1.015,s*.072,2.214-i*.091),
                     (1.053,s*(.317+i*.06),1.845-i*.163),.106,.71,(1,s*.431,0),.06)


def Gullump(body):
    light='a1b246'
    body.egg('56863d',(-.122,0,.914),(1.2,.854,.777),12,8)
    body.joint('Seat1',(.074,0,1.688))
    body.joint('Seat2',(-.637,0,1.60))
    body.joint('Load',(-1,0,1.457))
    head=body.joint('Head',(.42,0,1.169))
    head.form(['659343','8da83d','9bbb45'],[
        (.4,0,1.181,.69,.696),(.837,0,1.123,.658,.947),
        (.89,0,1.343,.63,.914),(.847,0,1.47,.375,.744)],12)
    pouch=head.joint('Pouch',(.952,0,1.123))
    pouch.form(['d97325','ec9239','ffcc5e','ffac35','f8cd5d','ee9d34','ffdb79'],[
        (.936,0,.282,0,0),(.953,0,.351,.387,.483),(1.084,0,.561,.51,.679),
        (1.121,0,.627,.518,.71),(1.122,0,.699,.514,.73),
        (1.143,0,.839,.498,.743),(1.061,0,.967,.478,.747),(1.018,0,1.082,.418,.696)],14)
    head.egg('6f402c',(.916,0,1.095),(.63,.939,.055),12,4)
    for s,k in SIDES:
        head.egg('638c40',(.863,s*.653,1.421),(.342,.29,.327),9,5)
        eye(head,(1.088,s*.731,1.531),.202,'ebac45',(.8,s*.543,.23))
        spots(head,'37552d',[(1.438,s*.18,1.382,.044)])
        spots(body,'a3bb54',[(-.725,s*.506,1.39,.064),(-.44,s*.469,1.49,.082),(-.164,s*.62,1.403,.069)])
        rear=body.joint('Thigh'+k,(-.87,s*.425,.843))
        rear.egg('72943c',(-.537,s*.786,.566),(.689,.367,.453),10,6)
        for i in range(4):
            rear.egg(light,(-.91+i*.224,s*1.065,.735+.048*sin(i)),(.076,.053,.074),7,4)
        calf=rear.joint('Knee'+k,(.043,s*.917,.514))
        calf.tube('506d38',[calf.p,(-.343,s*1.086,.375),(-1.245,s*1.202,.179)],
                  [.182,.213,.096],8)
        front=body.joint('Fore'+k,(.438,s*.665,.91))
        front.tube('69893f',[front.p,(.241,s*1.157,.523)],[.222,.165])
        arm=front.joint('Elbow'+k,(.241,s*1.157,.523))
        arm.tube([light,'739143'],[arm.p,(.427,s*1.205,.327),(.782,s*1.211,.139)],[.164,.167,.093])
        for limb,index,heel,d in [(calf,'Hind',(-1.245,s*1.202,.179),-1),(arm,'Front',(.782,s*1.211,.139),1)]:
            foot=limb.joint(index+'Pad'+k,heel)
            for i in (-1,0,1):
                toe=(heel[0]+d*(.531-.128*abs(i)),heel[1]+i*.253,.046)
                foot.tube(light,[heel,toe],[.105,.036],6)
                foot.egg('c6c743',toe,(.1,.087,.046),6,4)


def Siltwhale(body):
    amber='d58035'
    body.form([WARM,'c6752c','d79446','e7a54c','e69a36','ce7830','b05a2e'],[
        (-4.65,0,1.24,.274,.175),(-3.85,0,1.027,.417,.312),(-2.31,0,1.124,.831,.613),
        (-1.088,0,1.159,1.053,1.038),(.719,0,1.223,1.26,1.223),(2.265,0,1.164,1.316,1.142),
        (3.477,0,1.395,1.029,.835),(3.799,0,1.41,.63,.682)],12,'x')
    body.form(['e3ab6b','ffdc95','f9c674'],[(-1.983,0,.748,.25,.111),(.621,0,.629,1.005,.608),
              (2.588,0,.651,1.094,.531),(3.873,0,1.027,.61,.279)],10,'x')
    fin=body.joint('Dorsal',(-.663,0,1.989))
    fin.form(['9d4529',amber,'b7572b','f1bc53'],[(-.785,0,1.84,1.178,.305),
             (-.798,0,2.417,.899,.194),(-1.271,0,3.588,.494,.108),
             (-2.011,0,4.144,.258,.081),(-2.352,0,4.25,0,0)],8)
    fin.joint('Tow',(-1.702,0,3.472))
    tail=body.joint('Tail',(-4.307,0,1.146))
    for s,k in SIDES:
        body.joint('Grip'+k,(.659,s*.47,2.34))
        tail.blade([amber,'d8923e',WARM],(-4.147,0,1.145),(-5.644,s*1.918,1.658),.64,.41,bend=.111)
        wing=body.joint('Fin'+k,(.952,s*.967,1.308))
        wing.blade([amber,'de9844',WARM],wing.p,(-1.751,s*3.639,.592),.838,.33,bend=.116)
        eye(body,(2.745,s*1.151,1.357),.156,'4ab9bb',(.369,s,.11))
        body.tube(BROWN,[(2.617,s*1.112,1.066),(3.452,s*.98,1.108),(3.816,s*.57,1.193),(3.863,0,1.177)],
                  [.027,.049,.048,.052],6)
        for i in range(5):
            x=-.83+.612*i
            body.blade('fff0ba',(x,s*.497,1.936+.107*i),(x-.315,s*1.091,.867),
                       .085,.72,(0,s,0),.302)
        for i in range(6):
            spots(body,'fcd173',[(2.217-i*.451,s*(1.292-i*.026),1.137+.087*cos(i),.064+.014*sin(i))])


def Whifflet(body):
    body.egg('ffa65d',(0,0,.125),(.133,.114,.12),10,7)
    body.egg('fff1cc',(.067,0,.108),(.098,.097,.095),10,6)
    head=body.joint('Head',(.035,0,.17))
    head.egg('ea793c',(.057,0,.232),(.129,.146,.114),10,6)
    head.egg('ffdead',(.134,0,.219),(.065,.106,.066))
    head.egg(BROWN,(.197,0,.235),(.011,.013,.008))
    body.blade(BONE,(-.075,0,.144),(-.227,0,.233),.057,.94,(0,1,0))
    for s,k in SIDES:
        eye(head,(.145,s*.082,.255),.03,'48293c',(.845,s*.477,.128))
        head.egg('f89d84',(.14,s*.109,.218),(.022,.017,.015),6,4)
        ear=head.joint('Ear'+k,(.054,s*.092,.295))
        ear.blade(['de7540','fba540','ffd668'],ear.p,(-.014,s*.511,.655),.128,.483,(1,0,0),.025)
        ear.blade(['fff3af',BONE,'ffce72'],(.091,s*.134,.328),(.047,s*.472,.63),.081,.416,(1,0,0),.024)
        ear.tube('fbe4a5',[(.104,s*.155,.339),(.102,s*.302,.476),(.051,s*.46,.617)],[.012,.01,0],6)
        body.egg(WARM,(.058,s*.056,.022),(.056,.026,.022))
        body.egg('f38947',(.118,s*.065,.139),(.041,.032,.046),8,4)
        for i in range(4):
            body.blade(BONE,(-.058,s*.066,.104+i*.02),(-.147,s*(.087+.021*i),.098+.033*i),
                       .031,.771,(0,s,0))


def Vaskyr(body):
    navy='182d4e'
    silver='d2e6df'
    body.form([navy,'264568',BLUE,'344465','c7dce5'],[
        (-1.428,0,.427,.117,.059),(-.931,0,.397,.222,.128),(-.018,0,.366,.323,.224),
        (.492,0,.364,.416,.338),(.997,0,.412,.311,.291),(1.397,0,.55,.159,.217)],10,'x')
    head=body.joint('Head',(1.133,0,.449))
    head.egg('c0e0e5',(1.361,0,.54),(.321,.254,.243),10,6)
    head.tube(['62768d',navy],[(1.534,0,.497),(1.918,0,.472),(1.918,0,.277)],[.176,.106,0],7)
    for s,k in SIDES:
        eye(head,(1.546,s*.187,.563),.073,'5ff5ff',(.522,s*.768,.094))
        head.blade(silver,(1.532,s*.114,.618),(.751,s*.308,.911),.136,.508,(0,s,.54),.086)
        for i in range(3):
            head.blade(['bddeec',silver,navy],(1.448,s*.167,.489+i*.033),(.823,s*(.337+i*.021),.393+i*.086),.089,.68,(0,s,0))
        wing=body.joint('Wing'+k,(.491,s*.303,.502))
        wrist=(1.03,s*1.74,.866)
        wing.tube([navy,'527799'],[wing.p,(.606,s*1.249,.565),wrist],[.24,.19,.102])
        wing.blade(['416777',navy,'224363'],(.41,s*.188,.476),(-.138,s*2.568,.891),.721,.23,bend=-.034)
        outer=wing.joint('Wrist'+k,wrist)
        for i in range(10):
            # Dark long primaries. Shallow dip in the leading edge and upturned tips.
            inner=i<5
            part=wing if inner else outer
            origin=(.483+.063*i, s*(.21+.215*i),.477+.048*i)
            end=(-1.106+.201*max(i-5,0),s*(.621+i*.34),.305+.027*i+.017*i*i)
            part.blade([navy,'235772','467a92'] if i%2 else [BLUE,navy,TEAL],
                       origin,end,.295,.33,bend=.115)
            part.blade(['79aeaf',silver,'74abae'],V(origin)+V((.097,0,.105)),
                       V(origin).lerp(V(end),.612)+V((0,0,.115)),.262,.273,bend=.09)
        tail=body.joint('Tail'+k,(-1.106,s*.106,.439))
        for i in range(4):
            tail.blade([navy,BLUE,'c2e0eb'],tail.p,(-2.056-.216*i,s*(.186+.175*i),.477+.057*i),
                       .154,.212,bend=.054)
        body.tube('986c39',[(-.263,s*.141,.242),(-.611,s*.163,.151),
                  (-.799,s*.174,.114)],[.067,.05,0])
    crest=body.joint('Quills',(.712,0,.64))
    for i in range(8):
        x=.899-i*.125
        crest.tube(['7dabcd','def8ff'],[(x,0,.477),(x-.118,0,.789-i*.013),(x-.39,0,1.116-.035*i)],
                   [.049,.032,0],5)


def CradleRay(body):
    ivory='e9e9c2'
    sea='4d9d9f'
    body.form([TEAL,sea,'77c9c4','489d9b',BLUE],[
        (-2.746,0,.459,.203,.152),(-1.764,0,.576,.658,.337),(-.512,0,.638,1.107,.495),
        (.774,0,.625,1.155,.548),(1.977,0,.615,.967,.472),(2.317,0,.588,.536,.261)],12,'x')
    body.blade(ivory,(-2.019,0,.303),(2.323,0,.481),.899,.239,(0,0,-1),.266)
    for s,k in SIDES:
        wing=body.joint('Wing'+k,(.37,s*.78,.553))
        rings=[]
        # Airfoil sections along a curving span.
        for x,y,z,r,h in [(0,.765,.654,2.025,.262),(-.026,1.785,.51,1.568,.194),
                  (-.591,2.999,.767,1.031,.119),(-1.147,3.713,1.185,.647,.089),(-1.926,4.212,1.686,.096,.037)]:
            rings.append([(x+r*cos(a*tau/10),s*y,z+h*sin(a*tau/10)) for a in range(10)])
        wing.loft(rings,[TEAL,sea,'83c4bf','b9d6c6'])
        for i in range(5):
            x=1.838-i*.631
            wing.tube([ivory,'8bd1cb'],[(x,s*.787,.774),(x-.289,s*1.737,.69),
                     (x*.675-.69,s*2.961,.841),(x*.419-1.11,s*3.653,1.223)],
                     [.084,.061,.041,0],6)
        body.blade([BLUE,'4b94a3',ivory],(1.343,s*.527,.552),(2.944,s*1.349,.911),
                   .384,.568,(0,s,1),-.227)
        eye(body,(2.034,s*.797,.788),.147,'7feeff',(.634,s*.665,.23))
        tail=body.joint('Streamer'+k,(-1.954,s*.364,.518))
        tail.tube([BLUE,TEAL,ivory,'9adad9'],[tail.p,(-2.725,s*.487,.473),
                  (-4.105,s*.713,.877),(-5.544,s*.789,.854),(-6.421,s*1.044,.543)],
                  [.222,.107,.079,.053,0])
        for i in range(6):
            spots(body,ivory,[(1.594-.547*i,s*(.447+.095*cos(i)),1.073-.045*abs(2-i),.1)])
    body.joint('Perch1',(-.045,0,1.138))


def Wickmoth(body):
    coal='422235'
    candle='ffe17a'
    body.tube([coal,'ae4935',GOLD,BONE],[(.081,0,.071),(0,0,.071),(-.08,0,.036),
              (-.135,0,.041),(-.212,0,.042)],[.057,.05,.034,.029,0])
    body.egg(BONE,(.072,0,.079),(.066,.072,.062),9,6)
    for s,k in SIDES:
        eye(body,(.115,s*.042,.089),.029,'673745',(.773,s*.655,.109))
        ant=body.joint('Feeler'+k,(.08,s*.022,.121))
        ant.tube(['eb6426','ffc457','fff6a4',coal],[ant.p,(.139,s*.048,.214),
                 (.212,s*.113,.245),(.232,s*.124,.241),(.267,s*.134,.236)],
                 [.008,.011,.021,.022,0])
        wing=body.joint('Wing'+k,(0,s*.035,.085))
        # Two coloured lobes and a warm, ivory eye-spot.
        for a,b,w in [((.014,s*.029,.078),(.053,s*.282,.272),.11),
                      ((-.031,s*.029,.062),(-.249,s*.187,.142),.083)]:
            wing.blade(['c14931','f78928',coal],a,b,w,.155,bend=.02)
            for i in (-1,0,1):
                wing.blade(['f9d248',candle,'ffe687'],V(a)+V((0,0,.018)),
                           V(a).lerp(V(b),.85)+V((i*w*.477,0,.016)),.018,.212,bend=.018)
        for a,b in [(0,.056),(.031,.017),(-.025,.021)]:
            body.tube(coal,[(a,s*.037,.057),(a+b,s*.058,.033),(a+.039,s*.083,0)],[.008,.004,0],5)
    body.joint('Pollen',(.119,0,.033))


def Mosswick(body):
    olive='728848'
    body.egg('816349',(-.045,0,.211),(.37,.269,.196),10,6)
    body.egg(olive,(-.065,0,.297),(.369,.302,.173),10,6)
    head=body.joint('Head',(.176,0,.218))
    head.egg('c6975b',(.287,0,.231),(.18,.165,.161),10,6)
    head.egg('fcd593',(.399,0,.2),(.092,.123,.092),8,5)
    head.egg(BROWN,(.48,0,.241),(.023,.037,.023))
    for s,k in SIDES:
        eye(head,(.413,s*.103,.265),.038,'562936',(.813,s*.742,.04))
        head.blade(olive,(.225,s*.095,.314),(.178,s*.221,.444),.058,.464,(1,0,0))
        for x,t in ((-.216,'Hind'),(.136,'Fore')):
            leg=body.joint(t+k,(x,s*.148,.21))
            leg.tube(['8c5c37','543540'],[leg.p,(x-.014,s*.195,.08),(x+.034,s*.206,.033)],[.09,.068,.045])
            leg.egg(BROWN,(x+.034,s*.203,.037),(.091,.059,.037),7,4)
        for i in range(8):
            x=-.267+.061*i
            body.blade(['639454',LEAF,'c6cb5d'],(x,s*.095,.383),(x-.118,s*(.374+.032*sin(i)),.22+.061*cos(i)),
                       .073,.581,(0,s,1),.034)
    herb=body.joint('Herbs',(-.068,0,.396))
    for i,(x,y,z) in enumerate([(-.297,0,.645),(-.201,.134,.736),(-.027,-.121,.657),(.077,.085,.614)]):
        stem=(x,y,z)
        herb.tube(MOSS,[(x+.031,y,.376),stem],[.019,.008],5)
        for j in range(7):
            a=tau*j/7
            herb.blade([MOSS,'609649','9cab51'],(x,y,.387+.017*j),
                       (x+.18*cos(a),y+.14*sin(a),.512+.025*j),.052,.61,bend=.042)
        for j in range(5):
            a=tau*j/5
            herb.blade(IVORY if i%2 else 'ffb242',stem,(x+.083*cos(a),y+.083*sin(a),z+.033),.039,.52,bend=.017)
        herb.egg('f68022',stem,(.042,.042,.041),6,4)


def Ferryback(body):
    bark='5c463e'
    shell='327169'
    body.form(['e0a155',bark,'3b5155',MOSS,shell,'648852'],[
        (0,0,.387,1.022,.712),(0,0,.491,1.696,1.203),(-.11,0,.682,2.035,1.362),
        (-.11,0,.748,2.071,1.43),(-.11,0,.861,1.863,1.341),
        (-.085,0,1.41,1.338,.898),(-.1,0,1.587,.87,.667)],12)
    for i in range(12):
        t=tau*(i+.48)/12
        body.form(['bd934e','648445',shell],[
            (-.106+1.9*cos(t),1.338*sin(t),.648,.358,.299),
            (-.102+1.962*cos(t),1.382*sin(t),.731,.42,.308),
            (-.1+1.732*cos(t),1.257*sin(t),.912,.529,.368),
            (-.102+1.375*cos(t),.938*sin(t),1.303,.431,.351)],6,phase=t)
    for i in range(8):
        x=-1.569+i*.414
        z=1.551-.198*x*x
        body.egg('ffce7e',(x,0,z),(.245,.134,.361 if i in (0,1,6,7) else .08),8,5)
        if i in (0,1,6,7):
            body.tube(BONE,[(x-.051,0,z+.138),(x+.019,0,z+.311),(x+.113,0,z+.376)],
                      [.143,.076,0])
    body.joint('Seat1',(-.086,0,1.639))
    body.joint('Tow',(-2.127,0,.633))
    head=body.joint('Head',(1.365,0,.727))
    head.tube(['3e6e5d','749650'],[head.p,(1.815,0,.766),(2.259,0,1.022)],[.361,.297,.373],10)
    head.egg('85a051',(2.31,0,1.065),(.585,.463,.437),10,6)
    head.tube([BONE,'df9846'],[(2.652,0,1.01),(2.87,0,.954),(2.905,0,.763)],[.278,.147,0])
    for s,k in SIDES:
        eye(head,(2.568,s*.348,1.188),.116,'d6bc51',(.611,s*.83,.068))
        head.blade(BONE,(2.623,s*.274,1.32),(2.042,s*.394,1.212),.072,.644,(0,s,0),.1)
        for i in range(3):
            spots(head,'ccce76',[(2.432-.143*i,s*.426,1.004-.062*i,.047)])
        for d,t in [(1,'Fore'),(-1,'Hind')]:
            elbow=(1.03*d,s*1.093,.393)
            shoulder=body.joint(t+k,(.935*d,s*.608,.681))
            shoulder.tube('42715c',[shoulder.p,elbow],[.356,.295])
            paddle=shoulder.joint(t+'Paddle'+k,elbow)
            tip=(1.491*d,s*1.872,0)
            paddle.egg('548353',elbow,(.291,.264,.198),8,4)
            paddle.blade(['527c54','629153','95a75c'],elbow,tip,.511,.439,bend=.011)
            for i in range(-1,2):
                paddle.tube('d4bd7b',[(1.279*d+.186*i,s*1.576,.167),
                           (1.486*d+i*.24,s*1.849,0)],[.069,0],6)


def Drellak(body):
    rock='44324e'
    vein='af76a8'
    ice='91e8ec'
    body.form([rock,'594165','604272',rock,'34293f'],[
        (-1.469,0,.724,0,0),(-1.107,0,.724,.421,.361),(-.544,0,.704,.442,.361),
        (.018,0,.69,.416,.342),(.466,0,.72,.477,.376),(.811,0,.681,.314,.273)],10,'x')
    for i in range(4):
        x=-1.035+i*.45
        body.form(['776590','6c86bf','829cbe'],[(x,0,.728,.356,.455),(x,0,.931,.347,.462),
                  (x-.087,0,1.084,.302,.29),(x-.158,0,1.144,.151,.149)],8)
    body.joint('Seat1',(-.249,0,1.134))
    head=body.joint('Head',(.587,0,.686))
    head.egg(rock,(.886,0,.691),(.493,.349,.34))
    for s,k in SIDES:
        for i in range(3):
            x=.652-.697*i
            root=body.joint('Hip'+k+str(i+1),(x,s*.306,.762))
            dx=.853*(1-i)
            knee=(x+.48*dx,s*1.095,1.41-.19*abs(i-1))
            shin=(x+.859*dx,s*1.429,.378)
            foot=(x+dx,s*1.813,.094)
            root.tube(['726599','9385cc'],[root.p,(x+.341*dx,s*.86,1.107),knee],[.213,.141,.182])
            leg=root.joint('Knee'+k+str(i+1),knee)
            leg.tube([rock,'49315d',vein], [knee,V(knee).lerp(V(shin),.291),
                       V(knee).lerp(V(shin),.74),shin],[.179,.122,.111,.152])
            leg.blade(ice,knee,(knee[0]-.191,s*1.199,knee[2]+.237),.086,.86,(0,s,0))
            palm=leg.joint('Palm'+k+str(i+1),shin)
            palm.tube(rock,[shin,foot],[.149,.113])
            for t in range(-1,2):
                palm.tube([vein,ice],[foot,(foot[0]+t*.194,s*1.986,.112),(foot[0]+t*.244,s*2.087,0)],[.086,.058,0])
            spots(head,ice,[(1.29-.096*i,s*(.137+.069*i),.838,.069-.012*i)])
        head.blade(['6b5890','8276c7',ice],(1.029,s*.169,.614),(1.653,s*.431,.287),.136,.944,(0,s,.11),.141)
        head.tube(['774c81',ice],[(.923,s*.223,.919),(1.34,s*.598,1.115),(1.862,s*.806,1.251)],
                  [.068,.026,0],5)


def Snowmantle(body):
    dark='313145'
    white='e5e9d8'
    body.form(['7289a3','9fb5c3','91aabe','c5d5d9',white],[
        (-1.689,0,1.201,0,0),(-1.187,0,1.292,.598,.724),(-.504,0,1.233,.607,.641),
        (.251,0,1.354,.673,.781),(.914,0,1.503,.756,.858),(1.489,0,1.346,.433,.53)],12,'x')
    body.joint('Seat1',(-.34,0,1.938))
    body.egg('cfdfeb',(-1.555,0,1.461),(.213,.228,.201))
    head=body.joint('Head',(1.16,0,1.547))
    head.egg(white,(1.512,0,1.636),(.636,.556,.543),10,6)
    head.egg('fdf6df',(1.944,0,1.459),(.498,.359,.282),10,6)
    head.egg(dark,(2.313,0,1.572),(.171,.236,.127),9,5)
    for s,k in SIDES:
        for i in range(6):
            x=1.339-i*.314
            drag=1.066-.083*i
            body.blade(['f5f2e3','e5eeee','a7bcd2'],(x,s*.32,2.187-.047*i),
                       (x-.468,s*.842,drag),.328,.679,(0,s,.339),.229)
        for i in range(4):
            head.blade(['dfedee','fff4ea','b8d2e1'],(1.842-i*.211,s*.32,1.81),
                       (1.697-i*.195,s*.611,1.024-.097*i),.211,.907,(0,s,0),.078)
        head.egg('a7c7d4',(1.236,s*.395,2.004),(.184,.156,.236))
        head.egg('535573',(1.3,s*.437,2.02),(.136,.117,.141))
        eye(head,(1.964,s*.326,1.753),.096,'69cdd7',(.75,s*.628,.086))
        head.blade('ddebed',(2.062,s*.128,1.821),(1.645,s*.579,1.947),.106,.788,(1,1*s,0),.101)
        for d,t in [(1,'Fore'),(-1,'Hind')]:
            x=.886*d
            elbow=(x-.206,s*.466,.697)
            shoulder=body.joint(t+k,(x,s*.361,1.441))
            shoulder.tube(['7789a1','677892'],[shoulder.p,(x-.113,s*.465,1.16),elbow],
                          [.356,.375,.327],9)
            calf=shoulder.joint(t+'Knee'+k,elbow)
            paw=(x+.096,s*.491,.183)
            calf.tube(['495974',dark],[elbow,(x-.121,s*.48,.504),paw],[.31,.29,.269],8)
            calf.egg(dark,paw,(.397,.297,.183))
            for i in [-1,0,1]:
                calf.tube('d2c49b',[(x+.301,s*.491+i*.119,.163),(x+.46,s*.49+i*.122,.131),
                                    (x+.536,s*.491+i*.132,.022)],[.073,.054,0],6)


def Duneskip(body):
    sand='dc8543'
    stripe='863f30'
    body.form([sand,'c36736',sand,'efa857','fac16d'],[
        (-1.561,0,.24,.093,.076),(-1.113,0,.253,.225,.178),(-.323,0,.338,.411,.297),
        (.337,0,.418,.521,.391),(.714,0,.534,.474,.441),(1.093,0,.738,.357,.364)],10,'x')
    head=body.joint('Head',(.829,0,.736))
    head.egg('eaa04e',(1.125,0,.864),(.473,.431,.438),10,6)
    head.egg('ffdda0',(1.456,0,.724),(.309,.321,.231),10,5)
    head.egg(BROWN,(1.728,0,.813),(.088,.103,.069))
    body.joint('Tow',(-1.013,0,.413))
    for s,k in SIDES:
        eye(head,(1.461,s*.266,.931),.099,'412938',(.704,s*.677,.003))
        for i in range(3):
            head.tube(BONE,[(1.485,s*.239,.726-i*.048),(1.698+i*.062,s*.566,.689-i*.074),
                            (1.821+i*.036,s*.74,.636-i*.105)],[.012,.011,0],5)
        head.blade([stripe,sand,BONE],(.919,s*.288,1.017),(.698,s*.546,1.32),.127,.661,(1,s,0),.04)
        for i in range(4):
            body.blade(stripe,(-.848+.364*i,s*.017,.455+.112*i),
                       (-1.017+.33*i,s*(.221+.079*i),.257+.046*i),.084,.815,(0,s,0),.056)
        front=body.joint('Flipper'+k,(.613,s*.368,.436))
        front.blade(['e98c35','b6532d','823930'],front.p,(-.375,s*.98,0),.263,.491,(0,0,1),-.133)
        back=body.joint('Fin'+k,(-1.304,s*.092,.255))
        back.blade([sand,'c06436',stripe],back.p,(-1.89,s*.489,.176),.229,.432,bend=.052)
        # Flexible sand combs under the chest.
        for i in range(6):
            x=-.721+i*.233
            body.tube(['ac5630',BONE],[(x,s*.128,.254),(x-.035,s*.16,.094),
                                     (x-.147,s*.169,0)],[.077,.058,0],5)


def export(builder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name=builder.__name__
    root=Part(name)
    body=root.joint('Body',(0,0,0))
    builder(body)
    # A single matte material per animal, with colour at face corners.
    mat=bpy.data.materials.new(name+'Pigments')
    mat.use_nodes=True
    mat.use_backface_culling=True
    attr=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    attr.layer_name='Plumage'
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value=.82
    mat.node_tree.links.new(attr.outputs['Color'],bsdf.inputs['Base Color'])
    root.build(mat)
    bpy.context.view_layer.update()
    bounds=[o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type=='MESH' for v in o.data.vertices]
    assert all(math.isfinite(a) for p in bounds for a in p)
    # Keep an identity root and put the lowest visible point at ground level.
    bpy.data.objects['Body'].location.z=-min(p.z for p in bounds)
    bpy.context.view_layer.update()
    path=OUT/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False,
        export_texcoords=False,export_vertex_color='ACTIVE',export_yup=True)
    print('EXPORTED',name,path.stat().st_size)


if __name__=='__main__':
    animals=[Bellowram,Brindlehorn,Copperjaw,Orrumbel,Skerrick,Gullump,Siltwhale,Whifflet,Vaskyr,CradleRay,Wickmoth,Mosswick,Ferryback,Drellak,Snowmantle,Duneskip]
    selected=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
    names={f.__name__ for f in animals}
    if selected - names:
        raise ValueError(f'Unknown species: {sorted(selected - names)}')
    for creature in animals:
        if not selected or creature.__name__ in selected:
            export(creature)

