"""Motion copies of four Dry Nave patterns. Pass the original plate codes after --."""
from math import sin,cos,tau,pi,sqrt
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

# Downward distances in pattern units. Floor, ankle x, knee, hip, waist,
# chest, shoulder, elbow, wrist, neck, mask pivot and plate-specific action.
CUT={
    '411':(926,64,641,451,337,259,(79,0,208),(113,0,309),(154,-24,467),178,138,'bench'),
    '421':(916,52,615,396,324,235,(78,0,177),(90,4,302),(129,-19,443),145,106,'mount'),
    '431':(866,34,582,391,315,228,(83,0,183),(109,0,301),(140,-6,415),152,106,'lunge'),
    '441':(923,37,621,398,313,232,(78,0,178),(92,3,300),(121,-20,452),145,106,'listen'),
}
MASKS=('Ivory mask and carved ridges','Inlaid lenses','Violet mask seat','Ivory mask with open eye slits',
       'Pearl mask with raised brow','Mask gasket','Pierced porcelain mask','Inset eyes')
SKIRTS=('Quilted guard coat','Front opening and lower lining','Long striped underskirt',
        'Crossed and lifted overskirt','Column skirt','Sweeping robe overlap','Six horn toggles')
PACK=('Short canvas pack','Side lacing and brass hooks','Twin pack straps','Sprig on canvas flap')


def sample(a,m):
    if len(a)<=m:return a
    return [a[round((len(a)-1)*i/(m-1))] for i in range(m)]


def trim(code,g):
    """Sample each original panel again. Keep the pattern landmarks, reduce stitches."""
    oldmesh,oldline,oldgrid,oldball,oldshape=[g[k] for k in ('skinmesh','l','grid','b','shape')]
    tally={}
    def keep(step):
        key=form._current
        tally[key]=tally.get(key,0)+1
        return tally[key]%step==0

    def shape(rows,col,n=32,sub=2,folds=0,mod=None):
        name=form._current
        if name in MASKS or 'crown' in name.lower() or 'head' in name.lower():n=18
        elif name in ('Riding coat','Shoulders and chest','Laced bodice','Fitted robe'):n=18
        elif name.endswith(('leg','sleeve','breeches')):n=12
        else:n=10
        g['grid']=oldgrid
        try:return oldshape(rows,col,n,1,folds,mod)
        finally:g['grid']=grid

    def grid(f,n,m,c,loop=False,seal=False):
        name=form._current
        nn=max(1 if not loop else 6,round(n*.37))
        mm=max(1,round(m*.38))
        if name in MASKS:
            nn,mm=(13,9) if m>9 else (10,3) if m>3 else (10,1)
            if name=='Pearl mask with raised brow' and loop:nn,mm=20,13
        elif name.startswith('Quilted guard'):
            nn,mm=40,23
            seal=False
            def quilt(u,v):
                a=u*10
                b=v*385/68
                k=min(abs(a+b-round(a+b)),abs(a-b-round(a-b)))
                return '78281f' if k<.105 else 'b54230' if k>.31 else c
            return oldgrid(f,nn,mm,quilt,True,False)
        elif name.endswith('quilted sleeve'):
            def quilt(u,v):
                a=u*5
                b=v*238/68
                return '792820' if abs(a+b-round(a+b))<.087 or abs(a-b-round(a-b))<.087 else c
            return oldgrid(f,20,14,quilt,True,True)
        elif name in ('Long striped underskirt','Crossed and lifted overskirt'):
            return oldgrid(f,44,12,lambda u,v:c(u*.5,v))
        elif name=='Column skirt':
            if n==96:return
            nn,mm=44,14
        elif name=='Sweeping robe overlap':nn,mm=24,14
        elif name.endswith('split coat skirt'):
            if n!=38:return
            nn,mm=18,17
        elif name.endswith(('boot','shoe','slipper')):nn,mm=10,max(1,round(m*.47))
        elif name.endswith('bindings'):nn,mm=10,1
        elif name in ('Leaf edged shoulder panel','Raised hood'):nn,mm=29,10
        return oldgrid(f,nn,mm,c,loop,seal)

    def skinmesh(pts,faces,c):
        if len(pts)==18 and len(faces)==20:
            return oldmesh([pts[i] for i in (0,6,1,8,7)],[(j,(j+1)%4,4) for j in range(4)],c)
        if form._current=='Pierced porcelain mask' and len(pts)==69*59:
            # Preserve the cut-outs for the glass lenses at the original scale.
            indices=[i+j*69 for j in range(0,59,2) for i in range(0,69,2)]
            cells={f[0] for f in faces}
            faces=[]
            for j in range(29):
                for i in range(34):
                    a=i+35*j
                    if sum(indices[a]+k in cells for k in (0,1,69,70))>=3:
                        faces.append((a,a+1,a+36,a+35))
            return oldmesh([pts[i] for i in indices],faces,c)
        return oldmesh(pts,faces,c)

    def ball(p,r,c,n=12,m=7,rot=None):
        width=max(r) if isinstance(r,(tuple,list)) else r
        name=form._current
        if width<1.6:
            if width<.65 or not keep(4):return
            x,y,z=p
            d=width*1.35
            return oldmesh([(x+d,y,z),(x-d,y,z),(x,y+d,z),(x,y-d,z),(x,y,z+d),(x,y,z-d)],
                           [(i,j,k) for k in (4,5) for i,j in ((0,2),(2,1),(1,3),(3,0))],c)
        if name.endswith(('hand','crescent','boot')) and width<7:return
        if width<3 and name not in MASKS and not keep(4):return
        n,m=(10,5) if width>13 else (7,4) if width>5 or name in MASKS else (5,3)
        return oldball(p,r,c,n,m,rot)

    def line(pts,r,c,n=6,cl=False,k=1):
        p=list(pts)
        width=max(r) if isinstance(r,(tuple,list)) else r
        name=form._current
        size=13 if cl else 8
        if name.endswith('embroidered swallow'):size=6
        elif name in MASKS:
            if width<1.48:return
            size=24 if cl else 9
        elif name.endswith(('hand','crescent')):
            if width<2.8:return
            size=8
        elif name=='Leaf edged shoulder panel':
            if width<1.28:return
            size=30 if len(p)>80 else 8
        elif name.endswith('star pocket'):
            if width<1.5:return
        elif name.endswith('split coat skirt'):
            if width<1.84:return
            size=18
        elif name in ('Long striped underskirt','Crossed and lifted overskirt'):
            if width<1.81:return
            size=45 if len(p)>100 else 13
        elif name in ('Sprig on canvas flap','Side lacing and brass hooks'):size=6
        elif name.endswith(('boot','slipper','shoe')):
            if width<1.71:return
        elif name=='Laced bodice':
            if width<1:return
        else:
            if width<1.86:return
            if 'hood' in name.lower() and cl:size=22
            if name=='Quilted guard coat':size=40
        if isinstance(r,(list,tuple)):r=sample(r,size)
        return oldline(sample(p,size),r,c,5 if width>4.8 else 4,cl,1)

    g.update(grid=grid,shape=shape,l=line,b=ball,skinmesh=skinmesh,sew=lambda *args:None,
             box=lambda p,size,c,bevel=0,rot=None:form.box(p,size,c,0,rot))


def draft(code,adjust=trim):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    draw=runpy.run_path(str(SRC/('m'+code+'.py')))['build']
    g=draw.__globals__
    adjust(code,g)
    draw()
    if code=='431':
        # Feed the fringe over the diagonal layer from the upper sash edge.
        form.section('Broad folded side sash')
        form.tube([g['xyz']((x,y,z)) for x,y,z in [(46,-48,316),(53,-82,325),(66,-116,348),(70,-126,365)]],
                  g['U']*10,'c47725',6)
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
    return root,parts,g['U']


class Nave(Bear):
    """Pattern landmarks and split hems on the adult core rig."""
    def __init__(self,code,cut=CUT,adjust=trim):
        self.plate=code
        self.k=int(code[1])
        self.root,self.parts,self.unit=draft(code,adjust)
        floor,self.stance,knee,hip,waist,chest,shoulder,elbow,wrist,neck,head,self.verb=cut[code]
        self.hip,self.waist,self.knee,self.neck,self.mask,self.chest=[floor-v for v in (hip,waist,knee,neck,head,chest)]
        self.shoulder,self.elbow,self.wrist=[floor-p[2] for p in (shoulder,elbow,wrist)]
        self.floor=floor
        self.fit()
        surface.prepare(self.parts)
        count=sum(len(obj.data.loop_triangles) for obj in self.parts)
        print('NAVE',code,count,flush=True)
        assert count<=18000
        arm=bpy.data.armatures.new('Shadowfolk')
        self.rig=bpy.data.objects.new('Shadowfolk',arm)
        self.rig['motion_owner']='baked'
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,70))
        bone('hips','root',(0,0,self.hip),(0,0,self.waist))
        bone('spine','hips',(0,0,self.waist),(0,0,self.chest))
        bone('chest','spine',(0,0,self.chest),(0,0,self.neck))
        bone('neck','chest',(0,0,self.neck),(0,0,self.mask))
        bone('head','neck',(0,0,self.mask),(0,0,floor-30))
        bone('Seat','hips',(0,18,self.hip-45),(0,18,self.hip-15))
        for s,d in SIDES:
            a,b,c=[V((s*p[0],p[1],floor-p[2])) for p in (shoulder,elbow,wrist)]
            bone('shoulder'+d,'chest',(s*29,0,self.shoulder+5),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-5),-9,self.knee)
            ankle=(s*self.stance,0,53)
            self.half_hip=self.hip_width()
            bone('thigh'+d,'hips',(s*self.half_hip,0,self.hip),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-53,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-53,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
        self.auxiliary(bone)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def hip_width(self):
        return 48 if self.k==1 else 37

    def auxiliary(self,bone):
        h=self.hip
        for s,d in SIDES:
            bone('panel'+d,'hips',(s*47,(-17 if self.k==1 else -64),h+18),(s*77,-91,h-104))
            bone('vent'+d,'hips',(s*47,66,h+18),(s*77,88,h-104))
            if self.k!=1:
                bone('edge'+d,'vent'+d,(s*77,88,h-104),(s*94,96,h-246))
                bone('drop'+d,'panel'+d,(s*77,-91,h-104),(s*94,-97,h-246))
        if self.k==1:
            bone('bench','hips',(0,159,h+18),(0,164,h-110))
            bone('pack','chest',(0,86,677),(0,124,531))
            bone('peak','head',(0,1,845),(0,65,901))
        if self.k==2:
            bone('scarf','chest',(0,32,755),(0,65,782))
        if self.k==3:
            for s,d in SIDES:bone('wrap'+d,'panel'+d,(s*56,-86,h+3),(s*109,-163,h-172))
        if self.k in (3,4):
            bone('sash','hips',(62,-62,h+65),(81,-64,h-24))
            bone('fringe','sash',(81,-64,h-24),(101,-73,h-167))
        if self.k==4:
            bone('mantle','upper_arm.R',(-91,-19,731),(-144,7,539))
            bone('cowl','chest',(0,34,776),(0,90,710))

    def fit(self):
        for obj in self.parts:
            name=obj.name
            for v in obj.data.vertices:
                x,y,z=v.co/self.unit
                s=1 if x>0 else -1
                f=ease((self.waist-5-z)/103)
                if name in SKIRTS or name.endswith(('star pocket','split coat skirt','embroidered swallow')):
                    x*=1+(.18,.22,.35,.32)[self.k-1]*f
                    y*=1+(.32,.43,.63,.75)[self.k-1]*f
                    if name=='Front opening and lower lining':y-=19*f
                    if name=='Crossed and lifted overskirt':
                        x*=1.08
                        y*=1.13
                    if name=='Sweeping robe overlap':
                        x*=1.09
                        y*=1.13
                    if name.endswith(('split coat skirt','embroidered swallow')):
                        y+=9*f*ease(y/37)
                        if y>0:y-=.7*(y-135)*ease((y-39)/60)*ease((550-z)/51)*ease((z-345)/41)
                        if name.endswith('embroidered swallow'):y+=15
                elif name=='Ankles':
                    z-=95*ease((z-165)/155)
                elif name.endswith(('leg','breeches')) and name!='Cream saddle breeches':
                    s=-1 if name.startswith('Right') else 1
                    if self.k==1:
                        x=62*s+(x-62*s)*(.92-.18*ease((z-295)/95))
                        y*=1-.28*ease((z-298)/97)
                    if self.k==2:
                        x=36*s+(x-36*s)*.82
                        y*=.81
                    if self.k==3:
                        x+=s*13*ease((289-z)/157)
                        y*=.88
                elif name.endswith('dance slipper'):
                    x+=s*13
                elif name in ('Knot and fringed ends','Hip knot and fringed ends'):
                    x*=1+.34*f
                    if self.k==3:
                        y=y*(1+1.27*f)-36
                    else:y=y*(1+1.24*f)-18
                elif name=='Leaf edged shoulder panel':
                    x*=1+.12*ease((-x-48)/58)
                    y*=1+.24*ease((741-z)/50)
                elif name=='Lowered hood':
                    z-=21
                    y+=7
                elif name=='Gathered throat wraps':
                    z-=23
                elif name=='Saffron neck wrap':
                    z-=11
                elif name=='Folded wool scarf':
                    z-=20
                elif name=='Travel scarf':
                    z-=12
                elif name in PACK:
                    y+=12
                else:continue
                v.co=V((x,y,z))*self.unit

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '):d='.R'
        if name.startswith('Left '):d='.L'
        if name in MASKS or ' ear' in name and 'Head' not in name:return {'head':1.}
        if name in ('Raised hood','Open nape storm hood','Bare crown and throat','Head and ears',
                    'Nape and speckled head','Nape and crown','Stardust','Starlit crown'):
            if self.k==1 and z>844:return mix('head','peak',ease((z-844)/43))
            return chain(['chest','neck','head'],(z-self.neck+15)/34)
        if name in PACK:return {'pack':1.}
        if name=='Travel scarf':return mix('chest','scarf',ease((y-8)/41))
        if name=='Leaf edged shoulder panel':return mix('chest','mantle',ease((-x-42)/64)*ease((780-z)/46))
        if name=='Lowered hood':return mix('chest','cowl',ease((y-17)/49))
        if 'sleeve' in name or 'cuff' in name or 'hand' in name or 'speckled arm' in name or 'crescent' in name:
            return Bear.weights(self,'sleeve',p)
        if name.endswith(('studded boot','slipper','shoe')):return {'foot'+d:1.}
        if name.endswith(('leg','breeches','boot shaft','bindings')) or name=='Ankles':
            if name=='Cream saddle breeches':return {'hips':1.}
            if z>=self.hip-76:return mix('hips','thigh'+d,ease((self.hip+30-z)/71))
            if z<103:return mix('foot'+d,'shin'+d,ease((z-52)/48))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+29)/60))
        if 'knee shell' in name:return {'shin'+d:1.}
        if 'fringed' in name:return chain(['hips','sash','fringe'],(self.hip+46-z)/99)
        if name in ('Seat of the dance skirt','Broad folded side sash','Sea green sash','Belt and keeper loops',
                    'Chased belt buckle','Waist strap'):return {'hips':1.}
        if name.endswith('embroidered swallow'):return {'vent'+d:1.}
        if z<self.waist and (name in SKIRTS or name.endswith(('star pocket','split coat skirt'))):
            front=ease(((50 if self.k==2 else 65)-y)/(100 if self.k==2 else 130))
            f=ease((self.hip+(55 if self.k==2 else 35)-z)/(70 if self.k==2 else 76))
            if self.k==2:f=ease((self.hip+62-z)/64)
            hem=ease((self.hip-150-z)/90)
            if self.k==1:
                back=ease((y-66)/95)
                return {'hips':1-f,'panel'+d:f*front,'vent'+d:f*(1-front-back),'bench':f*back}
            if self.k==3 and abs(x)<82 and abs(y)>65:
                left=ease((x+82)/164)
                if name=='Crossed and lifted overskirt':
                    a=b='wrap' if y<0 else 'vent'
                else:
                    a,b=('panel','drop') if y<0 else ('vent','edge')
                if f<1 or a==b:return {'hips':1-f,a+'.L':f*left,a+'.R':f*(1-left)}
                return {a+'.L':left*(1-hem),a+'.R':(1-left)*(1-hem),
                        b+'.L':left*hem,b+'.R':(1-left)*hem}
            if name=='Crossed and lifted overskirt':
                return {'hips':1-f,'wrap'+d:f*front,'vent'+d:f*(1-front)}
            if f<1:return {'hips':1-f,'panel'+d:f*front,'vent'+d:f*(1-front)}
            return {'panel'+d:front*(1-hem),'drop'+d:front*hem,'vent'+d:(1-front)*(1-hem),'edge'+d:(1-front)*hem}
        return chain(['hips','spine','chest'],(z-self.waist)/((self.chest-self.waist)*.5))

    def motion(self,clip,t):
        work=clip.startswith('action_')
        sit,mount,lunge,listen=[work and self.k==i for i in range(1,5)]
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau
        progress=ease(t) if turn else 0
        reach=90*progress
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=10*sin(pi*progress)**2
        w=sin(pi*t)**2 if work else 0
        low=ease((t-.05)/.7) if sit else 0
        if sit:delta=V((0,174*low,-5-154*low))
        if mount:delta=V((41*w,-26*w,-5-22*w))
        if lunge:delta=V((69*w,-12*w,-5-48*w))
        lean=11 if run else 3.5 if gait else 1.4
        torso=(9 if run else 4)*sin(p)
        if sit:lean=1.6+11*w+4*low
        if mount:lean=3+14*w
        if lunge:torso=12*w
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),y=(3*lunge-4*mount)*w,z=.42*torso),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torso),
              'neck':rot(x=-.31*lean+cos(p),y=4*listen*w,z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)-3*listen*w,y=15*listen*w,
                         z=(11 if turn else 3)*sin(p)-(13*listen+9*mount)*w)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            pole=V((s*.09,-1,0))
            if gait:
                contact=.42 if run else .60
                span=76 if run else 57
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(41 if run else 28)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-reach
                end.x+=s*25*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=16*sin(pi*phase)**2
                sole=rot(z=foot_angle)
            if mount and s<0:
                end.x-=244*w
                end.z+=181*w
                end.y+=(138+90*sin(p))*w
                sole=rot(z=-28*w)
                pole=V((-.7,-1,0))
            if lunge and s>0:
                end.x+=144*w
                end.z+=12*sin(p)**2
                pole=V((.47,-1,0))
            if sit:end.x+=s*11*low
            a,b,c=self.leg(d,delta,end,pole)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(19 if run else 13)*cos(q) if gait else 2*sin(q)
            bend=(20 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=[17,13,16,14][self.k-1]
            roll=3*sin(q-.15)
            if sit:
                swing-=34*low
                bend+=28*low
            if mount:
                swing-=45*w
                bend+=21*w
            if lunge:
                spread+=42*w
                swing-=s*16*w
                bend+=9*w
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            wave=sin(q-.5)
            flare=11 if run else 7 if gait else 5
            back=6 if gait else 2
            front=flare
            outward=0
            if self.k==1:
                front=22 if gait else 8
                front+=72*low**.56
                back+=53*low**.92
            if self.k==2:
                back=14 if gait else 9
                front+=12
                if mount and s<0:
                    outward=53*w
                    back+=21*w
                    front+=22*w
            if lunge:
                outward=(22 if s>0 else 3)*w
                front+=11*w
            pose['panel'+d]=rot(x=-front+1.5*wave,y=-s*outward)
            pose['vent'+d]=rot(x=back+1.55*wave,y=-s*outward)
            if self.k==3:pose['wrap'+d]=rot(x=-1.38*w,y=-s*1.67*w,z=-s*1.13*w)
            if self.k!=1:
                pose['edge'+d]=rot(x=1.6*sin(q-.84))
                pose['drop'+d]=rot(x=2.3*sin(q-.93))
        if self.k==1:
            pose['bench']=rot(x=back)
            pose['peak']=rot(x=3*sin(p-.56))
            pose['pack']=rot(x=1.8*sin(p-.2))
        if self.k==2:pose['scarf']=rot(x=4*sin(p-.26))
        if self.k in (3,4):
            pose['sash']=rot(x=-12 if gait else -7,y=-18*lunge*w+2*sin(p-.17))
            pose['fringe']=rot(x=3*sin(p-.66),y=4*sin(p-.52))
        if self.k==4:
            pose['mantle']=rot(x=1.7*sin(p-.41),y=1.8)
            pose['cowl']=rot(x=3.6*sin(p-.3))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Nave(plate)
        wearer.animate()
        wearer.save()
