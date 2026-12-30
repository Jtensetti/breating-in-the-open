"""Move the courier, tunnel runner, weaver and regatta host on copies of their bases.

    blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/finish_fox_womenswear.py -- S107 V107 V307 V407
"""
from pathlib import Path
import sys
from math import sin, cos, pi, tau, degrees
from mathutils import Vector as V

sys.path.insert(0,str(Path(__file__).resolve().parent))
from finish_tailoring import Tailoring, SIDES, rot, ease, mix, chain
from finish_fox import Fox


def bank(t):
    return 7*sin(pi*t)**2


def deploy(t,s):
    # The left stud rail deploys on its first swing and the right on its second.
    return ease((t-(.16 if s>0 else .33))/.09)


class Womenswear(Tailoring):
    fits={'S107':(71,153,-11,105,183,'cutback'), 'V107':(63,160,-11,114,180,'deploy'),
          'V307':(58,164,-11,82,198,'treadle'), 'V407':(49,178,-11,71,201,'glance')}

    def accessories(self,bone):
        if self.plate=='S107':
            for s,d in SIDES:
                bone("latch"+d,"hips",(s*58,-72,513),(s*58,-82,430))
        if self.plate=='V107':
            for s,d in SIDES:
                bone('stud'+d,'foot'+d,(s*63,-40,14),(s*63,-40,2))
                for i in range(6):
                    a=.47*(i+.48)
                    x,y=s*71*sin(a),-63*cos(a)
                    bone('pleat'+str(i)+d,'hips',(x,y,540),(x*1.35,y*1.31,381))
        if self.plate in ('V307','V407'):
            for s,d in SIDES:
                # The cloth turns at the front seam, clear of the body.
                j=self.rig.data.edit_bones['panel'+d]
                j.head.y=(-57 if self.plate=="V307" else -86)*self.unit
                self.points['panel'+d].y=j.head.y/self.unit
        if self.plate=='V307':
            bone('apron','hips',(0,-66,523),(-64,-115,355))
            bone('lock','head',(0,-35,860),(-60,-49,799))
        if self.plate=='V407':
            bone('wrap','hips',(0,-95,523),(-87,-123,374))

    def bind(self):
        for ob in self.parts:
            if ob.name=='Case belt':
                for v in ob.data.vertices:
                    v.co.x*=1.24
                    v.co.y*=1.21
            if ob.name.endswith(' case'):
                angle={'front':.63,'side':1.50,'rear':2.30}[ob.name.split()[1]]
                normal=V((sin(angle)*(-1 if ob.name.startswith('Right') else 1),-cos(angle),0))
                for v in ob.data.vertices:
                    # Flare the bottom away from the rising thigh. The case and
                    # catch stay on the belt as one rigid piece once fitted.
                    v.co+=normal*self.unit*(21+10*ease((517-(ob.matrix_world@v.co).z/self.unit)/70))
            if ob.name=='Cyan Y harness':
                # Only the coloured luminous piping gets emission. Keep dark webbing matte.
                mesh=ob.data
                mat=mesh.materials[0].copy()
                mat.name='Courier light'
                node=mat.node_tree.nodes.get('Principled BSDF')
                node.inputs['Emission Color'].default_value=(.01,.72,1.,1.)
                node.inputs['Emission Strength'].default_value=1.3
                mesh.materials.append(mat)
                dye=mesh.color_attributes['Dye']
                for face in mesh.polygons:
                    if dye.data[face.loop_start].color[2]>.5:
                        face.material_index=len(mesh.materials)-1
                continue
            if self.plate=='V307' and 'Joined seat' in ob.name:
                # A continuous cuff over the four toes, even at the rear.
                for v in ob.data.vertices:
                    if (ob.matrix_world@v.co).z/self.unit<61:v.co.z=51*self.unit-ob.location.z
            if any(k in ob.name for k in ('Memory apron','indigo riding skirt','linen underdress',
                                         'royal skirt','pale underskirt','fur border','Fur lined diagonal')):
                transform=ob.matrix_world.copy()
                for v in ob.data.vertices:
                    p=transform@v.co/self.unit
                    clearance=ease((531-p.z)/70)
                    if self.plate=='V307':
                        # Leave room for the raised knees at the inner side seam.
                        side=ease((abs(p.x)-38)/34)
                        p.x*=1+.18*side*ease((537-p.z)/52)
                    p.x*=1+.04*clearance
                    p.y*=1+.09*clearance
                    if ob.name in ('Fur lined diagonal','Memory apron'):
                        # Keep the ivory piping over the face of the moving gold skirt.
                        # The waist is caught by the belt. The long end wraps to the hip.
                        normal=V((p.x,p.y,0)).normalized()
                        p+=normal*(10+11*ease((552-p.z)/52))
                    v.co=transform.inverted()@(p*self.unit)
        super().bind()

    def weights(self,name,p):
        x,y,z=p
        d='.R' if name.startswith('Right') or x<0 else '.L'
        if name.endswith('front case'):return {'latch'+d:1}
        if name.endswith(' case') or 'hinge' in name.lower() and 'silk' not in name:
            return {'hips':1}
        if 'pauldron' in name:return {'upper_arm'+d:1}
        if 'forearm guard' in name:return {'forearm'+d:1}
        if 'elbow guard' in name:
            return {'upper_arm'+d:1}
        if name=='Left ear receiver':return {'ear.L':1}
        if 'collar' in name or name=='Winter fan':return {'chest':1}
        if name=='Porcelain forelock':return mix('head','lock',ease((855-z)/41))
        if 'studs' in name:return {'stud'+d:1}
        if 'bare treadle' in name:return {'foot'+d:1}
        if 'fur cuff' in name:return {'forearm'+d:1}
        if 'sleeve leaves' in name or 'blossom sleeve' in name:
            return mix('forearm'+d,'upper_arm'+d,ease((z-564)/64))
        if name=='Gathered shoulder wrap':
            return mix('chest','upper_arm'+d,ease((abs(x)-86)/51)*ease((724-z)/53))
        if name=='Chest webbing':
            return chain(['hips','spine','chest'],(z-536)/64)
        if 'hinged silk' in name:
            return mix('hips','pleat'+name[-1]+d,ease((544-z)/46))
        if name in ('Fur lined diagonal','Memory apron'):
            follow=ease((556-z)/23) if name=='Memory apron' else ease((539-z)/62)
            rear=ease((y+97)/95) if name=='Memory apron' else ease((y+57)/94)
            pivot='apron' if name=='Memory apron' else 'wrap'
            return {k:v for k,v in [('hips',1-follow),(pivot,follow*(1-rear)),('vent.R',follow*rear)] if v>0}
        if any(k in name for k in ('skirt','underdress','fur border')):
            follow=ease((539-z)/62)
            rear=ease((y+57)/94)
            drop=ease((406-z)/103)
            return {k:v for k,v in [('hips',1-follow),('panel'+d,follow*(1-rear)*(1-drop)),
                    ('hem'+d,follow*(1-rear)*drop),('vent'+d,follow*rear)] if v>0}
        return super().weights(name,p)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        run=clip=='run-loop'
        phase=t*tau
        push=sin(pi*t)**2 if work else 0
        courier=self.plate=='S107'
        tunnel=self.plate=='V107'
        loom=self.plate=='V307'
        host=self.plate=='V407'
        base='run-loop' if work and (courier or tunnel) else 'idle-loop' if work else clip
        delta,m=Fox.motion(self,base,(t*3)%1 if work and base=='run-loop' else t)
        if work and (courier or tunnel):
            yaw=(135 if courier else 85)*ease((t-.18)/.57)
            m.update(hips=rot(z=yaw),spine=rot(9+5*push,10*push,8*sin(phase)),
                     chest=rot(7,6*push,12*sin(phase)),neck=rot(-7,0,10*sin(phase)),
                     head=rot(-6,0,13*sin(phase)))
            if tunnel:delta.z-=17
        if work and loom:
            delta=V((0,21,-155))
            m.update(spine=rot(7+3*sin(2*phase)),chest=rot(6,0,7*sin(phase)),
                     neck=rot(4),head=rot(7+4*sin(2*phase),0,11*sin(phase)))
        if work and host:
            delta=V((-25*push,0,-8-17*push))
            m.update(spine=rot(4*push,0,22*push),chest=rot(0,0,24*push),
                     neck=rot(-4*push,0,22*push),head=rot(0,0,32*push))
        for s,d in SIDES:
            q=phase+(pi if s<0 else 0)
            end=self.points['foot'+d].copy()
            if work and tunnel:
                m["upper_arm"+d]=rot(0,-s*7)@m["upper_arm"+d]
                # Both the planted boot and its studs share the banked floor normal.
                # Turn in local support coordinates. A controller supplies world travel.
                travel=(3*t+(.5 if s<0 else 0))%1
                swing=max(0,(travel-.36)/.64)
                end.x-=s*11
                end.y=119*(cos(pi*swing) if swing else (2*travel/.36-1))
                end.z+=71*sin(pi*swing)**2+(.016/self.unit-2)*deploy(t,s)
                surface=rot(0,bank(t))
                a,b,c=self.leg(d,delta,surface@end,V((s*.16,-1,0)))
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@surface})
                joint=self.rig.pose.bones['stud'+d]
                joint.location=self.rest['stud'+d].inverted()@V((0,0,-.016*deploy(t,s)))
                joint.keyframe_insert('location',frame=round(t*64),group='stud'+d)
            if work and loom:
                # Adjacent treadles. Alternate the raised paw twice over two seconds.
                height=.5+.5*s*cos(2*phase)
                end+=V((s*14,-161,14+33*height))
                a,b,c=self.leg(d,delta,end,V((s*.17,-1,0)))
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
                m['upper_arm'+d]=rot(-76-6*sin(q),-s*14)
                m['forearm'+d]=rot(-49-17*cos(q),0,-s*18)
                m['hand'+d]=rot(7*cos(q))
            if work and host:
                # Lift the left heel and point the toe to expose the entire gilded sole.
                lift=push if s>0 else 0
                end+=V((s*28*lift,111*lift,111*lift))
                a,b,c=self.leg(d,delta,end,V((s*.28,-1,0)))
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@rot(67*lift)})
                m['upper_arm'+d]=rot(-12*push,-s*(14+16*push))
                m['forearm'+d]=rot(-14-22*push,0,-s*7)
            f=degrees(m['thigh'+d].to_euler().x)
            sit=work and loom
            if courier:
                m['latch'+d]=rot(min(0,f)*.89)
            if tunnel:
                for i in range(6):
                    # Let one edge yield after the next, with the back clear of the root.
                    motion=min(0,f)*ease((4-i)/3)
                    fan=(8 if run or work else 3)+2*sin(q-.24*i)
                    m['pleat'+str(i)+d]=rot(motion+(i-3)*fan*.47,-s*fan*sin(.47*(i+.48)))
            if loom or host:
                m['hem'+d]=rot((16 if sit else 0)+3*sin(q-.71),-s*2)
                m['vent'+d]=rot(7+3*sin(q-.83)+(12 if sit else 0),-s*(21 if sit else 5))
        lead=min(0,*[degrees(m['thigh'+d].to_euler().x) for s,d in SIDES])
        if loom:
            if work or clip in ('walk-loop','run-loop'):
                # Take up the right-hand ring while seated. This frees the woven
                # corner from the outer layer of the coat just below the belt.
                joint=self.rig.pose.bones['apron']
                pull=V((-29,0,5)) if work else V((-13,-5,3))*ease((-lead-14)/18)
                joint.location=self.rest['apron'].inverted()@(pull*self.unit)
                joint.keyframe_insert('location',frame=round(t*(64 if work else 20 if run else 30)),group='apron')
            m['apron']=rot(max(-93,lead-9)+1.6*sin(phase-.6),0)
            m['lock']=rot(1.7*sin(phase-.44),3*sin(phase-.93))
        if host:m['wrap']=rot(lead-9+2*sin(phase-.44),0)
        if loom or host:
            for s,d in SIDES:
                m['panel'+d]=rot(max(-89 if loom else -73,lead-6)+.6*sin(phase-.45),0)
                m['upper_arm'+d]=rot(0,-s*7)@m['upper_arm'+d]
        for i,k in enumerate(self.tail):
            lift=(22 if run else 8)+5*cos(2*phase-.41*i)
            sway=2.3*sin(phase-.42*i)
            if work and courier:
                sway=6*sin(phase-.48*i)-5*push
                lift+=39*push
            if work and tunnel:lift+=15*push
            if work and loom:
                lift+=16 if i==0 else 59
                sway*=.3
            if work and host:
                lift+=29*push
                sway+=2*push
            m[k]=rot(lift/7,sway)
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Womenswear(plate)
        rig.animate()
        rig.save()
