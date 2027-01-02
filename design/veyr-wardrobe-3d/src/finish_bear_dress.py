"""Fitted copies of four Bearfolk women's outfits. All cloth motion is baked.

Run in background Blender with the plate IDs after --. Pattern dimensions and
accessory anchors come from bear_dress.py and the four individual patterns.
"""
import math
from math import sin, cos, pi, tau
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, rot, ease, mix, chain

# Pattern unit, boot spacing, relaxed sleeve offset, tail anchor and catalogue action.
CUT={
    'S108':(2.13/900,86,14,411,'snow'),
    'V208':(2.25/964,87,19,461,'ride'),
    'V308':(2.11/912,83,0,502,'train'),
    'V408':(2.095/900,86,0,419,'bids')
}


def pulse(t,start,stop,end,finish):
    return ease((t-start)/(stop-start))-ease((t-end)/(finish-end))


class Dress(Bear):
    """Reuse the Bearfolk arm rings, rigid hardware islands, leg targets and exporter."""
    def __init__(self,plate):
        self.plate=plate
        self.unit,self.stance,off,tail,self.verb=CUT[plate]
        self.shoulder,self.elbow,self.wrist,self.waist=682,579,462,527
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        arm=bpy.data.armatures.new('Bearfolk')
        self.rig=bpy.data.objects.new('Bearfolk',arm)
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
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,0,439),(0,0,527))
        bone('spine','hips',(0,0,527),(0,-2,616))
        bone('chest','spine',(0,-2,616),(0,0,719))
        bone('neck','chest',(0,0,719),(0,-3,780))
        bone('head','neck',(0,-3,780),(0,0,875))
        bone('Seat','hips',(0,55,386),(0,55,418))
        bone('tail','hips',(0,92,tail),(0,142,tail-10))
        for s,d in SIDES:
            a=V((s*132,0,682))
            b=V((s*(174+off*.66),-1,579))
            c=V((s*((195 if plate=='V208' else 191)+off),-20,462))
            bone('shoulder'+d,'chest',(s*35,0,701),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((0,-7,-75)))
            grip=c+V((-18*s,-21,-46))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-48,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*(self.stance-8),-6,259)
            ankle=(s*self.stance,0,64)
            bone('thigh'+d,'hips',(s*58,2,438),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*(self.stance+10),-74,23))
            bone('toe'+d,'foot'+d,(s*(self.stance+10),-74,23),(s*(self.stance+19),-122,16))
            bone('Sole'+d,'foot'+d,(s*self.stance,-30,0),(s*self.stance,-60,0))
            bone('ear'+d,'head',(s*48,-10,858),(s*58,-11,897))
            if plate=='V208':
                bone('riding_skirt'+d,'hips',(s*54,0,524),(s*89,0,218))
            if plate=='V308':
                bone('ribbon'+d,'head',(s*9,45,878),(s*23,128,743))
                bone('ribbon_end'+d,'ribbon'+d,(s*23,128,743),(s*36,138,598))
            if plate=='V408':
                bone('drape'+d,'upper_arm'+d,(s*177,15,562),(s*198,40,418))
                bone('coin'+d,'drape'+d,(s*198,40,418),(s*209,69,289))
        if plate=='V208':
            bone('cap','head',(0,62,919),(0,127,815))
            bone('shawl','chest',(0,-131,687),(0,-154,512))
            bone('fringe','shawl',(0,-154,512),(0,-149,305))
        else:
            bone('skirt_front','hips',(0,-94,499),(0,-128,167))
            bone('skirt_rear','hips',(0,94,499),(0,128,167))
            if plate=='V308':
                bone('apron','skirt_front',(0,-115,509),(0,-179,252))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.fit()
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
                u=abs(x)
                s=math.copysign(1,x)
                if self.plate=='S108' and name=='Cyan guidance':
                    if y>0:y+=19*ease((y-53)/34)
                elif self.plate=='S108' and 'forearm plate' in name:
                    z-=10*ease((z-520)/52)
                elif self.plate=='S108' and 'sleeve' in name:
                    f=ease((z-493)/38)*ease((615-z)/45)
                    x+=(s*189-x)*.09*f
                    y+=(-9-y)*.09*f
                elif self.plate=='V208' and any(a in name for a in ('dress panel','dress piping')):
                    continue
                elif self.plate=='V308' and 'wedding ribbon' in name:
                    x+=(10 if name.startswith('Left') else -10)*ease((z-734)/103)
                    y+=21*ease((z-802)/74)
                elif self.plate=='V308' and name=='Ribbon knot':
                    y+=14
                elif self.plate=='V408' and 'weighted sleeve' in name:
                    # Widen the lower part of the opening toward the thumb.
                    f=ease((621-z)/115)*ease((-y+18)/76)
                    y+=22*f
                    z+=67*f*ease((z-305)/98)
                    x+=(x-s*182)*.25*f
                elif self.plate=='S108' and name=='Amber strips' and z>465 and u>168:
                    # Centre this light above the dark inlaid rail.
                    y-=4.2
                elif 'stocking' in name:
                    f=ease((z-114)/96)*ease((460-z)/75)
                    x+=(s*72-x)*.15*f
                    y*=1-.15*f
                    if self.plate=='V208':
                        f=ease((195-z)/60)
                        x+=(s*self.stance-x)*.36*f
                        y*=1-.34*f
                elif any(k in name for k in ('dress panel','dress piping','hem plate','Amber strips',
                         'foil insert','hem flowers','Bird apron','Birds and posy','brocade panels')):
                    if name=='Amber strips' and u<20: y+=5
                    f=ease((493-z)/309)
                    x*=1+(.09 if self.plate=='S108' else .04)*f
                    y*=1+(.21 if self.plate=='S108' else .14)*f
                    if self.plate=='V408' and 'brocade panels' in name:
                        # Give the plum overlap room above the pleat ridges.
                        x*=1+.04*ease((508-z)/119)
                else: continue
                v.co=inv@(V((x,y,z))*self.unit)
            if 'brocade panels' in name:
                self.stitch_petals(obj)

    @staticmethod
    def stitch_petals(obj):
        # The brocade leaf motifs are little fans of four triangles. Fit their
        # points to the expanded drape so they follow the side profile.
        from mathutils.bvhtree import BVHTree
        mesh=obj.data
        surface=[tuple(f.vertices) for f in mesh.polygons if len(f.vertices)==4]
        points=[obj.matrix_world@v.co for v in mesh.vertices]
        tree=BVHTree.FromPolygons(points,surface)
        leaves={i for face in mesh.polygons if len(face.vertices)==3 for i in face.vertices}
        inv=obj.matrix_world.inverted()
        for i in leaves:
            foot,normal,_,_=tree.find_nearest(points[i])
            if normal.dot(V((foot.x,foot.y,0)))<0: normal=-normal
            mesh.vertices[i].co=inv@(foot+.002*normal)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '): d='.R'
        if name.startswith('Left '): d='.L'
        if name in ('Glacier spectacles','Rolled fleece','Ribbon knot','Parted crown'):
            return {'head':1.}
        if name=='Right ear wreath': return {'ear.R':1.}
        if name=='Navy cap':
            return mix('head','cap',ease((y-70)/45)*ease((934-z)/47))
        if 'cap ear' in name or 'cheek locks' in name: return {'head':1.}
        if name=='Throat': return chain(['chest','neck','head'],(z-709)/42)
        if name in ('Gloss collar','Shawl','Cream ruff','Raised collar'):return {'chest':1.}
        if name=='Fringed front':
            return chain(['chest','shawl','fringe'],(693-z)/146)
        if 'wedding ribbon' in name:
            return chain(['head','ribbon'+d,'ribbon_end'+d],(878-z)/104)
        if 'counterweight' in name: return {'coin'+d:1.}
        if 'weighted sleeve' in name:
            return chain(['upper_arm'+d,'drape'+d,'coin'+d],(566-z)/125)
        if 'mantle' in name:
            return mix('chest','upper_arm'+d,ease((abs(x)-95)/74)*ease((730-z)/78))
        if name=='Embossed girdle': return {'spine':1.}
        if 'gold stems' in name and abs(x)>135:
            return super().weights('sleeve',p)
        if name=='Cyan guidance':
            return {'chest':1.}
        if name=='Amber strips' and z>465 and abs(x)>168:
            return {'forearm'+d:1.}
        if 'riding cuff' in name:
            return super().weights('sleeve',p)
        if 'stocking' in name:
            if self.plate=='V208' and z<135:
                return super().weights('boot',p)
            return super().weights('trousers',p)
        if any(a in name for a in ('platform guard','slipper vine','fleece cuff')):
            return super().weights('boot',p)
        if name=='Vent lining':
            return mix('hips','riding_skirt'+d,ease(abs(x)/(23+26*(521-z)/338)))
        if 'dress ' in name or any(k in name for k in ('Amber strips','hem plate','hem flowers',
                             'foil insert','Bird apron','Birds and posy','riding braid','brocade panels')):
            if self.plate=='V208': return {'riding_skirt'+d:1.}
            f=ease((515-z)/113)
            if name in ('Bird apron','Birds and posy'):
                return mix('hips','apron',f)
            axis=ease((85-y)/170)
            weights={'hips':1-f,'skirt_front':f*axis,'skirt_rear':f*(1-axis)}
            return {k:v for k,v in weights.items() if v>0}
        return super().weights(name,p)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        snow=work and self.plate=='S108'
        ride=work and self.plate=='V208'
        train=work and self.plate=='V308'
        auction=work and self.plate=='V408'
        run=clip=='run-loop'
        walk=clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau*(2 if snow else 1)
        w=pulse(t,.04,.42,.65,.95) if work else 0
        seat=w if ride else 0
        crouch=w if snow else 0
        gather=pulse(t,.025,.32,.49,.93) if train else 0
        lift=pulse(t,.33,.57,.72,.95) if train else 0
        # Three successive auction signals. Each hem trails its elbow and settles.
        def bids(phase):
            return sum(h*pulse(phase,start,start+.145,start+.165,start+.268)
                       for h,start in [(.42,0),(.71,.34),(1,.67)])
        bid=bids(t) if auction else 0
        lag=bids(t-.032) if auction else 0
        pivot=90*ease(t) if turn else 82*ease((t-.18)/.77) if snow else 0
        if auction:p=0  # Hold the trunk steady while the bidding arm and shoulder move.
        delta=V((0,0,-3.3+1.5*sin(p)))
        if walk or run or snow:
            delta.x=(10 if run else 7)*cos(p)
            delta.z=(-14 if run else -8)-(5 if run else 3)*cos(2*p)
        if turn:
            delta.x=11*sin(p)
            delta.z-=11*sin(pi*t)**2
        delta.z-=64*seat+22*gather+12*crouch
        delta.y+=35*seat+18*gather
        lean=(7 if run else 4 if walk else 1.6)+9*seat+18*gather-11*lift+13*crouch
        yaw=(7 if turn else 3)*sin(p)+15*crouch-7*bid
        pose={'hips':rot(z=pivot),
              'spine':rot(x=.54*lean+.65*sin(p),z=1.6*sin(p)-3*bid),
              'chest':rot(x=.46*lean+.65*sin(p-.32),z=1.9*sin(p)+9*crouch),
              'neck':rot(x=-.34*lean+cos(p),z=.34*yaw),
              'head':rot(x=-.36*lean+sin(p-.55)-3*gather-2*lift+5*crouch-2*bid,z=.66*yaw),
              'tail':rot(x=2*sin(p-.52)+6*seat,z=2*sin(p-.78))}
        for s,d in SIDES:
            u=(p/tau+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if walk or run or snow:
                span=79 if run else 55
                if snow: span=55-35*ease(t)
                contact=.42 if run else .59
                if u<contact: end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(36 if run else 22)*sin(pi*flight)**2
            if turn:
                step=max(0,min(1,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(step)-pivot)@end
                end.z+=27*sin(pi*step)**2
            end.x+=s*100*seat
            end.y+=18*seat
            end.z+=18*seat
            a,b,c=self.leg(d,delta,end,V((s*(.035+1.22*seat),-1,0)))
            if turn:c=c@rot(z=90*ease(step)-pivot)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(18 if run else 10)*cos(q) if walk or run or snow else 1.5*sin(q)
            bend=(20 if run else 8)+(4 if run or walk else 1.3)*sin(q)
            spread=8
            roll=2*sin(q-.2)
            if snow:
                swing-=22*crouch
                bend+=13*crouch
                if s<0:
                    swing-=54*crouch
                    bend+=6*crouch
            if ride:
                swing-=42*seat
                bend+=8*seat
                spread+=5*seat
            if train:
                swing-=52*gather+12*lift
                bend+=6*gather+29*lift
                spread-=18*gather
                roll+=21*gather
            if self.plate=='V408':
                spread=12
                if s<0:
                    swing-=95*bid
                    bend+=32*bid
                    spread+=7*bid
                # A weight on the back corner hangs below the paw. The lagged
                # rotation changes direction just after the wrist reverses.
                follow=(bid-lag) if s<0 else 0
                pose['drape'+d]=rot(x=-.22*swing+19*follow+2*sin(q-.62),y=-s*4)
                pose['coin'+d]=rot(x=-.18*swing+24*follow+2.7*sin(q-1.11))
            pose['shoulder'+d]=rot(z=-s*(13*gather+7*seat))
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q)-8*lift,0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            pose['ear'+d]=rot(1.3*sin(q-.65),s*1.7*sin(p-.4),0)
            if self.plate=='V208':
                # Entire half including the striped return rotates as one piece.
                pose['riding_skirt'+d]=rot(y=-s*(.6+22*seat+3*run+1.5*walk),
                                           x=-1.7*sin(p-.47)-10*seat-3*run)
            if self.plate=='V308':
                pose['ribbon'+d]=rot(x=2+2*sin(p-.64)+1*gather,y=-s*(3+1.8*cos(p)))
                pose['ribbon_end'+d]=rot(x=-1+3*sin(p-1.10),y=3*sin(q-.75))
        if self.plate=='V208':
            pose['shawl']=rot(x=-3+2*sin(p-.6)-13*seat)
            pose['fringe']=rot(x=-3+3*sin(p-1.10)-11*seat,y=2*sin(p-.5))
            pose['cap']=rot(x=4+4*sin(p-.49),y=5*sin(p-.81))
        else:
            front=13 if run else 8 if walk else 7 if snow or turn else 3
            rear=7 if run else 4 if walk or snow or turn else 1
            pose['skirt_front']=rot(x=-front-5*gather+1.15*sin(p-.57))
            pose['skirt_rear']=rot(x=rear+1.4*sin(p-1.02))
            if self.plate=='V308':
                pose['apron']=rot(x=-1.6+1.2*sin(p-.79),y=1.1*cos(p-.95))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Dress(plate)
        wearer.animate()
        wearer.save()
