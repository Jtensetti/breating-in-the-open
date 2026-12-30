"""Rebuild V110's moving copy from the original metre-scale tailoring functions.

Run from the 3D directory with Blender. The saved studies are never opened for writing.
"""
from pathlib import Path
import math,sys
from math import cos,sin,pi,tau,exp
import bpy
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox,rot,mix,ease,chain,SIDES
from surface import prepare
import form
import v110 as draft

U=draft.U
STROKE=122
TURNS=5
WIRE=2.45
STEPS=50


def anchors(s):
    return V((s*161,-12,159)),V((s*161,-12,159+STROKE))


def spiral():
    path=[V(k) for k in [(0,93,371),(3,119,355),(11,145,347),(20,168,343),(27,182,339)]]
    for i in range(88):
        a=1.38-i*.105
        r=55*exp(-i*.025)
        path.append(V((6+.71*r*cos(a),211+.80*r*cos(a),290+r*sin(a))))
    return path


def mount(side,s,iron,gold,silver):
    a,b=anchors(s)
    for i,c in enumerate([a,b]):
        name='high' if i else 'low'
        form.section(side+' '+name+' strap')
        w,h,x=(75,84,68) if i else (58,69,81)
        draft.shape([(-10,w-2,h-2),(-7,w+3,h+3),(7,w+3,h+3),(10,w,h)],'614534',16,p=(s*x,0,c.z))
        draft.blk((s*(x-26),-h,c.z),(28,9,15),silver,2)
        draft.seg((s*124,-12,c.z),c,9,8,iron,10)
        draft.sph(c,10,iron,10,6)
        draft.seg(c,(s*175,-12,c.z),7,7,gold,8)
    form.section(side+' return spring')
    d=b-a
    path=[a+d*(.18+.64*i/STEPS)+V((12*cos(tau*TURNS*i/STEPS),12*sin(tau*TURNS*i/STEPS),0)) for i in range(STEPS+1)]
    draft.pipe(path,WIRE,gold,6)
    form.section(side+' piston')
    draft.seg(a,b,5,5,iron,10)
    for off in (-1,1):
        p=V((0,off*18,0))
        draft.seg(a+p+d*.095,b+p-d*.095,2,2,silver,7)
    for k in [0,1]:
        form.section(side+(' upper stop' if k else ' lower stop'))
        end=b if k else a
        sign=-1 if k else 1
        draft.seg(end,end+V((0,0,sign*12)),21,21,silver,14)
        draft.seg(end+V((0,0,sign*8)),end+V((0,0,sign*10)),21.5,21.5,iron,14)


def garment():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    group=bpy.data.collections.new('V110 moving copy')
    bpy.context.scene.collection.children.link(group)
    root=bpy.data.objects.new('V110',None)
    group.objects.link(root)
    form.reset()
    draft.build()
    for part in ('Right shock absorber','Left shock absorber','Tail vent and prehensile tail'):
        del form._parts[part]
    form.section('Vent')
    draft.shape([(351,37,38,0,97),(365,37,37,0,97),(384,33,30,0,90),(400,29,26,0,86),(426,24,18,0,83),(438,23,13,0,80)],'394359',16)
    draft.circle((0,97,354),37,38,2,'9e8d73',n=16)
    form.section('Prehensile tail')
    route=spiral()
    ids=[0,1,2,3,4]+list(range(5,93,2))+[92]
    radii=[25,24,22,19,17]+[16.6*exp(-i*.019) for i in range(88)]
    draft.pipe([route[i] for i in ids],[radii[i] for i in ids],'779851',9)
    for i in range(5,92,7):
        draft.sph(route[i]+V((.78,-.62,0))*radii[i]*.88,radii[i]*.23,'b4c667',6,4)
    draft.sph(route[-1],3.7,'9bb45a',8,4)
    silver=form.mat('Piston nickel','c4b39b',.65,.38)
    iron=form.mat('Piston iron','463e3b',.62,.46)
    gold=form.mat('Spring brass','e3a949',.66,.35)
    old=set(form._parts)
    for s,side in [(1,'Left'),(-1,'Right')]:mount(side,s,iron,gold,silver)
    parts=form.finish(group)
    fixed=sum(len(o.data.loop_triangles) for o in parts if o.name not in old or o.name in ('Prehensile tail','Vent'))
    scores={}
    for o in parts:
        o.parent=root
        name=o.name
        if name not in old or name in ('Prehensile tail','Vent'):continue
        quality=1.
        if name=='Facial scales and crest':quality=.52
        if name in ('Head and throat','Rolled sleeve','Right hand','Left forearm and digits') or 'trouser' in name:quality=1.65
        if 'satchel' in name:quality=1.3
        scores[o]=len(o.data.loop_triangles)**.66*quality
    bpy.ops.object.select_all(action='DESELECT')
    for o,val in scores.items():
        bpy.context.view_layer.objects.active=o
        mod=o.modifiers.new('Close model','DECIMATE')
        mod.ratio=min(1.,(17420-fixed)*val/sum(scores.values())/len(o.data.loop_triangles))
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        o.data.validate()
        o.data.update()
        if 'boot' in o.name:
            floor=min(v.co.z for v in o.data.vertices)
            for v in o.data.vertices:v.co.z-=floor*ease((.04-v.co.z)/.034)
        if 'satchel' in o.name:
            for v in o.data.vertices:v.co+=V((-5,-23,8))*U
        if 'webbing' in o.name:
            for v in o.data.vertices:v.co.y-=U*20*ease(-v.co.y/(U*60))*ease((533-v.co.z/U)/106)
    count=sum(len(o.data.loop_triangles) for o in parts)
    print('REDUCTION',count,fixed,flush=True)
    assert count<=18000
    prepare(parts)
    return root,parts


class Lift:
    bind,leg,save=Fox.bind,Fox.leg,Fox.save
    unit,plate,verb=U,'V110','land'

    def __init__(self):
        self.root,self.parts=garment()
        arm=bpy.data.armatures.new('Lift mechanic')
        self.rig=bpy.data.objects.new('Lift mechanic',arm)
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def joint(name,parent,a,b):
            j=arm.edit_bones.new(name)
            j.head,j.tail=V(a)*U,V(b)*U
            if parent:j.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        joint('root',None,(0,0,0),(0,0,80))
        joint('hips','root',(0,0,366),(0,0,449))
        joint('spine','hips',(0,0,449),(0,0,530))
        joint('chest','spine',(0,0,530),(0,0,624))
        joint('neck','chest',(0,0,624),(0,0,668))
        joint('head','neck',(0,0,668),(0,0,802))
        joint('satchel','hips',(-66,-149,468),(-60,-151,406))
        for s,d in SIDES:
            shoulder=(s*124,0,565)
            elbow=(160,-3,475) if s>0 else (-151,1,501)
            wrist=(184,-33,383) if s>0 else (-177,-18,404)
            joint('shoulder'+d,'chest',(s*39,0,592),shoulder)
            joint('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            joint('forearm'+d,'upper_arm'+d,elbow,wrist)
            joint('hand'+d,'forearm'+d,wrist,(s*185,-47,303))
            joint('thigh'+d,'hips',(s*62,0,366),(s*74,-4,219))
            joint('shin'+d,'thigh'+d,(s*74,-4,219),(s*83,0,79))
            joint('foot'+d,'shin'+d,(s*83,0,79),(s*84,-73,20))
            joint('toe'+d,'foot'+d,(s*84,-73,20),(s*84,-127,18))
            a,b=anchors(s)
            for kind,loc in [('shock',a),('capA',a),('capB',b)]:
                joint(kind+d,'hips',loc,loc+V((0,0,STROKE)))
        self.route=spiral()
        self.knots=[0,2,4,9,16,24,35,48,66,92]
        self.links=['tail','curl']+['curl_%02d'%i for i in range(2,9)]
        for i,k in enumerate(self.links):
            joint(k,'hips' if i==0 else self.links[i-1],self.route[self.knots[i]],self.route[self.knots[i+1]])
        joint('TailGrip',self.links[-1],self.route[-1],self.route[-1]+V((0,0,8)))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or (not name.startswith('Right ') and x>=0) else '.R'
        for part,joint in [('high strap','thigh'),('low strap','shin'),('return spring','shock'),
                           ('piston','shock'),('lower stop','capA'),('upper stop','capB')]:
            if name.endswith(part):return {joint+d:1}
        if name=='Right hand':return {'hand.R':1}
        if name=='Rolled sleeve':return mix('forearm.R','upper_arm.R',ease((z-467)/67))
        if name=='Left shoulder and elbow':return {'upper_arm.L':1}
        if name=='Left forearm and digits':return {'forearm.L' if z>383 else 'hand.L':1}
        if name=='Head and throat' and z<645:return chain(['chest','neck','head'],(z-597)/26)
        if name.startswith(('Head','Smile','Facial','Leather','Twin')):return {'head':1}
        if name=='Storm collar and neckerchief':return {'chest':1}
        if name=='Vermilion tool satchel':return {'satchel':1}
        if name=='Prehensile tail':
            j=min(range(len(self.route)),key=lambda i:(self.route[i]-p).length_squared)
            k=next(k for k in range(9) if j<=self.knots[k+1])
            return chain(self.links,k+(j-self.knots[k])/(self.knots[k+1]-self.knots[k])-.38)
        if name=='Vent':return {'hips':1}
        if 'boot' in name:
            if z<54:return mix('foot'+d,'toe'+d,ease((-y-74)/45))
            return mix('foot'+d,'shin'+d,ease((z-73)/40))
        if 'trouser' in name:
            if z>286:return mix('thigh'+d,'hips',ease((z-301)/74))
            return mix('shin'+d,'thigh'+d,ease((z-183)/69))
        if name.startswith('Shoulder yoke') and z<404:
            return {'thigh'+d:1}
        if name.startswith('Overalls') and z<366:
            return mix('hips','thigh'+d,ease((366-z)/93)*ease(abs(x)/48))
        return chain(['hips','spine','chest'],(z-447)/60)

    def motion(self,clip,t):
        running=clip=='run-loop'
        stepping=running or clip=='walk-loop'
        turn=clip=='turn'
        drop=clip.startswith('action_')
        p=t*tau
        hit=ease((t-.18)/.19)*(1-ease((t-.39)/.27)) if drop else 0
        recoil=8*sin((t-.56)*pi*7)*ease((t-.56)/.15)*ease((1-t)/.26) if drop else 0
        hover=49*(1-ease(t/.24)) if drop else 0
        reach=ease((t-.50)/.20)*ease((1-t)/.14) if drop else 0
        depth=(18 if running else 11)+5*cos(2*p) if stepping else 4+2*sin(p)
        delta=V(((9 if stepping else 2)*sin(p),21*hit,hover-depth-69*hit+recoil))
        lean=(7 if running else 2)+12*hit+3*reach
        pose={'hips':rot(z=90*ease(t) if turn else 0),
              'spine':rot(.45*lean),'chest':rot(.55*lean,z=1.6*sin(p)*(1-reach)),
              'neck':rot(-.35*lean),'head':rot(-.51*lean+9*reach,1.3*sin(p),4*sin(p-.28)-7*reach),
              'satchel':rot(-7-13*hit-2*sin(p),2*cos(p),2*sin(p))}
        for i,k in enumerate(self.links):
            pose[k]=rot((6 if not i else 1.1)*sin(p-.28*i)+hit*(6 if not i else .24),
                        2*sin(p-.39*i),(-13 if turn else 0)*sin(pi*t)/(i+1)**2+1.5*cos(p-.26*i))
        for s,d in SIDES:
            q=p+(0 if s==1 else pi)
            pose['upper_arm'+d]=rot((-(16 if running else 9)*sin(q) if stepping else 2*sin(q))-7*hit,-s*(10+9*hit))
            pose['forearm'+d]=rot(-8-9*hit-(10 if running else 0))
            pose['hand'+d]=Q()
            if s<0 and reach:
                # The right hand moves towards the buckle after the spring rebound.
                pose['upper_arm.R']=pose['upper_arm.R'].slerp(rot(-2,28+19*sin(pi*reach)),reach)
                pose['forearm.R']=pose['forearm.R'].slerp(rot(-60,-24*reach),reach)
                pose['hand.R']=rot(5*reach,-20*reach**3)
            ankle=V((s*83,-(66 if running else 44)*sin(q) if stepping else 0,
                     79+hover+((49 if running else 25)*max(0,cos(q))**2 if stepping or turn else 0)))
            thigh,shin,foot=self.leg(d,delta,ankle,V((s*.115,-1,0)))
            pose['thigh'+d],pose['shin'+d],pose['foot'+d]=thigh,shin,foot
            pose['toe'+d]=Q()
            bottom,top=anchors(s)
            pivot=self.points['thigh'+d]
            knee=self.points['shin'+d]
            a=pivot+thigh@(knee-pivot+shin@(bottom-knee))
            b=pivot+thigh@(top-pivot)
            aim=(top-bottom).rotation_difference(b-a)
            for part,offset in [('capA',a-bottom),('capB',b-top),('shock',a-bottom)]:
                key=part+d
                bone=self.rig.pose.bones[key]
                bone.location=self.rest[key].inverted()@(offset*U)
                bone.keyframe_insert('location',frame=self.frame,group=key)
                pose[key]=aim
                if part=='shock':
                    bone.scale=V((1,(b-a).length/STROKE,1))
                    bone.keyframe_insert('scale',frame=self.frame,group=key)
        self.frame+=1
        if t==1:self.frame=0
        return delta,pose


if __name__=='__main__':
    worker=Lift()
    worker.frame=0
    Fox.animate(worker)
    worker.save()
