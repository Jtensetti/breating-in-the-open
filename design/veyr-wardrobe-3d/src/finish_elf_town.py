"""Motion rigs for After Closing, the auction, the painter and the lock baron.

Load a copy of each corresponding pattern. Keep fitted and painted decoration
in the cloth's coordinate system and give weighted cases their own hinges.
"""
from pathlib import Path
from math import sin, cos, pi, tau, atan
import sys
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain
from elf_town import FIT

CUT={plate:(i,verb,ear) for i,(plate,verb,ear) in enumerate([
    ('V124','stroll',107),('V224','auction',133),('V324','paint',109),('V424','canal',91)])}


def pulse(t,start,stop,end,finish):
    return ease((t-start)/(stop-start))-ease((t-end)/(finish-end))


class Elf(Bear):
    """Reuse the two-link leg solver, twist weights and sampled GLB exporter."""
    def __init__(self,plate):
        self.plate=plate
        self.k,self.verb,reach=CUT[plate]
        self.stance,shoulder,elbow,wrist,self.waist,top,height=FIT[self.k]
        self.unit=height/top
        self.shoulder,self.elbow,self.wrist=695,590,454
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Elf')
        self.rig=bpy.data.objects.new('Elf',arm)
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
        bone('hips','root',(0,0,452),(0,0,522))
        bone('spine','hips',(0,0,522),(0,0,610))
        bone('chest','spine',(0,0,610),(0,0,710))
        bone('neck','chest',(0,0,710),(0,-2,770))
        bone('head','neck',(0,-2,770),(0,0,856))
        bone('Seat','hips',(0,18,408),(0,18,438))
        for s,d in SIDES:
            a=V((s*shoulder,-1,695))
            b=V((s*elbow,0,590))
            c=V((s*wrist,-36,454))
            bone('shoulder'+d,'chest',(s*29,0,704),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-8),-5,270)
            ankle=(s*self.stance,0,53)
            bone('thigh'+d,'hips',(s*51,0,452),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+6),-56,15))
            bone('toe'+d,'foot'+d,(s*(self.stance+6),-56,15),(s*(self.stance+8),-86,10))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            middle=(s*(40+(reach-40)*.5),5,833)
            bone('ear'+d,'head',(s*40,-2,816),middle)
            bone('ear_tip'+d,'ear'+d,middle,(s*reach,12,836))
            if self.k==0:
                bone('case'+d,'thigh'+d,(s*114,-71,399),(s*139,-78,212))
                bone('lapel'+d,'hips',(s*84,-58,509),(s*98,-73,383))
            if self.k==1:
                bone('pendant'+d,'ear_tip'+d,(s*110,3,835),(s*116,-2,782))
            if self.k==3:
                bone('leaf'+d,'hips',(s*52,-49,561),(s*77,-101,112))
        if self.k:
            bone('locks','head',(0,62,807),(0,73,755))
            bone('ends','locks',(0,73,755),(0,87,(0,599,722,666)[self.k]))
        else:
            bone('beard','head',(0,-59,783),(0,-75,730))
        if self.k==1:
            bone('pouch','hips',(88,-73,486),(97,-78,397))
            bone('fringe','pouch',(97,-90,417),(100,-89,365))
        if self.k==2:
            bone('apron','hips',(0,-91,560),(0,-111,435))
            bone('hem','apron',(0,-111,435),(0,-119,305))
            bone('rear','hips',(0,91,560),(0,116,304))
            bone('cord','apron',(0,-101,549),(0,-122,468))
        if self.k==3:
            bone('skirt','hips',(0,63,562),(0,95,355))
            bone('sweep','skirt',(0,95,355),(0,111,135))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.fit()
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def attach(self,name,targets,relief=2):
        """Press applied ornament onto the outer surface in pattern units."""
        obj=bpy.data.objects[name]
        tr=obj.matrix_world.copy()
        inv=tr.inverted()
        verts,polys=[],[]
        for target in targets:
            fabric=bpy.data.objects[target]
            n=len(verts)
            verts.extend(fabric.matrix_world@v.co/self.unit for v in fabric.data.vertices)
            polys.extend(tuple(i+n for i in f.vertices) for f in fabric.data.polygons)
        tree=BVHTree.FromPolygons(verts,polys)
        for v in obj.data.vertices:
            p=tr@v.co/self.unit
            base,normal,_,gap=tree.find_nearest(p)
            if 'blossom' in name or 'bouquet' in name:
                # The sleeve bell is round. Seat even the inside edges of
                # petals over its front surface and preserve their relief.
                point=tree.ray_cast(V((p.x,-151,p.z)),V((0,1,0)))[0]
                if point is not None:
                    height=(point.y-p.y)*.13
                    point.y-=2.2+(atan(height) if 'bouquet' in name else max(-.8,min(2,height)))
                    v.co=inv@(point*self.unit)
                    continue
            if 'saddle pocket' in name:
                # The first six rows of eleven points are cloth. The remaining
                # points form the horseshoe stitched on top.
                relief=1.1 if v.index<66 else 3.8
            if gap>relief:
                v.co=inv@((base+(p-base).normalized()*(relief+.075*gap))*self.unit)

    def fit(self):
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                s=-1 if name.startswith('Right ') else 1
                if 'leg' in name:
                    f=ease((z-91)/90)
                    x+=(s*self.stance-x)*f*(.07,.04,.13,.16)[self.k]
                    y*=1-f*(.11,.07,.21,.22)[self.k]
                elif self.k==0 and name=='Trouser yoke':
                    f=ease((456-z)/67)
                    y*=1-.31*f
                    z+=21*f
                elif name=='Left shoulder plate':
                    z+=9+16*ease((x-89)/45)
                    y*=.93
                elif self.k==0 and ('tool case' in name or 'case latch' in name):
                    x+=s*1.5
                    y-=4
                elif self.k==1 and name in ('Left carved pouch','Pouch fringe'):
                    f=ease((494-z)/63)
                    x+=7
                    y-=22+9*f+9*ease((89-x)/19)
                    contact=ease((z-480)/9)*ease((y+91)/14)
                    x-=3*contact
                    y+=5.5*contact
                elif self.k==1 and 'saddle pocket' in name:
                    y+=7
                elif self.k==2 and ('apron' in name or 'waist cord' in name):
                    f=ease((569-z)/117)
                    x*=1+.05*f
                    y*=1+.10*f
                    if 'cord' in name:y-=6
                elif self.k==3 and ('robe' in name or 'Canal' in name or 'canal' in name):
                    f=ease((578-z)/160)
                    x*=1+.19*f
                    y*=1+.25*f
                    if z<=572 and y>0:
                        y-=12*ease((z-498)/72)*ease(y/37)
                    if name=='Canal trunk':
                        y+=4*ease((599-z)/28)
                elif name in ('Loose locks','Braid'):
                    y+=(0,63,28,30)[self.k]*ease((818-z)/94)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)
        for side in ('Left ','Right '):
            if self.k:
                motif=['','sleeve blossom','cuff bouquet','sleeve stitch'][self.k]
                self.attach(side+motif,[side+'sleeve'])
            if self.k==1:
                self.attach(side+'saffron embroidery',['Jacket body'],3)
                self.attach(side+'saddle pocket',[side+'leg'])
            if self.k==2:
                self.attach(side+'peonies',['Jacket body'],3)
        if self.k==2:
            self.attach('Back emblem',['Jacket body'],1.2)
            self.attach('Ivory bib',['Jacket body'],2)
        if self.k==0:
            self.attach('Left shoulder plate',['Left sleeve','Left lapel','Jacket body'],5)
            self.attach('Geometric back yoke',['Right lapel','Left lapel'])
            self.attach('Panelled left case latch',['Left tool case'],3)
        if self.k==3:
            self.attach('Left canal branches',['Left robe','Jacket body'],3)
            self.attach('Right canal branches',['Right robe','Jacket body'],3)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name=='Nape':return chain(['chest','neck','head'],(z-702)/36)
        if 'long ear' in name or 'ear rim' in name:
            reach=CUT[self.plate][2]
            return chain(['head','ear'+d,'ear_tip'+d],.47+2.35*(abs(x)-40)/(reach-40))
        if name=='Left ear receiver':return {'ear.L':1.}
        if 'ear pendant' in name:return {'pendant'+d:1.}
        if name in ('Braid','Loose locks'):return chain(['head','locks','ends'],(826-z)/51)
        if name=='Chin tuft' and self.k==0:return mix('head','beard',ease((783-z)/32))
        if any(a in name for a in ('Chin tuft','Brow cheek','expression','lip','moustache',
                                   'Crown','hairline','Hair brooch')):
            return {'head':1.}
        if 'hand' in name:return super().weights('paw',p)
        if 'sleeve' in name or 'cuff bouquet' in name or 'shoulder plate' in name:
            return super().weights('sleeve',p)
        if 'shoe' in name or 'sandal' in name:
            if z<39:return mix('foot'+d,'toe'+d,ease((-y-52)/30))
            return mix('foot'+d,'shin'+d,ease((z-39)/42))
        if 'leg' in name or 'saddle pocket' in name:
            if z>=376:return mix('hips','thigh'+d,ease((484-z)/87))
            if z<82:return mix('foot'+d,'shin'+d,ease((z-39)/42))
            return mix('shin'+d,'thigh'+d,ease((z-241)/65))
        if name in ('Trouser yoke','Worn belt','Oval buckle','Cloth belt'):return {'hips':1.}
        if 'tool case' in name or 'case latch' in name:return {'case'+d:1.}
        if 'tool strap' in name:return mix('hips','case'+d,ease((489-z)/84))
        if 'lapel' in name and z<509:
            return mix('hips','lapel'+d,ease((509-z)/90)*ease((44-y)/88))
        if name=='Left carved pouch':return {'pouch':1.}
        if name=='Pouch fringe':return {'fringe':1.}
        if 'waist cord' in name:return mix('hips','cord',ease((563-z)/42))
        if 'apron' in name:
            front=ease((65-y)/130)
            drop=ease((565-z)/83)
            curl=ease((478-z)/91)
            weights={'hips':1-drop,'apron':drop*front*(1-curl),'hem':drop*front*curl,
                     'rear':drop*(1-front)}
            return {k:v for k,v in weights.items() if v>0}
        if self.k==3 and z<571 and ('robe' in name or 'canal' in name.lower()):
            front=ease((48-y)/98)
            drop=ease((570-z)/94)
            hem=ease((419-z)/157)
            weights={'hips':1-drop,'leaf'+d:drop*front,'skirt':drop*(1-front)*(1-hem),
                     'sweep':drop*(1-front)*hem}
            return {k:v for k,v in weights.items() if v>0}
        if self.k==3:
            # Keep the gold trunk and the centre seam on a single waist ring.
            return chain(['hips','spine','chest'],(z-571)/55)
        return chain(['hips','spine','chest'],(z-523)/66)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        stroll=work and self.k==0
        auction=work and self.k==1
        paint=work and self.k==2
        canal=work and self.k==3
        run=clip=='run-loop'
        gait=run or clip=='walk-loop' or stroll
        turn=clip=='turn' or canal or auction
        stride=2*t if stroll else t
        p=stride*tau
        look=pulse(t,.05,.35,.47,.86) if stroll else 0
        bid=pulse(t,.21,.45,.67,.91) if auction else 0
        stroke=pulse(t,.05,.33,.68,.94) if paint else 0
        sweep=pulse(t,.30,.53,.70,.98) if paint else 0
        # The baron turns through two steps of 90 degrees. Both feet take
        # a separate pivot in each quarter turn.
        progress=2*ease(t) if canal else ease(t/.85) if auction else ease(t) if turn else 0
        reach=90*progress
        delta=V((0,0,-4+1.5*sin(p)))
        if gait:
            delta.x=(11 if self.k==3 else 14)*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=17*sin(pi*progress)**2
        delta.z-=27*stroke
        delta.y+=17*stroke
        lean=(12 if run else 4 if gait else 1.4)+14*stroke-3*bid
        torsion=sin(p)*(8 if run else 4)+14*sweep
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torsion),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torsion),
              'neck':rot(x=-.31*lean+cos(p),z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)-6*bid+4*stroke,
                         z=(9 if turn else 3)*sin(p)+15*look-10*sweep)}
        for s,d in SIDES:
            u=(stride+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                contact=.42 if run else .60
                span=68 if stroll else (118 if run else 83) if self.k<2 else (91 if run else 62)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(61 if run else 31)*sin(pi*flight)**2
            if turn:
                step=int(progress)
                phase=min(1.,max(0.,2*(progress-step)-(0 if s==1 else 1)))
                foot_angle=90*(step+ease(phase))-reach
                end=rot(z=foot_angle)@end
                end.z+=30*sin(pi*phase)**2
            if paint and s<0:
                end.y-=75*stroke
                end.z+=18*sin(pi*stroke)**2
            a,b,c=self.leg(d,delta,end,V((s*.13,-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(24 if run else 10 if stroll else 14)*cos(q) if gait else 2*sin(q)
            bend=(24 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=[8,6,8,7][self.k]
            roll=3*sin(q-.15)
            shoulder=0
            if s<0:
                swing-=38*bid+55*stroke
                bend+=66*bid+29*stroke-13*sweep
                spread+=9*bid+8*stroke-19*sweep
                roll+=17*bid+24*stroke
                shoulder+=5*bid+8*stroke
            else:
                swing-=18*stroke
                bend+=21*stroke
                spread-=7*stroke
            if canal:
                spread+=7*sin(pi*t)
                swing+=7*sin(q)
            pose['shoulder'+d]=rot(z=-s*shoulder)
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-8*sweep,0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            flick=bid+look if s>0 else .5*sweep
            pose['ear'+d]=rot(x=sin(q-.61),y=s*(2*sin(p-.43)-5*flick),z=s*1.6*cos(q))
            pose['ear_tip'+d]=rot(y=s*(2.5*sin(p-.96)-2*flick),z=s*2.7*cos(q-.66))
            if self.k==0:
                pose['case'+d]=rot(x=1.6*sin(q-.52),y=-s*2)
                pose['lapel'+d]=rot(x=-4+4.3*sin(q-.81),y=-2*s)
            if self.k==1:
                pose['pendant'+d]=rot(x=6*sin(q-.72)+9*bid,y=-s*3*sin(p-.33))
            if self.k==3:
                pose['leaf'+d]=rot(x=-(21 if run else 15 if gait or turn else 6)+2.4*sin(q-.81),y=-s*6)
        if self.k:
            pose['locks']=rot(x=.45*lean+2.7*sin(p-.51),y=3*cos(p-.47))
            pose['ends']=rot(x=.43*lean+3*sin(p-1.11),y=4*cos(p-1.07)-7*bid)
        else:
            pose['beard']=rot(x=3*sin(p-.62),y=2*cos(p-.9))
        if self.k==1:
            pose['pouch']=rot(x=-(22 if run else 14 if gait else 6)+3.6*sin(p-.48),y=-4)
            pose['fringe']=rot(x=-6+6*sin(p-.97),y=5*cos(p-1.1))
        if self.k==2:
            lift=20 if run else 14 if gait else 10 if turn else 3
            pose['apron']=rot(x=-lift-18*stroke+1.7*sin(p-.24))
            pose['hem']=rot(x=-3+13*stroke+3*sin(p-.78))
            pose['rear']=rot(x=6+3*sin(p-.76))
            pose['cord']=rot(x=-3+2*sin(p-.55),y=3*cos(p-.45))
        if self.k==3:
            pose['skirt']=rot(x=(8 if run or turn else 4)+1.4*sin(p-.58))
            pose['sweep']=rot(x=4+3*sin(p-.8),y=4*sin(p-1.16)+9*sin(pi*t)*canal)
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Elf(plate)
        wearer.animate()
        wearer.save()
