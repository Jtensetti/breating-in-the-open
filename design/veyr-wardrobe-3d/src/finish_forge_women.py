"""Four separate rigged Hornfolk studies, rebuilt at an animation-friendly density."""
from math import sin,cos,tau,pi,degrees,exp
from types import FunctionType
from pathlib import Path
import runpy
import sys
import bpy
import bmesh
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from build import names
import form
import surface
from finish_fox import SIDES,rot,ease,mix,chain
from finish_bear import Bear
from finish_horn_men import phase

# Downward distances in pattern units. The pilot's pattern is in metres.
# Floor, ankle x, knee, hip, waist, chest, shoulder, elbow, wrist, neck, head.
CUT={
    '511':(926,76,635,447,355,254,(91,0,193),(118,5,317),(176,-23,452),144,106,'winch'),
    '521':(919,82,621,431,367,262,(105,0,202),(134,0,322),(178,-26,463),152,115,'overlap'),
    '531':(873,52,582,413,338,252,(96,0,192),(126,6,311),(164,-16,437),151,112,'dance'),
    '541':(938,74,670,468,367,285,(96,0,218),(118,4,340),(136,-27,468),149,116,'shoal')
}
FACES=('Dark amber eyes and freckles','Mouth','Eyes and cheek markings',
       'Lips and expression lines','Hazel eyes and freckles','Smile')
HAIR=('Coal black curls','Centre part and swept hair','Nape and parting')
BRAIDS=('Rear plait and silver clasp','Left temple plait','Right temple plait')


def sample(values,n):
    if len(values)<=n:return values
    return [values[round((len(values)-1)*j/(n-1))] for j in range(n)]


def trim_pattern(code,g):
    """Adjust the line, grid and ring detail inside a private pattern namespace."""
    oldmesh,oldline,oldgrid,oldball,oldshape=[g[k] for k in ('skinmesh','l','grid','b','shape')]
    tally={}
    def keep(step):
        key=form._current
        tally[key]=tally.get(key,0)+1
        return tally[key]%step==0

    def grid(f,n,m,c,loop=False,seal=False):
        name=form._current
        if name.endswith(' horn'):
            def band(u,v):
                if int(v*36)%3==0:return '67442d' if code!='521' else 'b58963'
                return c(u,v) if callable(c) else c
            return oldgrid(f,10,36,band,True,True)
        if name in FACES:return oldgrid(f,8,2,c,loop,seal)
        if name.endswith('long coat panel') and (n,m)==(24,16):return
        if name.endswith(' riding boot') and loop:return oldgrid(f,9,7,c,loop,seal)
        if name=='Gathered charcoal skirt' and n==110:return
        if name=='Pinstriped amber apron':return oldgrid(f,36,10,c)
        if name=='Gathered charcoal skirt':return oldgrid(f,48,13,c,True)
        if name=='Ochre work blouse' and n==22:return oldgrid(f,14,18,c)
        nn,mm=max(3,round(n*.42)),max(1,round(m*.39))
        return oldgrid(f,nn,mm,c,loop,seal)

    def shape(rows,col,n=32,sub=2,folds=0,mod=None):
        name=form._current
        if name in ('Neck and face','Jaw and neck','Portrait') and len(rows)>10:n=32
        elif name in ('Broad torso','Neck and upper torso','Claret bodice','Wine coat'):n=24
        elif name in ('Woven petticoat','Work trousers and fly'):n=20
        else:n=14 if n>=24 else 12
        if name in ('Standing undercollar','Brown belt and mountain buckle') or name.endswith(' riding boot'):n=10
        if code=='531' and name.endswith(' arm'):
            side=1 if name.startswith('Left') else -1
            rows=[(165,11,13,72*side,0),(174,22,25,80*side,0),*rows]
        if name.endswith((' leg',' broad sleeve',' arm')):
            # Keep the original joint contours, with support on either side of the bend.
            mid=CUT[code][2] if name.endswith(' leg') else CUT[code][7][2]
            profile=g['profile'](rows)
            for t in (mid-20,mid,mid+20):
                if rows[0][0]<t<rows[-1][0] and min(abs(r[0]-t) for r in rows)>10:
                    rows=sorted([*rows,(t,*profile(t))],key=lambda r:r[0])
        g['grid']=oldgrid
        try:return oldshape(rows,col,n,1,folds,mod)
        finally:g['grid']=grid

    def ball(p,r,c,n=12,m=7,rot=None):
        name=form._current
        width=max(r) if isinstance(r,(tuple,list)) else r
        if name in FACES:
            if width<1.6:return
            return oldball(p,r,c,5,3,rot)
        if width<3.6:return
        if name.endswith((' hand',' boot',' clog')) and width<8:return
        if name.endswith((' broad sleeve',' fleece',' coat panel')) or name=='Fleece collar':
            if not keep(21):return
            return oldball(p,r,c,5,3,rot)
        n,m=(11,6) if width>14 else (6,4) if width>7 else (5,3)
        return oldball(p,r,c,n,m,rot)

    def line(pts,r,c,n=6,cl=False,k=1):
        p=list(pts)
        width=max(r) if isinstance(r,(tuple,list)) else r
        name=form._current
        if name.endswith(' horn'):return
        if name in FACES:
            if width<1.05:return
            size=6
        elif name in HAIR or name.endswith('temple curls'):
            if width<3.1 or not keep(3 if code=='511' else 2):return
            size=5
        elif name in BRAIDS:
            if width<2 or (len(p)==5 and not keep(3)):return
            size=14 if width>7 else 9
        elif name.endswith(' hand'):
            if width<3:return
            size=6
        elif name=='Individual kerchief fringes':
            if not keep(2):return
            size=4
        else:
            if width<1.95 and name not in ('Three laced openings','Brass ring harness'):return
            if name=='Three laced openings' and 1.3<width<1.35:
                return oldline(sample(p,3),r,c,4,cl,1)
            if width<1.36:return
            if name in ('Fleece collar','Golden swing clasps') and width<3:return
            if name.endswith(' riding boot') and width<3.6:return
            size=14 if cl else 9
            if name.endswith((' long coat panel',' ochre facing and fleece')) and width>9:size=14
            if name=='Gold sunset and embroidered peaks' and width<2.32:return
            if name=='Gathered charcoal skirt':size=40
        if isinstance(r,(tuple,list)):r=sample(r,size)
        return oldline(sample(p,size),r,c,5 if width>4 else 4,cl,1)

    def skinmesh(pts,faces,c):
        if len(pts)==18 and len(faces)==20:
            return oldmesh([pts[i] for i in (0,6,1,8,7)],[(j,(j+1)%4,4) for j in range(4)],c)
        if form._current=='Woven petticoat':
            faces=[face for face in faces if len(face)<6]
        return oldmesh(pts,faces,c)

    def box(p,size,c,bevel=0,rot=None):
        # The front, outer hip and back cases share a section in the study.
        # Separate them at their actual seams before deciding how they hinge.
        if code=='511' and form._current.endswith((' belt cases',' side kit',' rear kit')):
            side='Left ' if p[0]>0 else 'Right '
            name='rear kit' if p[1]>.11 else 'side kit' if p[1]>0 else 'belt cases'
            form.section(side+name)
        form.box(p,size,c,0,rot)
    g.update(grid=grid,b=ball,l=line,shape=shape,skinmesh=skinmesh,link=lambda *args:None,
             box=box)


def trim_pilot(g):
    """Keep the original cut and use compact versions of its metric primitives."""
    oldgrid=g['grid']
    def grid(f,n,m,c,closed=False,smooth=True):
        name=form._current
        if name.endswith(' horn'):
            oldgrid(f,10,34,c,True)
            for i,face in enumerate(form._parts[name][2][-340:]):
                if i//10%3==1:form._parts[name][2][-340+i]='a47b58'
            return
        if name=='Stepped skirt':
            # Spread the edge returns separately from the hip pleats and leave a
            # channel for the knee. The waist seam stays at its original width.
            def slit(u,v):
                p=f(u,v)
                ease_in=ease((v-.071)/.155)
                p.x+=ease_in*((.068-.055*ease((v-.30)/.4))*ease((.23-u)/.225)-.044*ease((u-.76)/.225))
                p.y-=.026*ease_in*ease((-p.y-.075)/.062)
                return p
            oldgrid(slit,36,14,c)
            for u in (0,1):
                form.tube([slit(u,i/14) for i in range(15)],.0029,'dbad5b',5)
            form.tube([slit(i/36,1) for i in range(37)],.0024,'ffe0a6',4)
            return
        if name=='Crossover bodice' and (n,m)==(10,16):
            # Extend each shoulder band down to the front and back bodice edges.
            side=1 if f(.5,.5).x>0 else -1
            def band(u,v):
                return (side*(.084+.057*u+.022*(2*v-1)**2),.207*(v-.5),
                        1.458+.096*sin(pi*v)-.006*u)
            oldgrid(band,4,10,c)
            form.tube([band(0,i/10) for i in range(11)],.0026,'dbad5b',4)
            return
        if name=='Double shoulder mantle':return oldgrid(f,19,8,c)
        return oldgrid(f,max(3,round(.42*n)),max(2,round(.44*m)),c,closed,smooth)

    def ball(p,r,c,n=10,m=6,rot=None):
        name=form._current
        w=max(r) if isinstance(r,(tuple,list)) else r
        if name.endswith(' sandal') and p[2]>1:
            form.section('Torso and clavicles')
            return
        if name=='Torso and clavicles':return
        if w<.004 or (name.endswith(' hand') and w<.01):return
        if name.endswith(' sandal') and w<.009:return
        return form.ball(p,r,c,10 if w>.03 else 6,6 if w>.03 else 3,rot)

    def line(points,r,c,n=8,closed=False,cap=True,smooth=True):
        name=form._current
        width=max(r) if isinstance(r,(tuple,list)) else r
        if name in ('Stepped skirt','Torso and clavicles'):return
        if name=='Crossover bodice' and len(points)==25:return
        if name.endswith(' horn') and len(points)==7 and width>.004:
            form.section('Nape and loose hair')
            return line(points,r,c,n,closed,cap,smooth)
        if name.endswith(' horn'):return
        if name=='Hair' and len(points)==5 and points[0][0]*points[0][0]>.00256:return
        if width<(.004 if name in ('Hair','Nape and loose hair') else .0021):return
        if name.endswith(' sandal') and width<.003:return
        size=14 if name in ('Stepped skirt','Double shoulder mantle') else 6
        if isinstance(r,(tuple,list)):r=sample(r,size)
        return form.tube(sample(list(points),size),r,c,5 if width>.005 else 4,closed,cap,smooth)

    def curve(points,r,c,n=8,steps=4,closed=False):
        return line(points,r,c,n,closed)
    def loft(rows,c,n=32):
        if form._current=='Torso and clavicles':
            # Integrate the separate chest forms and clavicles into the torso rings.
            # The second set of details in the original loop followed the right sandal.
            def torso(u,v):
                z,w,r,x,y=(*rows[round(v*(len(rows)-1))],0,0)[:5]
                a=tau*u
                x+=w*sin(a)
                y-=r*cos(a)
                y-=(.037*exp(-((abs(x)-.073)/.052)**2-((z-1.355)/.065)**2)+
                    .009*exp(-((z-1.492)/.014)**2))*max(0,cos(a))
                return (x,y,z)
            return oldgrid(torso,26,len(rows)-1,c,True)
        return form.loft(rows,c,16 if n>24 else 12)
    def ring(p,rx,ry,r,c,n):
        if p[2]<.14:form.ring(p,rx,ry,r,c,10)
    def mesh(v,f,c,smooth=True):
        if len(v)==15*56:
            vv=[v[i*56+j] for i in range(15) for j in range(0,56,2)]
            ff=[(i*28+j,i*28+(j+1)%28,(i+1)*28+(j+1)%28,(i+1)*28+j)
                for i in range(14) for j in range(28)]
            return form.mesh(vv,ff,c)
        return form.mesh(v,f,c,smooth)
    g.update(grid=grid,ball=ball,tube=line,curve=curve,loft=loft,ring=ring,mesh=mesh,
             ellipse=lambda p,x,y,r,c,n:form.ellipse(p,x,y,r,c,12))
    for name in ('portrait','hand'):
        fn=g[name]
        g[name]=FunctionType(fn.__code__,g,name,fn.__defaults__)


def draft(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    draw=runpy.run_path(str(SRC/('m'+code+'.py')))['build']
    g=draw.__globals__
    unit=g.get('U',.002)
    if code=='541':trim_pilot(g)
    else:trim_pattern(code,g)
    draw()
    if code=='511':
        for s,side in ((1,'Left'),(-1,'Right')):
            form.section(side+' hanger strap')
            for offset in (-4,4):
                path=[V((s*(x+offset),y,z))*unit for x,y,z in [(72,-46,569),(86,-68,542),(98,-72,508)]]
                form.tube(path,4.7*unit,'60402c',4)
    group=bpy.data.collections.new(code+' · '+names[code])
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    root=bpy.data.objects.new(code,None)
    root['plate']=code
    root['title']=names[code]
    group.objects.link(root)
    low=min(p.co.z for obj in parts for p in obj.data.vertices)
    for obj in parts:
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
        flat=[f for f in bm.faces if f.calc_area()<1.e-12]
        if flat:bmesh.ops.delete(bm,geom=flat,context='FACES')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
        obj.parent=root
        for p in obj.data.vertices:p.co.z-=low
    bpy.context.view_layer.update()
    return root,parts,unit


class Forge(Bear):
    """Pattern-specific landmarks and auxiliary chains on the shared adult core."""
    def __init__(self,code):
        self.plate=code
        self.root,self.parts,self.unit=draft(code)
        floor,ankle,knee,hip,waist,chest,shoulder,elbow,wrist,neck,head,self.verb=CUT[code]
        self.g=floor/926
        self.stance=ankle
        self.knee=floor-knee
        self.hip=floor-hip
        self.waist=floor-waist
        self.shoulder,self.elbow,self.wrist=[floor-p[2] for p in (shoulder,elbow,wrist)]
        self.parts.sort(key=lambda obj:obj.name)
        self.fit()
        surface.prepare(self.parts)
        count=sum(len(obj.data.loop_triangles) for obj in self.parts)
        print('FORGE',code,count,flush=True)
        assert count<=18000
        arm=bpy.data.armatures.new('Hornfolk')
        self.rig=bpy.data.objects.new('Hornfolk',arm)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        self.root.users_collection[0].objects.link(self.rig)
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def add(name,parent,a,b):
            item=arm.edit_bones.new(name)
            item.head=V(a)*self.unit
            item.tail=V(b)*self.unit
            if parent:item.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        add('root',None,(0,0,0),(0,0,60))
        hubs=[self.hip,self.waist,floor-chest,floor-neck,floor-head,floor-42]
        for j,name in enumerate(('hips','spine','chest','neck','head')):
            add(name,('root','hips','spine','chest','neck')[j],(0,0,hubs[j]),(0,0,hubs[j+1]))
        add('Seat','hips',(0,35,self.hip-36),(0,35,self.hip))
        g=self.g
        for s,d in SIDES:
            a,b,c=[V((s*x,y,floor-z)) for x,y,z in (shoulder,elbow,wrist)]
            add('shoulder'+d,'chest',(s*35,0,self.shoulder+19),a)
            add('upper_arm'+d,'shoulder'+d,a,b)
            add('forearm'+d,'upper_arm'+d,b,c)
            add('hand'+d,'forearm'+d,c,c+V((0,-7,-72*g)))
            grip=c+V((-s*5,-8,-42*g))
            add('Grip'+d[1:],'hand'+d,grip,grip+V((0,-45*g,-20*g)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    add(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            leg=(s*(ankle-7),-6,self.knee)
            ankle_pos=(s*ankle,0,58*g)
            add('thigh'+d,'hips',(s*ankle*.71,1,self.hip),leg)
            add('shin'+d,'thigh'+d,leg,ankle_pos)
            add('foot'+d,'shin'+d,ankle_pos,(s*ankle,-55*g,15*g))
            add('toe'+d,'foot'+d,(s*ankle,-55*g,15*g),(s*ankle,-118*g,12*g))
            add('Sole'+d,'foot'+d,(s*ankle,-32*g,0),(s*ankle,-54*g,0))
            if code=='511':
                add('keeper'+d,'hips',(s*94,40,567),(s*109,52,482))
                add('hanger'+d,'hips',(s*92,-45,585),(s*101,-38,477))
                add('pocket'+d,'thigh'+d,(s*107,-17,447),(s*119,-24,333))
                add('cap'+d,'shin'+d,(s*69,-58,291),(s*69,-74,237))
            if code=='521':
                add('temple'+d,'head',(s*45,-15,825),(s*66,-80,743))
                add('tip'+d,'temple'+d,(s*66,-80,743),(s*78,-99,620))
                add('lap'+d,'hips',(s*47,-82,580),(s*74,-109,423))
                add('border'+d,'lap'+d,(s*74,-109,423),(s*108,-147,135))
            if code!='511':
                add('skirt'+d,'hips',(s*57,-62,self.hip+34),(s*86,-115,self.knee-64))
                add('back'+d,'hips',(s*61,73,self.hip+34),(s*108,131,self.knee-72))
        if code=='511':
            add('tie','chest',(0,-86,653),(0,-79,615))
            add('curls','head',(0,34,897),(0,56,814))
        elif code=='521':
            add('braid','head',(0,62,847),(0,101,733))
            add('plait','braid',(0,101,733),(0,110,610))
            add('tassel','plait',(0,110,610),(0,108,501))
        elif code=='531':
            add('kerchief','head',(0,67,800),(0,86,715))
            add('fringe','kerchief',(0,86,715),(0,98,590))
            add('bow','hips',(0,93,535),(0,135,295))
        elif code=='541':
            add('clasp','chest',(-56,-63,741),(-56,-63,756))
            add('ends','hips',(54,-85,552),(62,-103,220))
            add('mantle','chest',(-79,-21,750),(-145,35,606))
            add('nape','head',(0,56,901),(0,73,809))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit(self):
        for obj in self.parts:
            name=obj.name
            for v in obj.data.vertices:
                x,y,z=v.co/self.unit
                side=1 if x>0 else -1
                if self.plate=='511':
                    if name=='Broad torso':
                        f=ease((778-z)/55)
                        x*=1-.08*f
                        y*=1-.09*f
                    if name.endswith(' voluminous trouser leg'):
                        x=side*62+(x-side*62)*.81
                        y*=.82
                    if name.endswith(' belt cases') or name=='Pin punch and two driver handles':
                        x+=side*11
                        y-=20
                        z=510+(z-510)*.87
                    if name.endswith(' side kit'):
                        y+=12*ease((558-z)/32)*ease((y+6)/30)
                    if name.endswith(' thigh bellows pocket'):
                        x=side*108+(x-side*113)*.90
                        z=356+(z-390)*.95
                        y=y*.77+9
                    if name.endswith(' knee shell'):y+=5
                    if name=='Coal black curls':z+=4
                elif self.plate=='521':
                    if name=='Centre part and swept hair':
                        z+=8*ease((z-847)/33)
                    if name=='Woven petticoat':
                        x*=.84
                        y*=.84
                    if name.endswith(' riding boot'):y*=.89
                    if name.endswith((' long coat panel',' ochre facing and fleece')) and z<551:
                        f=ease((551-z)/119)
                        y*=1+.17*f*ease(-y/105)
                    if name=='Gold sunset and embroidered peaks':y+=5
                    if name.endswith((' long coat panel',' ochre facing and fleece')) or name=='Gold sunset and embroidered peaks':
                        # Shorten both returns and their trim together. Preserve the cut at the buckle.
                        z+=14*ease((256-z)/158)
                    if name=='Rear plait and silver clasp':
                        y+=13*ease((836-z)/100)
                        z+=12*ease((778-z)/248)
                    if name.endswith(' temple plait'):
                        y-=10*ease((789-z)/91)
                        x*=1+.04*ease((789-z)/91)
                elif self.plate=='531':
                    if name.endswith(' leg'):
                        x=side*51+(x-side*51)*.85
                        y*=.78
                    if name=='Neck and upper torso':
                        f=ease((636-z)/26)
                        y*=1-.07*f
                        x*=1-.07*f
                    if name.endswith(' arm'):
                        f=ease((z-606)/29)
                        x+=(side*103-x)*.19*f
                        y*=1-.22*f
                    if name=='Pinstriped amber apron':y-=6
                    if name in ('Claret bodice','Three laced openings'):
                        y*=1-.045*ease((z-609)/25)
                    if name=='Apron strings and bow' and y>80:y-=8*(1-ease((531-z)/45))
                else:
                    if name.endswith(' leg'):
                        f=ease((z-56)/50)
                        x=side*66+(x-side*66)*(1-.18*f)
                        y*=1-.15*f
                    if name=='Torso and clavicles':
                        f=ease((757-z)/52)
                        x*=1-.09*f
                        y*=1-.10*f
                    if name=='Crossover bodice':
                        y*=1+.061*ease((z-687)/48)
                    if name=='Stepped skirt':
                        f=ease((536-z)/89)
                        x*=1+.17*f
                        y*=1+.18*f
                    if name=='Overlapping hip pleats':
                        y*=1.12
                    if name=='Fringed sash ends':y-=26*ease((539-z)/125)
                    if name=='Double shoulder mantle':x-=14*ease((752-z)/76)
                v.co=V((x,y,z))*self.unit

    def weights(self,name,p):
        x,y,z=p
        d='.R' if name.startswith('Right ') or x<0 and not name.startswith('Left ') else '.L'
        if name in FACES or name.endswith((' horn',' ear',' temple curls')):return {'head':1}
        if name in ('Neck and face','Jaw and neck','Portrait'):
            return chain(['chest','neck','head'],(z-self.shoulder+15)/(self.g*40))
        if name in ('Broad torso','Neck and upper torso','Torso and clavicles') and z>self.shoulder-5:
            return mix('chest','neck',ease((z-self.shoulder+5)/62))
        if name=='Coal black curls':return mix('head','curls',ease((893-z)/75)*ease((y-10)/29))
        if name=='Nape and loose hair':return mix('head','nape',ease((877-z)/60))
        if name in HAIR or name in ('Hair','Silver drop earrings','Scarf crown'):return {'head':1}
        if name=='Rear plait and silver clasp':return chain(['head','braid','plait','tassel'],(862-z)/104)
        if name.endswith(' temple plait'):return chain(['head','temple'+d,'tip'+d],(838-z)/94)
        if name in ('Flowered kerchief','Individual kerchief fringes'):
            return chain(['head','kerchief','fringe'],(795-z)/94)
        if name=='Tied blouse ends':return mix('chest','tie',ease((663-z)/29))
        if name=='Pin punch and two driver handles':return {'hanger.L':1}
        if name.endswith(' hanger strap'):return mix('hips','hanger'+d,ease((568-z)/44))
        if name.endswith(' belt cases'):return {'hanger'+d:1}
        if name.endswith(' rear kit'):return {'hips':1}
        if name.endswith(' side kit'):return mix('hips','keeper'+d,ease((558-z)/28))
        if name.endswith(' thigh bellows pocket'):return {'pocket'+d:1}
        if name.endswith(' knee shell'):return {'cap'+d:1}
        if name.endswith((' puttees',' riding boot',' laced boot',' leather clog',' sandal')):
            if name.endswith(' riding boot') and z>self.knee-60:
                return mix('shin'+d,'thigh'+d,ease((z-self.knee+50)/95))
            return mix('foot'+d,'shin'+d,ease((z-47*self.g)/(42*self.g)))
        if name.endswith(' leg'):
            if z>=self.hip-97*self.g:return mix('thigh'+d,'hips',ease((z-self.hip+97*self.g)/(86*self.g)))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+47*self.g)/(94*self.g)))
        if name.endswith(' hand'):return {'hand'+d:1}
        if name.endswith((' arm',' sleeve')):
            return super().weights(name+' sleeve',p)
        if name in ('Work trousers and fly','Broad utility belt','Brown belt and mountain buckle','Ivory sash'):
            return {'hips':1}
        if name=='Pilot clasp':return {'clasp':1}
        if name=='Fringed sash ends':return mix('hips','ends',ease((518-z)/93))
        if name=='Double shoulder mantle':return mix('chest','mantle',ease((756-z)/103))
        if name=='Apron strings and bow' and y>73:
            return mix('hips','bow',ease((527-z)/68))
        if name in ('Woven petticoat','Gold sunset and embroidered peaks','Gathered charcoal skirt',
                    'Pinstriped amber apron','Apron strings and bow','Stepped skirt','Overlapping hip pleats') or (
                    name.endswith((' long coat panel',' ochre facing and fleece')) and z<557):
            f=ease((self.waist-z)/123)
            front=ease((57-y)/105)
            if name=='Stepped skirt':
                # Separate the forward lip from the outside of the thigh opening.
                d='.L' if x>-76 else '.R'
                front=ease((57-y)/74)
            if name.endswith((' long coat panel',' ochre facing and fleece')):
                edge=ease((-y-8)/44)*ease((555-z)/59)*ease((2.29-abs(x)/max(1,-y))/1.40)
                low=ease((487-z)/157)
                return {k:v for k,v in [('hips',(1-f)*(1-edge)),('back'+d,f*(1-edge)),
                           ('lap'+d,edge*(1-low)),('border'+d,edge*low)] if v>0}
            return {k:v for k,v in [('hips',1-f),('skirt'+d,f*front),('back'+d,f*(1-front))] if v>0}
        return chain(['hips','spine','chest'],(z-self.waist+6)/(65*self.g))


    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        wave=sin(p)
        w=sin(pi*t)**2
        run=clip=='run-loop'
        walk=clip=='walk-loop'
        gait=run or walk
        turn=clip=='turn'
        squat=phase(t,.08,.42)-phase(t,.63,.94) if work and self.plate=='511' else 0
        fold=phase(t,.07,.45)-phase(t,.76,.98) if work and self.plate=='521' else 0
        dance=work and self.plate=='531'
        lift=phase(t,0,.26)-phase(t,.75,1) if dance else 0
        step=phase(t,.06,.42)-phase(t,.64,.97) if work and self.plate=='541' else 0
        yaw=90*ease(t) if turn else 176*phase(t,.17,.84) if dance else 0
        lean=(8 if run else 3.5 if walk else 1.6)+22*squat+3*fold-3*lift+2*step
        g=self.g
        delta=V((0,0,-6+1.4*wave))*g
        if gait:
            delta.x=8*g*cos(p)
            delta.z=g*((-23 if run else -13)-(8 if run else 4)*cos(2*p))
        if turn:delta+=V((12*wave,0,-19*w))*g
        if work:delta+=V((42*step,109*squat,-209*squat-8*fold-7*step+3*lift*cos(2*p)))*g
        twist=1.6*wave+5*lift*wave-3*squat
        look=-36*step
        m={'hips':rot(z=yaw),'spine':rot(.54*lean+.8*wave,0,twist),
           'chest':rot(.46*lean+.8*sin(p-.32),0,twist),
           'neck':rot(-.26*lean+cos(p)+8*step+2*fold,0,1.3*wave+.42*look),
           'head':rot(-.26*lean+sin(p-.5)+9*step+5*squat+3*fold,0,(10 if turn else 1.3)*wave+.58*look)}
        angles={}
        for s,d in SIDES:
            progress=(t+(.5 if s<0 else 0))%1
            q=tau*progress
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                span=(108 if run else 74)*g*{'511':1,'521':.77,'531':.76,'541':.74}[self.plate]
                contact=.42 if run else .59
                if progress<contact:
                    end.y+=span*(2*progress/contact-1)
                else:
                    flight=(progress-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(59 if run else 40)*g*sin(pi*flight)**2
            if turn:
                beat=max(0,min(1,2*t-(0 if s==1 else 1)))
                sole=rot(z=90*ease(beat)-yaw)
                end=sole@end
                end.z+=36*g*sin(pi*beat)**2
            if dance:
                # The feet take alternating quarter turns while the scarf lags behind.
                local=4*phase(t,.17,.84)-(0 if s==1 else 1)
                beat=max(0,min(1,local))+max(0,min(1,local-2))
                angle=(ease(min(1,beat))+ease(max(0,beat-1)))*88
                sole=rot(z=angle-yaw)
                end=sole@end
                end.z+=25*g*sin(pi*beat)**2
            if s<0 and step:
                end+=V((-5,-164,171))*step
                sole=rot(13*step)
            pole=V((s*(.19+.28*squat),-1,0))
            a,b,c=self.leg(d,delta,end,pole)
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angle=degrees(a.to_euler().x)
            angles[d]=angle
            swing=(24 if run else 13)*cos(q) if gait else 2*sin(q)
            elbow=(25 if run else 10)+(5 if gait else 1)*sin(q)
            spread=6
            if self.plate=='511':
                spread=9+5*squat
                swing-=59*squat
                elbow+=24*squat
                m['keeper'+d]=rot(3+33*squat,-s*5*squat)
                m['hanger'+d]=rot(-3+angle*.28-42*squat,-s*(4+min(17,max(0,-angle)*.52)+16*squat))
                m['pocket'+d]=rot(1.7*sin(q-.4),s*2*squat)
                m['cap'+d]=rot(2*sin(q))
            elif self.plate=='521':
                spread=8
                swing-=35*fold
                elbow+=27*fold
                m['temple'+d]=rot(-2+1.1*sin(q-.53),s*1.6*cos(q))
                m['tip'+d]=rot(-3+2*sin(q-.83),2*cos(q-.74))
                # One overlapping front edge travels forward of the opposite return.
                m['lap'+d]=rot(min(0,angle+8)*.55-1+.5*sin(q-.6)-(19.5 if s<0 else 1)*fold,
                                s*(31*fold-2),-s*1.5*fold)
                m['border'+d]=rot((8 if s<0 else 0)*fold+.77*sin(q-.87),-s*21*fold)
            elif self.plate=='531':
                spread=6+103*lift
                swing-=20*lift
                elbow+=12*lift
            else:
                spread=12+4*step
                swing*=.55
                swing+=(-13 if s>0 else 7)*step
            if self.plate!='511':
                m['skirt'+d]=rot(min(0,angle)*.82-3+1.25*sin(q-.66),-s*(2+3.5*lift))
                m['back'+d]=rot(max(0,angle)*.65+3+sin(q-.83),-s*(2+3.5*lift))
            if self.plate=='521':
                m['back'+d]=rot(3+2*run+1.2*sin(p-.8),cos(p-.7))
                m['skirt'+d]=rot(min(0,angle+9)*.26-1,.55*wave)
            if self.plate=='541':
                if s<0:
                    m['skirt'+d]=rot(min(0,angle)*.18-2,2+11*step)
                else:
                    m['skirt'+d]=rot(min(0,angle)*.82-3,-3-7*step)
            m['upper_arm'+d]=rot(swing,-s*spread)
            m['forearm'+d]=rot(-elbow,-s*22*lift,-s*34*fold)
            m['hand'+d]=rot(4*sin(q),-s*3*sin(q-.31),8*lift*wave)
            for i,f in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.75*sin(q-.4)*f)
                m['forearm_twist'+str(i)+d]=rot(z=-s*1.8*sin(q-.2)*f)
        if self.plate=='511':
            m['tie']=rot(-3+2*sin(p-.2),2*sin(p-.4))
            m['curls']=rot(2*sin(p-.51),1.7*cos(p-.24))
        elif self.plate=='521':
            m['braid']=rot(2+1.2*sin(p-.45)-2*fold,2*cos(p))
            m['plait']=rot(1.2+1.8*sin(p-.81),1.5*cos(p-.49))
            m['tassel']=rot(2+2*sin(p-1.11),2*cos(p-.74))
        elif self.plate=='531':
            m['kerchief']=rot(3+1.6*sin(p-.3)+3*lift,1.5*cos(p)-6*lift)
            m['fringe']=rot(3+2*sin(p-.71)+6*lift,3*cos(p-.5)-10*lift+11*wave*lift)
            m['bow']=rot(max(0,max(angles.values()))*.51+3+sin(p-.65),4*wave-5*lift)
        else:
            m['mantle']=rot(-.47*lean+2*sin(p-.61),3+cos(p-.4))
            m['ends']=rot(min(0,angles['.L'])*.92-4+sin(p-.7),-3+cos(p-.6))
            m['nape']=rot(1.5*sin(p-.61),2*cos(p-.53))
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Forge(plate)
        rig.animate()
        rig.save()
