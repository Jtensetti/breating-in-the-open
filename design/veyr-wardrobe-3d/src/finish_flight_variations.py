"""Independent Wingfolk adult flight fittings, from unchanged atlas studies.

Accessory motion uses bounded angular springs integrated at 120 Hz and baked at
30 Hz. The GLB carries the baked result, not a Blender cloth modifier.
"""
from pathlib import Path
import sys
from math import sin,cos,pi,tau,sqrt,copysign
import bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_glade import Glade,Horn,Bear,CUT,SIDES,rot,mix,chain,pulse,ease
from finish_v303 import membranes
FIT={'V103':(1.755/900,67,86,119,162,'overhead_inspect'),
     'V203':(1.76/900,56,86,119,162,'crosswind'),
     'V403':(1.74/900,46,86,119,153,'pour')}
CUT.update(FIT)
WINGS=('fore wing','hind wing')
DUR={'idle-loop':72,'walk-loop':30,'run-loop':20,'turn':36}

def wing_grid(o,unit,hind):
    m=o.data
    vs=sorted({i for f in m.polygons if m.materials[f.material_index].diffuse_color[3]<.999 for i in f.vertices})
    assert len(vs)==481,(o.name,len(vs))
    def p(i,j):return m.vertices[vs[13*i+j]].co
    def at(t,u):
        y,x=t*36,u*12;i,j=min(35,int(y)),min(11,int(x))
        q=p(i,j).lerp(p(i,j+1),x-j).lerp(p(i+1,j).lerp(p(i+1,j+1),x-j),y-i)
        q.y+=(.075 if hind else .028)*ease(t*3)
        return q
    points=[at(i/18,j/4) for i in range(19) for j in range(5)]
    faces=[(q,q+1,q+6,q+5) for i in range(18) for j in range(4) for q in (i*5+j,)]
    if o.name.startswith('Right'):faces=[f[::-1] for f in faces]
    new=bpy.data.meshes.new(o.name+' fine membrane');new.from_pydata(points,[],faces)
    new.uv_layers.new();new.materials.append(bpy.data.materials.new('Wing underlay'))
    for f in new.polygons:f.use_smooth=True
    new.update();o.data=new
    return [o.matrix_world@points[j]/unit for j in (2,32,62,92)]


def springs(clip,amount,k):
    n=DUR.get(clip,64)*4; dt=1/120
    omega=tau/(n*dt);freq=sqrt(9.81/(.16+.065*k))
    x=v=0.;out=[]
    for i in range(9*n+1):
        p=i*omega*dt
        if i>=8*n and i%4==0:out.append(x)
        force=amount*(sin(p+.53*k)+.20*cos(2*p))
        v+=dt*(force-2*.42*freq*v-freq*freq*x)
        x+=dt*v
        if abs(x)>.16:x=max(-.16,min(.16,x));v*=-.1
    return out

class Flight(Glade):
    def __init__(self,code):
        self.k=0;self.plate=code;self.unit=FIT[code][0]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(code+'.blend')),load_ui=False,use_scripts=False)
        root=bpy.data.objects[code];parts=list(root.children)
        wings=[o for o in parts if o.name.endswith(' wing')]
        self.paths={};self.names={}
        for o in wings:
            side='.L' if o.name.startswith('Left') else '.R'
            hind=o.name.endswith('hind wing');prefix='hind' if hind else 'fore'
            self.paths[o.name]=wing_grid(o,self.unit,hind)
            self.names[o.name]=[prefix+'_'+k+side for k in ('root','mid','tip')]
        membranes(parts,self.names)
        untouched=('Shoulders and continuous sleeves','Joined seat and folded trousers','Nape','Left hand','Right hand','Cheeks and nose bridge','Brows and mouth')
        # Protect original shoulder seam, knees and facial / hand topology.
        cuts=[o for o in parts if o not in wings and o.name not in untouched]
        scores={o:len(o.data.loop_triangles)**.78 for o in cuts}
        total=sum(scores.values()); target=11500
        for o in cuts:
            bpy.context.view_layer.objects.active=o
            mod=o.modifiers.new('Reduced close fit','DECIMATE');mod.ratio=min(1.,target*scores[o]/total/len(o.data.loop_triangles));mod.use_collapse_triangulate=True
            bpy.ops.object.modifier_apply(modifier=mod.name);o.data.update()
        if code=='V403':
            # The upper seat stays underneath both the hip wrap and pleats;
            # delete its unseen faces rather than let the sleeve reveal a
            # hidden skin surface through the edge during the action pose.
            import bmesh
            seat=bpy.data.objects['Joined seat and folded trousers']
            bm=bmesh.new();bm.from_mesh(seat.data)
            hidden=[f for f in bm.faces if all((seat.matrix_world@v.co).z/self.unit>465 for v in f.verts)]
            bmesh.ops.delete(bm,geom=hidden,context='FACES');bm.to_mesh(seat.data);bm.free();seat.data.update()
        self.springs={}
        Horn.__init__(self,code,root)
        self.rig.name=self.rig.data.name='Wingfolk';self.rig['lineage']='Wingfolk'

    def accessories(self,bone):
        Glade.accessories(self,bone)
        for s,d in SIDES:
            if self.plate=='V203':
                bone('streamer'+d,'head',(s*26,23,863),(s*99,190,855))
            if self.plate=='V403':
                bone('lace'+d,'forearm'+d,(s*152,19,590),(s*195,43,331))
                bone('lace_tip'+d,'lace'+d,(s*195,43,331),(s*207,55,145))
        if self.plate=='V203':bone('plait','head',(0,43,817),(0,82,555))
        if self.plate=='V103':bone('coat_tail','hips',(-70,-18,537),(-119,12,201))
        if self.plate=='V403':bone('train','hips',(-69,-77,532),(-140,24,202))

    def fit(self):
        for o in self.parts:
            tr=o.matrix_world.copy(); inv=tr.inverted();name=o.name
            for v in o.data.vertices:
                x,y,z=tr@v.co/self.unit
                if name in self.paths:continue
                if self.plate=='V103' and ('storm collar' in name or name=='Collar stand'):
                    # Outer stepped collar: preserve the front opening and allow head tilt.
                    q=ease((z-734)/60);x*=1+.18*q;y*=1+.23*q;z-=13*q
                elif self.plate=='V103' and name in ('Runway tail','Right patch pocket'):
                    q=ease((533-z)/200);x*=1.24+.32*q;y*=1.34+.42*q
                elif self.plate=='V203' and name=='Black plait':
                    y-=13*ease((790-z)/95)
                elif self.plate=='V403' and 'waterfall' in name:
                    # Additional outward spacing from the hand, support the roots at elbow.
                    t=ease((590-z)/40);x+=copysign((39 if name.startswith('Left') else 12)*t,x);y+=10*t
                elif self.plate=='V403' and name=='Bias train':
                    t=ease((532-z)/95);x*=1.1+.60*t;y*=1.1+.86*t
                elif self.plate=='V403' and name in ('Apricot pleats','Violet hip wrap'):
                    t=ease((532-z)/95);x*=1+.12*t;y*=1+.22*t
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p;d='.L' if name.startswith('Left ') else '.R' if name.startswith('Right ') or x<0 else '.L'
        if name in self.paths:
            pts=self.paths[name];return chain(self.names[name],(pts[0].z-z)*3/(pts[0].z-pts[3].z)-.5)
        if name.endswith(' feelers'):return mix('head','feel'+d,ease((abs(x)-32)/25))
        if name.endswith(' cap streamer'):return mix('head','streamer'+d,ease((y-28)/55))
        if name=='Black plait':return mix('head','plait',ease((822-z)/90))
        if name=='Nape':return chain(['chest','neck','head'],(z-727)/30)
        if name in ('Brows and mouth','Cheeks and nose bridge','Combed hair','Rope bun','Smoke glasses','Swept locks','Crest','Wind cap','Swept side locks','Lilac curls','Crown','Pollen') or name.endswith(' ear'):return {'head':1.}
        if name.endswith(' wing socket') or 'collar' in name.lower():return {'chest':1.}
        if name.endswith(' hand'):return {'hand'+d:1.}
        if name=='Shoulders and continuous sleeves' and self.sleeve or name.endswith((' sleeve keepers',' flounce')):return Bear.weights(self,'sleeve',p)
        if name.endswith(' waterfall'):
            f=ease((589-z)/52);q=ease((340-z)/100)
            return {'forearm'+d:1-f,'lace'+d:f*(1-q),'lace_tip'+d:f*q}
        if name.endswith(' midnight bow'):return mix('forearm'+d,'lace'+d,ease((567-z)/110))
        if name.endswith((' shoe',' boot',' brocade ankle')):return Bear.weights(self,'boot',p)
        if name.endswith(' stirrup braid'):
            return mix('shin'+d,'thigh'+d,ease((z-228)/78)) if z>150 else Bear.weights(self,'boot',p)
        if name=='Joined seat and folded trousers' or name.endswith((' knee cap',' hip frogs')) or name=='Chart pouch':return Bear.weights(self,'trousers',p)
        if name in ('Runway tail','Right patch pocket'):return mix('hips','coat_tail',ease((540-z)/113))
        if name=='Bias train':return mix('hips','train',ease((536-z)/104))
        if name in ('Apricot pleats','Violet hip wrap','Jewel pin'):
            f=ease((530-z)/108);u=ease((30-y)/58);return {'hips':1-f,'front':f*u,'rear':f*(1-u)}
        return chain(['hips','spine','chest'],(z-520)/79)

    def motion(self,clip,t):
        delta,pose=Glade.motion(self,clip,t)
        p=t*tau;act=clip.startswith('action_');a=pulse(t,.05,.38,.65,.95) if act else 0
        gait=clip in ('run-loop','walk-loop');run=clip=='run-loop'
        if clip not in self.springs:self.springs[clip]=[springs(clip,2.1 if run or act else 1.0 if gait else .4,k) for k in range(8)]
        idx=round(t*DUR.get(clip,64));v=[s[idx]*180/pi for s in self.springs[clip]]
        if self.plate=='V103':
            pose['neck']=rot(x=-4*a);pose['head']=rot(x=-24*a,z=3*sin(p));pose['coat_tail']=rot(x=(12 if gait else 3)+v[0],y=-8*a+v[1])
        if self.plate=='V203':
            pose['head']=rot(z=-12*a,x=4*a);pose['plait']=rot(x=-6+v[0],y=8*a+v[1])
        if self.plate=='V403':
            pose['neck']=rot(x=-3*a);pose['head']=rot(x=-12*a,z=8*a);pose['train']=rot(x=9+v[0],y=-10+v[1])
        for s,d in SIDES:
            delay=.12 if s<0 else 0
            b=pulse(t,.05+delay,.35+delay,.64,.94) if act else 0
            for j,root in enumerate(('fore','hind')):
                out=(30 if self.plate=='V403' else 41)*(1-.29*j)*b
                pose[root+'_root'+d]=rot(x=8+j*4+v[j]*.35,y=-s*(5+out),z=s*(4*j))
                pose[root+'_mid'+d]=rot(x=v[2+j]*.75,y=-s*v[3+j]*.4)
                pose[root+'_tip'+d]=rot(x=v[4+j],y=-s*v[5+j]*.5)
            pose['feel'+d]=rot(x=-4*a+v[4],z=s*v[3])
            if self.plate=='V203':pose['streamer'+d]=rot(x=-5*a+v[4],z=15*a+v[5])
            elif self.plate=='V403':
                pose['upper_arm'+d]=rot((-19 if s>0 else -7)*a,(15*a-10*(1-a)) if s>0 else 10)
                pose['forearm'+d]=rot(-8-(58 if s>0 else 40)*a,y=(15 if s>0 else -25)*a)
                pose['hand'+d]=rot((-29 if s>0 else 12)*a,y=s*10*a)
                pose['lace'+d]=rot(x=38*a+v[5],y=-s*(7+v[6]))
                pose['lace_tip'+d]=rot(x=v[6],y=-s*v[7])
            elif self.plate=='V103':
                pose['upper_arm'+d]=rot(-21*a,-s*12);pose['forearm'+d]=rot(-38*a)
        if self.plate=='V403' and act:
            # Bring opposite palm beneath the pouring elbow using an analytic
            # two-link solve. The bow is supported, not pulled by a rigid IK chain.
            l0,l1=[self.points[k+'.L'] for k in ('upper_arm','forearm')]
            pouring_elbow=l0+pose['upper_arm.L']@(l1-l0)
            r0,r1,r2=[self.points[k+'.R'] for k in ('upper_arm','forearm','hand')]
            goal=pouring_elbow+V((-18,-17,-36))
            target=r2.lerp(goal,a)
            line=(target-r0).normalized();r=min((target-r0).length,(r1-r0).length+(r2-r1).length-.1)
            l,h=(r1-r0).length,(r2-r1).length
            along=(r*r+l*l-h*h)/(2*r)
            pole=V((-.35,-1,-.12));bend=(pole-line*pole.dot(line)).normalized()
            elbow=line*along+bend*sqrt(max(0,l*l-along*along))
            upper=(r1-r0).rotation_difference(elbow)
            lower=(r2-r1).rotation_difference(line*r-elbow)
            pose['upper_arm.R']=pose['upper_arm.R'].slerp(upper,a)
            pose['forearm.R']=pose['forearm.R'].slerp(upper.inverted()@lower,a)
            pose['hand.R']=lower.inverted()@rot(y=-84*a,x=-12*a)
            # Gravity: keep the unsupported falling lace upright while the
            # support forearm rises. Add the integrated angular response.
            for s,d in SIDES:
                # Cancel actual composed arm rotation before applying gravity
                # and the outboard bias of the four stiffened lace strips.
                parent=pose['upper_arm'+d]@pose['forearm'+d]
                pose['lace'+d]=parent.inverted()@rot(x=-33*a+v[5],y=-s*((32 if s>0 else 31)*a+7+v[6]))
        return delta,pose

if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        r=Flight(code);r.animate();r.save()
