"""Veyr human studies. Blender 4.3+, no external assets.
blender -b -t 2 -noaudio -P people.py
All input coordinates in cm. Blender -Y faces camera. Local centres are joints.
"""
import bpy
import math
from math import sin, cos, pi, tau
from mathutils import Vector as V
from pathlib import Path
from functools import lru_cache

OUT = Path(__file__).resolve().parent
# Skin, hair, coat, trim, sash, trouser, scale and shoulder breadth.
PEOPLE = {
    'Ward':       ('B86945','261F26','5A5D66','E7AC4D','B73523','37333A',1.040,1.22),
    'Weaver':     ('C88557','D2C7B6','244864','E9C382','347388','384150',1.060,.94),
    'Windshot':   ('D98452','F3DABA','53663A','EDCF8B','813D2B','393236',.990,.92),
    'Steamer':    ('A85D3E','241A23','652E42','F7DBB2','D78B2A','3B2A2A',1.025,1.14),
    'Traveler':   ('C6754B','231F23','3A6564','E8CEAA','F6A518','473331',.994,.95),
    'MaraFinch':  ('B8643E','26232A','283959','F7DDB4','39496F','4F332E',.965,.95),
    'NellaVoss':  ('D68D67','82422A','963D35','FFE4C8','D59B51','593939',.945,1.12),
    'BramOakes':  ('885037','372831','244D56','E1A961','D68337','2B3238',1.010,1.21),
    'EddaQuill':  ('924421','241E22','8D3829','F3D1A8','B56E3F','493836',.960,.94),
    'TallisReed': ('AA5D38','3D3331','404844','ECD7B3','AE4932','403337',1.025,1.04),
    'EdwinRook':  ('D49772','D6CCC3','6C6339','E5C889','944530','463734',.970,1.00),
}
INK, LEATHER, TAN, GOLD, GOLD_L, BONE = '241823','533024','A26637','E3A541','FFDA78','F3E2C2'
TEAL, WATER, COPPER, RED, STEEL = '14666C','55CCBC','AC542C','AC3528','AAACB2'

def shade(color, v):
    return ''.join(f'{max(0,min(255,round(int(color[k:k+2],16)*v))):02x}' for k in (0,2,4))

@lru_cache(None)
def lin(hex_code):
    def l(v):
        return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4
    return tuple(l(int(hex_code[j:j+2],16)/255) for j in (0,2,4))+(1.,)

class Node:
    """Collect all rigid islands at a single pivot before writing any meshes."""
    def __init__(self, label, parent=None, pt=(0,0,0)):
        self.label, self.parent, self.pt = label, parent, V(pt)
        self.verts, self.faces, self.colors = [], [], []
        nodes.append(self)

    def geometry(self, color, verts, faces):
        start = len(self.verts)
        self.verts.extend(V(v) for v in verts)
        for i, face in enumerate(faces):
            self.faces.append(tuple(k+start for k in face))
            c = color[i % len(color)] if isinstance(color,list) else color
            self.colors.append(lin(c))

    def build(self, mat):
        me = None
        if self.verts:
            me = bpy.data.meshes.new(self.label)
            me.from_pydata([(p-self.pt)*scale for p in self.verts], [], self.faces)
            me.update()
            col = me.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='CORNER')
            for poly, color in zip(me.polygons, self.colors):
                for i in poly.loop_indices:
                    col.data[i].color = color
            me.materials.append(mat)
        self.obj = bpy.data.objects.new(self.label, me)
        bpy.context.collection.objects.link(self.obj)
        if self.parent:
            self.obj.parent = self.parent.obj
            self.obj.location = (self.pt-self.parent.pt)*scale

    def rings(self, color, rings, caps=True):
        n = len(rings[0])
        verts = [v for ring in rings for v in ring]
        faces = [(a+j,a+(j+1)%n,a+n+(j+1)%n,a+n+j)
                 for a in range(0,len(verts)-n,n) for j in range(n)]
        if caps:
            faces += [tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
        self.geometry(color,verts,faces)

    def form(self, color, rows, n=8):
        """Rows from feet up. Each row is x, y, z, radius x, radius y."""
        self.rings(color,[[(x+rx*sin(tau*(i+.5)/n),y-ry*cos(tau*(i+.5)/n),z)
                           for i in range(n)] for x,y,z,rx,ry in rows])

    def oval(self, color, pos, size, n=7, lat=3):
        x,y,z=pos
        rx,ry,rz=size
        ringlist=[]
        for j in range(1,lat+1):
            t=pi*(j/(lat+1)-.5)
            ringlist.append([(x+rx*cos(t)*sin(tau*(i+.5)/n),y-ry*cos(t)*cos(tau*(i+.5)/n),z+rz*sin(t))
                             for i in range(n)])
        self.rings(color,ringlist,False)
        for sign,ring in [(-1,ringlist[0]),(1,ringlist[-1])]:
            self.geometry(color,ring+[(x,y,z+rz*sign)],[(i,(i+sign)%n,n) for i in range(n)])

    def shaft(self,color,a,b,r,end=None,n=7):
        a,b=V(a),V(b)
        w=(b-a).normalized()
        u=(V((0,1,0)) if abs(w.y)<.9 else V((0,0,1))).cross(w).normalized()
        v=w.cross(u)
        self.rings(color,[[p+d*(cos(tau*i/n)*u + sin(tau*i/n)*v) for i in range(n)]
                          for p,d in [(a,r),(b,end if end is not None else r)]])

    def line(self,color,points,r,n=5):
        for a,b in zip(points,points[1:]):
            self.shaft(color,a,b,r,n=n)

    def brick(self,color,at,size,bevel=.16,angle=0):
        """Chamfered box. Rotate in the silhouette plane, degrees."""
        x,y,z=at
        a,b,c=(q*.5 for q in size)
        d=min(a,c)*bevel
        f=math.radians(angle)
        outline=[(a-d,-c),(a,-c+d),(a,c-d),(a-d,c),(-a+d,c),(-a,c-d),(-a,-c+d),(-a+d,-c)]
        if d==0: outline=outline[::2]
        self.rings(color,[[(x+u*cos(f)-v*sin(f),y+w,z+u*sin(f)+v*cos(f)) for u,v in outline]
                          for w in [b,-b]])

    def leaf(self,color,a,b,width,depth=None):
        """Folded, tapered motif with a central crease facing the camera."""
        a,b=V(a),V(b)
        v=b-a
        u=V((v.z,0,-v.x)).normalized()*width*.5
        m=a+v*.39
        y=V((0,depth if depth is not None else width*.25,0))
        self.geometry(color,[a,m+u,b,m-u,m-y,m+y],
                      [(i,(i+1)%4,4) for i in range(4)]+[((i+1)%4,i,5) for i in range(4)])

    def loop(self,color,pos,rx,rz,r,n=16):
        x,y,z=pos
        rings=[]
        for i in range(n+1):
            a=i*tau/n
            rings.append([(x+(rx+r*cos(t))*cos(a),y+r*sin(t),z+(rz+r*cos(t))*sin(a))
                          for t in (tau*j/5 for j in range(5))])
        self.rings(color,rings,False)

    def gem(self,pos,r=2,color=GOLD):
        x,y,z=pos
        self.leaf([color,shade(color,.74),shade(color,.92),shade(color,1.18)],(x,y,z-r),(x,y,z+r),r*2,r*.46)

def band(node,c,x,y,z,rx,ry,h=2):
    node.form(c,[(x,y,z-h/2,rx,ry),(x,y,z+h/2,rx,ry)],10)

def face(head):
    # Broad front facet, chin and tilted cheeks. Eyes are faceted inlays.
    head.form(skin,[(0,-4,148,3.8,5.3),(0,-2,150,7,8),
                    (0,0,155,10.4,10.3),(0,.3,162,10.9,10.9),
                    (0,.8,168,9.3,9.8),(0,1,172,6,6)],10)
    detail=shade(skin,.59)
    for s in (-1,1):
        head.oval(skin,(s*10,.1,156),(1.72,1.55,3.7),6,2)
        head.oval(shade(skin,.73),(s*10.6,-1.1,156),(1.02,.57,2.1),5,2)
        x=s*4.05
        head.leaf('FFEDD7',(s*1.72,-10.07,158.4),(s*6.79,-8.63,159.1),2.33,.40)
        head.oval(INK,(x,-9.88,158.74),(1.27,.59,1.27),7,2)
        head.oval('FFF7DD',(x-.32,-10.42,159.27),(.36,.14,.31),5,1)
        head.leaf(INK,(s*1.74,-10.2,158.95),(s*7.69,-8.64,159.86),.92,.22)
        tilt = {'Ward':.45,'Windshot':.51,'BramOakes':.33,'EddaQuill':-.36,'NellaVoss':-.6,'MaraFinch':-.39}.get(name,-.12)
        brow=shade(hair,.63) if name!='Windshot' else '804431'
        head.leaf(brow,(s*1.62,-10.36,162.1-tilt),(s*6.37,-9.22,162.08+tilt*.3),1.71,.56)
        head.leaf(brow,(s*5.7,-9.61,162.12),(s*7.37,-8.24,161.64),1.09,.46)
        if name in ['MaraFinch','Windshot','NellaVoss']:
            for j in range(3):
                head.oval(detail,(s*(4.7+j*.85),-9.16+j*.47,156+.45*(j%2)),(.21,.29,.19),4,1)
        if name in ['Ward','MaraFinch','EddaQuill','Steamer','Traveler']:
            head.gem((s*10.6,-1.7,152.05),1.61,GOLD_L)
    head.geometry([skin,shade(skin,.78),detail,shade(skin,1.07)],
                  [(0,-9.72,160),(-1.5,-9.81,154.6),(1.5,-9.81,154.6),(0,-12.1,155.12)],
                  [(0,1,3),(2,0,3),(1,2,3),(2,1,0)])
    smile=.52 if name in ['NellaVoss','MaraFinch','Steamer','Ward'] else .04
    head.line(shade(skin,.46),[(-2.82,-9.97,152.9+smile),(0,-10,152.69),(2.67,-9.91,153.16+smile)],.22,4)
    head.leaf(shade(skin,1.22),(-1.35,-9.91,152.20),(1.55,-9.91,152.27),.37,.15)
    if name in ['Weaver','BramOakes','EdwinRook','TallisReed']:
        L=12 if name=='Weaver' else 6
        grey='BFA998' if name=='TallisReed' else hair
        head.form(grey,[(0,-15,148-L,1.3,1.72),(0,-7.3,147.2,6.43,6.51),(0,-2,150,8.2,8.8)])
        for s in (-1,1):
            head.leaf(grey,(s*9,-4,158),(s*5,-8.1,146.8),4.6,2.4)
            head.leaf(shade(hair,.93),(0,-10.36,154.37),(s*5.66,-10,151.26),2.66,1.13)
        head.leaf(shade(grey,1.10),(-1.3,-11.6,149.6),(1,-18.7,148-L-.92),6.29,1.85)
    if name=='EdwinRook':
        for s in (-1,1):
            head.loop(GOLD,(s*4.2,-10.96,158.7),3.29,3.04,.34,11)
            head.shaft(GOLD,(s*7.48,-10.7,159),(s*10,-1,158),.28)
        head.shaft(GOLD,(-1,-10.8,159.5),(1,-10.8,159.5),.33)

def hairdo(head):
    head.form(hair,[(0,1,163.7,11.87,11.21),(0,.6,169.5,11.06,11.65),
                    (0,1,173.2,8.6,8.71),(0,1.2,175.11,4.7,5.64)],10)
    head.oval(hair,(0,6.2,158.2),(11,6.4,13),9,4)
    for s in (-1,1):
        head.leaf(hair,(s*6,-7.3,168),(s*9.02,-4.85,155.2),5.24,2.31)
    if name=='Ward':
        for s in (-1,1):
            for i in range(5):
                x=s*(4+i*2.52)
                head.oval(shade(hair,1+i*.086),(x,6+i*1.27,169-i*4.8),(6.1,6.84,7.44),6,3)
                head.oval(hair,(x+s*1.14,9,163-i*5.5),(5.63,5.32,6.12),6,2)
            head.oval(hair,(s*5,-5,169),(6.78,6.1,6.96))
            head.leaf(hair,(s*6.1,-8.3,166),(s*10,-9,158),3.82)
    elif name in ['Weaver','Windshot']:
        for s in (-1,1):
            head.leaf(hair,(0,-7.7,171.7),(s*11.85,-7,160.3),7.3,3.75)
            head.leaf(shade(hair,.85),(s*8,-3.3,165),(s*13,-.1,149),6.6,2.64)
        if name=='Windshot':
            for j in range(4):
                head.leaf(shade(hair,.87+.06*j),(-8+j*4,-7.8,169+j),(2+j*4,-10.3,161+1.6*j),7.9-j,4.34)
            head.oval(shade(hair,.91),(-3,9,163),(9,6,6.7))
        else:
            for j in range(11):
                x=-11.4+(j%2)*2.65
                head.oval(shade(hair,.83 if j%2 else 1),(x,-.3-min(15,j*3),155-j*3.48),(3.24,3.81,4.84),6,2)
            band(head,GOLD,-10,-15,117.7,2.87,3.02,2.6)
            head.leaf(hair,(-10,-15,117.5),(-12,-16,109.8),5.64)
    elif name in ['BramOakes','EdwinRook']:
        for i in range(6):
            head.leaf(shade(hair,.83+i*.037),(-10+i*3.7,-5,168),(-6+i*3.33,-10,162+i%2),5,3.51)
        c,w=('90633B',19) if name=='EdwinRook' else ('23353A',14.38)
        band(head,c,0,0,165.8,w,w+.63,1.4)
        head.form(c,[(0,0,166,12.7,13),(0,.8,173,11.1,12.69),(-1,2,178,9.9,10.39)])
        band(head,sash,0,0,168.25,12.91,13.43,3.32)
        head.gem((4,-12.6,168),2.45)
    else:
        high = name in ('Steamer','NellaVoss')
        for i in range(7):
            a=tau*i/7
            center=(5.52*cos(a),5.92+5*sin(a),173+2.6*(i%2)) if high else (6*cos(a),12.8+3*sin(a),158+4.1*(i%3))
            head.oval(shade(hair,.91+.11*(i%3)),center,(4.82,5.51,6.53),6,3)
        if name=='Steamer':
            band(head,GOLD,0,5,170,8.72,7.78,2.36)
            return
        if name=='MaraFinch':
            band(head,BONE,0,0,168.8,12.59,12.89,5.36)
            head.leaf(BONE,(6,10,166),(19,15,144),8)
            head.leaf(BONE,(6,10,166),(9,17,139),7)
        for side in (-1,1):
            lock='CDB9A8' if name in ['NellaVoss','TallisReed'] else hair
            head.leaf(lock,(0,-9,168),(side*11,-7,160),6.49,3.03)
            head.leaf(lock,(side*7,-7,164),(side*10,-6,156),3.35)
        if name in ['MaraFinch','EddaQuill','Traveler']:
            head.line(hair,[(6.4,-9.6,165),(8,-10,162),(9.05,-9,158),
                            (8.41,-10,155.3),(9.51,-9,153.3)],.82)
            head.oval(hair,(-6,-8,166),(4.31,3.26,3.17),6,2)
            for side in (-1,1):
                head.loop(GOLD,(side*10.44,-1.62,151.6),1.69,2.19,.47,8)
        if name=='EddaQuill':
            for side in (-1,1):
                for i in range(7):
                    head.oval(shade(hair,1+.11*(i%2)),(side*(11.2+1.01*(i%2)),-7-min(8,i*2.7),152-4*i),(2.77,3.33,4.23),6,2)
                    if i%2: band(head,GOLD,side*12.16,-7-min(8,i*2.7),152-4*i,3.08,3.53,1.39)
                head.leaf(hair,(side*11,-15,128),(side*12,-15,119),5.44)

def boot(root,s,label):
    x=11*width*s
    y=s*1.72
    knee=V((x+s,-2+y,49))
    foot=V((x+s*2,y,9))
    thigh=Node('Thigh'+label,root,(9*s*width,0,87))
    shin=Node('Shin'+label,thigh,knee)
    shoe=Node('Boot'+label,shin,foot)
    x1,x2=x+s,foot.x
    k=1.10 if name in ['Steamer','Ward','BramOakes'] else .92
    thigh.form(trouser,[(x1,y-2,46,6.6*k,6.8),(x1,y-2,53,8.35*k,8.25),
                         (x1,y-1,58,7.3*k,7.7),(x,y,72,9.17*k,9.51),
                         (.78*x,0,87,8.38*k,9.87),(.71*x,0,95,8.19*k,9.01)])
    shin.form(trouser,[(x2,y,7,5.5,6),(x1,y,35,7*k,7.87),(x1,y-2,51,7.13*k,7.16)])
    armor=name=='Ward'
    c=coat if armor else ('593D32' if name!='Weaver' else '3A3036')
    if name=='Traveler': c='733730'
    high=42 if name in ['Ward','Windshot','TallisReed','MaraFinch','Traveler'] else 28
    shin.form(c,[(x2,y,7,6.2*k,7.19),(x2,y,15,6.15*k,7.68),
                 (x1,y,high-7,7.48*k,8.22),(x1,y,high,7.79*k,8.32)])
    shoe.form(c,[(x2,y-5,1.4,7.66*k,13.07),(x2,y-5,6.15,7.78*k,12.85),
                 (x2,y-1,11,6.86*k,8.4),(x2,y,15,5.7*k,6.45)])
    shoe.form('37252A',[(x2,y-5,0,7.93*k,13.52),(x2,y-5,2.7,7.95*k,13.48)])
    band(shin,shade(c,1.46),x1,y,high,8.37*k,8.74,4.87)
    for z,angle in [(13,-s*18),(high-6,s*17)]:
        shin.brick(TAN if not armor else LEATHER,(x1,y-7.37,z),(11*k,2.27,2.88),.12,angle)
    if name in ['Windshot','TallisReed']:
        for j in range(6):
            a=tau*j/6
            shin.oval(BONE,(x1+6.84*sin(a),y+7.13*cos(a),high+1),(3.43,3.54,4.76),5,2)
    if armor:
        shin.leaf(STEEL,(x1,y-7,47),(x2,y-7,15),11.12,2.69)
        shin.gem((x1,y-10,37),2.13)
        thigh.leaf('83848A',(x1,y-8,57),(x1,y-9.16,42),15.1,3.57)

def coat_body(root):
    body=Node('Chest',root,(0,0,95))
    body.form(skin,[(0,0,136,6.88,7.16),(0,0,151,5.99,6.18)],9)
    body.form(coat,[(0,0,88,17*width,13),(0,0,103,15.4*width,11.73),
                    (0,0,123,18.42*width,14),(0,0,135,20.33*width,12.47),
                    (0,0,141,16.75*width,10.21),(0,0,144,6.72,7.06)],10)
    if name=='Ward':
        for j in range(3):
            z=100+11*j
            body.form(['727078','525462','5D606D'][j],[(0,0,z,18+j*2,13+j),
                      (0,0,z+4,20.51+j*2,15+j),(0,0,z+14,21+j*2,15+j)],10)
            band(body,'ABA59E',0,0,z+4.42,20.7+j*2,15.4+j,1.92)
        body.gem((0,-17.1,127),4.63)
    elif name in ['Steamer','NellaVoss','MaraFinch']:
        body.brick(sash,(0,-12.66,117),(23*width,3.5,29),.14)
        for side in (-1,1):
            body.line(TAN if name!='NellaVoss' else BONE,[(side*11*width,-14.5,125),
                        (side*14*width,-9,139),(side*13*width,1,143),(side*12*width,12,135)],2.21)
            body.brick(GOLD,(side*11*width,-15.86,129),(4.67,1.7,4.8))
            body.gem((side*11*width,-17,129),1.25,LEATHER)
        body.leaf(shade(sash,.81),(0,-14.63,126),(0,-14.58,109),10,.47)
        body.gem((0,-15,118),2.28,trim)
    elif name!='Weaver':
        for side in (-1,1):
            body.leaf(trim,(side*9.3,-9.6,141),(0,-13.49,118),9.05,2.88)
            body.gem((6.2*side,-12.16,115),1.36,GOLD)
            body.gem((6.2*side,-12.06,107),1.38,GOLD)
        body.line(LEATHER,[(16*width,-8,140),(8,-14,128),(-11,-13,108),(-16*width,-5,99)],2.66)
        body.brick(GOLD,(5,-16.2,125),(6.3,1.83,6.12),.20,42)
        body.brick(TAN,(5,-17.22,125),(4.23,1.14,4.24),.20,42)
    # Belt at the moving joint between coat and lower garments.
    band(root,BONE if name=='NellaVoss' else LEATHER,0,0,98,19*width,15.87,8.26)
    root.brick(GOLD,(0,-15.1,98),(10,2.32,7.52))
    root.brick(LEATHER,(0,-16.47,98),(7.7,1.1,4.81))
    root.gem((0,-17.16,98),2.06,trim)
    for s in (-1,1):
        root.gem((s*9.82,-13.53,98),1.06,trim)
    if name not in ['Steamer','Windshot']:
        root.brick(LEATHER,(16*width,-9.43,91),(11.8,9.3,13.71))
        root.brick(TAN,(16*width,-10.11,94),(11.95,9.91,6.42))
        root.gem((16*width,-15.5,92.4),1.72)
    hem={'Ward':66,'Weaver':32,'Windshot':82,'Steamer':48,'MaraFinch':81,
         'NellaVoss':34,'EddaQuill':62,'EdwinRook':61}.get(name,74)
    radius=(21.5+(98-hem)*.13)*width
    root.form(coat,[(0,.96,hem,radius,17.61),(0,0,85,21.86*width,15.28),(0,0,96,18.39*width,13.69)],10)
    band(root,trim,0,.96,hem+2.93,radius+.66,17.93,1.68)
    band(root,shade(coat,.65),0,.96,hem+.76,radius+.62,17.99,1.6)
    if name in ['Steamer','NellaVoss','MaraFinch','Weaver','Ward']:
        w=14.32 if name in ['Steamer','MaraFinch','NellaVoss'] else 8.6
        root.brick(sash,(0,-15.55,(92+hem)/2),(w*2,1.96,100-hem),.21)
        root.brick(trim,(0,-16.69,hem+1.31),(1.91*w,.38,1.36))
        if hem<78:
            root.shaft(trim,(0,-16.82,hem+4),(0,-16.82,hem+21),.61)
            for s in (-1,1):
                for i in range(2):
                    root.leaf(trim,(0,-16.81,hem+6+6*i),(s*w*.61,-16.82,hem+12+6*i),2.6,.33)
            root.gem((0,-16.97,hem+21),2.17,trim)
    if name=='Ward':
        for s in (-1,1):
            root.brick('3F414B',(s*16,-11,80),(14,6,26),.24,s*11)
            root.brick(coat,(s*16,-11,83),(15,8,19),.25,s*11)
            root.gem((s*16,-15.34,81),2.74)
    return body

def wrap(body):
    high=name in ['Weaver','TallisReed','EdwinRook']
    if high:
        body.form(trim if name=='TallisReed' else coat,[(0,0,124,27,17.58),(0,0,136,26,17.11),(0,0,144,18,11.5)],10)
        body.form(sash,[(0,0,137,12,11.44),(0,0,142,16,13),(0,0,146,15.8,13.7)])
        body.leaf(shade(coat,1.19),(0,12,140),(0,23,48 if name=='Weaver' else 74),39,6.77)
        body.leaf(trim,(0,22.6,104),(0,26,68 if name=='Weaver' else 86),7.1,2.72)
        body.gem((0,21,111),4.42,trim)
        body.gem((0,23,111),2.64,sash)
        for s in (-1,1):
            # Two overlapping flared skirts leave calf clearance at the front.
            bottom=24 if name=='Weaver' else 57
            body.form(shade(trim if name=='TallisReed' else coat,.91 if s==-1 else 1.07),
                      [(s*21,12,bottom+(s+1)*5,12,11),(s*20,10,101,11,12),
                       (s*19,6,123,11,14),(s*14,3,140,7,9)])
            b=bottom+(s+1)*5
            for j in [0,6]:
                body.leaf(sash if name=='TallisReed' else trim,(s*14,21,b+18+j),(s*28,21,b+3+j),3.49,3.54)
                body.leaf(sash if name=='TallisReed' else trim,(s*14,1,b+18+j),(s*28,1,b+3+j),3.49,2.84)
            body.leaf(trim,(s*22,-7.9,136),(s*11,-17.94,96),5.24,2.66)
            body.leaf(BONE if name=='TallisReed' else sash,(s*23,-6.8,140),(s*11,-17,85),18,5)
        for z in [125,135]:
            body.brick(GOLD,(0,-17,z),(10,2.76,3.39))
            body.gem((3.76,-19,z),2.12,GOLD_L)
            body.gem((-3.76,-19,z),2.12,GOLD_L)
    if name in ['Ward','Windshot','BramOakes','Traveler']:
        c=BONE if name=='Windshot' else sash
        body.form(c,[(0,-1,134,14.77,14.7),(0,-2,139,20.64,16.05),
                     (0,-1,144,15.5,13.44),(0,0,148.7,11,10.4)],10)
        body.shaft(shade(c,.78),(-14,-14.5,145.33),(10,-17.8,136),2.65,3.51)
        if name=='Ward':
            for j in range(6):
                body.gem((-11+3.4*j,-17.9-j*.42,144.1-j*1.27),1.11,trim)
        if name=='Windshot':
            for side in (-1,1):
                body.leaf(BONE,(side*9,-3,173),(side*18,0,168),5.44)
                body.leaf(BONE,(side*12,-3,165),(side*16,-4,151),5.66)
        if name!='Windshot':
            body.brick(c,(12,-15.9,126),(10.53,3.46,29),.2,11)
            body.gem((12,-17.9,125),3.29,trim)
            for i in range(4):
                body.shaft(c,(5.97+i*2.35,-16.8,114),(4.9+i*2.33,-16.7,108+(i%2)),1,.59,4)
        else:
            body.form('D8C39C',[(0,7,130,16,9),(0,8,154,17.7,12.58),(0,9,171,15,9.62),(0,8,177.28,7.82,4.6)])
            for s in (-1,1):
                body.line(BONE,[(0,6,176.1),(s*11.83,4,171.9),(s*14.19,1,161),(s*14.26,-1,145),(s*10.91,-8.4,140)],3.49)
    if name=='TallisReed':
        for s in (-1,1):
            for i in range(5):
                body.oval(trim,(s*(5+i*4),-16+i*1.92,139-.9*i),(5.09,5.43,5.41),6,2)

def arm(body,s,label,grip):
    shoulder=V((20*s*width,0,134))
    elbow=V((s*(27*width+2),-2,108.5))
    delta=V(grip)-elbow
    wrist=elbow+delta*.79
    upper=Node('Arm'+label,body,shoulder)
    lower=Node('Forearm'+label,upper,elbow)
    hand=Node('Hand'+label,lower,wrist)
    socket=Node('Grip'+label,hand,grip)
    sleeveless=name in ['MaraFinch','NellaVoss','Steamer','EddaQuill','Traveler']
    sleeve=trim if name in ['MaraFinch','NellaVoss','EddaQuill'] else coat
    upper.shaft(sleeve,shoulder,elbow,9.58,7.76)
    upper.oval(sleeve,shoulder,(9.61,10.14,8.48),8,3)
    upper.shaft(trim,shoulder+(elbow-shoulder)*.75,shoulder+(elbow-shoulder)*.84,8.66,8.69)
    lower.oval(skin if sleeveless else coat,elbow,(6.31,6.95,6.73))
    lower.shaft(skin if sleeveless else LEATHER,elbow,wrist,6.41,4.3)
    if name=='Ward':
        h=6 if s==1 else 1
        upper.form('64636D',[(s*25,-1,124,14,13),(s*25,-1,132,15.48,15.44),
                             (s*23,0,138+h,11.26,12),(s*21,0,141+h,6,7.8)])
        band(upper,STEEL,s*25,-1,125.3,14.91,14.2,2.25)
        upper.gem((s*25,-15.95,132),3.23)
        lower.shaft('7D7E8A',elbow+delta*.12,elbow+delta*.7,8,5.84)
    if name=='Weaver':
        lower.shaft(coat,elbow,elbow+delta*.65,10,13)
        lower.shaft(trim,elbow+delta*.57,elbow+delta*.66,13.2,13.57)
    if not sleeveless:
        lower.shaft(TAN if name!='Ward' else GOLD,elbow+delta*.67,wrist,5.77,5.64)
    else:
        upper.shaft(trim,shoulder+(elbow-shoulder)*.91,elbow,8.33,8.31)
    gloved=name in ['Windshot','TallisReed','Ward']
    c='45302D' if gloved else skin
    hand.shaft(c,wrist,grip,4.43,4.69)
    hand.oval(c,grip,(4.47,4.77,5.04),7,3)
    for j in range(3):
        at=V(grip)+V((s*.48,-2.85,2.26-j*2.26))
        hand.oval(shade(c,.95),at,(3.12,1.85,1.47),5,2)
    hand.oval(c,V(grip)+V((-s*2.81,-2.87,2.02)),(1.97,2.45,3.15),6,2)
    return socket


def back_details(body,hips):
    # The back view is the player's most common encounter with their coat.
    if name in ['Ward','BramOakes','EddaQuill']:
        body.line(LEATHER,[(-16*width,8,138),(-6,16.9,125),(10,15,113),(15*width,6,100)],2.8)
        body.brick(GOLD,(0,18,120),(6.68,2.81,6.6),.2,42)
        body.brick(LEATHER,(0,19.1,120),(3.45,1.55,3.46),.2,42)
        body.leaf(sash,(-10,8,141),(-20,17,110),12.65,3.12)
        body.leaf(shade(sash,.8),(-9,9,142),(-10,17,116),9.35,2.8)
    if name in ['MaraFinch','NellaVoss']:
        c=TAN if name=='MaraFinch' else BONE
        for s in (-1,1):
            body.line(c,[(s*13*width,10.42,137),(s*5,14.1,128),(-s*10,13,111),(-s*13*width,9,99)],2.22)
            hips.leaf(c,(0,15,98),(s*12,18,103),5.34)
            hips.leaf(c,(0,15,98),(s*6,20,76+s*4),4.51)
        hips.gem((0,16,98),3.38,c)
    if name=='Windshot':
        body.brick(LEATHER,(0,14.36,122.3),(14.02,7.3,15.52))
        body.gem((0,18.42,122),5.44,GOLD)
        body.gem((0,20,122),3.39,TEAL)
        for s in (-1,1):
            body.leaf(trim,(0,18,130),(s*9,13,149),3.11)
            body.shaft(TAN,(s*4,17,118),(s*12,10,99),1.44)
    if name=='Steamer':
        for s in (-1,1):
            hips.leaf(trim,(s*6,14,93),(s*13,18,57),7.13)

def ward(right,left,body,root):
    hammer=Node('WardHammer',right,right.pt)
    x,y,z=right.pt
    p=V((x-9,y,41))
    hammer.shaft(TAN,p,(x+3.3,y,z+15),2.72,2.1,8)
    hammer.shaft(GOLD,(x+2.83,y,z+12),(x+3.58,y,z+16),3.41,3.98)
    hammer.brick('777984',p,(33,16,19),.24,-11)
    hammer.brick('434454',p,(15,18,21),.22,-11)
    hammer.gem((p.x,y-9.29,41),6.34)
    for s in (-1,1):
        hammer.brick(STEEL,p+V((s*14.14,0,-s*2.75)),(5.89,17.21,21.5),.18,-11)
    shield=Node('WayShield',left,left.pt)
    x,y,z=left.pt
    shield.shaft(LEATHER,(x,y,z-15),(x,y,z+13),1.92)
    for h in [-12,11]:
        shield.shaft(LEATHER,(x,y,z+h),(x,y-8.41,z+h),1.79)
    for c,w,f,h in [(LEATHER,19,10,1),(GOLD,18.62,13,.992),('343A49',16.39,15,.931)]:
        shield.form(c,[(x,y-f,z-h*36,1.3,1.1),(x,y-f,z-h*19,w*.88,3.9),
                       (x,y-f,z+h*22,w,4.4),(x,y-f,z+h*28,w*.7,3.7)],8)
    shield.leaf(STEEL,(x,y-19.32,z+17),(x,y-19.42,z-27),9.38,1.42)
    for s in (-1,1):
        shield.leaf(GOLD,(x,y-19.52,z-7),(x+s*11.37,y-18.7,z+17),5.41,1.23)
        for h in (18,-14):
            shield.gem((x+s*10.47,y-18.26,z+h),1.71,GOLD_L)
    shield.gem((x,y-21.42,z+1),5.51)

def weaver(right,left,body,root):
    staff=Node('WeaverStaff',right,right.pt)
    x,y,z=right.pt
    bottom=3
    h=bottom+195/S
    radius=18/S-1.42
    mid=h-18/S
    staff.shaft(LEATHER,(x,y,bottom),(x,y,mid-radius),1.81,2.16,8)
    for z in [bottom+2,59,mid-radius-5]:
        band(staff,GOLD,x,y,z,2.6,2.6,4)
    staff.loop(GOLD,(x,y,mid),radius,radius,1.42,22)
    staff.loop(TAN,(x,y,mid),radius-2.67,radius-2.67,.43,18)
    glass=Node('Plumb',staff,(x,y,h-2))
    glass.shaft(LEATHER,(x,y,h-2),(x,y,mid+4),.54)
    glass.oval(WATER,(x,y,mid),(4.48,4.48,5.24),8,3)
    glass.oval('AFF5DA',(x-1.18,y-3.76,mid+1.6),(1.05,.55,1.11),6,1)
    staff.gem((x,y-1.2,mid-radius),3.34)
    band(staff,TEAL,x,y,mid-radius-9.42,2.99,3.01,4.49)

def windshot(right,left,body,root):
    for side,label in [(-1,'R'),(1,'L')]:
        wing=Node('Sail'+label,body,(side*9,13,134))
        wing.shaft(LEATHER,(side*5,10,123),(side*43,9,160),2.39,1.78)
        wing.shaft(TAN,(side*14,16,140),(side*51,12,146),1.64,1.31)
        for j in range(5):
            xx=side*(21+j*6.28)
            a=V((xx,13.3,134+4.33*j))
            b=V((side*(33.47+j*6.37),19.7,65+13*j))
            c=BONE if j%2==0 else 'D6C098'
            wing.leaf(c,a,b,13.4,2.68)
            wing.shaft(TAN,a,b+(a-b)*.12,.73,.11,4)
            wing.gem((xx,12,a.z-3.54),1.43)
        wing.line(LEATHER,[(side*17,10,140),(side*33,11,153),(side*45,11,154)],2.21)
        wing.shaft(GOLD,(side*40,11,154),(side*44,11,154),2.29)
    q=Node('Quiver',root,(-14,-7,91))
    q.shaft(LEATHER,(-26,-13,64),(-19,-19,94),5.76,7.36)
    q.shaft(TAN,(-20,-18.54,89),(-19,-19,94),7.59,7.76)
    q.gem((-19,-26,92),1.63)
    for j in range(4):
        x=-24+j*3
        z=111+(j%3)*3
        q.shaft(TAN,(x,-19.5,91),(x+2,-19.5,z),.42)
        q.leaf(trim if j!=2 else RED,(x+2,-20.4,z),(x+1,-20.41,z-10),2.66)
    bow=Node('WindBow',left,left.pt)
    x,y,z=left.pt
    bow.shaft(LEATHER,(x,y,z-11),(x,y,z+11),2.67)
    for s in (-1,1):
        pts=[(x,y,z+9*s),(x+6,y,z+26*s),(x+6,y,z+35*s),(x-3,y,z+51*s),(x-2,y,z+57*s)]
        for j in range(4): bow.shaft(TAN if j%2 else '75452A',pts[j],pts[j+1],2.42-.4*j,2.1-.4*j)
        band(bow,GOLD,x,y,z+9*s,3.07,3.07,3.1)
        band(bow,GOLD,x-2,y,z+57*s,1.53,1.53,3.9)
    bow.line(BONE,[(x-2,y,z-57),(x-9.93,y,z),(x-2,y,z+57)],.31)

def steamer(right,left,body,root):
    rack=Node('Basket',body,(0,10,128))
    rack.form(TAN,[(0,22,93,20,11),(0,21,116,29,17),(0,20,145,30,17)],10)
    for j in range(4):
        band(rack,LEATHER,0,20,109+j*12,30,18.11,2.19)
    for s in (-1,1):
        for x in [9,20,27]:
            rack.shaft('D28B44',(s*x*.79,33-x*.26,97),(s*x,37.14-x*.21,145),1.78)
    rack.brick(LEATHER,(0,37,124),(23,3.17,17.1))
    rack.brick('D19147',(0,38.7,124),(19,1.56,13.61))
    for side in (-1,1):
        rack.leaf(BONE,(0,40,118),(side*7.39,40,129),4.81)
    kettle=Node('Kettle',rack,(15,20,145))
    kettle.form(COPPER,[(15,20,140,11,11),(15,20,151,19.5,16),(15,20,161,18,15),
                         (15,20,166,13,11),(15,20,172,3,2.8)],10)
    band(kettle,GOLD,15,20,166,15.92,12.71,2.39)
    band(kettle,LEATHER,15,20,173,3.31,3.61,3.82)
    kettle.loop(TAN,(34,20,156),6.32,4.77,1.35,9)
    ladle=Node('SteamerLadle',right,right.pt)
    x,y,z=right.pt
    ladle.shaft(LEATHER,(x-1,y,z-3),(x+5,y,z+13),2.02)
    ladle.shaft(COPPER,(x,y,z),(x-12,y,z-35),1.38)
    ladle.form(COPPER,[(x-15,y,z-43,3.2,3.1),(x-15,y,z-40,7,6.6),
                        (x-15,y,z-34,8.48,7.95),(x-15,y,z-33.8,7.81,7.41),
                        (x-15,y,z-40,4.37,4.24)],9)
    for j in range(3):
        x=j*9-1
        y=-21+j*.8
        z=81+j*2
        bottle=Node('Flask'+str(j),root,(x,y,99))
        bottle.shaft(TAN,(x,-14,99),(x,y,z+8),1.09)
        bottle.form(BONE,[(x,y,z-4,2.84,3.01),(x,y,z,4.61,4.66),(x,y,z+3.9,4.26,4.28),
                          (x,y,z+6.6,2.31,2.29)],7+j)
        band(bottle,GOLD,x,y,z+7.13,2.61,2.62,2.57)
        bottle.gem((x,y-4.39,z),2.03,[RED,TEAL,shade(WATER,.6)][j])
    root.brick(BONE,(-12,-19,83),(10.21,3.31,30.28),.25,-8)
    root.brick(TAN,(-13.21,-21,72),(10,1.1,2.33),.25,-8)

def mara(right,left,body,root):
    spanner=Node('Spanner',left,left.pt)
    x,y,z=left.pt
    spanner.shaft(COPPER,(x-3,y,z-7),(x+10,y,z+26),1.77,2.36)
    spanner.line(GOLD,[(x+3,y,z+31),(x+4,y,z+25),(x+10,y,z+23),
                        (x+16,y,z+26),(x+15,y,z+32)],2.17)
    sack=Node('FruitBasket',right,right.pt)
    x,y,z=right.pt
    sack.loop(LEATHER,(x,y,z-13),12,13,1.3,13)
    sack.form(TAN,[(x,y,z-36,10,10),(x,y,z-18,15,13)],10)
    for j in range(3):
        band(sack,'E4AE6B',x,y,z-31+j*6,12.61+j*1.72,11.46+j*1.12,2.09)
    for j in range(5):
        a=tau*j/5
        xx=x+8.37*sin(a)
        yy=y-6.28*cos(a)
        sack.oval(RED if j!=2 else GOLD,(xx,yy,z-17+j%2),(4.77,4.71,5.81),7,3)
        sack.leaf('537342',(xx,yy,z-13),(xx+4.33,yy,z-9),3.46)
    for j in range(3):
        xx=-16+j*4.44
        root.shaft(LEATHER,(xx,-15,94),(xx-2,-18,77+j*1.32),1.83)
        band(root,GOLD,xx,-16.51,92,2.05,2.08,4.6)

def nella(right,left,body,root):
    body.form('D0A467',[(0,0,134,9.4,8.56),(0,-.8,138,11.33,10.86),(0,0,142,8.93,8.71)])
    lamp=Node('RedLantern',right,right.pt)
    x,y,z=right.pt
    lamp.loop(TAN,(x,y,z-7),6,7,1.04,10)
    lamp.form('FFD581',[(x,y,z-31,7.87,7.87),(x,y,z-13,6.76,6.76)],6)
    lamp.form('C83326',[(x,y,z-16,10.02,10.02),(x,y,z-13,9.21,9.21),(x,y,z-8,3.34,3.34)])
    band(lamp,RED,x,y,z-31,9.38,9.38,3.64)
    for j in range(5):
        p=x+6.56*sin(j*tau/5)
        q=y+6.56*cos(j*tau/5)
        lamp.shaft(RED,(p,q,z-31),(p,q,z-14),1)
    pan=Node('BreadPaddle',left,left.pt)
    x,y,z=left.pt
    pan.shaft(TAN,(x,y+3,z-13),(x+1,y-6,z+12),2.32)
    pan.brick(TAN,(x,y-12,z+11),(25,23.5,2.29))
    pan.oval('D48B38',(x,y-12,z+15),(11.8,9.55,7.63),9,3)
    for d in (-4.2,0,4.2):
        pan.leaf('FBD689',(x+d-1.4,y-21.58,z+15.2),(x+d+1.55,y-10,z+23.1),2.64,1.56)

def bram(right,left,body,root):
    ring=Node('CityKeys',left,left.pt)
    x,y,z=left.pt
    ring.loop(TAN,(x,y,z-6.5),6.99,6.55,1.17,10)
    for s in (-1,1):
        p=x+s*4.43
        ring.loop(GOLD,(p,y,z-14),3.82,3.83,.91,9)
        ring.shaft(GOLD,(p,y,z-17),(p,y,z-31+s*2),1.11)
        ring.brick(GOLD,(p+2,y,z-28+s*2),(5,2,4.71))
    book=Node('Ledger',right,right.pt)
    x,y,z=right.pt
    book.brick(LEATHER,(x,y,z-13),(22,7,28))
    book.brick(BONE,(x,y,z-13),(22.58,4.79,26.67))
    book.brick(TAN,(x-10,y,z-13),(3,7.33,27.56))
    book.brick(RED,(x,y,z-13),(3.49,8.25,28.28))
    book.gem((x,y-4.47,z-13),3.41)

def edda(right,left,body,root):
    satchel=Node('SurveyBag',body,(0,11,132))
    satchel.brick('98734C',(0,18,119),(33,16,30))
    satchel.brick('B3986E',(0,22,126),(32,12.71,12.12))
    satchel.gem((0,29,125),3.12)
    for i in range(2):
        satchel.shaft(BONE,(9*i,20.36,131),(9*i+6.6,21,148-5*i),3.72)
    slate=Node('Slate',right,right.pt)
    x,y,z=right.pt
    slate.brick(TAN,(x,y,z-12),(23.43,4,27.11))
    slate.brick('354551',(x,y-2.5,z-12),(20.22,1.16,24.21))
    for j in range(3):
        slate.line(BONE,[(x-8,y-3.17,z-10-4*j),(x-4,y-3.17,z-8-4*j),
                         (x+2,y-3.17,z-10-4*j),(x+8,y-3.17,z-8-4*j)],.47,4)
    knocker=Node('Doorknocker',left,left.pt)
    x,y,z=left.pt
    knocker.loop(COPPER,(x,y,z-10.54),8.68,10.63,2.23,13)
    knocker.gem((x,y-1.5,z-20.19),3.34)
    knocker.brick(GOLD,(x,y,z-1),(6.62,3.87,9.1))
    root.line(LEATHER,[(-10,-13,98),(-8,-16,88),(1,-17,84),(10,-13.1,96)],.81)
    root.gem((1,-17,83.5),3.14,WATER)

def tallis(right,left,body,root):
    crow=Node('Crow',body,(-25,0,144))
    for x in (-27,-24):
        crow.shaft(INK,(x,-.73,140),(x,0,151),.82)
        crow.shaft(INK,(x,-5,141),(x,-.73,142),.79)
    crow.brick(LEATHER,(-25,0,141),(9.39,11.41,2.88))
    crow.oval('243247',(-26,1,154),(5.85,7.8,7.8),8,3)
    crow.oval('14212D',(-28,-3,161),(4.32,4.61,4.37))
    crow.shaft('473538',(-30,-4,161),(-36,-9.6,160),2.08,.22,6)
    crow.oval(GOLD_L,(-29.27,-7.2,161.33),(.62,.67,.67),5,2)
    crow.leaf('192132',(-26,0,155),(-22,19,149),7.96,2.7)
    for s in (-1,1):
        crow.leaf('16202B',(-26+s*5.31,-4,157),(-26+s*3.13,13,148),6.6,2.7)
    coil=Node('CoiledLine',left,left.pt)
    x,y,z=left.pt
    for j in range(3): coil.loop('BF8F55',(x,y+2*j,z-13),10+j,12.36+j,1.38,12)
    coil.line(TAN,[(x+7,y,z-23),(x+6,y,z-35),(x+7,y,z-44)],1.26)
    anchor=Node('Hook',right,right.pt)
    x,y,z=right.pt
    anchor.shaft(STEEL,(x,y,z-15),(x,y,z+21),1.46)
    anchor.line(STEEL,[(x-8,y,z+17),(x-7,y,z+22),(x,y,z+23),(x+8,y,z+21),(x+11,y,z+15)],1.87)
    anchor.loop(LEATHER,(x,y,z-16),3.54,3.73,.86,8)

def edwin(right,left,body,root):
    quill=Node('Quill',left,left.pt)
    x,y,z=left.pt
    quill.shaft(GOLD,(x-1,y,z-6),(x+5,y,z+31),.48)
    quill.leaf(trim,(x+1,y,z+9),(x+6,y,z+36),8.46,2.44)
    quill.shaft(TAN,(x+1,y-2.54,z+9),(x+6,y-2.54,z+34),.48)
    book=Node('Compendium',right,right.pt)
    x,y,z=right.pt
    for s in (-1,1):
        x1=x+s*8.34
        book.brick(LEATHER,(x1,y-6,z+5),(18,24,2.11),.26,15*s)
        book.brick(BONE,(x1,y-6,z+7),(16.65,23.11,3.42),.2,15*s)
    book.shaft(RED,(x-1,y-17,z+7),(x-1,y-20,z-9),.77)
    bag=Node('MapBag',body,(0,11,129))
    bag.brick(LEATHER,(0,21,121),(39.1,19.1,39.2))
    bag.brick(TAN,(0,23,131),(40.1,22.34,17.38))
    bag.gem((0,35,131),4.8)
    for j in range(3):
        x=14-j*11
        bag.shaft(BONE,(x,22,134),(x+6,25,156-j*4),4)
        band(bag,TAN,x+4,24,147-j*4,4.7,4.7,3.44)

def traveler(right,left,body,root):
    sack=Node('TrailPack',body,(0,11,134))
    sack.form('AC8155',[(0,22,99,15.1,7.4),(0,22.2,110,18.3,11.31),(0,22,134,17.42,10.88)],10)
    sack.brick('CEAB75',(0,24,131),(31,19.77,14.18),.42)
    for side in (-1,1):
        sack.line(TAN,[(side*10,-13,102),(side*15,-11,126),(side*15,1,141),(side*14,15,124)],1.9)
        sack.brick(GOLD,(side*14,-12,122),(5.61,3.4,4.1))
        sack.brick(LEATHER,(side*8,33,119),(3.36,3.1,23.89))
        sack.gem((side*8,35,122),2.37)
    scarf=Node('ScarfTail',body,(7,9,142))
    scarf.leaf(sash,(7,9,142),(31,26,122),12,2.71)
    scarf.leaf(sash,(22,20,129),(34,31,104),9,2.53)
    stick=Node('WalkingStick',left,left.pt)
    x,y,z=left.pt
    stick.shaft(TAN,(x+4,y,2),(x-1,y,z+22),1.37,2.07)
    stick.oval(LEATHER,(x-1,y,z+22),(3.56,2.72,2.71))
    band(stick,GOLD,x-1,y,z+17,2.72,2.62,2.44)

# Grip coordinates define a relaxed carrying pose for each pair of tools.
POSES = {
    'Ward':(ward,(-35,-21,86),(37,-22,99)),
    'Weaver':(weaver,(-37,-28,109),(34,-19,91)),
    'Windshot':(windshot,(-32,-12,86),(42,-23,95)),
    'Steamer':(steamer,(-34,-21,88),(32,-15,89)),
    'Traveler':(traveler,(-30,-16,88),(32,-20,90)),
    'MaraFinch':(mara,(-34,-20,90),(36,-22,100)),
    'NellaVoss':(nella,(-36,-20,90),(32,-26,105)),
    'BramOakes':(bram,(-34,-22,88),(33,-20,93)),
    'EddaQuill':(edda,(-32,-23,95),(33,-21,98)),
    'TallisReed':(tallis,(-34,-22,96),(35,-22,93)),
    'EdwinRook':(edwin,(-24,-29,112),(29,-26,109))
}

def generate(key):
    global name, skin, hair, coat, trim, sash, trouser, S, width, scale, nodes
    bpy.ops.wm.read_factory_settings(use_empty=True)
    name=key
    skin,hair,coat,trim,sash,trouser,S,width=PEOPLE[name]
    scale=S*.01
    nodes=[]
    root=Node(name)
    hips=Node('Hips',root,(0,0,88))
    boot(hips,-1,'R')
    boot(hips,1,'L')
    body=coat_body(hips)
    wrap(body)
    back_details(body,hips)
    head=Node('Head',body,(0,0,148))
    face(head)
    hairdo(head)
    # Individual proportions keep faces recognisable even without their tools.
    sx,sz,turn = {
        'Traveler':(.99,1.03,-.08),'Ward':(1.09,1,.09),'Weaver':(.985,1.064,.14),'TallisReed':(.94,1.04,-.11),
        'MaraFinch':(1,1,-.17),'Windshot':(.981,1.03,-.13),'EdwinRook':(1.02,1.025,.08),
        'NellaVoss':(1.104,.99,-.13),'BramOakes':(1.10,.99,.06),
        'EddaQuill':(1.04,1.02,.08),'Steamer':(1.045,1.026,-.07)
    }[name]
    for v in head.verts:
        v.x,v.y=sx*v.x*cos(turn)-v.y*sin(turn),sx*v.x*sin(turn)+v.y*cos(turn)
        v.z=148+(v.z-148)*sz
    equipment,grip_r,grip_l=POSES[name]
    right=arm(body,-1,'R',grip_r)
    left=arm(body,1,'L',grip_l)
    equipment(right,left,body,hips)
    mat=bpy.data.materials.new('VeyrPaint')
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.79
    color=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    color.layer_name='Paint'
    mat.node_tree.links.new(color.outputs['Color'],shader.inputs['Base Color'])
    for node in nodes:
        node.build(mat)
    bpy.context.view_layer.update()
    path=OUT/(name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False,
        export_texcoords=False,export_yup=True,export_vertex_color='MATERIAL',
        export_all_vertex_colors=False,export_normals=True)
    print(name,path.stat().st_size,'bytes')

if __name__=='__main__':
    if not bpy.app.background:
        raise RuntimeError('Use blender -b -P people.py to preserve open scenes')
    for key in PEOPLE:
        generate(key)

