"""V207 · The Dust Rider. Rig a reduced, transient copy of the saved study.

Blender: -P src/finish_v207.py -- V207
Writes rigged/V207.glb only. blend/V207.blend is opened, never saved.
"""
from pathlib import Path
from math import sin, cos, pi, tau
import hashlib
import sys
import bpy
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_fox import Fox, SIDES, rot, ease, mix, chain
from surface import prepare

CODE='V207'
U=1.75/906
BUDGET=17800
BRUSH='White tipped brush'      # review_export measures floor clearance by this name
EXPECTED={'Riding breeches','Left riding boot','Right riding boot','Blouse and placket',
          'Saddle belt','Split riding jacket','Cornflower embroidery','Left embroidered sleeve',
          'Right embroidered sleeve','Left gloved hand','Right gloved hand','Brush',
          'Mask and ruff','Gaze','Tufted ears','Upturned felt hat','Braided chin cord'}
# Static brush: height, sideways centre. The drawing hangs it on the centreline.
SWEEP=[(144,37),(173,41),(201,44),(238,48),(276,46),(311,41),(349,34),(393,23),(439,11),(487,2),(527,0)]
# Brush joints after fitting (Y,Z).
PATH=[(70,533),(95,487),(109,430),(118,370),(124,310),(125,250),(121,196),(105,144)]


# ---- Reduction. Keep a subset of the original sewn rows and columns. ----

def offset(p,a,b):
    d=b-a
    t=max(0.,min(1.,(p-a).dot(d)/max(d.length_squared,1e-12)))
    return (p-a-d*t).length


def pick(rows,tol,gap=1e9):
    """Insert the row furthest from the current chords until all lie within tol."""
    memo={}
    def score(a,b):
        if (a,b) not in memo:
            best=(0.,None)
            for r in range(a+1,b):
                e=max(offset(p,u,w) for p,u,w in zip(rows[r],rows[a],rows[b]))
                if best[1] is None or e>best[0]:best=(e,r)
            if b-a>1 and best[0]<=tol and max((w-u).length for u,w in zip(rows[a],rows[b]))>gap:
                best=(tol*1.001,(a+b)//2)
            memo[a,b]=best
        return memo[a,b]
    keep=[0,len(rows)-1]
    while True:
        e,r=max((score(a,b) for a,b in zip(keep,keep[1:])),key=lambda k:k[0])
        if r is None or e<=tol:return keep
        keep=sorted(keep+[r])


def spaced(n,k,closed=True):
    k=min(n,k)
    if closed:return sorted({round(i*n/k) for i in range(k)})
    return sorted({round(i*(n-1)/(k-1)) for i in range(k)})


def around(n,q):
    # Belt/piping and brim/piping share source counts, so their corners stay aligned.
    return max(9,round(min(24,n*.5)*q))


class Island:
    """One connected primitive. Decode form.py's row and column order where present."""
    def __init__(self,points,polys,contiguous):
        self.p,self.polys=points,polys
        self.n=0
        quads={frozenset(f[0]):f for f in polys if len(f[0])==4}
        if not contiguous or not quads:return
        first=sorted(next(f[0] for f in polys if len(f[0])==4))
        n,count=first[2],len(points)
        if n<3 or first!=[0,1,n,n+1] or count%n not in (0,2):return
        m=count//n
        self.ball=count%n==2
        if m<2:return
        self.n,self.m,self.quads=n,m,quads
        self.ring=frozenset((0,n-1,n,2*n-1)) in quads
        self.loop=m>2 and frozenset((0,1,(m-1)*n,(m-1)*n+1)) in quads
        self.cap=any(len(f[0])==n and set(f[0])==set(range(n)) for f in polys)

    def at(self,r):
        return self.p[r*self.n:(r+1)*self.n]

    def source(self,r,c):
        n,b,d=self.n,(c+1)%self.n,(r+1)%self.m
        return self.quads.get(frozenset((r*n+c,r*n+b,d*n+c,d*n+b)),self.polys[0])


def plan(name,g,q):
    """Return rows, columns, ring, caps, section growth and flat shading."""
    n,m=g.n,g.m
    if g.ball:
        c=(g.p[-1]+g.p[-2])*.5
        r=max((p-c).length for p in g.p)
        if name=='Gaze' and r>=2.4:k,rings=9,3
        elif r<3.2:k,rings=4,1
        elif r<8:k,rings=5,2
        else:k,rings=max(8,round(9*q)),3
        rows=sorted({min(m-1,max(0,round((j+1)*(m+1)/(rings+1))-1)) for j in range(rings)})
        return rows,spaced(n,k),True,False,1.12 if k<=5 else 1.,False
    row=g.at(m//2)
    c=sum(row,V())/n
    d=[(p-c).length for p in row]
    r=sum(d)/n
    circle=g.ring and n<=10 and min(d)>.9*max(d)
    boot='boot' in name
    if g.ring and n==6 and m==5 and not circle and g.cap:
        return [0,2,4],[4,0,2],False,False,1.,False       # ridged leaf, lock or petal
    if g.ring and n==8 and not circle and boot:
        return pick([[p[i] for i in (1,2,5,6)] for p in map(g.at,range(m))],.8/q),[1,2,5,6],True,True,1.,True
    if circle:
        k=5 if 'hand' in name and r>3 else 4 if name=='Saddle belt' and g.loop and m==8 else 3
        if g.loop:
            rows=list(range(m)) if m<=9 else spaced(m,around(m,q) if m in (40,64) else max(8,round(m*.36*q)))
        elif m>60 and name=='Braided chin cord':rows=spaced(m,19,False)
        elif boot and m==3:rows=[0,2]
        else:rows=pick([g.at(i) for i in range(m)],(.3+.1*r)/q)
        return rows,spaced(n,k),True,g.cap and k==5,{3:1.22,4:1.1,5:1.05}[k],False
    if g.ring:
        cols=list(range(n)) if n<=10 else spaced(n,around(n,q))
        tol=.3 if name=='Riding breeches' else .45
        rows=pick([[g.at(i)[j] for j in cols] for i in range(m)],tol/q,38)
        return rows,cols,True,g.cap,1.,boot and n==22
    cols=pick([[g.at(i)[j] for i in range(m)] for j in range(n)],.5/q)
    rows=pick([[g.at(i)[j] for j in cols] for i in range(m)],.5/q,45)
    return rows,cols,False,False,1.,False


def normal(points):
    if len(points)==4:return (points[2]-points[0]).cross(points[3]-points[1])
    return (points[1]-points[0]).cross(points[2]-points[0])


def sew(name,g,q):
    """Return vertices, faces, material indices and smooth flags."""
    if not g.n:
        return list(g.p),[f[0] for f in g.polys],[f[1] for f in g.polys],[len(f[0])<5 for f in g.polys]
    rows,cols,ring,cap,grow,flat=plan(name,g,q)
    k,h=len(cols),len(rows)
    verts,faces,tone,smooth=[],[],[],[]
    for r in rows:
        pts=g.at(r)
        c=sum(pts,V())/g.n
        verts.extend(c+(pts[j]-c)*grow for j in cols)
    facing=0.
    for i in range(h if g.loop else h-1):
        i2=(i+1)%h
        r=(rows[i]+((rows[i2]-rows[i])%g.m)//2)%g.m
        for j in range(k if ring else k-1):
            j2=(j+1)%k
            c=(cols[j]+((cols[j2]-cols[j])%g.n)//2)%g.n
            f=(i*k+j,i*k+j2,i2*k+j2,i2*k+j)
            _,index,was=g.source(r,c)
            facing+=normal([verts[v] for v in f]).dot(was)
            faces.append(f);tone.append(index);smooth.append(not flat)
    if g.ball:
        bottom=len(verts)
        verts.extend(g.p[-2:])
        centre=(verts[-1]+verts[-2])*.5
        facing=0.
        for j in range(k):
            j2=(j+1)%k
            for f in ((bottom,j2,j),(bottom+1,(h-1)*k+j,(h-1)*k+j2)):
                pts=[verts[v] for v in f]
                facing+=normal(pts).dot(sum(pts,V())/3-centre)
                faces.append(f);tone.append(g.polys[0][1]);smooth.append(True)
    if cap:
        faces.extend([tuple(reversed(range(k))),tuple(range((h-1)*k,h*k))])
        tone.extend([g.source(0,0)[1],g.source(g.m-2,0)[1]])
        smooth.extend([False,False])
    if facing<0:faces=[tuple(reversed(f)) for f in faces]
    return verts,faces,tone,smooth


def read(ob):
    data,world=ob.data,ob.matrix_world.copy()
    points=[world@v.co/U for v in data.vertices]
    up=list(range(len(points)))
    def find(i):
        while up[i]!=i:
            up[i]=up[up[i]]
            i=up[i]
        return i
    for f in data.polygons:
        a=find(f.vertices[0])
        for i in f.vertices[1:]:
            b=find(i)
            if a!=b:up[b]=a
    ids,polys={},{}
    for i in range(len(points)):ids.setdefault(find(i),[]).append(i)
    for f in data.polygons:
        polys.setdefault(find(f.vertices[0]),[]).append((tuple(f.vertices),f.material_index,f.normal.copy()))
    out=[]
    for key,fs in polys.items():
        own=ids[key]
        place={v:i for i,v in enumerate(own)}
        out.append(Island([points[i] for i in own],[(tuple(place[i] for i in f),t,w) for f,t,w in fs],
                          own[-1]-own[0]+1==len(own)))
    return out


# ---- Fit corrections in plate units ----

def table(rows,z):
    if z<=rows[0][0]:return rows[0][1]
    for (a,x),(b,y) in zip(rows,rows[1:]):
        if z<=b:return x+(y-x)*(z-a)/(b-a)
    return rows[-1][1]


def fit(name,p):
    p=p.copy()
    x,y,z=p
    side=1 if x>=0 else -1
    if name in ('Split riding jacket','Cornflower embroidery'):
        # Ease over the belt, then open the points either side of the brush root.
        w=ease((597-z)/32)
        p.x*=1+.28*w
        p.y*=1+.25*w
        p.x+=side*9*ease((566-z)/36)*ease((75-abs(x))/45)*ease(y/40)
    elif name==BRUSH:
        p.x-=table(SWEEP,z)
        p.y+=8*ease((500-z)/90)
    elif 'breeches' in name:
        # The static hip is deeper than the side drawing.
        p.y=3+(y-3)*(1-.12*ease((z-372)/50)*ease((535-z)/45))
    elif name=='Gaze':
        p.z-=.17*(abs(x)-21)                           # level the scowling brow
    elif 'boot' in name:
        p.z=max(0,z)
    return p


def reduce(parts):
    source=[(ob,read(ob)) for ob in parts]
    for step in range(19):
        q=1.08-.04*step
        output,totals=[],{}
        for ob,islands in source:
            groups={}
            for g in islands:
                verts,faces,tone,smooth=sew(ob.name,g,q)
                target=BRUSH if ob.name=='Brush' else ob.name
                if target=='Riding breeches':
                    x=sum(v.x for v in g.p)/len(g.p)
                    if abs(x)>6:target=('Left' if x>0 else 'Right')+' riding breeches'
                bag=groups.setdefault(target,([],[],[],[]))
                n=len(bag[0])
                bag[0].extend(verts)
                bag[1].extend(tuple(n+i for i in f) for f in faces)
                bag[2].extend(tone)
                bag[3].extend(smooth)
            output.append((ob,groups))
            totals[ob.name]=sum(len(f)-2 for b in groups.values() for f in b[1])
        if sum(totals.values())<=BUDGET:break
    else:
        raise ValueError('Triangle budget not met: '+str(totals))
    print('REDUCTION',CODE,sum(totals.values()),'quality %.2f'%q,totals,flush=True)
    loose=sum(not g.n for _,gs in source for g in gs)
    print('UNDECODED ISLANDS',loose,'(2 lapel fans expected)',flush=True)
    result=[]
    for ob,groups in output:
        world,parent,collection=ob.matrix_world.copy(),ob.parent,ob.users_collection[0]
        inverse=world.inverted()
        targets=[]
        for i,name in enumerate(groups):
            if i:
                copy=bpy.data.objects.new(name,ob.data.copy())
                collection.objects.link(copy)
                copy.parent=parent
                copy.matrix_world=world
                targets.append(copy)
            else:targets.append(ob)
        for target,(name,(verts,faces,tone,smooth)) in zip(targets,groups.items()):
            target.name=name
            data=target.data
            data.clear_geometry()
            data.from_pydata([inverse@(fit(name,p)*U) for p in verts],[],faces)
            for f,index,soft in zip(data.polygons,tone,smooth):
                f.material_index=index
                f.use_smooth=soft
            data.update()
            data.validate(clean_customdata=False)
            result.append(target)
    bpy.context.view_layer.update()
    return result


# ---- Rig and motion ----

class Rider(Fox):
    def __init__(self):
        self.plate,self.verb,self.unit=CODE,'trot',U
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(CODE+'.blend')),load_ui=False,use_scripts=False)
        bpy.context.view_layer.update()
        self.root=bpy.data.objects[CODE]
        parts=[o for o in self.root.children if o.type=='MESH']
        if {o.name for o in parts}!=EXPECTED:
            raise ValueError('Unexpected sections: '+str(sorted({o.name for o in parts}^EXPECTED)))
        top=max((o.matrix_world@v.co).z for o in parts for v in o.data.vertices)/U
        if not 895<top<925:raise ValueError('Unexpected scale, top at %.1f units'%top)
        self.parts=reduce(parts)
        print('MATERIALS',prepare(self.parts),flush=True)
        data=bpy.data.armatures.new('Salt Hoof')
        self.rig=bpy.data.objects.new('Salt Hoof',data)
        self.root.users_collection[0].objects.link(self.rig)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=data.edit_bones.new(name)
            joint.head,joint.tail=V(a)*U,V(b)*U
            if parent:joint.parent=data.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,80))
        bone('hips','root',(0,0,466),(0,0,548))
        bone('spine','hips',(0,0,548),(0,-2,628))
        bone('chest','spine',(0,-2,628),(0,0,722))
        bone('neck','chest',(0,0,730),(0,-2,772))
        bone('head','neck',(0,-2,772),(0,3,850))
        bone('Seat','hips',(0,30,432),(0,30,456))
        bone('cord','chest',(3,-60,716),(4,-77,668))
        bone('cord_tip','cord',(4,-77,668),(4,-50,594))
        for s,d in SIDES:
            shoulder,elbow,wrist=(s*75,0,695),(s*96,5,580),(s*123,-29,466)
            hip,knee,ankle,ball=(s*42,4,462),(s*47,-5,281),(s*60,4,62),(s*67,-66,16)
            bone('shoulder'+d,'chest',(s*28,0,706),shoulder)
            bone('upper_arm'+d,'shoulder'+d,shoulder,elbow)
            bone('forearm'+d,'upper_arm'+d,elbow,wrist)
            bone('hand'+d,'forearm'+d,wrist,(s*124,-36,397))
            bone('Grip'+d[1:],'hand'+d,(s*117,-40,418),(s*117,-65,418))
            bone('thigh'+d,'hips',hip,knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,ball)
            bone('toe'+d,'foot'+d,ball,(s*71,-100,12))
            bone('Sole'+d,'foot'+d,(s*62,-25,0),(s*62,-50,0))
            bone('ear'+d,'head',(s*37,3,846),(s*42,3,872))
            bone('ear_tip'+d,'ear'+d,(s*42,3,872),(s*52,5,906))
            bone('vent'+d,'hips',(s*44,50,566),(s*34,92,525))
        self.tail=['brush_%02d'%i for i in range(7)]
        for i,k in enumerate(self.tail):
            bone(k,self.tail[i-1] if i else 'hips',(0,*PATH[i]),(0,*PATH[i+1]))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={b.name:b.matrix_local.to_quaternion() for b in data.bones}
        self.bind()
        for ob in self.parts:
            for v in ob.data.vertices:
                if abs(sum(g.weight for g in v.groups)-1)>1e-4:
                    raise ValueError('Unbound vertex in '+ob.name)
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Left '):d='.L'
        if name.startswith('Right '):d='.R'
        if name==BRUSH:
            i=next((i for i in range(6) if z>=PATH[i+1][1]),5)
            return chain(self.tail,i+(PATH[i][1]-z)/(PATH[i][1]-PATH[i+1][1]))
        if 'gloved hand' in name:return mix('hand'+d,'forearm'+d,ease((z-452)/22))
        if 'sleeve' in name:
            if z<640:return mix('forearm'+d,'upper_arm'+d,ease((z-552)/56))
            return mix('upper_arm'+d,'chest',ease((z-672)/48)*ease((96-abs(x))/42))
        if 'boot' in name:return mix('foot'+d,'shin'+d,ease((z-56)/46))
        if name.endswith(' riding breeches'):
            if z>350:return mix('hips','thigh'+d,ease((506-z)/92))
            return mix('shin'+d,'thigh'+d,ease((z-250)/66))
        if name in ('Riding breeches','Saddle belt'):return {'hips':1.}
        if name in ('Gaze','Upturned felt hat'):return {'head':1.}
        if name=='Tufted ears':return chain(['head','ear'+d,'ear_tip'+d],(z-846)/22)
        if name=='Mask and ruff':
            # The low muzzle is part of the head, not the throat.
            return chain(['chest','neck','head'],max((z-730)/22,2*ease((-y-34)/12)))
        if name=='Braided chin cord':
            if z>700:return mix('head','cord',ease((786-z)/86))
            return mix('cord','cord_tip',ease((684-z)/50))
        base=chain(['hips','spine','chest'],(z-548)/70)
        if name in ('Split riding jacket','Cornflower embroidery'):
            follow=ease((566-z)/38)
            if follow>0:
                base={k:w*(1-follow) for k,w in base.items() if follow<1}
                base['vent'+d]=follow
        return base

    def motion(self,clip,t):
        run,walk,turn=clip=='run-loop',clip=='walk-loop',clip=='turn'
        gait=run or walk
        ride=clip.startswith('action_')
        # Three posting strides in the 64-frame action. Frame 0 equals frame 64.
        p=tau*t*(3 if ride else 1)
        rise=.5-.5*cos(p) if ride else 0
        yaw=90*ease(t) if turn else 0
        lean=7+11*rise if ride else 10 if run else 4 if walk else 0
        delta=V((0,0,-4+1.5*sin(p)))
        if gait:
            delta=V((7*sin(p),0,(-24 if run else -13)-(9 if run else 5)*cos(2*p)))
        if turn:delta.z-=9*sin(pi*t)**2
        if ride:delta=V((0,10-26*rise,-118+42*rise+3*cos(2*p)))
        twist=(4 if gait else 1.5)*cos(p) if not ride else 0
        m={'hips':rot(z=yaw),
           'spine':rot(.5*lean+.7*sin(p),0,.5*twist),
           'chest':rot(.5*lean+.6*sin(p-.35),0,.5*twist),
           'neck':rot(-.42*lean+.8*cos(p),0,-.4*twist),
           'head':rot(-.42*lean+1.2*sin(p-.6),0,(9 if turn else 1.5)*sin(p)-.4*twist)}
        for s,d in SIDES:
            q=p+(pi if s<0 and not ride else 0)
            end=self.points['foot'+d].copy()
            pole=V((s*.115,-1,0))
            if gait:
                step=(t+(.5 if s<0 else 0))%1
                contact=.37 if run else .54
                span=104 if run else 76
                flight=max(0,(step-contact)/(1-contact))
                end.y+=span*(cos(pi*flight) if step>=contact else 2*step/contact-1)
                end.z+=(76 if run else 42)*sin(pi*flight)**2
                end.x-=s*3
            if turn:
                progress=min(1.,max(0.,2*t-(0 if s==1 else 1)))
                end=rot(z=90*ease(progress)-yaw)@end
                end.z+=37*sin(pi*progress)**2
            if ride:
                # The feet stay on fixed stirrup points while the hips rise.
                end.x+=s*62
                pole=V((s*.7,-1,0))
            a,b,c=self.leg(d,delta,end,pole)
            if turn:c=c@rot(z=90*ease(progress)-yaw)
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            if ride:
                m['upper_arm'+d]=rot(-20+9*rise,-s*9,0)
                m['forearm'+d]=rot(-66+12*rise,0,-s*13)
                m['hand'+d]=rot(8-3*rise,0,-s*4)
            else:
                stride=(29 if run else 18)*cos(q) if gait else 2*sin(q)
                elbow=(34 if run else 10)+(8 if gait else 2)*sin(q)
                m['upper_arm'+d]=rot(stride,-s*(10 if run else 7 if walk else 4),0)
                m['forearm'+d]=rot(-elbow,0,-s*3)
                m['hand'+d]=rot(3*sin(q))
            force=1.5 if ride else 1.2 if run else .8 if walk else .45
            m['ear'+d]=rot(-1.5*(run+ride)+2*force*sin(q-.6),0,s*3*force*sin(q-.2))
            m['ear_tip'+d]=rot(-2.5*(run+ride)+4.5*force*sin(q-1.2))
            m['vent'+d]=rot((6 if ride else 3 if gait else 1)+force*sin(q-.6),-s*(3+2*(run+ride)))
        # Cords swing forward of the blouse, never into it.
        force=1.5 if ride else 1.3 if run else .8 if walk else .4
        m['cord']=rot(-(.5*lean+2)-1.6*force*(1+sin(p-.7)),2.5*force*sin(p-.5))
        m['cord_tip']=rot(-(.3*lean+2)-2.4*force*(1+sin(p-1.3)),4*force*sin(p-1.1))
        lift=40 if run else 26 if walk else 5
        reach=30 if ride else 24 if run else 20 if walk else 7
        back=(.10,.20,.20,.18,.14,.10,.08)
        across=(0,.06,.14,.20,.22,.20,.18)
        saddle=(20,22,14,6,-8,-12,-12)
        for i,k in enumerate(self.tail):
            # In a gait the brush crosses away from the trailing heel.
            wave=-cos(p+.5-.3*i) if gait else sin(p-.45*i)
            flutter=(2.2 if ride else 1.3 if gait else .4)*sin((1 if ride else 2)*p-.4*i)*ease(i/4)
            m[k]=rot((saddle[i] if ride else lift*back[i])+flutter,reach*across[i]*wave,0)
        return delta,m


if __name__=='__main__':
    codes=sys.argv[sys.argv.index('--')+1:]
    if codes!=[CODE]:raise SystemExit('This source finishes V207 only')
    blend=ROOT/'blend'/(CODE+'.blend')
    before=hashlib.sha256(blend.read_bytes()).hexdigest()
    rider=Rider()
    rider.animate()
    rider.save()
    if hashlib.sha256(blend.read_bytes()).hexdigest()!=before:raise RuntimeError('Protected blend changed')
    print('FINISHED',CODE,'protected blend unchanged',flush=True)
