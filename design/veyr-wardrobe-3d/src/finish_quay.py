"""Small Knytling bodies. Fit on an in-memory copy, in the drawing's 900 units."""
from pathlib import Path
import math
from math import sin,cos,tau,sqrt
import bpy,sys
from mathutils import Vector as V, Quaternion as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, SIDES, chain, mix, rot, ease

# Hip, knee, ankle, wrist, socket, action.
FIT={
    '213':(364,218,68,(157,-18,387),(55,68,314),'sledge'),
    '223':(377,240,67,(164,-10,392),(0,71,314),'button'),
    '233':(412,237,59,(162,-14,410),(0,72,379),'thread'),
    '243':(366,222,65,(169,-22,422),(0,74,340),'ferry')
}


def slide(t):
    return ease((min(t,1-t)-.24)/.21)


def eye(ob):
    """Make room for a sliding wooden pin, with leather stays clear of its bore."""
    import bmesh
    vertices,faces=[],[]
    def cable(path,radius,ring=False):
        first=len(vertices)
        n=8
        for i,p in enumerate(path):
            before=path[(i-1)%len(path)] if ring or i else path[0]
            after=path[(i+1)%len(path)] if ring or i+1<len(path) else path[-1]
            axis=(after-before).normalized()
            a=(V((1,0,0)) if ring else V((0,0,1))).cross(axis).normalized()
            b=axis.cross(a)
            for k in range(n):
                t=tau*k/n
                vertices.append(ob.matrix_world.inverted()@((p+radius*(a*cos(t)+b*sin(t)))*(.85/900)))
        for i in range(len(path) if ring else len(path)-1):
            for j in range(n):
                u=first+i*n
                w=first+((i+1)%len(path))*n
                k=(j+1)%n
                faces.append((u+j,u+k,w+k,w+j))
        if not ring:
            faces.append(tuple(first+i for i in reversed(range(n))))
            faces.append(tuple(len(vertices)-n+i for i in range(n)))
    cable([V((0,-101+10.3*cos(tau*i/20),522+10.3*sin(tau*i/20))) for i in range(20)],1.9,True)
    for sign in (-1,1):
        cable([V((sign*x,y,522+z)) for x,y,z in [(28,-74,4),(24,-86,10),(10,-95,11),(0,-101,10)]],2.35)
        cable([V((sign*x,y,522-z)) for x,y,z in [(28,-74,4),(24,-86,10),(10,-95,11),(0,-101,10)]],2.35)
    mesh=bpy.data.meshes.new('Open leather throat')
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(next(m for m in ob.data.materials if m.name=='Dyed surfaces'))
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    tones=mesh.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='CORNER')
    for corner in tones.data:corner.color=(.28,.074,.029,1)
    for poly in mesh.polygons:poly.use_smooth=True
    ob.data=mesh


def tailor(parts,code):
    """Allocate detail to the gaze, joint rings, fingers and the working closures."""
    bpy.ops.object.select_all(action='DESELECT')
    scores={}
    for o in parts:
        name=o.name
        factor=1.36 if any(n in name for n in ('amber eye','hand','sleeve','tail','Curl','guard','knee','leg','breeches','trousers','gathers','boot')) else 1
        if name in ('Middle loop','Middle toggle','Satchel strap','Mustard snow cape'):factor=1.72
        scores[o]=len(o.data.loop_triangles)**.80*factor
    total=sum(scores.values())
    for o,score in scores.items():
        bpy.context.view_layer.objects.active=o
        mod=o.modifiers.new('Close model','DECIMATE')
        mod.ratio=min(1.,17340*score/total/len(o.data.loop_triangles))
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        o.data.validate()
        o.data.update()
        assert o.data.polygons,o.name
    if code=='233':eye(bpy.data.objects['Middle loop'])
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('REDUCTION',code,count,flush=True)
    assert count<=18000
    for o in parts:o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    try:
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(57),island_margin=.0014,
                                 margin_method='ADD',scale_to_bounds=True)
    finally:
        bpy.ops.object.mode_set(mode='OBJECT')


class Quay:
    bind,leg,save=Fox.bind,Fox.leg,Fox.save
    unit=.85/900

    def __init__(self,code):
        self.plate=code
        hip,knee,w,wrist,socket,self.verb=FIT[code]
        self.w=w
        self.height=hip
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        self.root=bpy.data.objects[code]
        self.parts=list(self.root.children)
        arm=bpy.data.armatures.new('Lower harbour')
        self.rig=bpy.data.objects.new('Lower harbour',arm)
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def joint(name,parent,a,b):
            j=arm.edit_bones.new(name)
            j.head,j.tail=V(a)*self.unit,V(b)*self.unit
            if parent:j.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        joint('root',None,(0,0,0),(0,0,75))
        joint('hips','root',(0,0,hip),(0,0,452))
        joint('spine','hips',(0,0,452),(0,-2,532))
        joint('chest','spine',(0,-2,532),(0,0,635))
        joint('neck','chest',(0,0,635),(0,0,682))
        joint('head','neck',(0,0,682),(0,0,810))
        # Follow the spiral by ring order. Two turns can be spatially close
        # while a long distance apart along the skin.
        name,n,count={'213':('Spiral tail',14,59),'223':('Spiral tail',13,81),
                      '233':('Curl',14,61),'243':('Port spiral',12,75)}[code]
        coil=bpy.data.objects[name]
        pts=[coil.matrix_world@v.co/self.unit for v in coil.data.vertices]
        centres=[sum(pts[i*n:(i+1)*n],V())/n for i in range(count)]
        assert (centres[0]-V(socket)).length<70
        self.links=['tail','curl']+['curl_%02d'%i for i in range(2,8)]
        knots=[0]+[round((count-1)*f) for f in (.055,.15,.27,.39,.56,.75,1.)]
        route=[V(socket)]+[centres[j] for j in knots]
        for i,k in enumerate(self.links):
            joint(k,'hips' if i==0 else self.links[i-1],route[i],route[i+1])
        joint('TailGrip',self.links[-1],route[-1],route[-1]+V((0,0,9)))
        if code=='233':
            joint('shuttle','chest',(0,-95,522),(27,-95,522))
        if code=='243':
            joint('bag','hips',(86,-134,402),(99,-136,354))
        for s,d in SIDES:
            shoulder=(s*94,0,583)
            elbow=(s*134,-5,493)
            palm=(s*wrist[0],*wrist[1:])
            joint('shoulder'+d,'chest',(s*35,0,605),shoulder)
            joint('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            joint('forearm'+d,'upper_arm'+d,elbow,palm)
            joint('hand'+d,'forearm'+d,palm,(s*wrist[0],palm[1],palm[2]-98))
            joint('thigh'+d,'hips',(s*55,0,hip),(s*w,-5,knee))
            joint('shin'+d,'thigh'+d,(s*w,-5,knee),(s*w,0,59))
            joint('foot'+d,'shin'+d,(s*w,0,59),(s*w,-60,18))
            joint('toe'+d,'foot'+d,(s*w,-60,18),(s*w,-100,14))
            joint('skirt'+d,'hips',(s*56,-67,422),(s*67,-97,300))
            joint('vent'+d,'hips',(s*55,70,424),(s*67,88,297))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in arm.bones}
        param=coil.data.attributes.new('Sweep','FLOAT','POINT')
        for i,p in enumerate(pts):
            j=i//n if i<n*count else min(range(count),key=lambda j:(p-centres[j]).length_squared)
            k=next(k for k in range(7) if j<=knots[k+1])
            param.data[i].value=.52+k+(j-knots[k])/(knots[k+1]-knots[k])
        for ob in self.parts:
            mat=ob.matrix_world.copy()
            inv=mat.inverted()
            for v in ob.data.vertices:
                p=mat@v.co/self.unit
                if ob.name=='Middle toggle':
                    # Shave the wood to slip through the existing leather throat.
                    p.z=522+(p.z-522)*.64
                    p.y=-101+(p.y+95.46)*.64
                if code=='223' and ob.name in ('Split linen shirt','Scarlet wrap jacket') and p.y>0:
                    p.z+=14*ease((390-p.z)/46)*ease((68-abs(p.x))/45)
                if code=='243' and ob.name=='Ferry bag':
                    p.y-=27
                if code=='243' and ob.name=='Satchel strap':
                    p.y-=27*ease((485-p.z)/92)*ease(-p.y/91)
                    p.y+=10*ease(p.y/68)*ease((564-p.z)/95)
                    p.x+=10*ease((p.x-87)/35)*ease((85-abs(p.y))/50)
                if code=='233' and 'divided apron' in ob.name:
                    p.y*=1+.09*ease((425-p.z)/113)
                if code=='213' and ob.name=='Mustard snow cape':
                    p.y*=1+.055*ease((531-p.z)/139)
                    margin=ease((abs(p.x)-91)/64)*ease((627-p.z)/110)
                    p.x*=1+.15*margin
                    p.y*=1+.30*margin
                if code=='243' and ob.name in ('Violet shoulder cape','Vine border'):
                    margin=ease((-p.x-56)/79)*ease((630-p.z)/92)
                    p.x*=1+.12*margin
                    p.y*=1+.14*margin
                    p.z+=8*margin
                v.co=inv@(p*self.unit)
        tailor(self.parts,code)
        param=coil.data.attributes['Sweep']
        self.sweep={tuple(coil.matrix_world@v.co/self.unit):param.data[v.index].value for v in coil.data.vertices}
        coil.data.attributes.remove(param)
        for o in self.parts:
            if o.name.endswith(('clog','boot')):
                mat=o.matrix_world.copy()
                low=min((mat@v.co).z for v in o.data.vertices)
                for v in o.data.vertices:
                    pt=mat@v.co
                    pt.z-=low*ease((.04-pt.z)/.034)
                    v.co=mat.inverted()@pt
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or (not name.startswith('Right ') and x>=0) else '.R'
        if name in ('Spiral tail','Curl','Port spiral'):
            return chain(self.links,self.sweep[tuple(p)])
        if name=='Tail socket':
            return mix('hips','tail',ease((y-59)/38))
        if name in ('Round skull','Cheek and crown scales','Dorsal beads','Pale jaw',
                    'Drooping knit hood','Face ribbing','Crushed felt','Hidden hat lining',
                    'Sun faded hatband','Gathered cap','Embroidered brim') or 'amber eye' in name:
            return {'head':1}
        if name=='Nape and throat':return chain(['chest','neck','head'],(z-632)/28)
        if 'gripping hand' in name:return {'hand'+d:1}
        if 'sleeve' in name or name.endswith((' cuff',' forearm')):
            if z<453:return mix('hand'+d,'forearm'+d,ease((z-self.points['hand'+d].z+12)/35))
            if z<540:return mix('forearm'+d,'upper_arm'+d,ease((z-462)/62))
            return mix('upper_arm'+d,'chest',.74*ease((z-548)/74)*ease((142-abs(x))/70))
        if 'boot' in name or 'clog' in name:
            if z<47:return mix('foot'+d,'toe'+d,ease((-y-59)/38))
            return mix('foot'+d,'shin'+d,ease((z-52)/48))
        if name.endswith(('wool sock','deep turn-up','ankle')):return mix('foot'+d,'shin'+d,ease((z-53)/40))
        if name.endswith(('breeches','trousers','gathers','leggings','knee guard','patched knee')):
            if z>296:return mix('thigh'+d,'hips',ease((z-self.height+73)/75))
            return mix('shin'+d,'thigh'+d,ease((z-self.points['shin'+d].z+33)/66))
        if name=='Seat':return {'hips':1}
        if name=='Middle toggle':return {'shuttle':1}
        if name.endswith((' toggle',' loop')):return {'chest':1}
        if name=='Ferry bag':return {'bag':1}
        if name=='Satchel strap' and z<433:
            return mix('hips','bag',ease((433-z)/59)*ease((22-y)/122))
        if name.endswith('brass button'):
            return {'chest' if z>490 else 'spine':1}
        if name in ('Violet shoulder cape','Vine border'):
            return mix('chest','upper_arm.R',ease((-x-60)/103)*ease((630-z)/94))
        if name in ('Mustard snow cape','Storm yoke') and abs(x)>90 and z>410:
            pull=ease((abs(x)-90)/74)*ease((620-z)/108)
            return mix('chest','upper_arm'+d,pull)
        if z<422:
            f=ease((422-z)/100)
            rear=ease((y+32)/66)
            return {k:v for k,v in [('hips',1-f),('skirt'+d,f*(1-rear)),('vent'+d,f*rear)] if v>0}
        return chain(['hips','spine','chest'],(z-428)/61)

    def reach(self,s,d,t):
        """Guide the middle fingertip beside the rim of its button."""
        a,b,c=(self.points[k+d] for k in ('upper_arm','forearm','hand'))
        target=V((40,-97,580) if s>0 else (-52,-112.5,420))
        direction=V((-s*.86,.35,.36 if s>0 else -.42)).normalized()
        if self.plate=='233':
            # Approach the right end before drawing the toggle through the eye.
            target=V((-21-35*slide(t),-116,522))
            direction=V((.88,.18,-.21)).normalized()
        goal=target-direction*98
        u=goal-a
        l,h=(b-a).length,(c-b).length
        k=(u.length_squared+l*l-h*h)/(2*u.length)
        axis=u.normalized()
        pole=V((s,-.45,-.58))
        elbow=axis*k+(pole-axis*pole.dot(axis)).normalized()*sqrt(max(0,l*l-k*k))
        upper=(b-a).rotation_difference(elbow)
        fore=(c-b).rotation_difference(u-elbow)
        palm=V((s*4,0,-98)).rotation_difference(direction)
        return upper,upper.inverted()@fore,fore.inverted()@palm

    def motion(self,clip,t):
        phase=t*tau
        active=clip.startswith('action')
        running=clip=='run-loop'
        turning=clip=='turn'
        stepping=running or turning or clip=='walk-loop'
        code=self.plate
        work=ease(min(t,1-t)/.37) if active else 0
        reach=work if code=='223' else 0
        crouch=work if code=='213' else (ease(min(t-.54,1-t)/.185) if active and code=='223' else 0)
        if active and code=='223':reach=ease(min(t,.57-t)/.21)
        ferry=active and code=='243'
        travel=ease((t-.05)/.84) if ferry else 0
        depth=(17 if running else 11)+5*math.cos(2*phase) if stepping else 4+2*sin(phase)
        lean=(7 if running else 2.5)+9*crouch
        if active and code in ('223','233'):lean=0
        delta=V(((6*sin(phase) if stepping else 2*sin(phase)),22*crouch-185*travel,
                 -depth-(67 if code=='213' else 46)*crouch-23*work*ferry))
        pose={'hips':rot(z=90*ease(t) if turning else 0),'spine':rot(lean*.53),
              'chest':rot(lean*.47,z=0 if active else 2*sin(phase)),
              'neck':rot(-.35*lean),'head':rot(-.53*lean+2*sin(phase),0,3*sin(phase-.22)+6*work),
              'tail':rot(4*sin(phase)+13*crouch,0,6*sin(phase-.2)+(9 if ferry else 0)*work-(12*sin(math.pi*t) if turning else 0)),
              'curl':rot(5*sin(phase-.32),6*cos(phase-.37),4*sin(phase-.43))}
        for i,k in enumerate(self.links[2:],2):
            wave=phase-.37*i
            pose[k]=rot(1.7*sin(wave)+work*.6,1.3*cos(wave),1.2*sin(wave-.5))
        if code=='233':pose['shuttle']=Q()
        for s,d in SIDES:
            q=phase+(0 if s==1 else math.pi)
            swing=sin(q)
            length=(65 if running else 43 if not turning else 10) if stepping else 0
            lift=max(0,cos(q))**2*(48 if running else 23) if stepping else 0
            foot=V((s*self.w,-length*swing,59+lift))
            if ferry:
                u=min(1.,max(0.,(t-(.04 if s==1 else .49))/.45))
                foot.y=-185*ease(u)
                foot.z+=71*sin(math.pi*u)**2
            thigh,shin,heel=self.leg(d,delta,foot,V((s*.115,-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=thigh,shin,heel
            pose['toe'+d]=Q()
            drive=-(13 if running else 8)*swing if stepping else 1.4*sin(q)
            upper=rot(drive-(8 if code=='213' else 22)*crouch,-s*((4 if code=='213' else 10)+4*work),0)
            lower=rot(-5-23*crouch)
            palm=rot(0,s*3)
            grab=ease(min(t,1-t)/.23) if code=='233' and active and s==-1 else reach
            if grab:
                dest=self.reach(s,d,t)
                upper,lower,palm=[j.slerp(k,grab) for j,k in zip((upper,lower,palm),dest)]
            pose['upper_arm'+d],pose['forearm'+d],pose['hand'+d]=upper,lower,palm
            # The apron clears a rising knee. The rear point follows the socket independently.
            pose['skirt'+d]=Q().slerp(thigh,.75 if code in ('233','243') else .57)@rot(-2,-s*2)
            if code=='243' and s==1:
                # The satchel must clear the forward knee even at the edge of the dock.
                angle=min(0,math.degrees(thigh.to_euler().x))
                pose['bag']=rot(angle-9-6*work+2*sin(phase),-4-7*work,3*sin(phase))
            pose['vent'+d]=rot(3+(4 if code=='223' else 17)*crouch+2*sin(q-.6),-s*1.4)
        return delta,pose

    def animate(self):
        Fox.animate(self)
        if self.plate=='233':
            # Slide the carved peg through the central leather eye from the child's right.
            rig=self.rig
            action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
            rig.animation_data.action=action
            rig.animation_data.action_slot=action.slots[0]
            key=rig.pose.bones['shuttle']
            for f in range(65):
                key.location=self.rest['shuttle'].inverted()@(V((-35*slide(f/64),0,0))*self.unit)
                key.keyframe_insert('location',frame=f,group='shuttle')
            rig.animation_data.action=None
            key.matrix_basis.identity()


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        figure=Quay(plate)
        figure.animate()
        figure.save()
