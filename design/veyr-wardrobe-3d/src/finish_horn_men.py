"""Rig four Hornfolk patterns on in-memory copies of the saved bases."""
from math import sin, cos, pi, tau, sqrt, degrees
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V, Quaternion as Q

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from horn_men import LIMBS
import finish_bear
from finish_fox import SIDES, ease, rot, chain, mix

# Overall scale, ankle spacing, waist and motion check.
CUT={
    'V113':(1.912,95,478,'rail_lift'),
    'V213':(1.960,78,521,'bareback'),
    'V313':(1.895,84,522,'grapple'),
    'V413':(1.836,73,494,'unpin')
}


def reach(a,b,c,target,pole):
    """Solve both links in chest space. Retain the drawn lengths of both arms."""
    vec=target-a
    l,h=(b-a).length,(c-b).length
    r=min(vec.length,l+h-.1)
    axis=vec.normalized()
    d=(r*r+l*l-h*h)/(2*r)
    out=(pole-axis*pole.dot(axis)).normalized()
    e=axis*d+out*sqrt(max(0,l*l-d*d))
    upper=(b-a).rotation_difference(e)
    lower=(c-b).rotation_difference(axis*r-e)
    return upper,upper.inverted()@lower


def phase(t,a,b):return ease((t-a)/(b-a))


class Horn(finish_bear.Bear):
    """Use the adult two-link leg solver, hard-island skinning and GLB sampler."""
    def __init__(self,code):
        self.k=int(code[1])-1
        height,stance,waist,action=CUT[code]
        finish_bear.FIT[code]=(height/910,stance,*LIMBS[self.k],waist,403,action)
        super().__init__(code)

    def fit_underlayers(self):
        bpy.ops.object.mode_set(mode='EDIT')
        arm=self.rig.data
        arm.name=self.rig.name='Hornfolk'
        def add(name,parent,origin,tip):
            item=arm.edit_bones.new(name)
            item.parent=arm.edit_bones[parent]
            item.head=V(origin)*self.unit
            item.tail=V(tip)*self.unit
            self.points[name]=V(origin)
        # No tail or loose back panels on the two trousered patterns.
        for n in ('tail','fringe','sash','panel.R','panel.L','vent.L','vent.R'):
            arm.edit_bones.remove(arm.edit_bones[n])
        for s,d in SIDES:
            z=830-(58 if self.k==1 else 0)
            ear=arm.edit_bones['ear'+d]
            ear.head=V((s*43,-2,z))*self.unit
            ear.tail=V((s*54,-9,z+8))*self.unit
            if self.k==0:
                add('whisker'+d,'head',(s*33,-29,815),(s*62,-102,691))
                add('bearing'+d,'forearm'+d,(s*197,-27,470),(s*237,-27,470))
            if self.k==1:
                add('strap'+d,'chest',(s*63,0,714),(s*63,-38,690))
            if self.k==2:
                add('ropeloop'+d,'hips',(s*59,-89,531),(s*59,-135,469))
                add('gather'+d,'hips',(s*68,-6,519),(s*121,0,334))
            if self.k==3:
                add('whisker'+d,'head',(s*13,-52,806),(s*27,-141,715))
                add('wrap'+d,'hips',(s*63,0,447),(s*112,-2,328))
        if self.k==0:
            add('plait','head',(0,-49,805),(0,-94,733))
            add('beard_tip','plait',(0,-94,733),(0,-135,661))
        elif self.k==1:
            add('mane','head',(0,31,795),(0,84,718))
            add('curl','mane',(0,84,718),(0,106,628))
            add('plume','head',(29,-24,843),(59,0,909))
        elif self.k==2:
            add('apron','hips',(0,-95,514),(0,-115,386))
            add('apron_tip','apron',(0,-115,386),(0,-125,301))
            add('tuft','head',(0,-49,802),(0,-58,767))
        else:
            add('inside','chest',(91,-54,743),(126,-58,598))
            add('lapel','chest',(91,-54,743),(126,-58,598))
            add('clasp','chest',(-76,-96,744),(-76,-125,744))
            # Five independent arcs allow the fabric to close over the
            # arm before dropping. Their anchors travel in chest space.
            for j in range(5):
                add('fan'+str(j),'chest',(-74,44*j-88,743),(-208,44*j-88,611))
            add('ivory','chest',(-74,-39,751),(-105,-83,598))
            add('fall','hips',(-84,-123,492),(-106,-136,228))
            add('ends','hips',(93,-134,495),(114,-146,238))
            add('fold','hips',(0,97,486),(18,136,343))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        for obj in self.parts:
            name=obj.name
            tr=obj.matrix_world.copy()
            inv=tr.inverted()
            for v in obj.data.vertices:
                x,y,z=tr@v.co/self.unit
                if self.k==2 and name=='Torso':
                    f=ease((616-z)/34)
                    x*=1-.09*f
                    y*=1-.21*f
                elif self.k==3 and name in ('Torso','Navel and chest hair') and x>0:
                    x*=1-.22*ease((z-499)/50)
                    # Preserve the exposed shoulder below the armhole.
                    x+=30*ease((x-46)/28)*ease((z-634)/49)*ease((767-z)/40)*ease((40-abs(y))/24)
                elif self.k==3 and name in ('Torso','Navel and chest hair') and x<0:
                    x*=1-.09*ease((z-596)/40)
                elif self.k==3 and name=='Rear gathering':
                    y-=42
                    x+=19
                    z-=14
                elif self.k==3 and name=='Sunburst clasp':
                    x-=20
                elif self.k==3 and name in ('Ivory folds','Ivory edging'):
                    x-=19*ease((x-40)/40)*ease((z-527)/43)
                elif self.k==2 and name.endswith(' leg'):
                    # The breeches have excess fabric inside the overskirt.
                    take=ease((z-267)/75)
                    x*=1-.30*take
                    y*=1-.42*take
                elif self.k==2 and name=='Gathered seat':
                    x*=1+.09*ease((523-z)/116)
                    y*=1+.13*ease((523-z)/86)
                elif self.k==3 and name.endswith(' leg'):
                    take=ease((z-217)/82)
                    x*=1-.23*take
                    y*=1-.42*take
                elif self.k==3 and name in ('Long right fall','Velvet ends'):
                    y-=11*ease((507-z)/126)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.R' if name.startswith('Right ') or x<0 and not name.startswith('Left ') else '.L'
        if name.endswith(' ear'):return {'ear'+d:1}
        if name in ('Head','Eyes and bridge','Mouth and whiskers','Jaw whiskers','Scalp flecks',
                    'Rolled riding brim','Close curls') or name.endswith((' horn',' temple curls')):
            return {'head':1}
        if name=='Nape':return chain(['chest','neck','head'],(z-self.shoulder+1)/48)
        if name=='Long central plait':return chain(['head','plait','beard_tip'],(811-z)/55)
        if name.endswith((' side plait',' forked beard')):return mix('head','whisker'+d,ease((810-z)/43))
        if name=='Mane':return chain(['head','mane','curl'],(799-z)/75)
        if name=='Riding feathers':return mix('head','plume',ease((z-843)/36))
        if name=='Chin tuft':return mix('head','tuft',ease((808-z)/32)) if self.k==2 else {'head':1}
        if self.k==3 and name in ('Left arm','Left arm flecks') and z>=654:
            return mix('chest','upper_arm.L',ease((738-z)/78))
        if self.k==3 and name in ('Torso','Navel and chest hair') and x>-34 and z>=599:
            return mix('chest','inside',ease((x+34)/67)*ease((z-599)/42)*ease((-14-y)/34))
        if name.endswith((' arm',' arm flecks')):
            return super().weights(name+' sleeve',p)
        if name.endswith(' jacket sleeve'):
            return mix('chest','upper_arm'+d,ease((abs(x)-86)/78)*ease((756-z)/52))
        if name.endswith(' cuff'):return {'forearm'+d:1}
        if name.endswith(' wrist pivot'):return {'bearing'+d:1}
        if name.endswith((' hand',' gauntlet scales')):return {'hand'+d:1}
        if name.endswith(' knee guard'):return {'shin'+d:1}
        if name.endswith((' leg',' topstitching')):return super().weights(name+' trousers',p)
        if name.endswith((' shoe',' riding boot tooling',' bindings')):
            return mix('foot'+d,'shin'+d,ease((z-53)/43))
        if name.endswith((' foot',' toe cap',' slipper settings')):return {'foot'+d:1}
        if name.endswith(' battery pocket'):return mix('hips','thigh'+d,.56*ease((460-z)/72))
        if name in ('Trouser seat','Web belt','Trouser belt','Reinforced seat','Geometric sash','Velvet knot') or name.endswith((' embroidered pocket',)):
            return {'hips':1}
        if name.endswith(' brace') and z>640:
            return mix('chest','strap'+d,ease((z-640)/83))
        if name.endswith(' grip'):return {'ropeloop'+d:1}
        if name=='Gathered seat':
            f=ease((522-z)/86)
            left=ease((x+44)/88)
            return {k:v for k,v in [('hips',1-f),('gather.L',f*left),('gather.R',f*(1-left))] if v>0}
        if name=='Forked apron':return chain(['hips','apron','apron_tip'],(522-z)/101)
        if name=='Cropped embroidered jacket':return {'chest':1}
        if name=='Sunburst clasp':return {'clasp':1}
        if name=='Shoulder fan':return chain(['fan'+str(j) for j in range(5)],(y+88)/44)
        if name=='Rear gathering':return {'chest':1}
        if name=='Velvet ends':return mix('hips','ends',ease((491-z)/80))
        if name=='Velvet wrap':
            f=ease((457-z)/85)
            left=ease((x+59)/118)
            return {k:v for k,v in [('hips',1-f),('wrap.L',f*left),('wrap.R',f*(1-left))] if v>0}
        if name in ('Ivory folds','Ivory edging','Long right fall'):
            if z>=599:
                if x>0:return mix('chest','lapel',ease(x/47)*ease((z-599)/42)*ease((29-y)/63))
                return mix('chest','ivory',ease((-x-9)/61)*ease((z-599)/112)*ease((40-y)/38))
            if z<495:
                return mix('hips','fall' if name=='Long right fall' else 'fold',ease((495-z)/121))
        return chain(['hips','spine','chest'],(z-512)/64)

    def animate(self):
        super().animate()
        if self.k not in (1,3):return
        clip='action_'+self.plate+'_'+self.verb
        a=bpy.data.actions[clip]
        track=self.rig.animation_data
        track.action=a
        track.action_slot=a.slots[0]
        for frame in range(65):
            t=frame/64
            def offset(name,v):
                joint=self.rig.pose.bones[name]
                joint.location=self.rest[name].inverted()@(V(v)*self.unit)
                joint.keyframe_insert('location',frame=frame,group=name)
            if self.k==1:
                for s,d in SIDES:
                    offset('strap'+d,(0,0,3.8+2.6*sin(4*pi*t+s*.42)))
            else:
                release=phase(t,.28,.45)
                bridge=phase(t,.35,.54)
                catch=phase(t,.51,.69)
                settle=phase(t,.61,.97)
                offset('inside',V((-30,21,7))*phase(t,.08,.24))
                offset('lapel',V((-55,-12,7))*phase(t,.08,.24))
                offset('clasp',(23*release,-96*release,-36*release))
                offset('ivory',(-17*settle,-20*settle,-43*settle))
                for j in range(5):
                    y=44*j-88
                    offset('fan'+str(j),(-85*bridge+17*catch-22*sin(pi*bridge),
                           (-198-y*.77)*bridge-38*catch,73*bridge-162*catch+34*sin(pi*bridge)))
        track.action=None
        for bone in self.rig.pose.bones:bone.matrix_basis.identity()
        bpy.context.scene.frame_set(0)
        bpy.context.view_layer.update()

    def motion(self,clip,t):
        work=clip.startswith('action_')
        k=self.k
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        ride=work and k==1
        grapple=work and k==2
        unpin=work and k==3
        lift=work and k==0
        p=t*tau*(2 if ride else 1)
        sway=sin(p)
        w=sin(pi*t)**2
        lower=(phase(t,0,.33)-phase(t,.39,.79)) if lift else 0
        sink=(phase(t,.18,.56)-phase(t,.70,1)) if grapple else 0
        spread=(phase(t,0,.42)-phase(t,.71,1)) if grapple else 0
        tug=(phase(t,.24,.50)-phase(t,.71,.92)) if grapple else 0
        release=phase(t,.28,.45) if unpin else 0
        catch=phase(t,.51,.69) if unpin else 0
        yaw=90*ease(t) if turn else 0
        lean=(9 if run else 4 if gait else 1.2)+15*lower+11*sink
        delta=V((0,0,-4+1.6*sway))
        if gait:
            delta.x=12*cos(p)
            delta.z=(-24 if run else -15)-(8 if run else 5)*cos(2*p)
        if turn:
            delta.x=14*sway
            delta.z-=21*w
        if lift:
            delta+=V((0,22,-96))*lower
        if ride:
            # Mounted loop at the seat origin, no stirrup or saddle lift.
            delta=V((7*sin(p),6*cos(p),11*sin(p-.39)))
            lean+=8+4*cos(p)
        if grapple:
            delta+=V((0,31,-106))*sink
            delta.z-=32*spread
        twist=1 if not work else .42
        glance=9*w if unpin else 0
        m={'hips':rot(z=yaw),
           'spine':rot(.55*lean+.8*sway,0,2.1*sway*twist),
           'chest':rot(.45*lean+.9*sin(p-.32),0,2.3*sway*twist),
           'neck':rot(-.35*lean+cos(p),0,2*sway-.34*glance),
           'head':rot(-.34*lean+sin(p-.55)+9*lower,0,(10 if turn else 2)*sway-.66*glance)}
        angles={}
        for s,d in SIDES:
            end=self.points['foot'+d].copy()
            progress=(p/tau+(.5 if s<0 else 0))%1
            q=tau*progress
            pole=.16
            sole=rot()
            if gait:
                span=(114 if run else 81)*(.94,1,.92,.79)[k]
                contact=.42 if run else .59
                if progress<contact:
                    end.y+=span*(2*progress/contact-1)
                else:
                    flight=(progress-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(64 if run else 40)*sin(pi*flight)**2
            if turn:
                step=max(0,min(1,2*t-(0 if s==1 else 1)))
                sole=rot(z=90*ease(step)-yaw)
                end=sole@end
                end.z+=40*sin(pi*step)**2
            if lift:
                end.x+=s*14*lower
                pole+=.46*lower
            if ride:
                pole=.63
                end+=V((s*(75+4*cos(p)),-52+9*sin(q),62+11*sin(p-.88)))
                sole=rot(13+3*sin(p),0,s*13)
            if grapple:
                end.x+=s*105*spread
                pole+=1.05*spread
                sole=rot(z=s*25*spread)
            a,b,c=self.leg(d,delta,end,V((s*pole,-1,0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angles[d]=degrees(a.to_euler().x)
            swing=(24 if run else 14)*cos(q) if gait else 2*sin(q)
            elbow=(25 if run else 9)+(5 if gait else 1)*sin(q)
            away=9
            if ride:
                swing=-21+5*cos(p-.63)
                elbow=41+7*sin(p)
                away=3
            if k==3 and s<0:
                swing*=.35
                away=4
                elbow*=.64
            up=rot(swing,-s*away)
            lo=rot(-elbow,0,-s*.55*sin(q))
            palm=rot(3*sin(q),0,-s*3*sin(q-.3))
            start,mid,tip=[self.points[n+d] for n in ('upper_arm','forearm','hand')]
            def solve(target,hint,desired,amount):
                high,low=reach(start,mid,tip,V(target),V(hint))
                return (up.slerp(high,amount),lo.slerp(low,amount),
                        palm.slerp((high@low).inverted()@desired,amount))
            if lift:
                # The two grip sockets stay level on one transverse virtual rail.
                amount=phase(t,.03,.35)
                raised=phase(t,.38,.84)
                up,lo,palm=solve((s*147,-141-70*raised,529+128*raised),(s*1.6,.15,-1),
                                 rot(-38-21*raised),amount)
            if grapple:
                m['ropeloop'+d]=rot(-23*tug,-s*22*tug)
                m['gather'+d]=rot(4*spread,-s*(7+40*spread+sin(q-.6)))
                # Solve in chest coordinates for a world-space grip on each loop.
                handle=V((s*59,-89,531))+m['ropeloop'+d]@V((s*17,-28,-36))
                target=handle+V((s*23,-10-16*(1-tug),36))
                spine,chest=self.points['spine'],self.points['chest']
                target=chest+m['chest'].inverted()@(spine+m['spine'].inverted()@(target-spine)-chest)
                up,lo,palm=solve(target,(s*1.3,-.25,-.2),rot(-19,y=s*9),
                                 phase(t,0,.27)-phase(t,.72,1))
            if unpin:
                if s>0:
                    pre=phase(t,0,.14)
                    pull=phase(t,.12,.28)
                    pivot=self.points['shoulder'+d]
                    roll=rot(z=-40*pull)
                    m['shoulder'+d]=roll
                    target=V((183,-163,558)).lerp(V((-63+22*release,-162-105*release,700-36*release)),pull)
                    target.y-=47*sin(pi*pull)
                    target=pivot+roll.inverted()@(target-pivot)
                    up,lo,palm=solve(target,roll.inverted()@V((1,-1,-1.7)),
                                     roll.inverted()@rot(140,-49,-4),pre)
                else:
                    up,lo,palm=solve((-231,-151,565),(-1,.35,-1),rot(-91,15,12),
                                     phase(t,.39,.61))
            m['upper_arm'+d]=up
            m['forearm'+d]=lo
            m['hand'+d]=palm
            roll=3.2*sin(q-.2)
            for i,f in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                m['forearm_twist'+str(i)+d]=rot(z=-s*.56*roll*f)
            m['ear'+d]=rot(1.7*sin(q-.66),s*2*sin(p-.41),0)
            if k in (0,3):
                m['whisker'+d]=rot((2.3 if gait else 1.1)*sin(p-.57),s*1.8*cos(p-.4))
            if k==1:
                m['strap'+d]=rot(2*sin(q-.8),s*.9*cos(p-.6))
        if k==0:
            m['plait']=rot(2.4*sin(p-.54)-4*lower,2*sin(p-.32))
            m['beard_tip']=rot(3.2*sin(p-.83),2*cos(p-.6))
        if k==1:
            m['mane']=rot(4+3*sin(p-.59),3*sin(p-.3))
            m['curl']=rot(4+4.5*sin(p-1.1),5*sin(p-.8))
            m['plume']=rot(-4+4*cos(p-.7),3*sin(p-.25))
        if k==2:
            if not grapple:
                for s,d in SIDES:
                    m['gather'+d]=rot(max(0,angles[d])*.5+1,-s*(6+1.7*sin(p-.6)))
                    m['ropeloop'+d]=rot(2*sin(p-.5),s*3*cos(p-.3))
            m['apron']=rot(min(0,min(angles.values()))*(.50 if grapple else .8)-2+sin(p-.57),1.7*cos(p))
            m['apron_tip']=rot(-2+1.5*sin(p-.78),1.2*cos(p-.4))
            m['tuft']=rot(2*sin(p-.45),3*sin(p-.4))
        if k==3:
            for s,d in SIDES:
                m['wrap'+d]=rot(1.4*sin(p-.48)+.45*min(0,angles[d]),-s*(3+11*int(gait)))
            m['fall']=rot(min(0,angles['.R'])*.75-4+sin(p-.52),3+cos(p-.4))
            m['ends']=rot(min(0,angles['.L'])*.8-3+sin(p-.54),-2+cos(p-.58))
            m['fold']=rot(3+1.7*sin(p-.56))
            m['ivory']=rot(-1+1.2*sin(p-.67),1.4*cos(p)-6*catch)
            m['clasp']=rot(11*release,-14*release)
            for j in range(5):
                m['fan'+str(j)]=rot(.7*sin(p-.11*j),-2-.7*sin(p-.3*j)-9*catch)
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Horn(plate)
        rig.animate()
        rig.save()
