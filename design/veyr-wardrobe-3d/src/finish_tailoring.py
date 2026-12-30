"""Rig four additional Foxfolk silhouettes with separate ornaments and seat actions."""
import sys
from pathlib import Path
from math import sin, cos, pi, tau
from mathutils import Vector as V, Quaternion as Q
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finish_fox import Fox, rot, ease, mix, chain, SIDES


class Tailoring(Fox):
    fits={'V115':(71,156,3,118,180,'drive'), 'V215':(68,159,1,112,185,'reins'),
          'V315':(69,168,7,90,189,'banquet'), 'V415':(55,159,-7,68,196,'depart')}
    cut='722'

    def accessories(self,bone):
        if self.plate=='V315':
            for length,z in [('Long',565),('Short',606)]:
                bone(length,'chest',(0,-86,z+16),(0,-86,z-12))
            bone('napkin','hips',(0,-65,528),(0,-98,335))
        if self.plate=='V415':
            bone('purse','hips',(42,-62,538),(78,-104,449))

    def bind(self):
        if self.plate=='V315':
            # Fit the linen between the moving lapels. Keep its central embroidery
            # and fringe intact while gathering the corners under the buckle.
            apron=next(ob for ob in self.parts if ob.name=='Front apron')
            space=apron.matrix_world
            for vertex in apron.data.vertices:
                p=space@vertex.co/self.unit
                p.x*=.86-.22*ease((p.z-425)/86)
                p.y-=9*ease((517-p.z)/40)
                vertex.co=space.inverted()@(p*self.unit)
        super().bind()

    def weights(self,name,p):
        x,y,z=p
        d='.R' if name.startswith('Right') or x<0 else '.L'
        # A buckle flourish shares the right spur mesh in the source study.
        if name=='Right boot rowel' and z>500:return {'hips':1}
        if name=='Ice goggles':return {'head':1}
        if name in ('Padded hood','Open storm collar','Gold standing collar','Knotted neckerchief'):
            return {'chest':1}
        if name=='Right thigh pocket':return {'thigh.R':1}
        if 'ear hoops' in name:return {'ear'+d:1}
        if 'sleeve flowers' in name or 'cuff zip' in name:
            return mix('forearm'+d,'upper_arm'+d,ease((z-564)/64))
        if name in ('Waistcoat embroidery','Open waistcoat'):
            return chain(['hips','spine','chest'],(z-536)/64)
        if 'breeches point' in name or name=='Cropped split jacket':
            return mix('hips','vent'+d,ease((533-z)/105))
        if name.endswith('medallion'):return {name.split()[0]:1}
        if name in ('Long chain','Short chain'):return {'chest':1}
        if name=='Front apron':return mix('hips','napkin',ease((519-z)/18))
        if name=='Left purse':return {'purse':1}
        if name=='Purse chain':return mix('hips','purse',ease((540-z)/50))
        if name.endswith('skirt'):
            follow=ease((535-z)/91)
            rear=ease((y-5)/90)
            drop=ease((385-z)/89)
            return {k:v for k,v in [('hips',1-follow),('panel'+d,follow*(1-rear)*(1-drop)),
                    ('hem'+d,follow*(1-rear)*drop),('vent'+d,follow*rear)] if v>0}
        return super().weights(name,p)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        drive=self.plate=='V115'
        ride=self.plate=='V215'
        dine=self.plate=='V315'
        leave=self.plate=='V415'
        phase=t*tau
        strike=sin(pi*t)**2
        # The guest begins seated. A single forward weight transfer leads the rise.
        sit=(1-ease((t-.18)/.68) if dine else 1.) if work and (drive or dine) else 0
        base='turn' if work and leave else 'idle-loop' if work else clip
        delta,m=super().motion(base,t)
        if work and (drive or dine):
            # Keep the boots planted. Carry the pelvis over them as the speaker
            # stands so that he leaves the bench behind his knees.
            delta=V((0,21*sit-142*(1-sit),-7-148*sit))
            lean=(8 if drive else 28)*strike
            glance=36*strike if drive else 0
            m.update(spine=rot(lean*.53,0,glance*.46),chest=rot(lean*.47,0,glance*.54),
                     neck=rot(-lean*.4,0,glance*.45),head=rot(-lean*.34,0,glance*.65))
        forward=[]
        for s,d in SIDES:
            q=phase+(pi if s<0 else 0)
            if work and (drive or dine):
                end=self.points['foot'+d]+V((s*37,-142,0))
                a,b,c=self.leg(d,delta,end,V((s*.19,-1,0)))
                m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
                m['upper_arm'+d]=rot(-42-12*strike if drive else -24*strike,-s*(10+20*strike))
                m['forearm'+d]=rot(-28 if drive else -64*ease(t/.26)*(1-ease((t-.52)/.36)),0,-s*16)
                m['hand'+d]=rot(8*strike)
            if work and ride:
                m['upper_arm'+d]=rot(-25-16*strike+s*6*sin(phase),-s*14)
                m['forearm'+d]=rot(-40-8*strike,0,-s*21)
                m['hand'+d]=rot(-13*strike,s*9*sin(q))
                m['chest']=rot(3+8*strike,0,7*sin(phase))
            if work and leave:
                m['chest']=rot(4*strike,0,13*sin(phase))
                m['head']=rot(2*strike,0,26*sin(phase))
                m['upper_arm'+d]=rot(20*sin(q),-s*16)
            a=m['thigh'+d]
            forward.append(a.to_euler().x)
            m['vent'+d]=rot(3+2*sin(q-.6),-s*(3+6*sit))
            if dine or leave:
                m['panel'+d]=a@rot(-3,-s*5)
                m['hem'+d]=rot(4*sin(q-.76),-s*1.6)
            if drive or ride:
                m['ear'+d]=rot(2*sin(q),s*2*sin(q-.4))
        if dine:
            m['Long']=rot(8*sin(phase-.58),9*sin(phase-.8))
            m['Short']=rot(5*sin(phase-.15),6*sin(phase-.25))
            m['napkin']=rot(min(0,min(forward)*57.296)-6-6*sit+1.6*sin(phase-.63))
        if leave:
            m['purse']=rot(min(0,forward[0]*57.296)-5+2*cos(phase-.5),-5*sin(phase-.43))
        if work:
            for i,k in enumerate(self.tail):
                # Fold the lower brush away from the floor on a low bench.
                lift=15*sit+((32 if leave else 9)*strike)
                if i>=1:lift+=(30 if drive else 47)*sit
                m[k]=rot((lift+5+3*cos(phase-.4*i))/7,(4 if leave else .3 if dine else 2)*sin(phase-.35*i))
        return delta,m


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Tailoring(plate)
        rig.animate()
        rig.save()
