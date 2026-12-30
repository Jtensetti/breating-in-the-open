"""Fit the four Foxfolk children on copies of the saved studies, then bake GLBs."""
from pathlib import Path
from math import sin, cos, pi, tau, radians, degrees
import sys
import bpy
import bmesh
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, SIDES, ease, rot, chain, mix
from surface import prepare

# Study scale, lateral ankle, wrist, hip, knee, shoulder, eye, tail root and tip.
FIT={
    '713':(1.18/910,55,125,443,267,636,778,471,144,'kneel'),
    '723':(1.19/913,56,139,402,245,634,782,479,132,'highstep'),
    '733':(.001326,57,142,453,259,670,800,529,108,'cross'),
    '743':(1.32/790,45,109,365,215,566,678,381,98,'balance')
}

# Two outlines in the paddock plate's native units, one pair of bones per
# moving row. The first ring stays under the boot lip.
DOWN=[(147,34,37),(153,38,41),(155,42,44),(150,43,46),(134,41,44),
      (123,44,47),(117,44,46),(115,40,43),(118,36,39),(132,35,37)]
UP=[(146,35,38),(151,37,39),(158,41,43),(165,42,45),(183,43,47),
    (188,44,48),(193,45,49),(193,40,43),(184,35,39),(151,32,34)]


def cuff_mesh(root,unit):
    # The source puts the second trouser leg in the preceding boot section.
    # Split it off before replacing both cuff outlines.
    # The left daisy was appended after the right paw in the study.
    paw=bpy.data.objects['Right paw']
    flowers=bpy.data.objects['Clover and daisy embroidery']
    bm=bmesh.new()
    bm.from_mesh(paw.data)
    flower={v for v in bm.verts if (paw.matrix_world@v.co).y>0}
    assert flower
    target=bmesh.new()
    target.from_mesh(flowers.data)
    move=flowers.matrix_world.inverted()@paw.matrix_world
    mapping={v:target.verts.new(move@v.co) for v in bm.verts if v in flower}
    for face in bm.faces:
        if face.verts[0] not in flower:continue
        f=target.faces.new([mapping[v] for v in face.verts])
        mat=paw.data.materials[face.material_index]
        f.material_index=flowers.data.materials.find(mat.name)
        assert f.material_index>=0
        f.smooth=face.smooth
    target.to_mesh(flowers.data)
    target.free()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v in flower],context='VERTS')
    bm.to_mesh(paw.data)
    bm.free()
    right=bpy.data.objects['Right boot turnup']
    leg=right.copy()
    leg.data=right.data.copy()
    leg.name='Left tucked trouser'
    root.users_collection[0].objects.link(leg)
    bm=bmesh.new()
    bm.from_mesh(leg.data)
    gone=[]
    for v in bm.verts:
        x,y,z=leg.matrix_world@v.co/unit
        if x<0 and z<170:gone.append(v)
    bmesh.ops.delete(bm,geom=gone,context='VERTS')
    bm.to_mesh(leg.data)
    bm.free()
    for s,side in [(1,'Left'),(-1,'Right')]:
        ob=bpy.data.objects[side+' boot turnup']
        ob.data.clear_geometry()
        n=20
        points=[V((s*56+x*sin(tau*i/n),2-y*cos(tau*i/n),z))*unit
                for z,x,y in DOWN for i in range(n)]
        faces=[]
        for j in range(len(DOWN)):
            a=j*n
            b=((j+1)%len(DOWN))*n
            for i in range(n):
                u=(i+1)%n
                faces.append((a+i,a+u,b+u,b+i))
        ob.data.from_pydata(points,[],faces)
        ob.location=(0,0,0)
        for f in ob.data.polygons:
            f.material_index=2 if f.index//n in (2,6) else 1 if f.index//n in (3,4,5) else 0
            f.use_smooth=True
        ob.data.update()
    bpy.context.view_layer.update()


def simplify(plate):
    """Retain the silhouette and face relief. Remove tiny isolated stitch dashes."""
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
    root=bpy.data.objects[plate]
    unit=FIT[plate][0]
    if plate=='723':cuff_mesh(root,unit)
    parts=list(root.children)
    scores={}
    for ob in parts:
        name=ob.name
        if name.endswith('turnup'):continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        small=[]
        for vert in bm.verts:
            if vert.tag:continue
            island=[vert]
            vert.tag=True
            for v in island:
                for edge in v.link_edges:
                    other=edge.other_vert(v)
                    if not other.tag:
                        other.tag=True
                        island.append(other)
            if len(island)<5 or ('eyes' not in name and max((v.co-vert.co).length for v in island)<9*unit):
                small.extend(island)
        if small:bmesh.ops.delete(bm,geom=small,context='VERTS')
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
        factor=1.28 if any(x in name for x in ('eyes','paw','ear','knee','leg','trouser','sleeve')) else 1
        if name=="Single shoulder mantle":factor=1.85
        scores[ob]=len(ob.data.loop_triangles)**.78*factor
    total=sum(scores.values())
    budget=16600 if plate=='723' else 17400
    bpy.ops.object.select_all(action='DESELECT')
    for ob,score in scores.items():
        bpy.context.view_layer.objects.active=ob
        mod=ob.modifiers.new('Close range','DECIMATE')
        mod.ratio=min(1.,budget*score/total/len(ob.data.loop_triangles))
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.data.validate()
        ob.data.update()
        assert ob.data.polygons,ob.name
    print('SIMPLIFIED',plate,sum(len(o.data.loop_triangles) for o in parts),flush=True)
    return root,parts


class Cub:
    bind=Fox.bind
    leg=Fox.leg
    save=Fox.save

    def __init__(self,plate):
        self.plate=plate
        (self.unit,stance,wrist,hip,knee,shoulder,eye,top,tip,self.verb)=FIT[plate]
        self.hip,self.knee,self.shoulder,self.eye=hip,knee,shoulder,eye
        self.tail_top,self.tail_tip=top,tip
        self.small=plate=='743'
        self.root,self.parts=simplify(plate)
        self.fit()
        if plate=='743':
            # The study shares a gilt colour between a rigid clasp and a long
            # embroidered edge. The latter must fold with both shoulders.
            mantle=bpy.data.objects['Single shoulder mantle']
            for slot in mantle.material_slots:
                if slot.material.metallic>=.35:
                    thread=slot.material.copy()
                    thread.name='Gold thread'
                    thread.metallic=0
                    slot.material=thread
        prepare(self.parts)
        arm=bpy.data.armatures.new('Fox cub')
        self.rig=bpy.data.objects.new('Fox cub rig',arm)
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(key,parent,a,b):
            j=arm.edit_bones.new(key)
            j.head,j.tail=V(a)*self.unit,V(b)*self.unit
            self.points[key]=V(a)
            if parent:j.parent=arm.edit_bones[parent]
        waist=452 if self.small else 528
        neck=eye-86
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,0,hip),(0,0,waist))
        bone('spine','hips',(0,0,waist),(0,0,shoulder-32))
        bone('chest','spine',(0,0,shoulder-32),(0,0,neck))
        bone('neck','chest',(0,0,neck),(0,-4,eye-47))
        bone('head','neck',(0,-4,eye-47),(0,0,eye+44))
        bone('Seat','hips',(0,31,hip-32),(0,31,hip-12))
        self.wrist=386 if self.small else 439
        self.elbow=(shoulder+self.wrist)/2
        for s,d in SIDES:
            upper=(s*(64 if self.small else 78),0,shoulder)
            elbow=(s*(wrist-25),0,self.elbow)
            hand=(s*wrist,-12,self.wrist)
            bone('shoulder'+d,'chest',(s*21,0,shoulder+21),upper)
            bone('upper_arm'+d,'shoulder'+d,upper,elbow)
            bone('forearm'+d,'upper_arm'+d,elbow,hand)
            bone('hand'+d,'forearm'+d,hand,(s*wrist,-25,self.wrist-70))
            bone('Grip'+d[1:],'hand'+d,(s*(wrist-7),-32,self.wrist-39),(s*wrist,-50,self.wrist-39))
            pivot=(s*stance,-4,knee)
            ankle=(s*stance,0,50 if self.small else 57)
            toe=(s*(stance+8),-61,18)
            bone('thigh'+d,'hips',(s*(stance-9),2,hip),pivot)
            bone('shin'+d,'thigh'+d,pivot,ankle)
            bone('foot'+d,'shin'+d,ankle,toe)
            bone('toe'+d,'foot'+d,toe,(s*(stance+12),-94,13))
            bone('Sole'+d,'foot'+d,(s*stance,-30,0),(s*stance,-60,0))
            bone('ear'+d,'head',(s*46,2,eye+37),(s*58,4,eye+79))
            bone('ear_tip'+d,'ear'+d,(s*58,4,eye+79),(s*72,5,eye+115))
            if plate=='713':
                bone('mitten'+d,'chest',(s*39,-88,664),(s*72,-95,468))
                bone('cape'+d,'chest',(s*89,0,672),(s*164,35,472))
            if plate in ('723','743'):
                bone('panel'+d,'hips',(s*49,-56,waist-24),(s*63,-83,hip-103))
                bone('vent'+d,'hips',(s*43,62,waist-14),(s*74,93,hip-91))
            if plate=='723':
                for i,(z,x,y) in enumerate(DOWN):
                    bone('fold%d'%i+d,'shin'+d,(s*56,2,z),(s*56,2,z+9))
        if plate=='733':
            bone('apron','hips',(0,-71,534),(0,-108,389))
            bone('pleats','apron',(0,-108,389),(0,-91,263))
        if plate=='743':
            bone('sash','hips',(51,-56,447),(64,-84,338))
        if plate=='723':
            bone('ribbon','head',(-36,92,773),(-38,121,653))
        self.tail=['brush_%02d'%i for i in range(7)]
        path=[(0,y,top+(tip-top)*i/7) for i,y in enumerate((62,102,120,133,145,143,134,119))]
        for i,k in enumerate(self.tail):
            bone(k,self.tail[i-1] if i else 'hips',path[i],path[i+1])
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit(self):
        for ob in self.parts:
            m=ob.matrix_world.copy()
            inv=m.inverted()
            name=ob.name
            for v in ob.data.vertices:
                p=m@v.co/self.unit
                if name.endswith('leg and cargo pocket'):
                    # The concealed continuation travels with the shin.
                    p.z-=15*ease((153-p.z)/33)
                if self.plate=='723' and name in ('Left tucked trouser','Gathered blue trousers'):
                    center=V((55 if p.x>0 else -55,2,p.z))
                    p=center+(p-center)*(1-.18*ease((216-p.z)/28))
                if 'brush' in name.lower():
                    p.y+=26*ease((self.tail_top-32-p.z)/153)
                if name=='Tail vent button tab':
                    p.z+=15
                if name=='Split yellow cape':
                    p.x*=1+.11*ease((abs(p.x)-58)/87)
                if name=='Blue striped apron':
                    p.y-=13*ease((533-p.z)/55)
                if name=='Indigo sash':
                    p.y-=21*ease((524-p.z)/61)
                if name=='Single shoulder mantle':
                    p.x*=1+.12*ease((abs(p.x)-55)/58)
                if name in ('Layered linen tunic','Storm coat with open back skirts'):
                    p.x*=1+.09*ease((446-p.z)/65)
                    p.y*=1+.12*ease((444-p.z)/99)
                v.co=inv@(p*self.unit)
        # Keep the lowest surviving tread exactly at floor level.
        floor=min((o.matrix_world@v.co).z for o in self.parts for v in o.data.vertices)
        for o in self.parts:o.location.z-=floor
        bpy.context.view_layer.update()

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '):d='.R'
        if name.startswith('Left '):d='.L'
        if 'turnup' in name:
            i=min(range(len(DOWN)),key=lambda i:abs(DOWN[i][0]-z))
            return {'fold%d'%i+d:1}
        if 'paw' in name:return {'hand'+d:1}
        if 'sleeve' in name:
            if z>=self.shoulder-36:
                return mix('chest','upper_arm'+d,ease((abs(x)-41)/43)*ease((self.shoulder+29-z)/62))
            if z<self.elbow-34:
                return mix('hand'+d,'forearm'+d,ease((z-self.wrist+14)/39))
            return mix('forearm'+d,'upper_arm'+d,ease((z-self.elbow+34)/68))
        if 'boot' in name or 'shoe' in name or 'sock' in name:
            return mix('foot'+d,'shin'+d,ease((z-51)/40))
        if any(k in name.lower() for k in ('leg','trouser','breeches','stitched knee')):
            if z>self.knee+52:
                return mix('hips','thigh'+d,ease((self.hip+16-z)/95)*ease(abs(x)/32))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+48)/96))
        if 'brush' in name.lower():
            return chain(self.tail,(self.tail_top-z)*7/(self.tail_top-self.tail_tip))
        if 'ear' in name:
            if abs(x)<20 or y< -38:return {'head':1}
            return chain(['head','ear'+d,'ear_tip'+d],(z-self.eye-32)/37)
        if name=='Red hat band and knot':
            return mix('head','ribbon',ease((769-z)/77))
        if name=='Peaked rain hood':
            return mix('chest','head',ease((z-603)/54))
        if name in ('Throat and pale bib','Neck and cheek ruff','Cub head and neck','Fox cub and cheek ruffs'):
            return chain(['chest','neck','head'],(z-self.eye+94)/23)
        if name in ('Fox cub','Cub mask','Soft olive hat','Crown and nape') or 'eyes' in name:
            return {'head':1}
        if name=='Single shoulder mantle':
            return mix('chest','upper_arm'+d,ease((abs(x)-36)/60)*ease((610-z)/69))
        if name.endswith('patterned mitten'):return {'mitten'+d:1}
        if name=='Split yellow cape':
            lateral=ease((abs(x)-69)/96)*ease((667-z)/102)
            fall=ease((627-z)/160)
            return {'chest':(1-lateral)*(1-fall),'hips':(1-lateral)*fall,'cape'+d:lateral}
        if name=='Tail vent button tab':return {'hips':1}
        if name=='Pointed hood':return {'chest':1}
        if name=='Blue striped apron':return chain(['hips','apron','pleats'],(536-z)/144+.72)
        if name=='Indigo sash':return mix('hips','apron',ease((537-z)/34))
        if name=='Saffron waist wraps':return mix('hips','sash',ease((448-z)/44))
        waist=452 if self.small else 528
        if name in ('Overlapping wool coat','Clover and daisy embroidery','Wooden buttons',
                    'Storm coat with open back skirts','Layered linen tunic') and z<waist:
            drive=ease((waist-z)/95)
            rear=ease((y+24)/65)
            return {'hips':1-drive,'vent'+d:drive*rear,'panel'+d:drive*(1-rear)}
        return chain(['hips','spine','chest'],(z-waist)*2/(self.shoulder-33-waist))

    def motion(self,clip,t):
        phase=t*tau
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        action=clip.startswith('action_')
        p=sin(pi*t)**2 if action else 0
        kneel=p if self.plate=='713' else 0
        step=p if self.plate=='723' else 0
        dance=p if self.plate=='733' else 0
        balance=p if self.plate=='743' else 0
        yaw=90*ease(t) if turn else 0
        lean=(7 if run else 3) if gait else 12*kneel+7*step+37*dance+3*balance
        sway=sin(phase)
        delta=V((4*sway-11*step-14*dance+14*balance*sin(phase),0,-6+1.6*sway))
        if gait:
            delta.z=(-24 if run else -15)-6*cos(2*phase)
        elif turn:
            delta.z-=10*sin(pi*t)**2
        else:
            delta.z-=241*kneel+15*step+62*dance+6*balance
        pose={'hips':rot(z=yaw),'spine':rot(lean*.53+.8*sway,5*sway*balance,2*sway),
              'chest':rot(lean*.47+.6*sway,-3*sway*balance,2*sway+6*dance),
              'neck':rot(-lean*.3+9*dance+cos(phase),0,1.8*sway),
              'head':rot(-lean*.24+15*dance+1.1*sway,0,(9 if turn else 3)*sway-8*kneel)}
        thighs=[]
        for s,d in SIDES:
            u=(t+(0 if s==1 else .5))%1
            q=tau*u
            end=self.points['foot'+d].copy()
            if gait:
                span=(95 if run else 68)*(.86 if self.small else 1)
                support=.37 if run else .55
                if u<support:end.y+=span*(2*u/support-1)
                else:
                    flight=(u-support)/(1-support)
                    end.y+=span*cos(pi*flight)
                    end.z+=(69 if run else 32)*sin(pi*flight)**2
            if turn:
                a=max(0,min(1,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(a)-yaw)@end
                end.z+=29*sin(pi*a)**2
                if self.plate=='733':
                    end.x+=s*(47*sin(pi*a)+43*sin(pi*t)**2)
                    end.z+=55*sin(pi*a)
            if kneel:
                if s==1:end+=V((27,-166,0))*kneel
                else:
                    end+=V((-31,163,0))*kneel
                    pitch=radians(75*kneel)
                    end.z=57*cos(pitch)+108*sin(pitch)
            if s==1:
                end+=V((11,-137,145))*step
                end.x-=158*ease((dance-.37)/.61)
                end.y-=171*dance
                end.z+=101*ease(dance/.5)
            else:
                end+=V((28,-90,0))*dance
            if balance:
                half=max(0,min(1,t*2-(0 if s==1 else 1)))
                end.y+=45*balance*cos(pi*half)
                end.z+=38*sin(pi*half)**2
            thigh,shin,foot=self.leg(d,delta,end,V((s*(.12+(.26 if s>0 else -.10)*kneel+.15*dance),-1,0)))
            if turn:foot=foot@rot(z=90*ease(a)-yaw)
            if kneel and s<0:foot=foot@rot(x=75*kneel)
            pose.update({'thigh'+d:thigh,'shin'+d:shin,'foot'+d:foot})
            thighs.append(degrees(thigh.to_euler().x))
            stride=(18 if run else 12)*cos(q) if gait else 2*sin(q)
            lift=12+8*kneel+11*step+33*dance+43*balance
            pose['upper_arm'+d]=rot(stride-21*kneel+s*12*step-6*dance,-s*lift+4*sway*balance)
            pose['forearm'+d]=rot(-((24 if run else 8)+4*sin(q))-12*kneel-9*step-7*balance)
            pose['hand'+d]=rot(3*sin(q-.7),s*3*sin(q))
            pose['ear'+d]=rot(1.7*sin(q-.46),s*(1.9*sin(q-.31)+3*balance),s*2*sin(q))
            pose['ear_tip'+d]=rot(3*sin(q-.8),s*2.7*sin(q-.45))
            if self.plate=='713':
                pose['cape'+d]=rot(max(1,stride*.6)+8*kneel,-s*(7+11*kneel))
                pose['mitten'+d]=rot(-8+3*sin(q-.51)-62*ease(kneel*1.6),-s*(2+4*kneel))
            if self.plate in ('723','743'):
                pose['panel'+d]=Q().slerp(thigh,.63)@rot(-3+1.1*sin(q-.7),-s*2)
                pose['vent'+d]=rot(3+2*sin(q-.6),-s*2.2)
        if self.plate=='733':
            pose['apron']=rot(min(0,min(thighs))*.70-3+1.3*sin(phase-.61),-51*dance,14*dance)
            pose['pleats']=rot(2*sin(phase-.9)+10*dance,-11*dance)
        if self.plate=='723':
            pose['ribbon']=rot(5+3*sin(phase-.61),3*sin(phase-.87))
        if self.plate=='743':
            pose['sash']=pose['panel.L']@rot(-5+2*sin(phase-.8))
        for i,k in enumerate(self.tail):
            lag=phase-.28*i
            pose[k]=rot((6+(12 if run else 5 if gait else 0)+88*kneel+13*balance+18*dance)/7+
                        .65*sin(lag-.4),(1.6+1.6*dance)*sin(lag)-6*kneel)
        return delta,pose

    def animate(self):
        Fox.animate(self)
        if self.plate!='723':return
        act=bpy.data.actions['action_723_highstep']
        self.rig.animation_data.action=act
        for frame in range(65):
            # Unroll the outside edge before the shin comes up.
            u=ease((min(frame,64-frame)-1)/12)
            for s,d in SIDES:
                for i,((z,x,y),(up,a,b)) in enumerate(zip(DOWN,UP)):
                    k='fold%d'%i+d
                    j=self.rig.pose.bones[k]
                    travel=(up-z)*u
                    flare=5*sin(pi*u)*sin(i*pi/10)
                    j.location=self.rest[k].inverted()@V((0,0,travel*self.unit))
                    j.scale=(1+(u*(a-x)+flare)/x,1,1+(u*(b-y)+flare)/y)
                    for key in ('location','scale'):
                        j.keyframe_insert(key,frame=frame,group=k)
        self.rig.animation_data.action=None
        for b in self.rig.pose.bones:b.matrix_basis.identity()
        bpy.context.view_layer.update()


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Cub(plate)
        rig.animate()
        rig.save()
