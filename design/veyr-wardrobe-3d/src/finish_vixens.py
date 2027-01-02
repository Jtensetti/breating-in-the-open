"""Four adult Foxfolk rigs. Work on transient copies of the saved costume sections.

Run Blender from the wardrobe studio with -P src/finish_vixens.py -- 711 721 731 741.
Only the animated GLB exports are written. One drawing unit is specific to each plate.
"""
from pathlib import Path
from math import sin, cos, pi, tau, degrees
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, SIDES, rot, ease, mix, chain
from surface import prepare


# Scale, verb, anatomical landmarks and seven segments along the brush (Y,Z).
FIT={
    '711':(1.81/910,'balance',(47,50,268),(77,699,101,593,134,463),
           [(71,512),(97,483),(121,439),(144,383),(156,322),(164,246),(163,169),(153,108)]),
    '721':(1.793/906,'listen',(60,45,300),(76,697,91,598,121,480),
           [(54,504),(84,465),(98,425),(108,373),(117,311),(122,248),(125,174),(119,113)]),
    '731':(.001905,'pick',(43,45,261),(78,703,100,593,137,466),
           [(48,532),(84,494),(125,441),(150,388),(167,312),(177,245),(171,161),(151,94)]),
    '741':(1.75/906,'signal',(58,51,277),(74,695,99,592,130,440),
           [(40,497),(78,473),(104,437),(124,384),(138,341),(147,272),(146,199),(132,129)])
}


def resample(ob,cols,rows,step,loop=False):
    """Retain a subset of the original sewn rows and their colours.

    Long cords collapse into chords under simplification. Keep the actual
    curved cloth, respecting each stripe edge and both sides of the pocket.
    """
    data=ob.data
    n=len(cols)
    points=[tuple(data.vertices[row*step+col].co) for row in rows for col in cols]
    faces=[]
    dye=[]
    for j,row in enumerate(rows[:-1]):
        for i,col in enumerate(cols if loop else cols[:-1]):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.append((a,b,b+n,a+n))
            poly=data.polygons[row*(step if loop else step-1)+col]
            if (row*step+col) not in poly.vertices:
                raise ValueError('The base cloth order changed')
            dye.append((poly.material_index,poly.normal.copy()))
    data.clear_geometry()
    data.from_pydata(points,[],faces)
    data.update()
    for f,(index,normal) in zip(data.polygons,dye):
        f.use_smooth=True
        f.material_index=index
        if f.normal.dot(normal)<0:f.flip()
    data.update()


def simplify(code,parts):
    """Retain more detail for eyes, hands and knees than woven trim or buttons."""
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:
        name=ob.name.lower()
        if name=='sea blue twisted hatband':
            resample(ob,list(range(48)),[0,2,4,8,10],48,True)
            continue
        if name in ('striped apron and tail opening','open cherry fold'):
            n=270 if name.startswith('striped') else 90
            cols=[j for j in range(n+1) if j%10 in (0,1,2,8)]
            rows=[0,3,6,9,12,16,19,21] if n==270 else [0,1,3,5,7,9,11,13,16,17]
            resample(ob,cols,rows,n+1)
            continue
        ratio=.12
        if any(s in name for s in ('mask','gaze','eye','fox head','ear','paw','sleeve','leg')):
            ratio=.20
        elif any(s in name for s in ('ribbed','hatband','marigold','laced','standing',' hem','clasp','gaiter','hip wrap','shoe','brim')):
            ratio=.07
        elif 'clove skirt' in name:ratio=.33
        mod=ob.modifiers.new('Costume reduction','DECIMATE')
        mod.ratio=ratio*{'711':.968,'721':.94,'731':.77,'741':.96}[code]
        mod.use_collapse_triangulate=True
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        # Collapse of fine decorative rings can leave duplicate triangles.
        ob.data.validate(clean_customdata=False)
        ob.data.update()
        if name.endswith(' shoe') or name.endswith(' welt'):
            ob.name+=' and sole'
    triangles=sum(len(o.data.loop_triangles) for o in parts)
    print('REDUCTION',code,triangles,flush=True)
    if triangles>18000:raise ValueError('Close-range triangle budget exceeded')


class Vixen(Fox):
    def __init__(self,code):
        self.plate=code
        self.unit,self.verb,leg,arm,self.path=FIT[code]
        stance,kx,kz=leg
        sx,sz,ex,ez,wx,wz=arm
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        bpy.context.view_layer.update()
        self.root=bpy.data.objects[code]
        self.parts=list(self.root.children)
        simplify(code,self.parts)
        self.fit_panels()
        prepare(self.parts)
        data=bpy.data.armatures.new('Salt Hoof')
        self.rig=bpy.data.objects.new('Salt Hoof',data)
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=data.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:joint.parent=data.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,0,461),(0,0,548))
        bone('spine','hips',(0,0,548),(0,0,629))
        bone('chest','spine',(0,0,629),(0,0,718))
        bone('neck','chest',(0,0,718),(0,-3,777))
        bone('head','neck',(0,-3,777),(0,1,853))
        bone('Seat','hips',(0,39,424),(0,39,450))
        for s,d in SIDES:
            shoulder=(s*sx,0,sz)
            elbow=(s*ex,4,ez)
            wrist=(s*wx,-18,wz)
            bone('shoulder'+d,'chest',(s*35,0,705),shoulder)
            bone('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            bone('forearm'+d,'upper_arm'+d,elbow,wrist)
            bone('hand'+d,'forearm'+d,wrist,(s*wx,-26,wz-69))
            bone('Grip'+d[1:],'hand'+d,(s*(wx-7),-33,wz-46),(s*(wx-7),-58,wz-46))
            knee=(s*kx,-8,kz)
            ankle=(s*stance,2,56)
            toe=(s*(stance+7),-66,18)
            bone('thigh'+d,'hips',(s*41,2,459),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,toe)
            bone('toe'+d,'foot'+d,toe,(s*(stance+12),-94,14))
            bone('Sole'+d,'foot'+d,(s*stance,-24,0),(s*stance,-49,0))
            bone('ear'+d,'head',(s*39,2,843),(s*44,4,878))
            bone('ear_tip'+d,'ear'+d,(s*44,4,878),(s*54,6,908))
            bone('panel'+d,'hips',(s*46,-40,506),(s*64,-77,385))
            bone('hem'+d,'panel'+d,(s*64,-77,385),(s*77,-91,231))
            bone('vent'+d,'hips',(s*52,52,514),(s*82,89,355))
        if code=='711':bone('diamond','hips',(0,74,566),(0,157,451))
        if code=='721':bone('silk','head',(0,82,826),(0,151,714))
        if code=='731':
            bone('carrier','hips',(0,-40,506),(0,-71,391))
            bone('load','carrier',(0,-208,506),(0,-146,321))
            bone('knot','hips',(50,-60,555),(73,-130,365))
        if code=='741':
            bone('mantle','chest',(-68,-1,728),(-127,0,616))
            bone('sash','hips',(55,-50,528),(76,-72,313))
        self.tail=['brush_%02d'%i for i in range(7)]
        for i,k in enumerate(self.tail):
            bone(k,self.tail[i-1] if i else 'hips',(0,*self.path[i]),(0,*self.path[i+1]))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in data.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit_panels(self):
        for ob in self.parts:
            name=ob.name
            tr=ob.matrix_world.copy()
            inv=tr.inverted()
            for v in ob.data.vertices:
                p=tr@v.co/self.unit
                x,y,z=p
                ease_drop=ease((522-z)/138)
                if name=='Diamond tail flap':
                    p.y+=10*ease((567-z)/52)
                if 'cupped fox ear' in name:
                    side=-1 if x<0 else 1
                    p.x=side*39+(x-side*39)*.84
                    p.y=2+(y-2)*.84
                if name in ('Short pilot mantle','Paired sailor leaves'):
                    follow=ease((-x-35)/51)
                    p.x-=11*follow
                    p.y*=1+.17*follow
                    p.z+=6*follow
                if any(k in name for k in ('quilt and split skirt','bellows pocket','Storm plackets',
                         'split coat skirt','blue flax','pointed coat tail','Crossover fly','Woven sash')):
                    p.x*=1+.12*ease_drop
                    p.y*=1+(.21 if y<0 else .025)*ease_drop
                if name in ('Clove skirt','Marigold hem','Striped apron and tail opening','Open cherry fold',
                            'Cherry pocket gussets','Fringed sash knot') or 'apron tie' in name:
                    p.y*=1+(.16 if y<0 else 0)*ease_drop
                    if name=='Open cherry fold':p.y-=9+6*ease((90-abs(x))/35)
                if 'brush' in name or name=='White-tipped tail':
                    p.y+=ease((468-z)/165)*(33 if self.plate in ('721','741') else 13)
                if ('boot' in name or 'sole' in name) and p.z<2:
                    p.z=0
                v.co=inv@(p*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name.startswith(('Tufted ears',)) or name.endswith(('cupped fox ear','tufted ear')):
            if self.plate=='711' and z<831:return {'head':1}
            return mix('ear'+d,'ear_tip'+d,ease((z-864)/26))
        if name.startswith(('Gaze','Slanted gold','Copper mask','Cheek ruff','Fox head','Almond eyes',
                            'Crown and nape','Perforated','Wide woven','Sea blue')):
            return {'head':1}
        if name.startswith(('Mask and ruff','Pale cheek','Cream throat','White throat')):
            return chain(['chest','neck','head'],(z-711)/35)
        if name=='Knotted scarf and silk ends':
            return mix('head','silk',ease((810-z)/65))
        if 'brush' in name or name=='White-tipped tail':
            i=next((i for i in range(6) if z>=self.path[i+1][1]),5)
            return chain(self.tail,i+(self.path[i][1]-z)/(self.path[i][1]-self.path[i+1][1]))
        if any(k in name for k in ('sleeve','cuff','paw')):
            if z<530:return mix('hand'+d,'forearm'+d,ease((z-self.points['hand'+d].z+15)/39))
            if z<640:return mix('forearm'+d,'upper_arm'+d,ease((z-559)/67))
            return mix('upper_arm'+d,'chest',ease((z-675)/48)*ease((96-abs(x))/42))
        if any(k in name for k in ('gaiter','boot','sole')):
            return mix('foot'+d,'shin'+d,ease((z-50)/55))
        if name.endswith(('trousers','leg','breeches')):
            if z>359:return mix('hips','thigh'+d,ease((482-z)/79)*ease(abs(x)/22))
            if z<103:return mix('foot'+d,'shin'+d,ease((z-50)/53))
            return mix('shin'+d,'thigh'+d,ease((z-self.points['shin'+d].z+39)/74))
        if name=='Diamond tail flap':return mix('hips','diamond',ease((570-z)/46))
        if name in ('Short pilot mantle','Paired sailor leaves'):
            return mix('chest','mantle',ease((-x-46)/68))
        if name=='Star compass':return {'chest':1}
        if name in ('Fringed sash knot','Woven sash ends'):
            return mix('hips','knot' if self.plate=='731' else 'sash',ease((527-z)/85))
        if name in ('Open cherry fold','Cherry pocket gussets'):
            load=ease((105-abs(x))/81)
            return {'panel'+d:1-load,'load':load}
        if any(k in name for k in ('quilt and split skirt','bellows pocket','Storm plackets',
                   'split coat skirt','blue flax','pointed coat tail','Crossover fly','Clove skirt',
                   'Marigold hem','Striped apron','apron tie')) and z<548:
            follow=ease((526-z)/112)
            rear=ease((y+32)/90)
            hem=ease((401-z)/112)
            return {k:v for k,v in (('hips',1-follow),('vent'+d,follow*rear),
                    ('panel'+d,follow*(1-rear)*(1-hem)),('hem'+d,follow*(1-rear)*hem)) if v>0}
        if name in ('Seat','Seat and fly','Waist belt and double keepers','Ochre sash',
                    'Buckle and leather belt','Brick red hip wrap'):return {'hips':1}
        return chain(['hips','spine','chest'],(z-548)/69)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        run=clip=='run-loop'
        walk=clip=='walk-loop'
        turn=clip=='turn'
        gait=run or walk
        tracker=self.plate=='711'
        courier=self.plate=='721'
        picker=self.plate=='731'
        pilot=self.plate=='741'
        p=t*tau
        push=sin(pi*t)**2 if work else 0
        reach=ease((push-.04)/.73)
        yaw=90*ease(t) if turn else 0
        shift=reach if pilot else 0
        lean=(11 if run else 5 if walk else 0)-9*push*picker
        roll=16*push*tracker-5*shift
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=7*cos(p)
            delta.z=(-24 if run else -13)-(9 if run else 5)*cos(2*p)
        if turn:delta.z-=10*sin(pi*t)**2
        if work:
            delta.x=(-36*tracker+63*pilot)*reach
            delta.z-=(34*tracker+9*pilot)*reach
            delta.z+=2*push*picker
        twist=3.1*sin(p)+17*shift
        m={'hips':rot(z=yaw),'spine':rot(.51*lean+.8*sin(p),.5*roll,.5*twist),
           'chest':rot(.49*lean+.6*sin(p-.32),.5*roll,.5*twist),
           'neck':rot(-.39*lean+.9*cos(p),-.22*roll,3*sin(p)),
           'head':rot(-.31*lean+1.6*sin(p-.63)-16*push*picker,-.30*roll,10*sin(p) if turn else 2*sin(p)+23*shift)}
        if work and courier:
            for k in ('head','neck','spine','chest'):m[k]=Q()
            delta=V((0,0,-4))
        for s,d in SIDES:
            q=p+(pi if s<0 else 0)
            end=self.points['foot'+d].copy()
            if gait:
                step=(t+(.5 if s<0 else 0))%1
                contact=.37 if run else .54
                span=(94 if picker else 113) if run else (67 if picker else 79)
                flight=max(0,(step-contact)/(1-contact))
                end.y+=span*(cos(pi*flight) if step>=contact else 2*step/contact-1)
                end.z+=(79 if run else 42)*sin(pi*flight)**2
                end.x-=s*4
            if turn:
                progress=min(1.,max(0.,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(progress)-yaw)@end
                end.z+=37*sin(pi*progress)**2
            if work and pilot and s>0:
                end.x+=106*reach
                end.z+=29*sin(pi*reach)**2
            if work and tracker and s<0:
                end.x-=38*reach
                end.z+=18*sin(pi*reach)**2
            a,b,c=self.leg(d,delta,end,V((s*.115,-1,0)))
            if turn:c=c@rot(z=90*ease(progress)-yaw)
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            stride=(29 if run else 18)*cos(q) if gait else 2.4*sin(q)
            arm=11 if not picker else 15+8*gait
            elbow=(31 if run else 10)+(8 if gait else 2)*sin(q)
            if tracker:arm+=reach*(43+s*12)
            if pilot and s==1:
                arm+=58*reach
                stride-=8*reach
                elbow-=8*reach
            if picker:
                stride-=133*reach
                arm-=23*reach
                elbow+=12*reach
            m['upper_arm'+d]=rot(stride,-s*arm,0)
            m['forearm'+d]=rot(-elbow,0,-s*reach*(5 if picker else 4))
            m['hand'+d]=rot(3*sin(q)+11*push*picker,-s*6*shift,3*cos(p))
            ear=0 if courier else 4*sin(q-.65)
            m['ear'+d]=rot(ear,0,s*7*sin(q-.2))
            m['ear_tip'+d]=rot(3*sin(q-1.07) if not courier else 0)
            if courier and work:
                listen=ease((t-(.04 if s>0 else .19))/.29)*ease(((.84 if s>0 else .98)-t)/.29)
                m['ear'+d]=rot(z=s*180*listen)
            forward=min(0,degrees(a.to_euler().x))
            m['panel'+d]=rot(.80*forward-3,-s*(4+4*shift))
            m['hem'+d]=rot(-2+1.5*sin(q-1.05),s*1.1*cos(q))
            m['vent'+d]=rot(.8*sin(q-.63),-s*(3+10*shift))
        if tracker:m['diamond']=rot(2+4*push+sin(p-.5),3*push)
        if courier:m['silk']=rot(2.5*sin(p-.82),4*sin(p-.44))
        if picker:
            front=min(degrees(m['panel'+d].to_euler().x) for s,d in SIDES)
            for s,d in SIDES:
                m['panel'+d]=rot(front,-s*3)
                m['hem'+d]=rot(-1+1.5*sin(p-1.05))
            m['carrier']=rot(front-3)
            m['load']=rot(-8*push)
            m['knot']=rot(front-3,-3*sin(p-.42))
        if pilot:
            m['mantle']=rot(stride*.84,arm*.91,0)
            m['sash']=rot(degrees(m['panel.L'].to_euler().x)-3,-6+1.5*sin(p-.5))
        for i,k in enumerate(self.tail):
            influence=ease(i/4)
            lift=6+14*run+4*walk+5*push
            side=(3*sin(p-.45*i)+8*push*tracker+4*shift)*influence
            m[k]=rot((lift+3*cos(p*2-.38*i))*influence/4,side,0)
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Vixen(plate)
        rig.animate()
        rig.save()
