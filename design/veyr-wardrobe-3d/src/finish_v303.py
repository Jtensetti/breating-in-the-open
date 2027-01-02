"""V303 animated copy of the Kharoven basket dancer. Never saves the study.
    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/finish_v303.py -- V303
"""
from pathlib import Path
import sys
import bpy
import numpy as np
from math import *
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import v303
import form
import surface
import elf_women as adult
from elf_women import grid,patch,foil,stripe,ball,loft,section,ellipse
from finish_fox import Fox,rot,mix,ease,chain,SIDES
from check_elf_women import UPPER,LOWER

CODE='V303'
U=v303.U
WARP='Skirt upright bands'
WEFT='Skirt crossing bands'
LINING='Gathered petticoat'
APRON='Embroidered apron'
ARMS='Shoulders and continuous sleeves'
SKIN='bc7049'
HAZEL='542815'
NUT='66331f'
CURL='964527'
COPPER='b8622d'
SUN='fac760'
GOLD='e79c28'
STRAW='ce761e'
AMBER='a86129'
LINEN='ffdfa8'
RUST='9e351a'
BRICK='b64824'
EARTH='672a1a'
COFFEE='3e2118'
SAGE='474827'
MOSS='646634'
LACING='f9b359'
GREEN='282916'
HOSE='922d23'
POPPY='b84019'
STANCE=48
WRIST=187
WINGS=('long wing','lesser wing')
WING_LABELS=tuple(f'{side} {name}' for side in ('Left','Right') for name in WINGS)


def from_study(name,width,start=0):
    pts=pattern[name][0]
    return lambda r,c:V(pts[start+r*width+c])/U


def daisy(p,shade,size=11):
    p=V(p)
    for i in range(5):
        d=V((sin(tau*i/5),-.18,cos(tau*i/5)))*size
        foil([p,p+.66*d,p+d],[.7,size*.32,.8],shade)
    ball(p,(size*.27,2,size*.27),POPPY,6,3)


def portrait():
    section('Portrait')
    face=from_study('Neck and face',88,234)
    cols=[0,1,2,3,4,5,7,9,12,16,20,24,29,34,39,44,49,54,59,64,68,72,76,79,81,83,84,85,86,87]
    grid([[face(r,c) for c in cols] for r in (0,3,6,9,12,15,18,20,21,22,23,24,27,30,33,36,39,42,45)],SKIN)
    # Original eye and lip profiles at lower density. Keep both highlights.
    for s,side in adult.SIDES:
        eye=from_study('Eyes and pollen dots',17,128 if s<0 else 1246)
        def ep(r,c,depth=0):
            return eye(r,c)+V((0,-depth,0))
        patch([[ep(r,c,.7) for c in (1,2,4,6,8,10,12,14,15)] for r in (0,2,4,6)],'fff0cc')
        foil([ep(0,c,1.1) for c in (1,4,8,12,15)],1.2,COFFEE)
        ball(ep(3,8,2.1),(4.5,2.2,4.45),HAZEL,9,5)
        ball(ep(3,8,4.1),(2.8,1.1,3.3),'1d1112',7,4)
        ball(ep(2,7,5.1),(.73,.73,.73),'ffffff',5,3)
        stripe([(s*7,-52,843),(s*16,-49,847),(s*23,-44,847),(s*29,-39,843)],
               [1.4,2.1,2,.6],COFFEE,5)
        for j in range(3):ball((s*(21+4*j),-48+3*j,826+2*cos(j)),1.6,LINEN,5,3)
        ball((s*42,-1,824),(8,7,14),SKIN,8,5)
    lips=from_study('Smile',25)
    for i in (0,6):
        patch([[lips(r+i,c)+V((0,-.8,0)) for c in (1,4,8,12,16,20,23)] for r in (0,3,5)],
              'a33c27' if not i else 'ca5834')
    section('Nape')
    loft([(720,28,28),(753,26,24),(788,24,25),(811,26,26)],SKIN,12)
    section('Honey curls')
    ball((0,21,846),(54,51,59),NUT,13,7)
    ball((0,59,851),(54,37,44),CURL,11,6)
    for j in range(8):
        a=tau*j/8
        center=V((40*sin(a),66,854+34*cos(a)))
        stripe([center+V(((19-i)*sin(i*.91),5+i*2,(19-i)*cos(.91*i))) for i in range(8)],
               [12,11,11,11,10,9,7,4],COPPER if j%2 else CURL,5)
    for s,side in adult.SIDES:
        for i in range(4):
            path=[(s*3,-43+13*i,874+6*i),(s*17,-47+10*i,886+4*i),(s*38,-32+12*i,879+3*i),
                  (s*48,-23+14*i,862+i*4),(s*55,-21+14*i,842),(s*59,-11+15*i,823),
                  (s*48,-18+13*i,807),(s*52,-25+12*i,800)]
            stripe(path,[6,12,10,14,12,9,6,1],(CURL,COPPER,NUT,CURL)[i],6)
    section('Floral headband')
    band=from_study('Floral headband',56)
    grid([[(x*1.11,12+(y-12)*1.24,z) for x,y,z in [band(r,c) for c in range(0,56,2)]]
          for r in (0,1,3,4)],lambda i,j:LINEN if i==1 else POPPY,cap=False)
    for s,side in adult.SIDES:
        daisy((s*57,-33,855),LINEN,10)
        if s<0:
            daisy((s*66,-29,839),SUN,10)
            daisy((s*54,-32,837),LINEN,9)
        for j,line in enumerate(([(37,-18,56),(47,-21,38),(61,-24,26),(76,-24,22),(93,-24,28),(101,-24,39)],
                                 [(30,-11,52),(38,-12,32),(48,-11,21),(62,-10,15),(75,-8,17)])):
            section(side+(' inner antenna' if j else ' outer antenna'))
            path=[(s*x,y,923-z) for x,y,z in line]
            stripe(path,[2.8-1.6*i/len(line) for i in range(len(line))],AMBER,5)
            ball(path[-1],(2.4,2.4,3.8),AMBER,6,3)
        section('Floral headband')


def figure():
    # Keep one continuous shoulder and sleeve shell. Fitted rows double back
    # under each bell. Three rings support the elbow and two form the cuff.
    old,seam=adult.blouse(2,GOLD,[1]*19)
    vs,fs,cols,_=form._parts[UPPER]
    torso=[(522,53,45,0,0),(546,55,48,0,0),(558,60,54,0,-1),
           (569,75,64,0,0),(595,65,56,0,-1),(622,69,61,0,-4),
           (641,76,68,0,-8),(661,80,79,0,-11),(685,84,77,0,-11),
           (705,84,65,0,-6),(724,76,52,0,-2),(739,51,41,0,0),(746,33,32,0,-1)]
    for i,(x,y,z) in enumerate(vs[:294]):
        a,b,_,oy=adult.profile(old,z)
        w,h,_,cy=adult.profile(torso,z)
        vs[i]=(x*w/a,cy+(y-oy)*h/b,z)
    rows=[(98,687,19,37,43),(102,682,36,42,23),(104,675,40,44,16),
          (107,666,25,32,14),(113,649,33,39,13),(119,630,43,47,10),
          (121,625,44,48,10),(123,617,29,34,8),(128,604,34,38,7),
          (134,594,38,39,7),(142,577,45,46,8),(142,573,47,49,8),
          (146,563,33,39,8),(152,548,39,44,10),(161,527,50,53,10),
          (164,521,51,54,10),(169,499,22,25,6),(183,468,17,20,4),(187,461,18,19,4)]
    for s,side in adult.SIDES:
        for r,(x,z,w,h,tilt) in enumerate(rows):
            for j in range(16):
                a=tau*j/16
                q=1+(.09 if r<16 else .012)*cos(7*a+.54*r)
                index=294+(19*int(s>0)+r)*16+j
                vs[index]=(s*(x+w*q*sin(a)),-h*q*cos(a)-19*ease((526-z)/61),z+tilt*sin(a)+1.8*cos(5*a))
        hand,_,pigment,_=form._parts[side+' hand']
        hand[:]=[(x+s*(WRIST-162),y,z) for x,y,z in hand]
        pigment[:]=[SKIN]*len(pigment)
    for i,f in enumerate(fs):
        if max(f)<294:
            x,y,z=sum((V(vs[j]) for j in f),V())/len(f)
            cols[i]=GREEN if z<557 or 650<z<=658 else SAGE if z<662 or abs(x)>48 else GOLD
        else:
            row=((max(f)-294)//16)%19
            cols[i]=SUN if row in (2,6,11,15) else STRAW if row in (3,7,12,16) else GOLD
    section('Collar')
    loft([(720,45,39),(740,40,39),(756,34,33),(767,33,34),(772,32,33)],GOLD,16)
    for s,side in adult.SIDES:
        section('Bodice straps')
        heights=[648,661,685,705,724,739,746]
        rows=[[ellipse(torso,s*(pi-a if rear else a),h,2.2) for a in (.55,.60,.78,.83)]
              for rear in (False,True) for h in (heights[::-1] if rear else heights)]
        patch(rows,lambda i,j:SAGE if j==1 else LACING)
        for rear in (0,pi):
            for i in range(5):
                foil([ellipse(torso,rear+s*(.155-.31*t),561+18*(i+t),4)
                      for t in (0,.5,1)],1.65,LACING)
        for j in range(3):
            p=V(ellipse(torso,s*(.52+.08*j),575+19*j,5))
            adult.leaf(p,(s*12,2,15),LINEN)
    adult.feet(2,HOSE,GOLD,COFFEE)
    for s,side in adult.SIDES:
        section(side+' shoe')
        name=side+' slipper'
        upper=from_study(name,20)
        sole=from_study(name,16,480)
        vs,fs,col,sm=form._parts[side+' shoe']
        vs.clear()
        fs.clear()
        col.clear()
        sm.clear()
        def toe(p):
            x,y,z=p
            return (x+s*(STANCE-36),y,max(0,z))
        grid([[toe(upper(i,j)) for j in range(0,20,2)] for i in (0,2,4,6,9,12,14,16,19,21,23)],STRAW)
        grid([[toe(sole(i,j)) for j in range(0,16,2)] for i in range(0,25,3)],COFFEE)
        loft([(0,23,24,s*46,17),(14,24,25,s*46,17)],COFFEE,10)
        ball((s*58,-61,5),(21,19,5),COFFEE,8,4)
        foil([(s*58,-92,26),(s*62,-65,38),(s*56,-39,55)],2.3,MOSS)
        ball((s*56,-47,53),(5,5,4),POPPY,6,4)
    portrait()




# The drawing has twenty uprights and six courses. Use the same positions on
# the half steps of both grids to avoid exchanging depth when they turn.
def woven():
    skirt=from_study('Gathered petticoat',100)
    def surface(a,t,d):
        h=(389+62*t-342)*17/381
        i=max(0,min(16,floor(h)))
        k=floor(a*5)
        def ring(r):
            return skirt(r,k%100).lerp(skirt(r,(k+1)%100),5*a-k)
        x,y,z=ring(i).lerp(ring(i+1),h-i)
        angle=a*tau/20
        return V((x+sin(angle)*d,y-cos(angle)*d,z))
    section(LINING)
    grid([[surface(j/2,t,-3) for j in range(40)] for t in
          (-.74,-.45,0,.5,1.3,2.4,3.3,4,5,5.59)],COFFEE,cap=False)
    grid([[surface(j/2,t,d) for j in range(40)] for t,d in ((5.59,-3),(5.59,24),(5.55,28),(5.33,30))],
         lambda i,j:EARTH if i==0 else AMBER if i==1 else BRICK,cap=False)
    section('Basket binding')
    loft([(546,111,105),(552,106,100),(567,96,88),(580,83,74),(586,69,60)],
         SAGE,24,cap=False)
    for z,w,d in ((548,109,102),(576,87,79)):
        stripe([(w*sin(a),-d*cos(a),z) for a in [tau*i/24 for i in range(24)]],
               3,GOLD,5,True)
    section(WARP)
    for i in range(20):
        rows=[]
        for t in (-.69,-.48,0,.5,1,1.5,2,2.5,3,3.5,4,4.5,5,5.4):
            high=15-9*cos(pi*(t+i))
            rows.append([surface(i+x,t,high-e) for x,e in ((-.255,3),(-.21,0),(.21,0),(.255,3))])
        patch(rows,lambda r,c:EARTH if c!=1 else RUST if i%3 else BRICK)
    section(WEFT)
    for i in range(6):
        rows=[]
        for dy,e in ((-.235,3),(-.19,0),(.19,0),(.235,3)):
            rows.append([surface(j/2,i+dy,15+9*cos(pi*(j/2+i))-e) for j in range(40)])
        grid(rows,lambda r,c:EARTH if r!=1 else BRICK,cap=False)
    section(APRON)
    sample=from_study(APRON,57)
    def fabric(i,j):
        x,y,z=sample(i,j)
        f=ease((558-z)/80)
        return V((x,y-18-6*f,z))
    rows=[[fabric(i,j) for j in range(0,57,2)] for i in (0,1,3,5,7,9,11,13,14)]
    rows.insert(0,[V((x*.92,-85+.21*abs(x),565)) for x,y,z in rows[0]])
    patch(rows,lambda i,j:POPPY if i==8 or j in (0,27) else LINEN)
    def sprig(x,z,size):
        def place(a,h):
            w=max(-94,min(94,x+size*a))
            u=z+size*h
            f=1-ease((u-478)/80)
            return V((w,-(153+.214*(453-u))-9*f+abs(w)*.12,u))
        def leaf(a,b,w,c):
            p,q=place(*a),place(*b)
            v=(q-p).cross(V((0,1,0))).normalized()*size*w
            form.mesh([p,p.lerp(q,.47)+v,q,p.lerp(q,.55)-v],[(0,1,2,3)],c,False)
        foil([place(0,0),place(0,.39),place(0,.72),place(0,1)],size*.024,MOSS)
        for s in (-1,1):
            for h in (.08,.28,.48):
                leaf((0,h),(s*.25,h+.24),.054,MOSS)
            leaf((0,.83),(s*.19,1.01),.059,POPPY)
        leaf((0,.81),(0,1.13),.062,POPPY)
    sprig(0,332,135)
    for s,side in adult.SIDES:
        sprig(s*54,370,52)
        sprig(s*48,478,48)
    # Project the stitch work onto this cut, including the side lobes.
    from mathutils.bvhtree import BVHTree
    vs,fs,*_=form._parts[APRON]
    n=len(rows)*len(rows[0])
    cloth=BVHTree.FromPolygons(vs[:n],fs[:(len(rows)-1)*(len(rows[0])-1)])
    for i in range(n,len(vs)):
        x,y,z=vs[i]
        p=cloth.ray_cast((x,-267,z),(0,1,0))[0]
        if p:vs[i]=(x,p.y-2.7,z)


def wing_center(s,j,t):
    wave=sin(pi*t)
    if j:return V((s*(25+46*t+6*wave),82+158*t+38*wave,701-228*t))
    return V((s*(39+57*t+2*wave),62+166*t+23*wave,718-428*t))


def wings():
    for s,side in adult.SIDES:
        for j,name in enumerate(WINGS):
            section('Wing sockets')
            base=wing_center(s,j,0)
            ball(base-V((0,16 if j else 10,0)),(10,20 if j else 14,12),GREEN,8,4)
            stripe([base+V((10*sin(tau*i/12),0,11*cos(tau*i/12))) for i in range(12)],
                   1.94,AMBER,4,True)
            section(side+' '+name)
            rows=[]
            for i in range(19):
                t=i/18
                wave=sin(t*pi)
                w=(34 if j else 47)*wave**.69*(.47+.98*t)+2.4*(1-t)+.52
                rows.append([wing_center(s,j,t)+V((s*w*u,w*(.19*(1-u*u)-.22*u),6*u*wave))
                             for u in (-1,-.5,0,.5,1)])
            patch(rows,'ffffff')


def membranes(parts,labels=WING_LABELS):
    # Draw amber veins in UV space. A single packed RGBA image supplies
    # both the colour and the varying alpha of all four translucent cards.
    width,height=256,1024
    y,x=np.mgrid[0:height,0:width]
    u=x/(width-1)
    v=y/(height-1)
    lines=np.zeros_like(u)
    def mark(d,r):
        np.maximum(lines,np.clip(r+.5-abs(d),0.,1.),out=lines)
    longitudinal=[u*0]
    for i,base in enumerate((.20,.43,.66,.83)):
        curve=base+.026*np.sin(v*8.6+base*3)
        mark((u-curve)*width,2.6-1.42*v)
        longitudinal.append(curve)
    longitudinal.append(u*0+1)
    for i,(l,r) in enumerate(zip(longitudinal,longitudinal[1:])):
        q=(u-l)/(r-l)
        path=v*8+.47*(i%2)+.32*q*(-1)**i+.081*np.sin(pi*q)
        mark(np.where((q>=0)&(q<=1),(path-np.round(path))*height/8,9),1.53)
    mark(u*width,6)
    mark((1-u)*width,6)
    mark(v*height,10)
    mark((1-v)*height,10)
    rgba=np.stack((.94-lines*.15,.69-lines*.35,.43-lines*.344,
                   .195+.72*lines+.046*np.sin(21*u+7*v)**2),axis=-1).astype('float32')
    image=bpy.data.images.new('Amber tracery',width=width,height=height,alpha=True)
    image.alpha_mode='STRAIGHT'
    image.pixels.foreach_set(rgba.ravel())
    image.file_format='PNG'
    image.pack()
    glass=bpy.data.materials.new('Amber membrane')
    glass.use_nodes=True
    glass.surface_render_method='BLENDED'
    glass.use_backface_culling=False
    tree=glass.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.extension='EXTEND'
    shader=tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.43
    for target in ('Color','Alpha'):
        tree.links.new(tex.outputs[target],shader.inputs['Base Color' if target=='Color' else target])
    for ob in parts:
        if ob.name not in labels:continue
        mesh=ob.data
        mesh.materials[0]=glass
        uv=mesh.uv_layers.active.data
        if len(mesh.vertices)!=95:raise ValueError('Wing grid changed')
        for loop in mesh.loops:
            i,j=divmod(loop.vertex_index,5)
            uv[loop.index].uv=(j/4,i/18)
        mesh.update()


def make():
    global pattern
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    v303.build()
    pattern=form._parts.copy()
    form._parts.clear()
    figure()
    woven()
    wings()
    print('CUT',{k:sum(len(f)-2 for f in fs) for k,(vs,fs,*_) in form._parts.items()},flush=True)
    for vs,*_ in form._parts.values():
        vs[:]=[tuple(V(p)*U) for p in vs]
    group=bpy.data.collections.new(CODE)
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    total=sum(len(o.data.loop_triangles) for o in parts)
    print('BUDGET',total,flush=True)
    surface.prepare(parts)
    membranes(parts)
    root=bpy.data.objects.new(CODE,None)
    root['plate']=CODE
    root['title']='The Basket Dancer'
    group.objects.link(root)
    for ob in parts:ob.parent=root
    bpy.context.view_layer.update()
    return root,parts


class Dancer(Fox):
    cut='722'
    tail=()
    girth=-9
    plate=CODE
    unit=U
    stance=STANCE
    reach=WRIST
    verb='basket_turn'

    def __init__(self):
        self.root,self.parts=make()
        data=bpy.data.armatures.new('Orchard')
        self.rig=bpy.data.objects.new('Orchard',data)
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
            shoulder=(s*81,0,703)
            elbow=(s*133,0,595)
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

            for j,name in enumerate(('feel','sense')):
                a=(30,-11,871) if j else (37,-18,867)
                b=(48,-11,902) if j else (61,-24,897)
                c=(75,-8,906) if j else (101,-24,884)
                def point(p):return s*p[0],p[1],p[2]
                bone(name+d,'head',point(a),point(b))
                bone(name+'_tip'+d,name+d,point(b),point(c))
            for j,part in enumerate(('fore','hind')):
                path=[wing_center(s,j,t) for t in (0,.33,.68,1)]
                for n,key in enumerate(('root','mid','tip')):
                    name=part+'_'+key+d
                    bone(name,'chest' if not n else prev,path[n],path[n+1])
                    prev=name
        for i in range(8):
            a=i*tau/8
            def point(z,w,h):return w*sin(a),-h*cos(a),z
            knot=point(560,78,65)
            mid=point(392,145,128)
            bone('gore%d'%i,'hips',knot,mid)
            bone('hem%d'%i,'gore%d'%i,mid,point(193,190,154))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={j.name:j.matrix_local.to_quaternion() for j in data.bones}
        self.sole={}
        for s,side in adult.SIDES:
            ob=next(o for o in self.parts if o.name==side+' shoe')
            d='.'+side[0]
            self.sole[d]=[ob.matrix_world@v.co/U-self.points['foot'+d] for v in ob.data.vertices]
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or (not name.startswith('Right ') and x>=0) else '.R'
        if name in ('Honey curls','Portrait','Floral headband'):return {'head':1}
        if name=='Nape':return chain(['chest','neck','head'],(z-723)/35)
        if name.endswith('antenna'):
            inner='inner' in name
            k='sense' if inner else 'feel'
            return chain(['head',k+d,k+'_tip'+d],(abs(x)-(31 if inner else 38))/(16 if inner else 22)+.39)
        if name=='Collar':return mix('chest','neck',ease((z-728)/42))
        if name=='Basket binding':return {'hips':1}
        if name=='Wing sockets':return {'chest':1}
        if name.endswith('wing'):
            long=name.endswith('long wing')
            phase=(718-z)/428 if long else (701-z)/228
            stem='fore_' if long else 'hind_'
            return chain([stem+key+d for key in ('root','mid','tip')],3*phase-.41)
        if name in (WARP,WEFT,LINING,APRON):
            # Two neighbouring chains share each hem vertex. The top seam
            # blends into the hips before the lower hinge starts moving.
            t=(atan2(x,-y)*8/tau)%8
            n=floor(t)
            v=t-n
            follow=ease((562-z)/72)
            lower=ease((453-z)/104)
            weights={'hips':1-follow}
            for i,w in [(n,1-v),((n+1)%8,v)]:
                weights['gore%d'%i]=follow*w*(1-lower)
                weights['hem%d'%i]=follow*w*lower
            return {k:w for k,w in weights.items() if w>0}
        if name.endswith('hand'):return {'hand'+d:1}
        if name.endswith('shoe'):return {'foot'+d:1}
        if name==LOWER and z<100:return mix('foot'+d,'shin'+d,ease((z-46)/49))
        return super().weights(name,p)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        step=min(3,int(t*4)) if work else 0
        local=t*4-step if work else t
        delta,m=Fox.motion(self,'turn' if work else clip,local)
        yaw=90*step
        phase=tau*t
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        dancing=work or clip=='turn'
        pulse=sin(pi*t)**2 if work else 0
        if work:
            m['hips']=rot(z=yaw)@m['hips']
            m['spine']=rot(2*sin(phase*2),0,5*sin(phase))
            m['chest']=rot(1.7*sin(phase*2-.5),0,6*sin(phase))
            m['neck']=rot(1.7*sin(phase),0,4*sin(phase))
            m['head']=rot(2*sin(phase),0,14*sin(phase*2))
        for s,d in SIDES:
            q=phase+(pi if s<0 else 0)
            stride=(16 if run else 12)*cos(q) if gait else 4*sin(q)
            m['upper_arm'+d]=rot(stride+15*s*pulse,-s*(4+32*pulse))
            m['forearm'+d]=rot(-8-(14 if run else 0)-12*pulse)
            m['hand'+d]=rot(3.2*sin(q-.6),3*s*pulse)
            if gait:
                moving=(t+(.5 if s<0 else 0))%1
                end=self.points['foot'+d].copy()
                span=101 if run else 68
                support=.37 if run else .54
                if moving<support:end.y+=span*(2*moving/support-1)
                else:
                    flight=(moving-support)/(1-support)
                    end.y+=span*cos(pi*flight)
                    end.z+=(61 if run else 37)*sin(pi*flight)**2
                a,b,c=self.leg(d,delta,end,V((s*.068,-1,0)))
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            if dancing:
                # The leading and trailing foot each take one step per
                # quarter. Pitch the supporting heel around the toe contact.
                travel=min(1.,max(0.,2*local-(0 if s==1 else 1)))
                foot_yaw=38*(ease(travel)-ease(local))
                heel=(6 if work else 3.1)*sin(pi*local)**2
                pitch=rot(heel)
                end=rot(z=foot_yaw)@self.points['foot'+d]
                end.z=-min((pitch@p).z for p in self.sole[d])+34*sin(pi*travel)**2
                a,b,c=self.leg(d,delta,end,V((s*.19,-1,0)))
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@rot(z=foot_yaw)@pitch})
            for j,name in enumerate(('feel','sense')):
                m[name+d]=rot(3*sin(phase-.47*j),s*3*sin(q-.52),1.25*sin(q))
                m[name+'_tip'+d]=rot(3.5*sin(phase-.68-.47*j),s*4*sin(q-1.11))
            for j,part in enumerate(('fore','hind')):
                lag=2*j
                duration={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36}.get(clip,64)
                u=(t-lag/duration)%1
                if clip=='idle-loop':
                    # A single flick, with a quiet interval on either side.
                    beat=sin(pi*ease((u-.34)/.29))**2
                else:beat=sin(pi*u*(4 if work else 2))**2
                sweep=(7 if run else 5 if gait else 6)*beat
                fan=(22 if not j else 10)*pulse
                m[part+'_root'+d]=rot(2+4*j+sweep,-s*(2+fan+.35*sweep))
                m[part+'_mid'+d]=rot(.4*sweep,-s*(fan*.19+1.4*beat))
                m[part+'_tip'+d]=rot(-.22*sweep,-s*1.14*beat)
        lead=min(0,*[degrees(m['thigh'+d].to_euler().x) for s,d in SIDES])
        for i in range(8):
            a=i*tau/8
            opening=4.5*pulse+(.7 if gait else .21)
            front=ease((cos(a)+.21)/.85)
            sway=sin(phase-a-.45)
            push=(.72*lead-3)*front
            m['gore%d'%i]=rot(push-opening*cos(a)+.9*sway,-opening*sin(a),-2*pulse)
            m['hem%d'%i]=rot(-.36*push-.47*opening*cos(a)+1.2*sin(phase-a-1.02),-.47*opening*sin(a),-1.7*pulse)
        return delta,{k:r for k,r in m.items() if k in self.points}


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args!=[CODE]:raise SystemExit('Specify V303 only')
    dancer=Dancer()
    dancer.animate()
    dancer.save()
