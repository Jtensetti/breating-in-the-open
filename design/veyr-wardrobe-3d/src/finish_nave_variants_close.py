"""Motion fitting for two Dry Nave male variants. Retains the base material assignments.
The coat/flap movement and bead pendulum response are baked at 30 Hz.
"""
import sys,bpy
from pathlib import Path
from math import sin,cos,tau,pi,sqrt,atan2
from mathutils import Vector as V,Quaternion as Q
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox,SIDES,rot,ease,mix,chain
FIT={'V112':(1.89/910,56,52,256,445,505,610,720,780,(98,0,700),(118,-10,557),(136,-29,444),'stairs'),
     'V212':(1.86/910,58,47,275,445,547,632,721,785,(95,0,692),(125,-12,555),(144,-34,457),'saddle')}
DUR={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36}
@lru_cache(None)
def spring(clip,n):
    x,v=0.,0.;out=[]
    amp={'idle-loop':.018,'walk-loop':.085,'run-loop':.13,'turn':.10}.get(clip,.14)
    for k in range(13*n*4+1):
        if k>=12*n*4 and k%4==0:out.append(x*180/pi)
        v+=(amp*90*cos(k*tau/(4*n))-11*v-61*sin(x))/120
        x=max(-.17,min(.17,x+v/120))
    return out
class Variant(Fox):
    def __init__(self,id):
        self.plate=id;self.doc=id=='V112'
        self.unit,self.stance,self.hipx,self.knee,self.hip,self.waist,self.chest,self.neck,self.head,a,b,c,self.verb=FIT[id]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(id+'.blend')),load_ui=False,use_scripts=False)
        self.root=bpy.data.objects[id];self.parts=list(self.root.children)
        # Preserve panel topology, alpha/material boundaries and original facing silhouette.
        for ob in self.parts:
            name=ob.name
            # Use section-specific targets rather than blanket decimation.
            # Keep facial apertures, alpha seams, layered panels and joint-ring
            # correspondence. Reduce dense embroidery islands and repeated wraps.
            if self.doc:
                if name in ('Carved mask','Nape and speckled head'):ratio=.10
                elif name in ('Mask seat','Azure sockets','Red sweep'):ratio=.19
                elif name.endswith(('turquoise waistcoat','turquoise shoulder')):ratio=.29
                elif name.endswith('turquoise pockets'):ratio=.22
                elif name.endswith(('front zip','back zip')):ratio=.20
                elif name.endswith(('wash boot','upper arm')):ratio=.22
                elif name.endswith(('front skirt','side gusset')) or name=='Pointed front overlap':ratio=.43
                elif name=='Rear skirt':ratio=.26
                elif name in ('Rolled hood','White wrap coat'):ratio=.33
                elif name=='Hood point':ratio=.24
                elif name.endswith(('hand','trouser','gauntlet')) or name=='Seat':ratio=.5
                else:ratio=.24
            else:
                if name.endswith('saddle skirt'):ratio=.33
                elif name.endswith('leg wraps'):ratio=.21
                elif name.endswith(('gold scrolls','sleeve braid','fur tips')) or name in ('Gold tree','Breast embroidery'):ratio=.10
                elif name.endswith('turquoise drops'):ratio=.26
                elif name=='Raised collar':ratio=.48
                elif name in ('Diagonal closure','Back tab'):ratio=.30
                elif name in ('Nape','Night crown','Freckles','Face lining','Porcelain','Brow ridges','Embroidered cap','Fur brim') or 'lens' in name or 'ear' in name:ratio=.25
                elif name.endswith(('boot','hand')):ratio=.48
                elif name=='Crimson doublet':ratio=1
                else:ratio=.5
            if ratio<1:
                bpy.context.view_layer.objects.active=ob;mod=ob.modifiers.new('Close mesh reduction','DECIMATE');mod.ratio=ratio
                bpy.ops.object.modifier_apply(modifier=mod.name);ob.data.validate();ob.data.update()
        arm=bpy.data.armatures.new('Dry Nave variant');self.rig=bpy.data.objects.new('Dry Nave variant',arm)
        self.root.users_collection[0].objects.link(self.rig);self.rig.parent=self.root;self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig;bpy.ops.object.mode_set(mode='EDIT');self.points={}
        def bone(n,parent,p,q):
            j=arm.edit_bones.new(n);j.head=V(p)*self.unit;j.tail=V(q)*self.unit
            if parent:j.parent=arm.edit_bones[parent]
            self.points[n]=V(p)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,0,self.hip),(0,0,self.waist))
        bone('spine','hips',(0,0,self.waist),(0,0,self.chest))
        bone('chest','spine',(0,0,self.chest),(0,0,self.neck))
        bone('neck','chest',(0,0,self.neck),(0,0,self.head))
        bone('head','neck',(0,0,self.head),(0,0,self.head+75))
        bone('nape','chest',(0,54,736),(0,82,675))
        for s,d in SIDES:
            p,q,r=[(s*x,y,z) for x,y,z in (a,b,c)]
            bone('shoulder'+d,'chest',(s*35,0,710),p)
            bone('upper_arm'+d,'shoulder'+d,p,q);bone('forearm'+d,'upper_arm'+d,q,r);bone('hand'+d,'forearm'+d,r,(s*r[0]*s,-35,r[2]-70))
            bone('Grip'+d[1:],'hand'+d,(r[0],-43,r[2]-45),(r[0],-65,r[2]-45))
            bone('thigh'+d,'hips',(s*self.hipx,0,self.hip-8),(s*(self.stance-2),-9,self.knee))
            bone('shin'+d,'thigh'+d,(s*(self.stance-2),-9,self.knee),(s*self.stance,0,58))
            bone('foot'+d,'shin'+d,(s*self.stance,0,58),(s*(self.stance+10),-66,16));bone('toe'+d,'foot'+d,(s*(self.stance+10),-66,16),(s*(self.stance+15),-100,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-70,0))
            z=self.waist-16
            bone('front'+d,'hips',(s*53,-58,z),(s*77,-88,z-185))
            bone('hem'+d,'front'+d,(s*77,-88,z-185),(s*91,-112,z-340))
            bone('side'+d,'hips',(s*82,0,z),(s*111,0,z-185))
            bone('sidehem'+d,'side'+d,(s*111,0,z-185),(s*136,15,z-340))
            bone('rear'+d,'hips',(s*54,61,z),(s*87,101,z-185))
            bone('rearhem'+d,'rear'+d,(s*87,101,z-185),(s*100,135,z-340))
            if not self.doc:
                bone('beads'+d,'head',(s*49,-53,847),(s*53,-60,795));bone('drop'+d,'beads'+d,(s*53,-60,795),(s*49,-64,747))
        if self.doc:
            for s,d in SIDES:
                arm.edit_bones['side'+d].parent=arm.edit_bones['thigh'+d]
                arm.edit_bones['hem'+d].parent=arm.edit_bones['side'+d]
                arm.edit_bones['rearhem'+d].parent=arm.edit_bones['side'+d]
        bpy.ops.object.mode_set(mode='OBJECT');self.rest={j.name:j.matrix_local.to_quaternion() for j in arm.bones};self.fit();self.bind()
        self.rig.animation_data_create();bpy.context.scene.render.fps=30
    def fit(self):
        for ob in self.parts:
            m=ob.matrix_world.copy();inv=m.inverted();name=ob.name
            for v in ob.data.vertices:
                x,y,z=m@v.co/self.unit;s=1 if x>0 else -1
                if self.doc:
                    if name.endswith(('skirt','gusset','zip')) or name=='Pointed front overlap':
                        t=ease((self.waist-z)/210);x*=1+.14*t;y*=1+.24*t
                        f=ease((482-z)/35);x*=1+.11*f;y*=1+.25*f
                        y+=(1 if y>0 else -1)*20*f*ease(abs(y)/48)
                    if name.endswith('trouser'):
                        t=ease((self.hip-z)/150);f=ease((z-290)/95);x=s*self.stance+(x-s*self.stance)*(1-.20*t-.11*f);y*=1-.16*t-.20*f
                else:
                    if name.endswith(('saddle skirt','gold scrolls')):
                        t=ease((self.waist-z)/190);x*=1+.14*t;y*=1+.12*t
                    if name.endswith('breeches'):
                        t=ease((self.hip-z)/140);x=s*self.stance+(x-s*self.stance)*(1-.15*t);y*=1-.12*t
                    if name.endswith('turquoise drops'):
                        t=ease((840-z)/74);x*=1+.10*t;y-=4*t
                v.co=inv@(V((x,y,z))*self.unit)
    def panel(self,kind,d,z):
        f=ease((self.waist-z)/95);k=ease((self.waist-175-z)/130)
        tip={'front':'hem','side':'sidehem','rear':'rearhem'}[kind]
        return {'hips':1-f,kind+d:f*(1-k),tip+d:f*k}
    def weights(self,name,p):
        x,y,z=p;d='.L' if x>=0 else '.R';s=1 if x>=0 else -1
        if name.startswith('Right '):d='.R'
        if name.startswith('Left '):d='.L'
        if name.endswith('turquoise drops'):return mix('beads'+d,'drop'+d,ease((810-z)/43)) if not self.doc else {'head':1}
        if 'head' in name or any(k in name for k in ('crown','Mask seat','Carved mask','Red sweep','Azure sockets','Freckles','ear','Face lining','Porcelain','Brow ridges','lens','Embroidered cap','Fur brim','fur tips')):return {'head':1}
        if name=='Nape':return chain(['chest','neck','head'],(z-self.neck)/32)
        if name=='Hood point':return mix('chest','nape',ease((y-42)/35))
        if name.endswith('hand'):return {'hand'+d:1}
        if name.endswith(('gauntlet','upper arm','fitted sleeve','sleeve braid','shoulder')) and 'turquoise' not in name:
            if z<510:return {'forearm'+d:1}
            if z<620:return mix('forearm'+d,'upper_arm'+d,ease((z-520)/75))
            return mix('chest','upper_arm'+d,ease((abs(x)-58)/41))
        if name.endswith(('wash boot','trail boot','leg wraps')):
            return mix('foot'+d,'shin'+d,ease((z-65)/40))
        if name.endswith(('trouser','breeches')):
            if z>self.hip-80:return mix('hips','thigh'+d,ease((self.hip+28-z)/90))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+40)/80))
        if name=='Seat':return {'hips':1}
        if name in ('Rear skirt','Pointed front overlap') or name.endswith(('front skirt','side gusset','front zip','back zip','saddle skirt','gold scrolls')):
            if self.doc:
                if 'front skirt' in name or 'overlap' in name:kind='front'
                elif 'gusset' in name:kind='side'
                elif name=='Rear skirt':kind='rear'
                else:
                    # Teeth near the adjoining edge follow the fabric on their own side.
                    v=(483-z)/391
                    t=ease((self.waist-z)/210);f=ease((482-z)/35)
                    xr=x/((1+.14*t)*(1+.11*f))
                    yr=(y-(1 if y>0 else -1)*20*f*ease(abs(y)/48))/((1+.24*t)*(1+.25*f))
                    a=abs(atan2(xr/(83+42*v),-yr/(66+28*v)))
                    if 'front zip' in name:kind='front' if a<1.06 else 'side'
                    else:kind='side' if a<2.077 else 'rear'

                main=ease((self.waist-z)/75)
                split=ease((277-z)/105)*main
                # Bind the upper zipped seams to the same side of the wrap.
                # Below the zipper slider, independent hem bones can separate.
                w={'hips':1-main,'side'+d:main-split,{'front':'hem','side':'sidehem','rear':'rearhem'}[kind]+d:split}
                if kind in ('front','rear') and abs(x)<32:
                    c=ease(abs(x)/32)
                    w={k:v*c for k,v in w.items()};w['hips']+=1-c
                return {k:v for k,v in w.items() if v>0}
            else:
                f=ease((y+30)/100)
                front=self.panel('front',d,z);side=self.panel('side',d,z);back=self.panel('rear',d,z)
                # A continuous saddle skirt: blend between front, outside and rear.
                mid=1-abs(2*f-1);a=(1-f)*(1-mid);b=mid;c=f*(1-mid)
                w={}
                for v,r in ((front,a),(side,b),(back,c)):
                    for k,n in v.items():w[k]=w.get(k,0)+n*r
                w={k:v for k,v in sorted(w.items(),key=lambda i:i[1],reverse=True)[:4] if v>0};total=sum(w.values());return {k:v/total for k,v in w.items()}
        return chain(['hips','spine','chest'],(z-self.waist)/((self.chest-self.waist)*.55))
    def motion(self,clip,t):
        p=t*tau;act=clip.startswith('action');gait=clip in ('run-loop','walk-loop');run=clip=='run-loop';turn=clip=='turn';swing=spring(clip,DUR.get(clip,64))[round(t*DUR.get(clip,64))]
        seat=ease(min(t,1-t)/.24) if act and not self.doc else 0
        stair=ease(min(t,1-t)/.33) if act and self.doc else 0
        lean=(5 if gait else 0)+4*seat+7*stair
        delta=V((0,0,-6+2*sin(p)-125*seat))
        if gait:delta.z=-15-(10 if run else 5)*cos(2*p)
        if act and self.doc:
            q=ease((t-.14)/.65);delta.z+=100*q-14*stair;delta.y-=115*q
        yaw=90*ease(t) if turn else 0
        glance=(57*sin(tau*t))*seat if act and not self.doc else 0
        pose={'hips':rot(z=yaw),'spine':rot(lean*.53),'chest':rot(lean*.47),'neck':rot(-lean*.4,z=glance*.32),'head':rot(-lean*.4,z=glance*.68),'nape':rot(swing*.45)}
        for s,d in SIDES:
            u=(t+(0 if s>0 else .5))%1;q=u*tau;foot=self.points['foot'+d].copy()
            if gait:
                span=68 if run else 48;contact=.45 if run else .54
                if u<contact:foot.y+=span*(2*u/contact-1)
                else:
                    w=pi*(u-contact)/(1-contact);foot.y+=span*cos(w);foot.z+=(53 if run else 38)*sin(w)**2
            if turn:
                a=90*ease(max(0,min(1,2*t-(0 if s>0 else 1))));foot=rot(z=a-yaw)@foot;foot.x+=s*25*sin(pi*t)**2;foot.z+=25*sin(pi*a/90)**2
            if seat:foot.x+=s*62*seat;foot.y-=130*seat
            if act and self.doc:
                step=ease((t-(.04 if s>0 else .46))/.34);foot.z+=100*step+27*sin(pi*step)**2;foot.y-=115*step
            a,b,c=self.leg(d,delta,foot,V((s*(.22+.58*seat),-1,0)))
            if turn:c=c@rot(z=90*ease(max(0,min(1,2*t-(0 if s>0 else 1))))-yaw)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            arm=(12 if gait else 2)*cos(q)-20*seat;spread=14 if self.doc else 13
            pose['upper_arm'+d]=rot(arm,-s*(spread+16*seat));pose['forearm'+d]=rot(-8-27*seat+3*sin(q));pose['hand'+d]=rot(0,0,s*sin(q))
            lead=min(0,a.to_euler().x*180/pi);side=a.to_euler().y*180/pi
            pose['front'+d]=rot(lead*.89-3+.50*swing,y=side*.50-s*(5+17*seat+11*stair))
            pose['hem'+d]=rot(5+3*seat+.6*swing,y=-s*(4+6*stair))
            pose['side'+d]=rot(lead*.76+swing*.55,y=side*.78-s*(5+20*seat))
            pose['sidehem'+d]=rot(5+swing*.65,y=-s*(1+4*seat))
            pose['rear'+d]=rot(4+lead*.32+swing*.5,y=-s*(6+18*seat))
            pose['rearhem'+d]=rot(2+swing*.7,y=-s*(3+7*seat))
            if self.doc:
                # Each side of the coat follows its own thigh, and the back
                # hem clears the trailing boot. The open lower zips add ease.
                follow=0. if clip=='idle-loop' else -lead*.19
                pose['side'+d]=rot(follow+(.3*swing if clip=='idle-loop' else .6*swing),y=-s*(2*stair))
                pose['hem'+d]=rot((lead*.18-follow-7*stair) if clip!='idle-loop' else swing*.2,y=-s*7*stair)
                pose['sidehem'+d]=rot(4*stair+swing*.7,y=-s*17*stair)
                pose['rearhem'+d]=rot((-follow+12+(7 if run else 2)+18*stair) if clip!='idle-loop' else swing*.2,y=-s*4*stair)
                if clip=='idle-loop':
                    pose['side'+d]=a.inverted()
                    for key in ('hem','sidehem','rearhem'):pose[key+d]=rot(swing*.22)
            if not self.doc:
                pose['beads'+d]=rot(x=-2+swing*.4,y=s*3+swing*.32,z=-glance*.10)
                pose['drop'+d]=rot(x=-swing*.35,y=swing*.40)
        return delta,pose
    def animate(self):
        for name,n in list(DUR.items())+[('action_'+self.plate+'_'+self.verb,64)]:
            a=bpy.data.actions.new(name);a.use_fake_user=True;self.rig.animation_data.action=a
            for f in range(n+1):
                delta,pose=self.motion(name,f/n);hip=self.rig.pose.bones['hips'];hip.location=self.rest['hips'].inverted()@(delta*self.unit);hip.keyframe_insert('location',frame=f,group='hips')
                for k,r in pose.items():
                    q=self.rig.pose.bones[k];q.rotation_mode='QUATERNION';q.rotation_quaternion=self.rest[k].inverted()@r@self.rest[k];q.keyframe_insert('rotation_quaternion',frame=f,group=k)
            self.rig.animation_data.action=None;tr=self.rig.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,0,a)
        for q in self.rig.pose.bones:q.matrix_basis.identity()
        bpy.context.scene.frame_set(0)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in self.parts+[self.rig,self.root]:ob.select_set(True)
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'rigged'/(self.plate+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_cameras=False,export_lights=False,export_skins=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True)
if __name__=='__main__':
    for id in sys.argv[sys.argv.index('--')+1:]:Variant(id).animate()
