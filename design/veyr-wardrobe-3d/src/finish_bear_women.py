"""Motion copies of the four original Bearfolk women's studies.

Blender in background mode. The detailed studies stay intact. Retain the
artist's stripe boundaries and anchors for the four plate-specific actions.
"""
from pathlib import Path
from math import sin, cos, exp, pi, tau, sqrt
import sys
import bpy
import bmesh
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from finish_vixens import resample
from surface import prepare


# Metres per original pattern unit, shoulder, elbow, wrist, hip half-width,
# knee, ankle, garment waist, tail root and catalogue action.
CUT={
    '811':(2.16/905,(125,0,709),(177,6,589),(202,-25,476),65,89,97,568,394,'catch'),
    '821':(2.028/906,(121,1,694),(154,2,589),(196,-24,454),56,73,91,546,432,'haul'),
    '831':(2.035/885,(127,5,704),(161,7,593),(186,-26,478),61,75,82,528,494,'press'),
    '841':(2.12/906,(130,0,706),(163,-7,592),(187,-24,478),69,87,98,539,439,'address')
}


def pulse(t,start,stop,end,finish):
    return ease((t-start)/(stop-start))-ease((t-end)/(finish-end))


def reduce(parts,unit):
    bpy.ops.object.select_all(action='DESELECT')
    scores={}
    budget=17400
    for obj in parts:
        name=obj.name.lower()
        if name=='striped apron':
            # Six columns per red or cream stripe on the source cloth.
            resample(obj,list(range(0,133,3)),[0,2,5,9,13,16,19,21,22],133)
            budget-=len(obj.data.loop_triangles)
            continue
        mesh=bmesh.new()
        mesh.from_mesh(obj.data)
        small=[]
        for vertex in mesh.verts:
            if vertex.tag:continue
            group=[vertex]
            vertex.tag=True
            for v in group:
                for edge in v.link_edges:
                    neighbour=edge.other_vert(v)
                    if neighbour.tag:continue
                    neighbour.tag=True
                    group.append(neighbour)
            if 'eye' not in name and max((v.co-vertex.co).length for v in group)<7.4*unit:
                small.extend(group)
        if small:bmesh.ops.delete(mesh,geom=small,context='VERTS')
        mesh.to_mesh(obj.data)
        mesh.free()
        obj.data.update()
        weight=1.
        if any(x in name for x in ('eyes','paw','head','muzzle','leg','sleeve','trousers','coat skirt','gusset','shoulder web','body')):
            weight=1.48
        if any(x in name for x in ('woven brim','boot','apron','short back skirt','mantle')):
            weight=1.15
        if any(x in name for x in ('clasp','gilt','flor','flower','cuff','turn','sash','hatband','belt','embroidery','interlaced hem')):
            weight=.69
        scores[obj]=weight*len(obj.data.loop_triangles)**.78
    total=sum(scores.values())
    for obj,score in scores.items():
        bpy.context.view_layer.objects.active=obj
        mod=obj.modifiers.new('Close range','DECIMATE')
        mod.ratio=min(1.,budget*score/total/len(obj.data.loop_triangles))
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.data.validate()
        obj.data.update()
        assert obj.data.polygons,obj.name
    count=sum(len(obj.data.loop_triangles) for obj in parts)
    print('TRIANGLES',count,flush=True)
    if count>18000:raise ValueError('Close-range triangle budget exceeded')


class Matron(Bear):
    """Reuse the clip sampler, leg solver, twist weights and rigid metal rule."""
    def __init__(self,plate):
        self.plate=plate
        self.unit,shoulder,elbow,wrist,hip,knee_x,self.stance,self.waist,tail,self.verb=CUT[plate]
        self.shoulder,self.elbow,self.wrist=shoulder[2],elbow[2],wrist[2]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        reduce(self.parts,self.unit)
        self.fit()
        prepare(self.parts)
        arm=bpy.data.armatures.new('Rimewake')
        self.rig=bpy.data.objects.new('Rimewake',arm)
        self.rig['motion_owner']='baked'
        root.users_collection[0].objects.link(self.rig)
        self.rig.parent=root
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,70))
        bone('hips','root',(0,0,461),(0,0,522))
        bone('spine','hips',(0,0,522),(0,0,610))
        bone('chest','spine',(0,0,610),(0,0,710))
        bone('neck','chest',(0,0,710),(0,-2,770))
        bone('head','neck',(0,-2,770),(0,0,856))
        bone('Seat','hips',(0,18,408),(0,18,438))
        for s,d in SIDES:
            a,b,c=[V((s*pt[0],*pt[1:])) for pt in (shoulder,elbow,wrist)]
            bone('shoulder'+d,'chest',(s*29,0,704),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*10,-13,-97)))
            grip=c+V((s*6,-12,-56))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(knee_x),-5,272)
            ankle=(s*self.stance,0,54)
            bone('thigh'+d,'hips',(s*hip,2,458),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-56,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-56,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*53,-8,849),(s*62,-9,893))
            if plate=='821':
                bone('vent'+d,'upper_arm'+d,(s*124,-28,582),(s*114,-40,686))
            if plate=='831':
                bone('gather'+d,'forearm'+d,(s*175,-11,530),(s*185,-24,491))
        bone('tail','hips',(0,99,tail),(0,128,tail-44))
        bone('front','hips',(0,-94,self.waist),(0,-155,132))
        bone('rear','hips',(0,94,self.waist),(0,154,132))
        bone('train','rear',(0,138,311),(0,151,121))
        if plate=='811':
            bone('web','chest',(0,-131,630),(0,-109,712))
            bone('quilt','chest',(0,0,744),(0,0,763))
            bone('line','chest',(0,129,652),(0,192,652))
        if plate=='831':
            bone('knot','head',(0,95,789),(0,117,681))
        if plate in ('831','841'):
            v=1 if plate=='831' else -1
            bone('sash','front',(56*v,-117,539),(91*v,-134,296))
        if plate=='841':
            bone('mantle','chest',(-94,-4,761),(-210,-9,579))
            bone('bell','chest',(-55,-141,714),(-55,-141,667))
            bone('clapper','bell',(-55,-141,701),(-55,-141,661))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def fit(self):
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                s=-1 if name.startswith('Right') else 1
                if any(a in name for a in ('boot','clog','stacked heel')) and z<2:
                    z=0
                elif self.plate=='811':
                    if 'snow trousers' in name or name=='Padded seat':
                        ease_in=ease((z-183)/100)
                        x*=1-.16*ease_in
                        y*=1-.24*ease_in
                    elif name in ('Front apron','Large front patch pocket','Side panels','Short back skirt') or 'gores' in name:
                        f=ease((554-z)/153)
                        x*=1+.055*f
                        if y<0:y*=1+.17*f
                    elif 'storm sleeve' in name:
                        f=ease((z-642)/83)
                        x+=(s*123-x)*.12*f
                        y*=1-.16*f
                        z-=11*f
                    elif name=='Broad padded shoulders and body':
                        f=ease((z-593)/39)
                        x*=1-.035*f
                        y*=1-.043*f
                        z-=5*ease((z-694)/49)
                    elif name=='Integral fur lined hood':
                        x*=.94
                    elif name=='Shoulder webbing':
                        x+=2*ease((z-700)/60)*(1 if x>0 else -1)
                    else:continue
                elif self.plate=='821':
                    if name=='Wide belt and sun buckle':
                        x*=1.05
                        y*=1.055
                    elif 'riding breeches' in name or name=='Breeches and saddle seat':
                        f=ease((z-192)/65)
                        x*=1-.13*f
                        y*=1-.21*f
                    elif any(a in name for a in ('flaring coat skirt','raised cornflowers','Two skirt clasps','Short front lining')):
                        f=ease((540-z)/102)
                        x*=1+.105*f
                        y*=1+.12*f
                    elif 'round ear' in name:
                        x+=(s*58-x)*.12
                        y*=.84
                    else:continue
                elif self.plate=='831':
                    if 'leg' in name:
                        f=ease((z-65)/78)
                        x*=1-.075*f
                        y*=1-.12*f
                    elif name in ('Gathered brown skirt','Striped apron','Sash ends and fringes'):
                        f=ease((510-z)/155)
                        x*=1+.035*f
                        y*=1+.08*f
                        if name=='Striped apron':y-=7*f
                    elif 'paw' in name:
                        # Broaden the palm against the work plane, keeping the
                        # base of the thumb free to rotate under the cuff.
                        n=(s*x-186-(y+26))/sqrt(2)
                        tip=ease((446-z)/58)
                        # Curl the fingers slightly into the palm. A broad
                        # flattened patch under every digit carries the load.
                        inward=30*tip
                        m=n-inward
                        if m<-11:
                            m+=(-20+.01*(m+20)-m)*ease((-m-11)/6)
                        shift=(m-n)/sqrt(2)
                        x+=s*shift
                        y-=shift
                    else:continue
                elif self.plate=='841':
                    if name in ('Asymmetric aubergine mantle','Cream magnolias in relief'):
                        f=ease((-x-54)/83)
                        x-=16*f
                        y*=1+.14*f
                        z+=5*f
                    elif name in ('Full length pleated coat','Interlaced hem','Five paw-wide clasps','Woven sash falls'):
                        f=ease((537-z)/193)
                        x*=1+.17*f
                        y*=1+.18*f
                    elif 'underarm silk' in name:
                        z+=35*ease((684-z)/89)
                        x-=s*10
                        y*=.90
                    elif 'dress boot' in name:
                        f=ease((z-91)/69)
                        x+=(s*89-x)*.14*f
                        y*=1-.21*f
                    elif 'flared sleeve' in name or 'cuff embroidery' in name:
                        x+=(s*178-x)*.05
                        y*=.92
                    else:continue
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if 'rounded ear' in name.lower() or 'round ear' in name:return {'ear'+d:1.}
        if name=='Nape knot':return mix('head','knot',ease((786-z)/39))
        if 'head' in name:return chain(['chest','neck','head'],(z-702)/36)
        if any(t in name for t in ('ruff','Muzzle','eyes','Eyes','brows','Healed brow cut','crown','brim','hatband','kerchief','Gold flowers')):
            return {'head':1.}
        if 'tail' in name:return {'tail':1.}
        if 'paw' in name and 'clasps' not in name:
            if self.plate=='831':return mix('hand'+d,'forearm'+d,ease((z-462)/36))
            return super().weights('paw',p)
        if 'boot' in name or 'heel' in name or 'clog' in name:
            if z<39:return mix('foot'+d,'toe'+d,ease((-y-52)/30))
            return mix('foot'+d,'shin'+d,ease((z-44)/50))
        if any(q in name for q in ('snow trousers','riding breeches',' leg')):
            if z>=376:return mix('hips','thigh'+d,ease((490-z)/107))
            if z<99:return mix('foot'+d,'shin'+d,ease((z-44)/50))
            return mix('shin'+d,'thigh'+d,ease((z-239)/68))
        if 'gusset stud' in name:return {'upper_arm'+d:1.}
        if 'ventilation gusset' in name:
            opening=ease((z-593)/31)*ease((691-z)/36)*ease((138-abs(x))/32)
            return mix('upper_arm'+d,'vent'+d,opening)
        if 'storm sleeve' in name and z>620:
            return mix('chest','upper_arm'+d,ease((712-z)/92))
        if 'work sleeve' in name and 540<z<611:
            return mix('forearm'+d,'upper_arm'+d,ease((z-540)/34))
        if 'baker sleeve' in name and z<563:
            return mix('forearm'+d,'gather'+d,ease((568-z)/44))
        if 'cuff' in name:return {'forearm'+d:1.}
        if 'underarm silk' in name:return {'chest':1.}
        if 'sleeve' in name:
            return super().weights('sleeve',p)
        if 'seat' in name or 'belt' in name or 'waist wrap' in name or 'mustard sash' in name:return {'hips':1.}
        if name in ('Brass rescue ring','Back load tab','Integral fur lined hood'):return {'chest':1.}
        if name in ('Shoulder webbing','Broad padded shoulders and body','Front buckle and breast tab','Laced bib and drawcords'):
            if z<621:return mix('spine','chest',ease((z-562)/59))
            crown=ease((z-704)/47)*ease((abs(x)-54)/39)
            strap=ease((5-y)/75)*ease((z-621)/37)*ease((748-z)/47)
            if name=='Broad padded shoulders and body':
                strap*=exp(-((abs(x)-(.84*(z-640)+18))/33)**2)
            return {'chest':1-max(crown,strap),'quilt':crown,'web':strap} if crown*strap==0 else {
                'chest':(1-crown)*(1-strap),'quilt':crown,'web':strap*(1-crown)}
        if name in ('Asymmetric aubergine mantle','Cream magnolias in relief'):
            return mix('chest','mantle',ease((-x-53)/88)*ease((778-z)/98))
        if name in ('Cast shoulder pin','Suspension ring','Turned collar and blue vines'):return {'chest':1.}
        if name=='Hollow presentation bell':return {'bell':1.}
        if name=='Hanging clapper':return {'clapper':1.}
        if name in ('Sash ends and fringes','Woven sash falls'):return mix('hips','sash',ease((537-z)/91))
        if z<self.waist and any(a in name for a in ('apron','gores','skirt','Side panels','patch pocket','cornflowers','lining',
                                                'pleated coat','paw-wide clasps','Interlaced hem')):
            f=ease((self.waist-z)/110)
            front=ease((74-y)/148)
            hem=ease((348-z)/158)
            w={'hips':1-f,'front':f*front,'rear':f*(1-front)*(1-hem),'train':f*(1-front)*hem}
            return {k:v for k,v in w.items() if v>0}
        return chain(['hips','spine','chest'],(z-522)/58)

    def reach(self,pose,d,delta,target,pole,wrist,amount):
        """Two-link solver in chest space, with a world-space palm target."""
        shoulder,elbow,hand=[self.points[k+d] for k in ('upper_arm','forearm','hand')]
        a,b=self.points['spine'],self.points['chest']
        basis=pose['spine']@pose['chest']
        start=delta+a+pose['spine']@(b-a)+basis@(shoulder-b)
        direction=basis.inverted()@(target-start)
        u,v=(elbow-shoulder).length,(hand-elbow).length
        r=min(direction.length,u+v-.01)
        axis=direction.normalized()
        along=(r*r+u*u-v*v)/(2*r)
        bend=(pole-axis*pole.dot(axis)).normalized()
        centre=axis*along+bend*sqrt(max(0,u*u-along*along))
        top=(elbow-shoulder).rotation_difference(centre)
        low=(hand-elbow).rotation_difference(axis*r-centre)
        for part,q in [('upper_arm',top),('forearm',top.inverted()@low),('hand',(basis@low).inverted()@wrist)]:
            pose[part+d]=pose[part+d].slerp(q,amount)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        catch=work and self.plate=='811'
        haul=work and self.plate=='821'
        press=work and self.plate=='831'
        address=work and self.plate=='841'
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau
        load=pulse(t,.24,.335,.73,.96) if catch else 0
        brace=pulse(t,.05,.255,.83,.98) if catch else 0
        prepare=pulse(t,.0,.35,.72,1) if press else 0
        knead=pulse(t,.29,.45,.58,.77) if press else 0
        salute=pulse(t,.0,.39,.61,.92) if address else 0
        angle=90*ease(t) if turn else 0
        lean=(12 if run else 5 if gait else 1.5)-19*load+9*brace+19*prepare+5*float(haul)
        sway=(4 if run else 2)*sin(p)
        if catch or press:sway=0
        delta=V((0,0,-5+(0 if press or catch else 1.4*sin(p))))
        if gait:
            delta.x=12*cos(p)
            delta.z-=(21 if run else 13)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=9*sin(p)
            delta.z-=17*sin(pi*t)**2
        delta.z-=24*brace+14*load+44*prepare+13*knead
        delta.y+=24*load+10*prepare
        delta.x-=9*salute
        breath=0 if press or catch else .89*sin(p)
        pose={'hips':rot(z=angle),
              'spine':rot(x=.54*lean+.5*breath,z=sway*.45),
              'chest':rot(x=.46*lean+.5*breath,z=sway*.55),
              'neck':rot(x=-.31*lean+breath,z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+7*prepare+6*load,z=(7 if turn else 3)*sin(p)-6*salute)}
        shift={}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                contact=.42 if run else .60
                span=(95 if run else 69) if self.plate=='811' else (84 if run else 55)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 27)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*t-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-angle
                end=rot(z=foot_angle)@end
                end.z+=27*sin(pi*phase)**2
            if catch and s<0:
                end.y-=31*brace
                end.z+=27*sin(pi*brace)**2
            a,b,c=self.leg(d,delta,end,V((s*.19,-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if run else 11)*cos(q) if gait else 1.4*sin(q)
            bend=(20 if run else 6)+(4 if gait else 1.2)*sin(q)
            spread=7 if self.plate!='841' else 3
            roll=3*sin(q-.15)
            if self.plate=='841' and s<0:
                swing*=.63
                bend*=.69
            pose['shoulder'+d]=Q()
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            pose['ear'+d]=rot(x=sin(q-.61),y=s*(1.4*sin(p-.43)+3*load),z=s*cos(q))
            if catch:
                self.reach(pose,d,delta,V((s*119,-184+43*load,577+11*load)),
                           V((s*.75,.67,-.3)),rot(x=-66,y=s*21),brace)
            if haul:
                high=cos(q)
                self.reach(pose,d,delta,V((s*69,-187+21*sin(q),648+77*high)),
                           V((s*.81,.27,-.88)),rot(x=-12,y=67*s),1)
            if press:
                self.reach(pose,d,delta,V((s*153,-190+122*(1-ease((prepare-.52)/.48)),496-38*knead+53*sin(pi*prepare))),
                           V((s*.74,.36,-.65)),rot(x=-90,y=-s*90)@rot(z=s*45),prepare)
            if address and s>0:
                self.reach(pose,d,delta,V((5,-168,611)),V((.82,.38,-1.1)),
                           rot(y=84,z=9),salute)
                pose['upper_arm.L']=rot(x=-11*sin(pi*salute))@pose['upper_arm.L']
            if self.plate=='821':
                high=.5+.5*cos(q) if haul else 0
                shift['vent'+d]=V((-s*(2+16*high),-5*high,0))
            if self.plate=='831':
                axis=(self.points['forearm'+d]-self.points['hand'+d]).normalized()
                shift['gather'+d]=axis*(13*knead)
        front=(22 if run else 16 if gait else 10 if turn else 4)+21*brace+5*prepare
        back=7 if run else 5 if gait or turn else 2
        pose['front']=rot(x=-front+1.6*sin(p-.41))
        pose['rear']=rot(x=back+1.2*sin(p-.72))
        pose['train']=rot(x=1.6*sin(p-1.11),y=1.3*cos(p-.63))
        pose['tail']=rot(x=1.4*sin(p-.62),y=2*cos(p-.67))
        if self.plate=='811':
            shift['web']=V((0,6.5*load,0))
            shift['quilt']=V((0,0,-7.2*load))
        if self.plate=='831':
            pose['knot']=rot(x=2*sin(p-.77)+4*prepare,y=3*cos(p-.82))
        if self.plate in ('831','841'):
            pose['sash']=rot(x=-1.9+2.6*sin(p-.55),y=2*cos(p-.41))
        if self.plate=='841':
            pose['mantle']=rot(x=.45*pose['upper_arm.R'].to_euler().x*180/pi,y=1.7)
            swing=14*sin(2*p-.6)*sin(pi*t)**2 if address else (8 if run else 4)*sin(p-.67)
            pose['bell']=rot(y=swing)
            pose['clapper']=rot(y=2.3*sin((2 if address else 1)*p-1.15))
        self.shift=shift
        return delta,pose

    def animate(self):
        super().animate()
        if self.plate=='841':return
        for action in bpy.data.actions:
            duration=round(action.frame_range[1])
            self.rig.animation_data.action=action
            self.rig.animation_data.action_slot=action.slots[0]
            for frame in range(duration+1):
                self.motion(action.name,frame/duration)
                for name,offset in self.shift.items():
                    joint=self.rig.pose.bones[name]
                    joint.location=self.rest[name].inverted()@(offset*self.unit)
                    joint.keyframe_insert('location',frame=frame,group=name)
            self.rig.animation_data.action=None
            for joint in self.rig.pose.bones:joint.matrix_basis.identity()


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Matron(plate)
        wearer.animate()
        wearer.save()
