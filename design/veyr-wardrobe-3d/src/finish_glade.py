"""Fit the first four Wingfolk women on in-memory copies of their own studies."""
from pathlib import Path
import math
from math import sin,cos,tau,pi
import sys
import bpy
from mathutils import Vector as V,Quaternion as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_horn_women import Horn,CUT,rot,ease,mix,chain,SIDES,pulse
from finish_quay import tailor
from finish_bear import Bear
from finish_v303 import membranes
from surface import prepare

CUT.update({
    '311':(.001985,54,76,108,136,'line_reach'),
    '321':(.002047,55,78,111,135,'first_stroke'),
    '331':(.001897,59,80,124,153,'gather_lift'),
    '341':(.001959,42,76,99,126,'near_open')
})
LABELS={'311':('outer wing','inner wing'),'321':('long wing','lesser wing'),
        '331':('long wing','lesser wing'),'341':('hindwing','forewing')}


def resample(o,code):
    # Keep the original cambers, diagonal veins and distinct socket locations.
    # The close surface uses a 5 by 19 grid and the packed amber vein atlas.
    n,m={'311':(8,34),'321':(8,34),'331':(6,26),'341':(10,34)}[code]
    mesh=o.data
    source=sorted({i for face in mesh.polygons
                   if mesh.materials[face.material_index].diffuse_color[3]<.999
                   for i in face.vertices})
    assert len(source)==(n+1)*(m+1),(o.name,len(source))
    def sample(i,j):return mesh.vertices[source[i*(n+1)+j]].co
    def pos(t,u):
        t*=m
        u*=n
        i,j=min(m-1,int(t)),min(n-1,int(u))
        def row(r):return sample(r,j).lerp(sample(r,j+1),u-j)
        return row(i).lerp(row(i+1),t-i)
    points=[pos(i/18,j/4) for i in range(19) for j in range(5)]
    faces=[(q,q+1,q+6,q+5) for i in range(18) for j in range(4) for q in (i*5+j,)]
    if o.name.startswith('Right'):faces=[f[::-1] for f in faces]
    if code=='341' and o.name.endswith('forewing'):
        # The short membrane starts just behind the long one.
        for point in points:point.y+=.014
    new=bpy.data.meshes.new(o.name)
    new.from_pydata(points,[],faces)
    new.uv_layers.new()
    new.materials.append(bpy.data.materials.new('Wing underlay'))
    for face in new.polygons:face.use_smooth=True
    new.update()
    o.data=new
    return [o.matrix_world@points[j] for j in (2,32,62,92)]


class Glade(Horn):
    def __init__(self,code):
        self.k=int(code[1])
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        root=bpy.data.objects[code]
        parts=list(root.children)
        opaque=[o for o in parts if not o.name.endswith('wing')]
        self.names={}
        self.paths={}
        for sign,d in SIDES:
            side='Left ' if sign>0 else 'Right '
            for i,label in enumerate(LABELS[code]):
                name=side+label
                keys=[('fore','hind')[i]+joint+d for joint in ('_root','_mid','_tip')]
                self.names[name]=keys
                self.paths[name]=[p/CUT[code][0] for p in resample(bpy.data.objects[name],code)]
        if self.k==4:
            for o in opaque:
                if o.name!='Trailing wrap and high step opening':continue
                for i,m in enumerate(o.data.materials):
                    if m.metallic>.31:
                        yarn=m.copy()
                        yarn.metallic=.2
                        o.data.materials[i]=yarn
        tailor(opaque,code)
        prepare(opaque)
        membranes(parts,self.names)
        super().__init__(code,root)
        self.rig.name=self.rig.data.name='Wingfolk'
        self.rig['lineage']='Wingfolk'

    def accessories(self,bone):
        for name,keys in self.names.items():
            parent='chest'
            for i,key in enumerate(keys):
                bone(key,parent,*self.paths[name][i:i+2])
                parent=key
        for s,d in SIDES:
            bone('feel'+d,'head',(s*22,-37,817),(s*77,-49,865))
            bone('braid'+d,'head',(s*32,19,800),(s*58,42,640))
        bone('front','hips',(0,-69,529),(0,-116,176))
        bone('rear','hips',(0,69,529),(0,106,177))
        if self.k==4:bone('fall','chest',(-78,9,706),(-112,30,579))

    def fit(self):
        for o in self.parts:
            name=o.name
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            if any(k in name for k in ('boot','sandal','slipper')):
                o.location.z-=min((tr@v.co).z for v in o.data.vertices)
            for v in o.data.vertices:
                x,y,z=tr@v.co/self.unit
                if name in self.paths:
                    # Shift the lower ends aft, leaving the first edge fixed.
                    f=ease((self.paths[name][0].z-z)/135)
                    y+=f*{1:42,2:48,3:46,4:36}[self.k]
                    step=self.paths[name][0].z-z
                    if self.k==2 and name.endswith('lesser wing'):y+=22*ease(step/70)
                    if self.k==3 and name.endswith('lesser wing'):y+=44*ease(step/81)
                    if self.k==4 and name.endswith('forewing'):y+=28*ease(step/24)
                elif self.k==2 and name in ('Split scout coat','Poppy embroidery'):
                    f=ease((557-z)/166)
                    x*=1+.34*f
                    y*=1+.26*f
                elif self.k==3 and name in ('Striped apron','Striped back drape'):
                    # Group dye by azimuth to preserve the striped repeat after reduction.
                    from math import atan2
                    clr=o.data.color_attributes.get('Dye')
                    if v.index==0:
                        for face in o.data.polygons:
                            pt=tr@face.center
                            u=atan2(pt.x,abs(pt.y))
                            tone=(.47,.057,.032,1) if abs((u+.12)%.24-.12)<.038 else (.98,.78,.54,1)
                            for c in face.loop_indices:clr.data[c].color=tone
                    x*=1.025
                    y*=1.04
                elif name=='Cascading curls':
                    y-=36*ease((778-z)/83)
                elif self.k in (2,3,4) and name in ('Riding breeches','Left leg','Right leg'):
                    axis=(1 if x>=0 else -1)*self.stance
                    f=ease((482-z)/93)*ease((z-48)/52)
                    x+=(axis-x)*.26*f
                    if self.k==3:x+=(axis*.7-x)*.38*ease((z-396)/44)
                    y*=1-.22*f
                elif self.k==4 and name in ('Trailing wrap and high step opening','Crossed pale sash'):
                    t=ease((531-z)/173)
                    x*=1+.29*t
                    y*=1+.46*t
                    if name=='Crossed pale sash':
                        x*=1.11
                        y*=1.17
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)
        bpy.context.view_layer.update()

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') else '.R' if name.startswith('Right ') or x<0 else '.L'
        if name in self.paths:
            pts=self.paths[name]
            return chain(self.names[name],(pts[0].z-z)*3/(pts[0].z-pts[3].z)-.5)
        if name in ('Neck and face','Portrait','Neck and shoulders','Clavicles and back'):
            return chain(['chest','neck','head'],(z-718)/26)
        if name.startswith(('Antennae','Paired antennae')) or 'feelers' in name:
            return mix('head','feel'+d,ease((abs(x)-29)/19))
        if name in ('Cascading curls','Silver locks') or 'plait' in name:
            return mix('head','braid'+d,ease((822-z)/57))
        if name in ('Eyes and pollen dots','Face and earrings','Smile','Gathered curls','Apple blossoms',
                     'Paired drop earrings','Swept dark hair','Tilted felt hat','Russet plumes'):
            return {'head':1.}
        if name=='Clasped shoulder fall':return mix('chest','fall',ease((742-z)/85))
        if 'muslin sleeve' in name:
            return mix('chest','upper_arm'+d,ease((747-z)/81))
        if any(s in name for s in (' arm',' hand',' sleeve',' shoulder')):
            return Bear.weights(self,name+' sleeve',p)
        if name in ('Gold wing apertures','Wing sockets'):return {'chest':1.}
        if any(s in name for s in (' boot',' sandal',' slipper',' leg','Riding breeches')):
            if z>=353:return mix('hips','thigh'+d,ease((488-z)/97))
            if z<113:return mix('foot'+d,'shin'+d,ease((z-51)/55))
            return mix('shin'+d,'thigh'+d,ease((z-228)/78))
        if name in ('Split scout coat','Poppy embroidery','Gathered marigold skirt','Striped apron',
                    'Striped back drape','Saffron underskirt','Burgundy gathering bows',
                    'Trailing wrap and high step opening','Crossed pale sash'):
            f=ease((529-z)/106)
            u=ease((59-y)/110)
            return {'hips':1-f,'front':u*f,'rear':(1-u)*f}
        return chain(['hips','spine','chest'],(z-525)/81)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        active=pulse(t,.05,.38,.63,.94) if work else 0
        reach,launch,gather,near=[active if self.k==j else 0 for j in (1,2,3,4)]
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        pivot=ease(t) if turn else 0
        delta=V((0,0,-4+1.4*sin(p)))
        if gait:
            delta.x=7*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*pivot)
            delta.z-=17*sin(pi*pivot)**2
        delta.z+=23*launch
        lean=(5 if run else 2 if gait else 1.2)+22*reach+14*launch
        twist=sin(p)*(3 if run else 1.5)+9*near
        pose={'hips':rot(z=90*pivot),'spine':rot(x=lean*.45,z=twist*.42),
              'chest':rot(x=lean*.55,z=twist*.58),'neck':rot(x=-.34*lean,z=-.35*twist),
              'head':rot(x=-.46*lean+sin(p-.55)-8*launch,z=4*sin(p)+9*near)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                contact=.42 if run else .60
                span=(76 if run else 54)*(.57 if self.k==4 else 1)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 25)*sin(pi*flight)**2
            if turn:
                step=min(1.,max(0.,2*pivot-(0 if s==1 else 1)))
                foot_angle=90*ease(step)-90*pivot
                end.x+=s*(29 if self.k==4 else 48)*sin(pi*pivot)**2
                end=rot(z=foot_angle)@end
                end.z+=29*sin(pi*step)**2
            end+=V((s*26,-12,64))*launch
            a,b,c=self.leg(d,delta,end,V((s*(.12+launch*.29),-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if run else 12)*cos(q) if gait else 1.3*sin(q)
            bend=(20 if run else 6)+(5 if gait else 1.1)*sin(q)
            pose['upper_arm'+d]=rot(swing-76*reach-31*launch-24*gather,-s*(10+76*gather))
            pose['forearm'+d]=rot(-bend-9*reach-21*launch-17*gather)
            pose['hand'+d]=rot(3*sin(q)+6*reach)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*1.6*sin(q)*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*2.7*sin(q)*f)
            pose['feel'+d]=rot(x=2*sin(q-.61),z=s*1.3*sin(q))
            pose['braid'+d]=rot(x=1.6*cos(p)+6*reach,y=-s*(3+11*gather))
            for j,root in enumerate(('fore','hind')):
                open_phase=near
                if work and self.k==4:
                    delay=0 if s>0 else .19
                    open_phase=pulse(t,.02+delay,.35+delay,.68,.94)
                stretch=44*reach+65*launch+61*gather+64*open_phase
                stroke=12*launch*sin(2*p)
                a=(3 if gait else 1)*sin(p-.26*j)
                pose[root+'_root'+d]=rot(x=9+a+8*launch+stroke,y=-s*(5+stretch*(1-.33*j)+a))
                pose[root+'_mid'+d]=rot(x=1.1*sin(p-.51)+stroke*.2,y=-s*(1.3+.8*sin(p-.42)))
                pose[root+'_tip'+d]=rot(x=1.6*sin(p-.97),y=-s*1.6*sin(p-.8))
        if self.k==4:pose['fall']=rot(x=6+1.2*sin(p-.6),y=8+6*near)
        pose['front']=rot(x=-(21 if run else 14 if gait or turn else (10 if self.k==4 else 4))+1.4*sin(p)-25*launch)
        pose['rear']=rot(x=(14 if run else 9 if gait or turn else 3)+sin(p-.6)+27*launch+5*near)
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Glade(plate)
        rig.animate()
        rig.save()
