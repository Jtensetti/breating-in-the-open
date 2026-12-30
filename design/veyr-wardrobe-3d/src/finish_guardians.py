"""First wardrobe guardian action copies. Preserve the editable high density studies."""
from pathlib import Path
import sys
import bpy
import bmesh
from math import sin,cos,tau,pi
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_horn_women import Horn,CUT,SIDES,rot,chain,mix,pulse,ease
from finish_bear import Bear
from finish_quay import tailor
from surface import prepare

CUT.update({
    '911':(.00208,64,87,118,136,'lookout'),
    '921':(.00210,67,86,109,119,'lookback'),
    '931':(.002075,72,89,118,147,'sow'),
    '941':(.00210,68,85,110,128,'wade')
})
TYPES=('Pale','Dark','Amber')


class Wildwood(Horn):
    def __init__(self,code):
        self.kind=k=int(code[1])
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        root=bpy.data.objects[code]
        parts=list(root.children)
        if code=='911':
            # The close mesh uses two-sided wool. The separate coarse inner
            # grid crossed the outer weave at the deep side pleats.
            for o in parts:
                if o.name!='Split russet cloak with side points' and 'lower mantle' not in o.name:continue
                bm=bmesh.new()
                bm.from_mesh(o.data)
                lining=[f for f in bm.faces if o.data.materials[f.material_index].name=='Pigment 5E271D']
                assert len(lining)>200
                bmesh.ops.delete(bm,geom=lining,context='FACES')
                bm.to_mesh(o.data)
                bm.free()
                o.data.update()
        if code=='941':
            # The continuous braid is gold thread, even though its pigment
            # is shared with the rigid sun pin in the editable study.
            for o in parts:
                if o.name not in ('Reed skirt','Root embroidery','Cross grain overskirt','Saffron lining'):continue
                for i,m in enumerate(o.data.materials):
                    if m.name=='Hammered coin':
                        yarn=m.copy()
                        yarn.metallic=.23
                        o.data.materials[i]=yarn
        tailor(parts,code)
        prepare(parts)
        super().__init__(code,root)

    def accessories(self,bone):
        self.rig['lineage']='Forest guardians'
        k=self.kind
        for s,d in SIDES:
            bone('spray'+d,'head',(s*35,0,842),(s*77,4,886))
            if k==1:
                bone('lock'+d,'chest',(s*34,-64,758),(s*53,-91,596))
                bone('tassel'+d,'lock'+d,(s*53,-91,596),(s*56,-112,524))
            if k==2:
                bone('side'+d,'head',(s*42,20,814),(s*49,63,657))
            if k==3:
                bone('curl'+d,'head',(s*31,19,841),(s*68,80,610))
        bone('locks','head',(0,41,812),(0,85,716))
        bone('ends','locks',(0,85,716),(0,101,574))
        if k==1:
            bone('pack','chest',(0,86,669),(0,126,477))
            bone('berries','pack',(-77,149,652),(-96,178,774))
            bone('cloak','hips',(0,65,521),(0,103,179))
            bone('tabard','hips',(0,-74,516),(0,-96,334))
        if k==2:
            bone('plait','chest',(0,104,782),(0,128,557))
            bone('knot','chest',(26,-68,632),(39,-81,541))
        if k in (3,4):
            bone('front','hips',(0,-68,530),(0,-141,162))
            bone('rear','hips',(0,75,530),(0,120,115))
        if k==3:
            for i,colour in enumerate(TYPES):
                x=(i-1)*55
                bone('seed'+str(i),'front',(x,-122,483),(x,-146,378))
        if k==4:
            bone('mantle','chest',(-74,0,693),(-117,70,485))
            bone('mantle_tip','mantle',(-117,70,485),(-160,90,245))

    def fit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            if 'boot' in name or 'sandal' in name:
                o.location.z-=min((tr@v.co).z for v in o.data.vertices)
            for v in o.data.vertices:
                x,y,z=tr@v.co/self.unit
                if self.kind==1 and name in ('Split russet cloak with side points','Pale ash tree on centre back'):
                    f=ease((567-z)/96)
                    x*=1+.20*f
                    y*=1+.21*f
                elif self.kind==1 and name.endswith('voluminous trouser leg'):
                    axis=(1 if x>=0 else -1)*(59+6*ease((349-z)/103))
                    x=axis+(x-axis)*(.79+.21*ease((236-z)/70))
                    y*=.78+.22*ease((236-z)/70)
                elif self.kind==2 and ('shoulder plait' in name or 'Rear plait' in name):
                    y+=(26 if 'Rear' in name else 13)*ease((824-z)/87)
                elif self.kind==3 and name.endswith(' leg'):
                    axis=(1 if x>=0 else -1)*(59+10*ease((348-z)/172))
                    x=axis+(x-axis)*(.61+.39*ease((169-z)/82))
                    y*=.72+.28*ease((169-z)/82)
                elif self.kind==3 and name in ('Dark underlayer','Mycelium tier','Middle tier','Short upper tier','Rear saffron apron'):
                    width=ease((525-z)/154)
                    x*=1+.17*width
                    y*=1+.16*width
                elif self.kind==3 and name=='Front saffron apron':
                    width=ease((525-z)/154)
                    x*=1+.17*width
                    y*=1+.16*width
                    y-=12*ease((548-z)/55)
                elif self.kind==3 and ' seed' in name:
                    y-=25
                elif self.kind==4 and name.endswith(' leg'):
                    axis=(1 if x>=0 else -1)*53
                    x=axis+(x-axis)*(.82+.18*ease((117-z)/80))
                    y*=.83+.17*ease((117-z)/80)
                elif self.kind==4 and name in ('Rope fall','Nape ropes','Shoulder ropes'):
                    y+=(33 if name=='Rope fall' else 16)*ease((814-z)/66)
                elif self.kind==4 and name in ('Cross grain overskirt','Saffron lining','Reed skirt','Root embroidery'):
                    # Fan the shortened hem out below the calf so the inner
                    # edge also clears the returning foot during the stride.
                    flare=ease((190-z)/140)
                    x*=1+.12*flare
                    y*=1+.15*flare
                    z+=44*ease((180-z)/129)
                    f=ease((548-z)/151)
                    x*=1+.24*f
                    y*=1+.29*f
                    if name=='Cross grain overskirt':
                        x*=1+.09*ease((565-z)/65)+.19*ease((321-z)/110)+.39*ease((y-39)/42)*ease((350-z)/142)
                        y*=1+.10*ease((565-z)/65)
                    if name=='Saffron lining':
                        y-=29*ease((552-z)/47)
                elif self.kind==4 and name=='Navy mantle':
                    y+=max(-1,min(1,y/45))*23*ease((705-z)/96)
                    x-=24*ease((680-z)/89)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)
        bpy.context.view_layer.update()

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left') else '.R' if name.startswith('Right') or x<0 else '.L'
        k=self.kind
        if any(s in name for s in ('seasonal leaves','autumn foliage','autumn leaves','autumn shoots')):
            return {'spray'+d:1.}
        if name in ('Neck and face','Jaw and neck','Portrait'):
            return chain(['chest','neck','head'],(z-707)/28)
        if k==2 and name=='Rear plait and woven tendril':
            return mix('head','plait',ease((822-z)/48))
        if name in ('Silver nape plait','Nape ropes','Rope fall','Shoulder ropes',
                    'Rear plait and woven tendril','Woven roots'):
            return chain(['head','locks','ends'],(829-z)/91)
        if 'shoulder plait' in name:return mix('head','side'+d,ease((824-z)/69))
        if 'falling hair' in name:return mix('head','curl'+d,ease((812-z)/74))
        if name=='Silver front plaits':
            return chain(['head','lock'+d,'tassel'+d],(816-z)/134)
        if name in ('Green shoots and buds','Pressed maple wreath','Swept dreadlocks','Centre parted hair',
                    'Dark ringlets','Hair','Lips and expression lines','Mouth','Cheek and temple filaments',
                    'Eyes and cheek markings','Brown eyes and markings','Smile','Mycelium cheek marks',
                    'Amber eyes and painted cheek branches') or any(t in name for t in ('antler','temple curls',' ear','pendant')):
            return {'head':1.}
        if any(s in name for s in ('sleeve',' hand',' arm')):
            return Bear.weights(self,name+' sleeve',p)
        if any(s in name for s in ('boot','sandal','puttees',' leg','suede thigh','kneepad')):
            if z>=353:return mix('hips','thigh'+d,ease((488-z)/97))
            if z<113:return mix('foot'+d,'shin'+d,ease((z-51)/55))
            return mix('shin'+d,'thigh'+d,ease((z-228)/78))
        if k==1:
            if name=='Berry stems':return mix('pack','berries',ease((z-633)/67))
            if name in ('Canvas pack','Pack flap with tree'):return {'pack':1.}
            if name in ('Split russet cloak with side points','Pale ash tree on centre back'):
                a=ease((67-y)/131)
                w=ease((567-z)/99)
                return {'hips':1-w,'tabard':a*w,'cloak':(1-a)*w}
            if 'tabard' in name:return mix('hips','tabard',ease((530-z)/123))
            if 'mantle' in name or 'shoulder cape' in name:
                return mix('chest','upper_arm'+d,.36*ease((abs(x)-58)/81))
            if name in ('Folded front opening hood','Gold rescue harness'):return {'chest':1.}
        if k==2:
            if name=='Gathered side knot and tails':return mix('chest','knot',ease((644-z)/55))
            if 'buckle' in name or name in ('Tooled leather belt','Saddle breeches'):return {'hips':1.}
            if name in ('Overlapping rust wrap','Centre back facing') or 'jacket' in name or 'embroidery' in name:
                return {'chest':1.}
        if k==3:
            for i,colour in enumerate(TYPES):
                if name.startswith(colour+' seed'):return {'seed'+str(i):1.}
            if name=='Front saffron apron':
                if z>=510:return mix('hips','front',ease((535-z)/103))
                w=ease((510-z)/60)*ease((108-abs(x))/28)
                pin=(1-w)*(1-ease((535-z)/103))
                return {**{a:b*w for a,b in chain(['seed0','seed1','seed2'],1+x/55).items()},'front':1-w-pin,'hips':pin}
        if k==4:
            if name in ('Navy mantle','Mycelium and fruiting bodies'):
                return chain(['chest','mantle','mantle_tip'],(689-z)/228)
            if name=='Sun pin':return {'chest':1.}
        if name in ('Dark underlayer','Mycelium tier','Middle tier','Short upper tier','Rear saffron apron',
                    'Reed skirt','Saffron lining','Cross grain overskirt','Root embroidery'):
            if k==4:
                # The lining and overskirt occupy neighbouring bands. Use
                # the same local hinge gradient for all the overlapping cuts.
                front=ease((116-y)/205)
                return mix('rear','front',front)
            w=ease((535-z)/103)
            a=ease((47-y)/92)
            return {'hips':1-w,'front':a*w,'rear':(1-a)*w}
        return chain(['hips','spine','chest'],(z-522)/83)

    def motion(self,clip,t):
        k=self.kind
        p=t*tau
        act=pulse(t,.05,.40,.62,.97) if clip.startswith('action_') else 0
        scan,back,sow,wade=[act if j==k else 0. for j in (1,2,3,4)]
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        pivot=ease(t) if turn else 0
        delta=V((0,0,-4+1.4*sin(p)))
        if gait:
            delta.x=10*cos(p)
            delta.z-=(26 if run else 16)+(7 if run else 5)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*pivot)
            delta.z-=21*sin(pi*pivot)**2
        delta+=V((-28*wade,23*sow,-21*sow-4*wade))
        lean=(7 if run else 3 if gait else 1.4)+42*sow-3*scan+4*wade
        twist=sin(p)*(4 if run else 2)*(1-act)+37*back
        pose={'hips':rot(z=90*pivot+10*back),'spine':rot(x=lean*.45,z=twist*.42),
              'chest':rot(x=lean*.55,z=twist*.58),'neck':rot(x=-.34*lean-8*scan,z=-.35*twist+36*back),
              'head':rot(x=-.46*lean+sin(p-.55)-23*scan+26*sow,z=4*sin(p)+44*back-15*wade),
              'locks':rot(x=1.5*sin(p-.46)+17*scan-31*back+6*wade,z=-33*back),
              'ends':rot(x=1.7*sin(p-.94)+5*scan+12*back+6*wade,z=1.5*cos(p)-15*back)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                contact=.42 if run else .60
                span=(95 if run else 65)*(.67 if k==4 else 1)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 25)*sin(pi*flight)**2
            if turn:
                step=min(1.,max(0.,2*pivot-(0 if s==1 else 1)))
                foot_angle=90*ease(step)-90*pivot
                end.x+=s*36*sin(pi*pivot)**2
                end=rot(z=foot_angle)@end
                end.x+=s*11*sin(pi*pivot)**2
                end.z+=29*sin(pi*step)**2
            if s==1:end+=V((-4,-75,94))*wade
            a,b,c=self.leg(d,delta,end,V((s*(.12-.28*wade),-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if run else 12)*cos(q) if gait else 1.3*sin(q)
            bend=(20 if run else 6)+(5 if gait else 1.1)*sin(q)
            spread=[0,5,8,7,5][k]+sow*4+wade*(18 if s>0 else 4)
            if k==4 and s<0:
                swing=swing*.23+11*wade
                spread=10
                bend*=.4
            pose['upper_arm'+d]=rot(swing-21*sow-11*wade,-s*spread)
            pose['forearm'+d]=rot(-bend-12*sow)
            pose['hand'+d]=rot(3*sin(q)-8*sow)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*1.6*sin(q)*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*2.7*sin(q)*f)
            pose['spray'+d]=rot(x=1.2*sin(q-.6),z=s*1.5*sin(q))
            if k==1:
                pose['lock'+d]=rot(x=1.6*cos(q)-1.4*scan)
                pose['tassel'+d]=rot(x=-3+2.6*cos(q-.56))
            if k==2:pose['side'+d]=rot(x=3+sin(q)+13*back,z=-47*back)
            if k==3:pose['curl'+d]=rot(x=3+2*sin(q)-6*sow)
        if k==1:
            pose['pack']=rot(x=1.3+.9*sin(p))
            pose['berries']=rot(x=-1.8*sin(p-.8)-16*scan,y=-8*scan)
            pose['cloak']=rot(x=(19 if run else 12 if gait or turn else 4)+1.2*sin(p))
            pose['tabard']=rot(x=-(23 if run else 17 if gait or turn else 5)+1.7*sin(p))
        if k==2:pose['plait']=rot(x=4+3*sin(p-.39)+7*back,y=13*back)
        if k==2:pose['knot']=rot(x=-5+2*sin(p)-6*back,y=5*sin(p-.4))
        if k in (3,4):
            pose['front']=rot(x=-(22 if run else 16 if gait or turn else 5)+1.4*sin(p)-29*wade-9*sow)
            pose['rear']=rot(x=(15 if run else 12 if gait or turn else 3)+sin(p-.63))
        if k==3:
            for i in range(3):
                tip=pulse(t,.05+.08*i,.37+.08*i,.54+.08*i,.8+.08*i) if act else 0
                pose['seed'+str(i)]=rot(x=-1.2*sin(p-.34*i)-(28+6*i)*tip)
        if k==4:
            pose['mantle']=rot(x=3+1.1*sin(p-.6),y=11+4*wade)
            pose['mantle_tip']=rot(x=3+1.6*sin(p-.98),y=3*cos(p))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Wildwood(plate)
        rig.animate()
        rig.save()
