"""Resample four adult Hornfolk studies for animation. Static study files stay intact."""
from math import sin,cos,tau,pi,degrees
from pathlib import Path
import runpy
import sys
import bpy
import bmesh
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import form
import surface
from build import names
from finish_fox import SIDES,rot,ease,mix,chain
from finish_bear import Bear
from finish_horn_men import reach,phase

# Floor mark, ankle, knee, hip, waist, chest, shoulder, elbow, wrist, neck and head.
# The historical patterns use downward distances from the top of each sheet.
CUT={
    '512':(694,59,483,337,282,212,(80,0,168),(107,-3,239),(131,-51,335),121,86,'collar'),
    '522':(926,71,614,445,386,286,(101,0,208),(131,1,329),(156,-31,463),162,120,'reins'),
    '532':(927,84,658,462,381,280,(128,0,221),(173,1,333),(193,-23,474),161,124,'strike'),
    '542':(926,76,635,449,384,294,(109,2,207),(132,6,323),(154,-48,470),155,114,'sign')
}
HAIR=('Rough swept hair','Close ivory curls','Nape curls','Brushed waves and nape curls')
BEARD=('Forks of grey beard','Split whiskers','Swept moustache and silver beard')
FACE=('Crow lines and walnut eyes','Set mouth','Crooked smile','Quiet smile')


def draft(code):
    """Reuse the actual drawings' cut functions, rebuilding rings at a lower density."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    draw=runpy.run_path(str(SRC/('m'+code+'.py')))['build']
    scope=draw.__globals__
    unit=scope['U']
    floor=CUT[code][0]
    ratio=floor/926
    oldmesh,oldline,oldgrid,oldball,oldshape=[scope[n] for n in ('skinmesh','l','grid','b','shape')]
    tally={}

    def grid(f,N,M,c,loop=False,seal=False):
        name=form._current
        if name.endswith(' horn'):
            # Pigmented growth bands replace the separate annual ring tubes.
            return oldgrid(f,10,35,lambda a,v:c if int(v*35)%3 else '976747',True,True)
        if name in FACE:
            return oldgrid(f,8,2,c,loop,seal)
        if name=='Right half mantle':
            if M==1:return
            if name in form._parts:return
            return oldgrid(f,16,19,c,loop,seal)
        if name=='Split violet court coat' and (N,M) in ((56,6),(63,1)):return
        if name=='Checked sash' and N==102:return oldgrid(f,34,2,c,loop,seal)
        if (N,M)==(3,5):
            return oldmesh([f(u,v) for u,v in ((.5,0),(.05,.46),(.5,1),(.95,.46),(.5,.46))],
                           [(j,(j+1)%4,4) for j in range(4)],c)
        if seal:
            n,m=(16,14) if 'sleeve' in name else (12,min(M,10))
        else:
            n=max(3,round(N*.43))
            m=max(1,round(M*.36))
        return oldgrid(f,n,m,c,loop,seal)

    def shape(rows,col,n=32,sub=2,folds=0,mod=None):
        name=form._current
        if name=='Neck and face':n=32 if len(rows)>9 else 14
        elif name=='Breastbone and abdomen':n=26
        elif name in ('Rust jacket','Broad chest'):n=22
        else:n=16 if n>=28 else 12
        if name=='Right hammer glove':
            # Move the palm to the outside of the haft, leaving space for the curled grip.
            rows=[(t,w,h,x-19*ease((t-465)/34),y) for t,w,h,x,y in rows]
        if name.endswith((' breeches',' trousers')):
            # Add support beside the nearest three knee rings.
            knee=CUT[code][2]
            rows=sorted(rows,key=lambda a:a[0])
            sample=scope['profile'](rows)
            for t in (knee-21*ratio,knee,knee+21*ratio):
                if min(abs(a[0]-t) for a in rows)>8*ratio:
                    rows=sorted([*rows,(t,*sample(t))],key=lambda a:a[0])
        # shape() itself uses grid(). The count now refers to actual seams.
        scope['grid']=oldgrid
        try:return oldshape(rows,col,n,1,folds,mod)
        finally:scope['grid']=grid

    def ball(p,r,c,n=12,m=7,rot=None):
        w=max(r) if isinstance(r,(list,tuple,V)) else r
        name=form._current
        if name in FACE:
            if w<2:return
            return oldball(p,r,c,5,3,rot)
        if w<4.1*ratio:return
        if name.endswith((' hand',' glove')) and w<8*ratio:return
        if name.endswith(' vambrace') and w>5.5:return
        n,m=(12,7) if w>15*ratio else (7,4) if w>6.7*ratio else (5,3)
        return oldball(p,r,c,n,m,rot)

    def line(pts,r,c,n=6,cl=False,k=1):
        p=list(pts)
        width=max(r) if isinstance(r,(tuple,list)) else r
        name=form._current
        if name.endswith(' horn'):return
        if name=='Right hammer glove' and width>6:
            # Curl four fingers in planes normal to the haft. The thumb opposes them.
            j=tally.get(name,0)
            tally[name]=j+1
            def grasp(x,y,t):
                return (-188+x,-31-.718*y-.696*t,514-.696*y+.718*t)
            if j<4:
                p=[grasp(x,y,j*11-16.5) for x,y in
                   [(-22,-7),(-10,-13),(4,-14),(13,-7),(14,6),(5,13)]]
                return oldline(p,[7,6,6,5.8,5.4,4.7],c,6)
            p=[grasp(-18,10,8),grasp(-9,18,14),grasp(3,19,10),grasp(11,14,2)]
            return oldline(p,[11,9,7,5],c,6)
        if name=='Mantle gold laurel' and width<1.6:return
        if name.endswith(' russet boot') and width<2.2:return
        if name.endswith(' boot ties') and width<2:return
        if name.endswith(' rolled linen cuff') and width<3:return
        if name.endswith(' rolled sleeve') and width<6:return
        if name=='Upturned collar' and width<2.1:return
        if name=='Belt and square brass buckle' and cl and len(p)>12:return
        if name=='Four openwork clasps' and width<1.45:return
        if name=='Left hip knot and woven ends' and width<2.1:return
        if name=='Right half mantle' and width<2.36:return
        if name in FACE:
            if width<1.02*ratio:return
            size=6
        elif name in HAIR+BEARD or 'fleece' in name:
            if width<2.6*ratio:return
            tally[name]=tally.get(name,0)+1
            keep=15 if 'fleece' in name else 2
            if tally[name]%keep:return
            size=4
        elif name=='Bound plait':
            if width<2.5:return
            size=9
        elif name.endswith((' hand',' glove')):
            if width<3*ratio:return
            size=6
        else:
            if width<1.91*ratio and not (name in ('Four openwork clasps','Mantle gold laurel') or
                     name.endswith((' sleeve vine',' saddle flower',' front sprig')) and width>1.8):
                return
            size=(10 if cl else 7) if code in ('512','542') else (14 if cl else 10)
        idx=[round((len(p)-1)*j/(size-1)) for j in range(size)] if size<len(p) else list(range(len(p)))
        if isinstance(r,(tuple,list)):r=[r[j] for j in idx]
        return oldline([p[j] for j in idx],r,c,6 if width>5*ratio else 4,cl,1)

    def skinmesh(pts,faces,c):
        if form._current=='Cropped jacket' and len(pts)==98*39:
            # Keep the continuous outer panel. The gold return traces its hem.
            def point(u,v):return pts[round(v*38)*98+round(u*48)]
            return oldgrid(point,24,13,lambda u,v:c[round(v*37)*98],False,False)
        if len(pts)==18 and len(faces)==20:
            return oldmesh([pts[i] for i in (0,6,1,8,7)],[(j,(j+1)%4,4) for j in range(4)],c)
        return oldmesh(pts,faces,c)

    scope.update(grid=grid,b=ball,l=line,shape=shape,link=lambda *a,**kw:None,skinmesh=skinmesh)
    draw()
    if code=='512':
        form.section('Rough swept hair')
        # A continuous underlayer joins the swept locks to the nape at the crown.
        form.ball(V((0,0,653))*unit,tuple(V((33.5,35,27))*unit),'443838',14,8)
    if code=='532':
        form.section('Forged hammer')
        iron=form.mat('Forged steel','716861',.62,.36)
        def p(x,y,z):return V((x,y,z))*unit
        form.tube([p(-188,-6,439),p(-188,-31,413),p(-188,-163,276)],
                  [10*unit,9*unit,8*unit],'53372b',9)
        form.box(p(-188,-155,285),p(118,49,49),iron,5*unit,(.8,0,0))
        form.box(p(-242,-155,285),p(15,57,54),iron,3*unit,(.8,0,0))
        form.box(p(-134,-155,285),p(15,57,54),iron,3*unit,(.8,0,0))
    group=bpy.data.collections.new(code+' · '+names[code])
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    for obj in parts:
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
        flat=[f for f in bm.faces if f.calc_area()<1e-12]
        if flat:bmesh.ops.delete(bm,geom=flat,context='FACES')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
    root=bpy.data.objects.new(code,None)
    root['plate']=code
    root['title']=names[code]
    group.objects.link(root)
    low=min(p.co.z for obj in parts for p in obj.data.vertices)
    for obj in parts:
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
        if code=='532':self.rig['tool_slot']='GripR'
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
            if code in ('512','542'):
                add('flap'+d,'hips',(s*67,-58,self.waist),(s*85,-86,self.knee))
                add('rear'+d,'hips',(s*62,60,self.waist),(s*108,84,self.knee))
            if code=='522':
                add('edge'+d,'chest',(s*51,-57,686),(s*58,-64,572))
        if code=='512':
            add('collar','chest',(0,52,566),(0,79,621))
            add('storm','chest',(0,58,576),(0,96,431))
            add('point','storm',(0,96,431),(0,123,142))
            add('beard','head',(0,-42,624),(0,-58,586))
        elif code=='522':
            add('curls','head',(0,22,883),(0,38,807))
        elif code=='532':
            add('beard','head',(0,-54,810),(0,-83,756))
            add('plait','beard',(0,-83,756),(5,-112,725))
            add('tip','plait',(5,-112,725),(4,-131,681))
            add('hide','hips',(0,-126,536),(0,-143,342))
            add('border','hide',(0,-143,342),(0,-149,173))
            add('tailcloth','hips',(-56,-128,545),(-101,-145,287))
            add('hammer','hand.R',(-188,-31,413),(-188,-155,285))
        else:
            add('beard','head',(0,-47,804),(0,-58,773))
            add('knot','hips',(71,-80,558),(84,-103,328))
            add('mantle','chest',(-58,-75,746),(-165,76,530))
            add('train','mantle',(-165,76,530),(-186,114,148))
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
                if self.plate=='512':
                    if name=='Rough swept hair':
                        # Keep the nape at the back when lowering the front hairline.
                        nape=ease((y+6)/28)
                        y+=15*nape-11
                        z+=8-9*nape
                    if name.endswith(' rolled sleeve'):
                        # The linen sat proud of the reduced cape in profile.
                        side=1 if x>0 else -1
                        axis=side*(78+(.342*(530-z)))
                        x=axis+(x-axis)*.84-side*5
                    if name.endswith(' knee patch'):y-=4.2
                    if 'pointed rain cape' in name or name=='Yoke and back ring':
                        y+=31*ease((514-z)/193)*ease((y-1)/54)
                        y-=21*ease((535-z)/84)*ease((abs(x)-57)/37)*ease((-y+9)/53)
                        x*=1+.09*ease((abs(x)-95)/45)
                    if name=='Upturned collar':
                        # Keep the trailing rim out of the horn sweep.
                        x*=1+.17*ease((z-568)/33)
                        y*=1+.17*ease((z-568)/33)
                        z-=19*ease((z-568)/33)
                    if name.endswith((' red breeches',' knee patch')):
                        x*=.94
                        y*=.82
                    if 'long storm flap' in name:
                        x*=1+.06*ease((448-z)/124)
                        y*=1+.13*ease((448-z)/124)
                    if name.endswith((' forearm',' weathered hand')):
                        y-=16*ease((428-z)/64)
                elif self.plate=='522':
                    if name=='Close ivory curls':
                        f=ease((z-860)/32)
                        z+=8*f
                        x*=1+.07*f
                        y*=1+.12*f
                    if name in ('Cropped jacket','Jacket hem and collar') or name.endswith((' saddle flower',' front sprig')):
                        z+=17*ease((652-z)/76)
                        x*=1.025
                        y*=1.06
                    if name=='Breastbone and abdomen':
                        x*=.95
                        y*=.96
                elif self.plate=='532':
                    if name=='Nape curls':
                        f=ease((z-837)/41)
                        nape=ease((y+5)/37)
                        y+=(-18+21*nape)*f
                        z+=(12-13*nape)*f
                        x*=1+.09*f
                    if name.endswith(' gathered breeches'):
                        f=ease((z-137)/50)
                        x*=1-.14*f
                        y*=1-.18*f
                    if name in ('Soot apron','Tucked knot and fringe'):
                        x*=1+.07*ease((541-z)/188)
                        y-=19*ease((541-z)/188)
                else:
                    if name.endswith(' forearm'):
                        # Taper the covered end inside the rolled linen.
                        f=ease((z-510)/25)
                        center=145 if x>0 else -145
                        x+=(center-x)*.24*f
                        y+=(-16-y)*.23*f
                    if name=='Cross wound mist sash':
                        x*=1.045
                        y*=1.046
                    if name.endswith(' gathered cream trousers'):
                        f=ease((z-172)/85)
                        x*=1-.17*f
                        y*=1-.25*f
                    if name in ('Right half mantle','Mantle gold laurel'):
                        y+=65*ease((744-z)/160)
                        x-=18*ease((744-z)/150)
                    if name=='Broad chest':
                        x*=.86
                        y*=.80
                    if name in ('Split violet court coat','Cream inset and throat','Violet leaf facings','Left hip knot and woven ends'):
                        x*=1+.035*ease((545-z)/120)
                        y*=1+.12*ease((545-z)/135)
                v.co=V((x,y,z))*self.unit

    def weights(self,name,p):
        x,y,z=p
        d='.R' if name.startswith('Right ') or x<0 and not name.startswith('Left ') else '.L'
        if name=='Neck and face':
            return chain(['chest','neck','head'],(z-self.shoulder+7)/(self.g*48))
        if name in FACE or name.endswith(' horn'):return {'head':1}
        if name in HAIR:
            return mix('head','curls',ease((879-z)/67)*ease((y+20)/59)) if self.plate=='522' else {'head':1}
        if name in BEARD:
            return mix('head','beard',ease((self.points['beard'].z-z+5)/(37*self.g)))
        if name=='Bound plait':return chain(['beard','plait','tip'],(771-z)/34)
        if name.endswith((' boot',' welt and heel',' shag fleece',' boot ties')):
            return mix('foot'+d,'shin'+d,ease((z-47*self.g)/(42*self.g)))
        if name.endswith((' breeches',' knee patch',' trousers')):
            if z>=self.hip-97*self.g:return mix('thigh'+d,'hips',ease((z-self.hip+97*self.g)/(86*self.g)))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+44*self.g)/(89*self.g)))
        if name.endswith((' hand',' glove')):return {'hand'+d:1}
        if name=='Forged hammer':return {'hammer':1}
        if name.endswith((' vambrace',' wrist',' vine cuff',' linen cuff')):return {'forearm'+d:1}
        if name.endswith((' sleeve',' forearm',' freckled elbow',' sleeve vine')):
            return super().weights(name+' sleeve',p)
        if name=='Upturned collar':return mix('chest','collar',ease((z-544)/39)*ease((y+47)/68))
        if name in ('Leather belt','Palmette buckle','Checked sash','Cross wound mist sash','Belt and square brass buckle',
                    'Red gathered seat','Seat','Riding breeches seat','Pleated trouser seat'):
            return {'hips':1}
        if name.endswith(' pointed rain cape') or name=='Yoke and back ring':
            if y>36 or name=='Yoke and back ring':
                return chain(['chest','storm','point'],(574-z)/176)
            return mix('chest','upper_arm'+d,.78*ease((abs(x)-67)/57))
        if name in ('Cropped jacket','Jacket hem and collar') or name.endswith((' saddle flower',' front sprig')):
            return mix('chest','edge'+d,ease((636-z)/47)*ease((-y-12)/32)*ease(abs(x)/39))
        if name=='Soot apron':return chain(['hips','hide','border'],(545-z)/152)
        if name=='Tucked knot and fringe':return mix('hips','tailcloth',ease((542-z)/105))
        if name in ('Right half mantle','Mantle gold laurel'):
            return chain(['chest','mantle','train'],(748-z)/204)
        if name=='Left hip knot and woven ends':return mix('hips','knot',ease((548-z)/122))
        if name.endswith(' storm flap') or name in ('Split violet court coat','Cream inset and throat','Violet leaf facings'):
            if z<self.waist:
                f=ease((self.waist-z)/(132*self.g))
                front=ease((53-y)/107)
                return {k:v for k,v in [('hips',1-f),('flap'+d,f*front),('rear'+d,f*(1-front))] if v>0}
        return chain(['hips','spine','chest'],(z-self.waist+6)/(65*self.g))

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        swerve=sin(p)
        w=sin(pi*t)**2
        run=clip=='run-loop'
        walk=clip=='walk-loop'
        gait=run or walk
        turn=clip=='turn'
        snow=work and self.plate=='512'
        reins=work and self.plate=='522'
        forge=work and self.plate=='532'
        sign=work and self.plate=='542'
        collar=phase(t,.01,.15)-phase(t,.88,1) if snow else 0
        scan=72*(phase(t,.17,.34)-2*phase(t,.39,.66)+phase(t,.74,.87)) if snow else 0
        grip=phase(t,0,.4)-phase(t,.67,1) if reins else 0
        rise=phase(t,0,.40)-phase(t,.44,.72) if forge else 0
        hit=phase(t,.44,.72)-phase(t,.74,1) if forge else 0
        talk=phase(t,0,.28)-phase(t,.8,1) if sign else 0
        cross=phase(t,.24,.46)-phase(t,.59,.79) if sign else 0
        yaw=90*ease(t) if turn else 0
        lean=(9 if run else 4 if walk else 1.4)+7*grip+15*hit-4*rise
        g=self.g
        delta=V((0,0,-5+1.6*swerve))*g
        if gait:
            delta.x=g*10*cos(p)
            delta.z=g*((-23 if run else -14)-(8 if run else 4)*cos(2*p))
        if turn:delta+=V((14*swerve,0,-20*w))*g
        if work:delta+=V((-7*rise,4*hit,-26*hit-11*grip))*g
        m={'hips':rot(z=yaw),'spine':rot(.56*lean+.8*swerve,0,1.8*swerve+5*hit),
           'chest':rot(.44*lean+.8*sin(p-.32),0,1.8*swerve+5*hit),
           'neck':rot(-.35*lean+cos(p),0,1.6*swerve+.42*scan),
           'head':rot(-.35*lean+sin(p-.5)+6*hit-8*rise,0,(10 if turn else 1.6)*swerve+.58*scan)}
        angles={}
        for s,d in SIDES:
            progress=(t+(.5 if s<0 else 0))%1
            q=tau*progress
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                span=(110 if run else 77)*g*{'512':.81,'522':1,'532':.84,'542':.81}[self.plate]
                contact=.42 if run else .59
                if progress<contact:
                    end.y+=span*(2*progress/contact-1)
                else:
                    flight=(progress-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(59 if run else 40)*g*sin(pi*flight)**2
            if turn:
                step=max(0,min(1,2*t-(0 if s==1 else 1)))
                sole=rot(z=90*ease(step)-yaw)
                end=sole@end
                end.z+=36*g*sin(pi*step)**2
            a,b,c=self.leg(d,delta,end,V((s*.19,-1,0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angles[d]=degrees(a.to_euler().x)
            swing=(24 if run else 14)*cos(q) if gait else 2*sin(q)
            elbow=(25 if run else 9)+(5 if gait else 1)*sin(q)
            spread=8
            if self.plate=='512':
                swing=.44*swing-3
                spread=11
            if self.plate=='532':
                if s<0:
                    swing=.44*swing-3-137*rise-20*hit
                    spread=12+4*rise
                    elbow=9+17*rise+21*hit
                else:
                    swing-=27*rise+6*hit
                    elbow+=18*rise
            if self.plate=='542' and s<0:
                swing=.48*swing-6
                spread=8
            upper,lower,palm=rot(swing,-s*spread),rot(-elbow),rot(x=3*sin(q),z=-s*4*sin(q-.3))
            if reins or sign:
                start,mid,tip=[self.points[n+d] for n in ('upper_arm','forearm','hand')]
                if reins:
                    target=V((s*(79+12*swerve),-208-17*w,654+17*cos(p)))
                    aim=rot(-57+5*swerve,-s*13,0)
                else:
                    target=V((s*(127-145*cross),-168-(66 if s>0 else -35)*cross,
                              638+s*(12-54*cross)+16*sin(2*p)))
                    aim=rot(-155+19*cos(2*p)-36*cross*(s<0),-s*(37+14*cross),s*17*swerve)
                    if s>0:
                        pivot=self.points['shoulder'+d]
                        shift=rot(z=-24*cross)
                        m['shoulder'+d]=shift
                        target=pivot+shift.inverted()@(target-pivot)
                        aim=shift.inverted()@aim
                high,low=reach(start,mid,tip,target,V((s*1.35,.04,-1.7)))
                upper=upper.slerp(high,grip+talk)
                lower=lower.slerp(low,grip+talk)
                palm=palm.slerp((high@low).inverted()@aim,grip+talk)
            m['upper_arm'+d]=upper
            m['forearm'+d]=lower
            m['hand'+d]=palm
            roll=3.2*sin(q-.2)
            for i,f in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                m['forearm_twist'+str(i)+d]=rot(z=-s*.56*roll*f)
            if self.plate=='522':
                m['edge'+d]=rot(-2+1.7*sin(q-.42)-3*grip,-s*(2+3*grip))
            if self.plate in ('512','542'):
                m['flap'+d]=rot(min(0,angles[d])*.68-3+1.6*sin(q-.66),-s*4)
                m['rear'+d]=rot(max(0,angles[d])*.56+3+sin(q-.73),-s*4)
        if self.plate=='512':
            m['collar']=rot(27*collar)
            m['storm']=rot(-.54*lean+2+sin(p-.5))
            m['point']=rot((12 if run else 6 if walk else 2)+2*sin(p-.91),2*cos(p-.63))
            m['beard']=rot(1.7*sin(p-.22),2*cos(p-.4))
        elif self.plate=='522':
            m['curls']=rot(2.4*sin(p-.53),3*cos(p-.71))
        elif self.plate=='532':
            front=min(0,min(angles.values()))
            m['beard']=rot(-3+2*sin(p-.56),1.2*cos(p-.6))
            m['plait']=rot(-2+2.7*sin(p-.8),2*cos(p-.9))
            m['tip']=rot(-3+3*sin(p-1.11),3*cos(p-.94))
            m['hide']=rot(front*.85-2+sin(p-.4))
            m['border']=rot(-2+1.5*sin(p-.69))
            m['tailcloth']=rot(front*.84-4+sin(p-.52),1.7*cos(p-.6))
        else:
            m['beard']=rot(1.7*sin(p-.44),1.5*cos(p-.55))
            m['knot']=rot(min(0,angles['.L'])*.8-4+sin(p-.51),-2+cos(p-.4))
            m['mantle']=rot(-.63*lean+4+1.7*sin(p-.38),3+.7*cos(p))
            m['train']=rot((10 if run else 5 if walk else 2)+1.8*sin(p-.8),1.8*cos(p-.7))
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Forge(plate)
        rig.animate()
        rig.save()
