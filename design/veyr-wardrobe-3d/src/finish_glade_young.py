"""Motion copies of the Cloud Orchard children's four original fittings."""
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix
from types import SimpleNamespace
import importlib
import sys
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import form
from finish_fox import Fox,rot,ease,mix,chain,SIDES
from finish_v303 import membranes
from surface import prepare
from finish_horn_women import pulse

IDS=('313','323','333','343')
UNIT=tuple(size/910 for size in (1.23,1.26,1.29,1.21))
LABELS=('long wing','lesser wing')
WINGS=[side+label for side in ('Left ','Right ') for label in LABELS]
HEM=['hem_'+str(j) for j in range(8)]
SHOES=('boot and bindings','boot and bindings','ankle boot','deck boot')
UPPER='Joined shoulders sleeves wrists and palms'
LOWER='Joined seat and gathered legs'
CLOTH=('Split under hem','flaring coat panel','side fasteners','Linen undershirt','saddle skirt','meadow embroidery',
       'Gathered skirt','Striped apron','Square patch pocket','Petticoat','Split rain skirt','Side closures')
MITS=('snowflake mitten','winter star')


def resample(ob,n=10,m=32):
    """Trace the cambers at 19 stations with four cells across each chord."""
    mesh=ob.data
    source=sorted({i for face in mesh.polygons
                   if mesh.materials[face.material_index].diffuse_color[3]<.999
                   for i in face.vertices})
    assert len(source)==(n+1)*(m+1),(ob.name,len(source))
    def sample(i,j):return mesh.vertices[source[i*(n+1)+j]].co
    def pos(t,u):
        t*=m
        u*=n
        i,j=min(m-1,int(t)),min(n-1,int(u))
        def row(r):return sample(r,j).lerp(sample(r,j+1),u-j)
        return row(i).lerp(row(i+1),t-i)
    points=[pos(i/18,j/4) for i in range(19) for j in range(5)]
    faces=[(q,q+1,q+6,q+5) for i in range(18) for j in range(4) for q in (i*5+j,)]
    if ob.name.startswith('Right'):faces=[f[::-1] for f in faces]
    new=bpy.data.meshes.new(ob.name)
    new.from_pydata(points,[],faces)
    new.uv_layers.new()
    new.materials.append(bpy.data.materials.new('Wing underlay'))
    for face in new.polygons:face.use_smooth=True
    new.update()
    ob.data=new
    return [ob.matrix_world@points[j] for j in (2,32,62,92)]


def reduce(parts,protected):
    """Protect the continuous joint rings and allocate the rest by surface size."""
    bpy.ops.object.select_all(action='DESELECT')
    budget=17290
    scores={}
    for o in parts:
        n=len(o.data.loop_triangles)
        if o.name.endswith(protected):
            budget-=n
            continue
        priority=1.48 if any(s in o.name for s in ('eyes','nose','hand','fingers','boot','wing','sleeve','mitten')) else 1
        scores[o]=n**.77*priority
    total=sum(scores.values())
    for o,score in scores.items():
        bpy.context.view_layer.objects.active=o
        mod=o.modifiers.new('Close model','DECIMATE')
        mod.ratio=min(1.,budget*score/total/len(o.data.loop_triangles))
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        o.data.validate()
        o.data.update()
        assert o.data.polygons,o.name
    prepare(parts)


class Orchard(Fox):
    verbs=('wear_mittens','saddle_fold','touch_clasps','spring_hop')

    def body(self):
        code=self.plate
        bpy.ops.wm.read_factory_settings(use_empty=True)
        form.reset()
        importlib.import_module('m'+code).build()
        if self.k==0:
            # Only the last few centimetres of the lining are exposed. Keep
            # regular rings there instead of spanning the full coat with one face.
            del form._parts['Split under hem']
            from m313 import HEM as hem, THREAD, CORD
            from fox_men import patch
            form.section('Split under hem')
            for sign in (-1,1):
                def pt(j,w,d,z):
                    a=.16+(pi-.16)*j/32
                    return V((sign*w*sin(a),-d*cos(a),z))*self.unit
                patch([[pt(j,w,d,z+(7*(j%2) if z==334 else 0)) for j in range(33)]
                       for z,w,d in ((323,121,94),(328,122,95),(333,122,95),(334,122,95),
                                     (348,122,95),(352,122,95),(370,119,93),(388,112,86))],
                      lambda i,j:THREAD if i in (0,4) else CORD if i==2 else hem)
            # Open and deepen the cuff so the whole hand can enter. The original
            # two chest cords keep their end stitches at the upper edge.
            for s,side in ((1,'Left '),(-1,'Right ')):
                h=513-13*s
                for name in MITS+('keeper cord',):
                    vertices,faces,cols,smooth=form._parts[side+name]
                    if name==MITS[0]:
                        for j in range(len(faces)-1,-1,-1):
                            if all(vertices[v][2]/self.unit>h+35.5 for v in faces[j]):
                                del faces[j],cols[j],smooth[j]
                    for i,p in enumerate(vertices):
                        x,y,z=V(p)/self.unit
                        if name=='keeper cord':
                            a=ease((615-z)/(615-h-35))
                            x-=s*11*a
                            y-=42*a
                        else:
                            x=s*35+(x-s*24)*1.47
                            if name==MITS[0] and 162<=i<200:x+=s*7
                            y=-143+(y+113)*1.91
                            z=h+35+(z-h-35)*1.44
                        vertices[i]=V((x,y,z))*self.unit
        if self.k==2:
            # Remove the old underside cap across the two stocking openings.
            verts,faces,cols,smooth=form._parts['Petticoat']
            for j in range(len(faces)-1,-1,-1):
                if all(verts[v][2]/self.unit<251 for v in faces[j]):
                    del faces[j],cols[j],smooth[j]
        group=bpy.data.collections.new(code+' · Cloud Orchard')
        bpy.context.scene.collection.children.link(group)
        parts=self.parts=form.finish(group)
        self.paths={o.name:[p/self.unit for p in resample(o)] for o in parts if o.name in WINGS}
        opaque=[o for o in parts if o.name not in self.paths]
        reduce(opaque,(UPPER,LOWER,'rolled trouser','festival sleeve','Split under hem'))
        membranes(parts,WINGS)
        self.root=bpy.data.objects.new(code,None)
        self.root['plate']=code
        group.objects.link(self.root)
        for obj in parts:
            obj.parent=self.root
            name=obj.name
            if name.endswith(SHOES):
                lift=min(v.co.z for v in obj.data.vertices)
                obj.data.transform(Matrix.Translation((0,0,-lift)))
            for v in obj.data.vertices:
                x,y,z=v.co/self.unit
                if name in self.paths:
                    # Clear waist and skirt without moving the four pivots.
                    y+=ease((self.paths[name][0].z-z)/135)*(83 if self.k==2 else 50)
                    if name.endswith('lesser wing'):y+=ease((self.paths[name][0].z-z)/86)*31
                if self.k in (1,3) and name.endswith((LOWER,'rolled trouser')):
                    # Leave ease over the concealed thigh as the front rises.
                    inset=ease((z-238)/76)
                    if z>389:x*=1-.12*inset
                    else:x+=(copysign(52,x)-x)*.22*inset
                    y*=1-.22*inset
                if self.k==0 and name.endswith(('Split under hem','flaring coat panel','side fasteners')):
                    extra=ease((460-z)/113)
                    margin=.081*ease((484-z)/54) if name!='Split under hem' else -.047*ease((z-372)/45)
                    x*=1+.17*extra+margin
                    y*=1+.30*extra+margin
                    z+=9*ease((374-z)/47)
                if self.k in (1,3) and name.endswith(('saddle skirt','meadow embroidery','Split rain skirt')):
                    extra=ease((519-z)/143)
                    x*=1+.08*extra
                    y*=1+.22*extra
                if self.k==3 and name=='Twisted sash':
                    # The top edge of the raincoat must stay under all four cords.
                    x*=1.081
                    y*=1.11
                if self.k==3 and name=='Sash knot and tails':
                    y-=6*ease((z-427)/74)
                if self.k==0 and name.endswith((LOWER,'breech seam')):
                    inset=ease((z-268)/66)
                    x*=1-.14*inset
                    y*=1-.37*inset
                if self.k==2 and name.endswith('ribbed stocking'):
                    inset=ease((z-192)/60)
                    x*=1-.23*inset
                    y*=1-.29*inset
                if self.k==2 and name=='Petticoat':
                    inset=ease((481-z)/158)
                    x*=1+.09*inset
                    y*=1+.24*inset
                if self.k==0 and name.endswith('fingers'):
                    x=copysign(152+(abs(x)-152)*.89,x)
                    y=-25+(y+25)*.90
                if name.endswith('side clasps'):
                    x+=copysign(1.2,x)
                    y-=.81
                if name=='Hood braid':y-=16*ease((747-z)/60)
                v.co=V((x,y,z))*self.unit
        bpy.context.view_layer.update()
        print('MOTION COPY',code,sum(len(o.data.loop_triangles) for o in parts),flush=True)

    def __init__(self,code):
        k=self.k=IDS.index(code)
        self.plate=code
        self.unit=UNIT[k]
        self.verb=self.verbs[k]
        self.body()
        data=bpy.data.armatures.new('Wingfolk')
        rig=self.rig=bpy.data.objects.new('Wingfolk',data)
        self.root.users_collection[0].objects.link(rig)
        rig.parent=self.root
        rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(key,parent,a,b):
            ob=data.edit_bones.new(key)
            ob.head,ob.tail=V(a)*self.unit,V(b)*self.unit
            self.points[key]=V(a)
            if parent:ob.parent=data.edit_bones[parent]
        bone('root',None,(0,0,0),(0,0,60))
        bone('hips','root',(0,0,456),(0,0,521))
        bone('spine','hips',(0,0,521),(0,0,605))
        bone('chest','spine',(0,0,605),(0,0,709))
        bone('neck','chest',(0,0,709),(0,0,756))
        bone('head','neck',(0,0,756),(0,0,839))
        self.wings={}
        for s,d in SIDES:
            side='Left ' if s>0 else 'Right '
            bone('feel'+d,'head',(s*24,-32,822),(s*67,-36,872))
            bone('sensor'+d,'feel'+d,(s*67,-36,872),(s*93,-44,868))
            for j,label in enumerate(LABELS):
                name=side+label
                path=self.paths[name]
                keys=[part+d for part in (('fore_root','fore_mid','fore_tip') if not j else
                                          ('hind_root','hind_mid','hind_tip'))]
                self.wings[name]=keys
                for i,key in enumerate(keys):bone(key,keys[i-1] if i else 'chest',path[i],path[i+1])
            wrist=(153,154,133,153)[k]
            foot=(55,55,49,56)[k]
            a=(s*89,0,679)
            b=(s*(116 if k==2 else 124),-2,564)
            c=(s*wrist,-24 if k==2 else -18,451 if k==2 else 425)
            bone('shoulder'+d,'chest',(s*32,0,694),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,V(c)+V((s*4,-5,-69)))
            bone('thigh'+d,'hips',(s*47,2,452),(s*(foot-2),-12,252))
            bone('shin'+d,'thigh'+d,(s*(foot-2),-12,252),(s*foot,1,55))
            bone('foot'+d,'shin'+d,(s*foot,1,55),(s*(foot+5),-58,18))
            bone('toe'+d,'foot'+d,(s*(foot+5),-58,18),(s*(foot+8),-92,12))
            if k==0:
                z=548-13*s
                bone('glove'+d,'chest',(s*35,-143,z),(s*35,-143,z-101))
        for i,key in enumerate(HEM):
            u=i*tau/8
            bone(key,'hips',(87*sin(u),-73*cos(u),517),(124*sin(u),-102*cos(u),321))
            bone('edge_'+key,key,(124*sin(u),-102*cos(u),321),(142*sin(u),-118*cos(u),176))
        bone('hair','head',(0,48,805),(0,95,708))
        if k==3:
            bone('sash','hips',(82,-65,523),(112,-101,324))
            bone('cape','chest',(-42,0,710),(-165,0,609))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in data.bones}
        self.bind()
        rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R' if name.startswith('Right ') or x<0 else '.L'
        if name in self.paths:
            pts=self.paths[name]
            return chain(self.wings[name],(pts[0].z-z)*3/(pts[0].z-pts[3].z)-.5)
        if name.endswith('bound slot'):return {'chest':1}
        if name.endswith('feelers'):return chain(['head','feel'+d,'sensor'+d],(abs(x)-19)/36)
        if name in ('Hood braid','Wrapped knot','Hat band and trailing ribbons'):
            return mix('head','hair',ease((795-z)/95))
        if name=='Neck':return chain(['chest','neck','head'],(z-707)/28)
        if name.endswith(('Cheeks and nose bridge','Smile and eyes',' ear','Curled crown','Felt hat','chin tie')):
            return {'head':1}
        if name.endswith(MITS):return {'glove'+d:1}
        if name.endswith('keeper cord'):return mix('chest','glove'+d,(615-z)/(80 if d=='.L' else 54))
        if name=='Sash knot and tails':return mix('hips','sash',ease((526-z)/70))
        if name=='Storm flap':return mix('chest','cape',ease((abs(x)-41)/82))
        if name.endswith(('quilted knee','breech seam','ribbed gaiter','fleece and lacing',LOWER,
                          'boot and bindings','ribbed stocking','ankle boot','knotted laces',
                          'rolled trouser','ribbed sock','deck boot')):
            if z>=310:return mix('hips','thigh'+d,ease((465-z)/86)*ease(abs(x)/22))
            if z<143:
                ankle=ease((z-46)/61)
                toe=(1-ankle)*ease((-y-57)/28)
                return {k:v for k,v in (('foot'+d,1-ankle-toe),('toe'+d,toe),
                                       ('shin'+d,ankle)) if v>0}
            return mix('shin'+d,'thigh'+d,ease((z-206)/92))
        if name.endswith(('fingers','hand')):return {'hand'+d:1}
        if (name==UPPER and self.sleeve) or name.endswith(('festival sleeve','wrist flower','cuff piping','storm cuff')):
            if z>607:return mix('chest','upper_arm'+d,ease((682-z)/62))
            if z<522:return mix('forearm'+d,'hand'+d,ease((self.points['hand'+d].z+17-z)/34))
            return mix('forearm'+d,'upper_arm'+d,ease((z-522)/85))
        if name.endswith(CLOTH) and z<517:
            t=atan2(x,-y)*8/tau%8
            j=floor(t)
            q=t-j
            low=ease((356-z)/97)
            reach=ease((517-z)/69)
            out={'hips':1-reach}
            for h,w in ((HEM[j%8],1-q),(HEM[(j+1)%8],q)):
                out[h]=reach*w*(1-low)
                out['edge_'+h]=reach*w*low
            return {key:v for key,v in out.items() if v>0}
        if name=='Dropped hood':return {'chest':1}
        return chain(['hips','spine','chest'],(z-507)/91)

    def arms(self,pose,s,d,gait,run,work,t,saddle,bend,jump):
        p=(t+(.5 if s<0 else 0))*tau
        upper=rot(x=((15 if run else 10)*cos(p) if gait else 1.6*sin(p))-31*saddle-50*jump,
                  y=-s*(13+10*saddle+16*bend+42*jump))
        lower=rot(x=-((20 if run else 8)+4*sin(p)+27*saddle+8*bend))
        palm=rot(x=4*sin(p-.51))
        if self.k==2 and work:
            # From the outside bring the hand to the first brass button.
            phase=pulse(t,.05 if s>0 else .18,.44 if s>0 else .54,.67,.95)
            chain_points={'thigh'+d:self.points['upper_arm'+d],
                          'shin'+d:self.points['forearm'+d],'foot'+d:self.points['hand'+d]}
            tip=V((s*140,-104,524))
            a,b,c=Fox.leg(SimpleNamespace(points=chain_points),d,V((0,0,0)),tip,V((s*1,-.38,-.55)))
            r=V((-2*s,-5,-89)).rotation_difference(V((s*60,-79,552))-tip)
            upper=rot(x=-33*sin(pi*phase))@upper.slerp(a,phase)
            lower=lower.slerp(b,phase)
            palm=palm.slerp(c@r,phase)
        if self.k==0:
            action=t if work else 0
            phase=ease((action-(.03 if s>0 else .24))/.26)
            draw=ease((action-(.08 if s>0 else .29))/.23)
            slide=ease((action-(.33 if s>0 else .54))/.19)
            settle=ease((action-.76)/.24)
            r=rot(x=-22+15*settle,y=-s*(7+5*settle))
            q=rot(x=-47+39*settle)
            target=rot(x=-24+16*settle)
            upper=upper.slerp(r,phase)
            lower=lower.slerp(q,phase)
            palm=palm.slerp((r@q).inverted()@target,phase)
            base=self.points['upper_arm'+d]
            elbow=self.points['forearm'+d]
            wrist=self.points['hand'+d]
            axis=upper@lower@palm
            grip=base+upper@(elbow-base)+upper@lower@(wrist-elbow)
            origin=self.points['glove'+d]
            # Pass the opening below all fingertips, then pull it up the hand.
            cuff=grip+axis@V((-s*2,-7,-94*(1-slide)+3))
            swing=sin(pi*draw)
            location=origin.lerp(cuff,draw)+V((0,-101*swing,-47*swing))
            pose['glove'+d]=rot(x=2*sin(p-.37)-(49 if run else 24 if gait or self.rig.animation_data.action.name=='turn' else 1),y=s*1.6*cos(p)).slerp(axis,draw)
            if work:
                name='glove'+d
                hand=self.rig.pose.bones[name]
                hand.location=self.rest[name].inverted()@((location-origin)*self.unit)
                hand.keyframe_insert('location',frame=round(t*64),group=name)
        pose['upper_arm'+d],pose['forearm'+d],pose['hand'+d]=upper,lower,palm

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        k=self.k
        gait=clip in ('run-loop','walk-loop')
        run=clip=='run-loop'
        turn=clip=='turn'
        pivot=ease(t) if turn else 0
        buckle=pulse(t,.04,.42,.69,.97) if k==2 and work else 0
        saddle=pulse(t,.02,.43,.75,1.) if k==1 and work else 0
        hop=k==3 and work
        bend=(pulse(t,0,.24,.25,.4)+.48*pulse(t,.68,.78,.79,1.)) if hop else 0
        jump=sin(pi*min(1,max(0,(t-.4)/.28))) if hop else 0
        wear=(pulse(t,.03,.24,.69,.93) if k==0 and work else 0)
        lean=(7 if run else 3 if gait else 1.25)+7*saddle+22*bend-2*jump+5*wear
        yaw=90*pivot
        twist=sin(p)*(2.2 if run else 1.3)*(1-saddle)
        delta=V((0,0,-6+1.6*sin(p)))
        if gait:
            delta.x=6*cos(p)
            delta.z-=(21 if run else 14)+4*cos(2*p)
        if turn:delta.z-=14*sin(pi*pivot)**2
        delta.z+=-91*saddle-84*bend+105*jump
        delta.y=23*bend
        pose={'hips':rot(z=yaw),'spine':rot(x=.5*lean,z=.42*twist),
              'chest':rot(x=.5*lean,z=.58*twist),'neck':rot(x=-.35*lean,z=sin(p)),
              'head':rot(x=-.47*lean+2*cos(p)+15*wear+12*buckle-12*jump,z=4*sin(p)+9*sin(pi*pivot)),
              'hair':rot(x=2*sin(p-.64)+5*jump,y=3*cos(p-.24))}
        for s,d in SIDES:
            u=(t+(.5 if s<0 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            angle=0
            if gait:
                span=68 if run else 45
                stop=.45 if run else .58
                if u<stop:end.y+=span*(2*u/stop-1)
                else:
                    flight=(u-stop)/(1-stop)
                    end.y+=span*cos(pi*flight)
                    end.z+=(52 if run else 31)*sin(pi*flight)**2
            if turn:
                step=min(1.,max(0.,2*pivot-(0 if s==1 else 1)))
                angle=90*ease(step)-yaw
                end.x+=s*26*sin(pi*pivot)**2
                end=rot(z=.66*angle)@end
                end.z+=37*sin(pi*step)**2
            end+=V((s*(82*saddle+9*jump),-73*saddle+31*jump,41*saddle+128*jump))
            a,b,c=self.leg(d,delta,end,V((s*(.12+.65*saddle+.15*bend),-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=a,b,c@rot(z=.6*angle)
            self.arms(pose,s,d,gait,run,work,t,saddle,bend,jump)
            pose['feel'+d]=rot(x=3*sin(q-.27)+8*jump,z=s*1.6*sin(q))
            pose['sensor'+d]=rot(x=5*sin(q-.71)+6*jump,y=3*sin(q-.51))
            for j,prefix in enumerate(('fore','hind')):
                h=t-.037*j
                flick=pulse(h,.31,.36,.38,.48) if clip=='idle-loop' else 0
                flutter=sin((h-.06)*tau*2) if gait else 0
                fan=pulse(h,.25,.43,.52,.78) if hop else 0
                reach=(4+2*flutter+5*flick+45*buckle+61*fan)*(1-.33*j)*(1-saddle)
                pose[prefix+'_root'+d]=rot(x=7+1.7*flutter-5*saddle+9*fan,y=-s*reach)
                pose[prefix+'_mid'+d]=rot(x=1.5*sin(p-.4)+3*flick,y=-s*(1+.8*flutter)*(1-saddle))
                pose[prefix+'_tip'+d]=rot(x=1.7*sin(p-.87)+5*fan,y=-s*1.3*sin(p-.56))
        for i,key in enumerate(HEM):
            u=i*tau/8
            f=cos(u)
            side=sin(u)
            spread=(28 if run and k==0 else 25 if run and k in (1,3) else 19 if run else 19 if k==0 and (gait or turn) else 12 if gait or turn else 4)+saddle*(75 if f>0 else 21)+32*bend+17*jump
            pose[key]=rot(x=-spread*f+1.6*sin(p-.4-u),y=-side*(6+4*gait+60*saddle+12*bend+14*jump))
            pose['edge_'+key]=rot(x=-f*(2+1.7*sin(p-.67)),y=-side*(1.6+1.2*sin(p-.92)))
        if k==3:
            pose['sash']=rot(x=-12-10*gait+2*sin(p-.2)-29*bend-23*jump,y=-9-4*jump)
            pose['cape']=rot(y=8+2*sin(p-.49)+9*bend+33*jump)
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Orchard(plate)
        rig.animate()
        rig.save()
