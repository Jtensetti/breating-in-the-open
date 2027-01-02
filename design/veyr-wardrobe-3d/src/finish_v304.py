"""Re-cut and rig the Candle Maker without opening or saving the original study."""
from math import cos, sin, tau, pi, sqrt, degrees
from pathlib import Path
import runpy
import sys
import bpy
import bmesh
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import form
import surface
from finish_forge_women import trim_pattern, sample
from finish_bear import Bear
from finish_fox import SIDES, mix, chain, rot, ease
from finish_horn_women import pulse

CODE='V304'
APRON='Flowered apron'
STRIP='Gilt scalloped hem'
MASK='Ivory mask'
RUFF='Double fluted collar'
HOOD='Raised hood and vine stitch'
COWL='Folded nape and cowl'


def cut(g):
    """Retain the pattern's profiles but sample individual fabrics at playing density."""
    draw_grid,loft,ball,line=[g[key] for key in ('grid','shape','b','l')]
    trim_pattern(CODE,g)
    short=g['l']

    def shape(rows,col,n=32,sub=2,folds=0,mod=None):
        name=form._current
        n=14 if n>=24 else 10
        if name=='Jacket and waist sash':
            if len(rows)==11:return  # the enclosed torso lining
            n=22 if len(rows)>10 else 16
        if name.endswith((' slashed sleeve',' shoe',' removable ankle braid')):n=12
        if name==MASK:n=20
        if name=='Head and ears' and len(rows)>5:
            rows=[(t,w*.95,h*.93,x,y) for t,w,h,x,y,*_ in ((*r,0,0) for r in rows)]
        if name==HOOD:n=22
        if name=='Head and ears':
            n=12
            if len(rows)==4:rows=[(t,w*.8,h*.8) for t,w,h in rows]
        if name.endswith(' gathered trouser leg'):
            n=24
            # Re-space the inner returns to leave the apron free at full stride.
            rows=[(t,w*.95,h*.84,x,y,depth*.7) for t,w,h,x,y,depth in rows]
            folds=8
        if name.endswith((' gathered trouser leg',' slashed sleeve',' hand and forearm')):
            # Keep continuous ring runs, with support rows each side of the bend.
            mid=633 if name.endswith(' leg') else 467 if name.endswith(' forearm') else 329
            sample_at=g['profile'](rows)
            for t in (mid-19,mid,mid+19):
                if rows[0][0]<t<rows[-1][0] and min(abs(r[0]-t) for r in rows)>10:
                    rows=sorted([*rows,(t,*sample_at(t))],key=lambda r:r[0])
        g['grid']=draw_grid
        try:return loft(rows,col,n,1,folds,mod)
        finally:g['grid']=grid

    def grid(f,n,m,c,loop=False,seal=False):
        name=form._current
        if name==APRON:
            # Use the same parameter line in both patterns, including at the
            # two notches. Never leave a second copy of the scallops on the bib.
            def cut_at(u,v,lower):
                end=f(u,1)[2]
                border=(620-40*(2*u-1)**2-348)/(end-348)
                return f(u,border+v*(1-border) if lower else v*border)
            def upper(u,v):return cut_at(u,v,False)
            def lower(u,v):return cut_at(u,v,True)
            draw_grid(upper,32,9,c)
            for u in (0,1):
                line([upper(u,i/9) for i in range(10)],3.3,'c77c20',5)
            form.section(STRIP)
            draw_grid(lower,32,3,lambda u,v:'e29a2e' if v<.76 else c)
            for v in (0,1):
                line([lower(j/32,v) for j in range(33)],2.1 if v==0 else 3.6,'c77c20',5)
            for u in (0,1):
                line([lower(u,i/3) for i in range(4)],3.1,'c77c20',5)
            form.section(APRON)
            return
        if name==STRIP:return
        if name=='Gold apron stripe':return draw_grid(f,24,2,c)
        if name==RUFF:return draw_grid(f,114,3,c,True)
        if name==COWL:return draw_grid(f,14,3,c,loop)
        if name==MASK:return draw_grid(f,12,3,c)
        if name.endswith(' shoe'):return draw_grid(f,9,10,c,True,True)
        return draw_grid(f,6,6,c,loop,seal)

    def stitch(points,r,c,n=6,cl=False,k=1):
        name=form._current
        width=max(r) if isinstance(r,(list,tuple)) else r
        if name==RUFF or name==STRIP:return
        if name==APRON and len(points)==39:return
        if name==MASK:
            size=14 if len(points)>20 else 9
            rr=sample(r,size) if isinstance(r,(list,tuple)) else r
            return line(sample(list(points),size),rr,c,5,cl)
        if name==HOOD and len(points)==5 and width<1.17:return
        if name==HOOD and len(points)==64:
            return line(list(points)[::2],r,c,5,True)
        if name.endswith(' hand and forearm') and width<4 and len(points)<10:return
        if name.endswith(' removable ankle braid') and width<1.6:return
        if name.endswith(' shoe') and width<3:return
        if name in (APRON,HOOD) or name.endswith((' slashed sleeve',' jacket facing')):
            if 1.15<width<1.95 and len(points)>2:
                return line(points,r,c,4,cl)
        return short(points,r,c,n,cl,k)

    def dots(p,r,c,n=12,m=7,rot=None):
        name=form._current
        w=max(r) if isinstance(r,(list,tuple)) else r
        if name==RUFF or name==HOOD and w<3:return
        if name==HOOD and w>70:
            p,r=(0,-66,89),(51,7,72)
        if name==STRIP:
            if w<11.5:return
            return ball(p,r,c,5,3,rot)
        if name==MASK:return ball(p,r,c,6,4,rot)
        if name.endswith(' hand and forearm') and w<6:
            if w<.95 or w>2:return
            return ball(p,1.28,c,4,3)
        if w<4.2:return
        return ball(p,r,c,12 if w>16 else 6,7 if w>16 else 3,rot)

    g.update(grid=grid,shape=shape,l=stitch,b=dots)


def draft():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    study=runpy.run_path(str(SRC/'v304.py'))['build']
    cut(study.__globals__)
    study()
    unit=study.__globals__['U']
    # Embroidery bends with the cloth. Reserve the rigid material for the mask fittings.
    form._colours['@Bullion stitch']=('efa21e',.26,.41,1.)
    form._colours['@Azure inlay']=('33e9ff',.4,.28,1.)
    group=bpy.data.collections.new('The Candle Maker')
    bpy.context.scene.collection.children.link(group)
    parts=form.finish(group)
    root=bpy.data.objects.new(CODE,None)
    root['plate']=CODE
    root['title']='The Candle Maker'
    group.objects.link(root)
    low=min(v.co.z for obj in parts for v in obj.data.vertices)
    for obj in parts:
        name=obj.name
        obj.parent=root
        for v in obj.data.vertices:
            x,y,z=v.co/unit
            if name==MASK:
                # Shallow convex back. Keep the carved face relief on the outside.
                y=min(y-6,-83+.07*(y+77))
                z+=6
            if name in (HOOD,COWL) and y<-65:
                y=-65+.51*(y+65)
            if name==RUFF:z+=-6+35*ease((abs(x)-56)/58)*ease((y+102)/66)
            if name.endswith(' slashed sleeve'):z-=11*ease((z-687)/48)
            if name in (APRON,STRIP,'Gold apron stripe'):
                y-=16*ease((577-z)/117)
            v.co=V((x,y,z))*unit
            v.co.z-=low
        bm=bmesh.new()
        bm.from_mesh(obj.data)
        if name==HOOD:
            # The neck passes through the lower opening. Leave just the crown sealed.
            cap=[face for face in bm.faces if len(face.verts)==22 and face.calc_center_median().z<800*unit]
            assert len(cap)==1
            bmesh.ops.delete(bm,geom=cap,context='FACES')
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000003)
        flat=[f for f in bm.faces if f.calc_area()<1.e-12]
        if flat:bmesh.ops.delete(bm,geom=flat,context='FACES')
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()
    bpy.context.view_layer.update()
    count={obj.name:len(obj.data.loop_triangles) for obj in parts}
    print('CUT',sum(count.values()),count,flush=True)
    assert sum(count.values())<=18000
    surface.prepare(parts)
    return root,parts,unit



class CandleMaker(Bear):
    """Pattern landmarks in drawing units above the floor, mirrored about the bib."""
    def __init__(self):
        self.plate=CODE
        self.verb='replace'
        self.root,self.parts,self.unit=draft()
        self.waist,self.shoulder,self.elbow,self.wrist=574,717,594,456
        arm=bpy.data.armatures.new('Shadowfolk')
        self.rig=bpy.data.objects.new('Shadowfolk',arm)
        self.rig.parent=self.root
        self.rig['motion_owner']='baked'
        self.root.users_collection[0].objects.link(self.rig)
        bpy.context.view_layer.objects.active=self.rig
        bpy.ops.object.mode_set(mode='EDIT')
        self.points={}
        def bone(name,parent,a,b):
            joint=arm.edit_bones.new(name)
            joint.head,joint.tail=V(a)*self.unit,V(b)*self.unit
            if parent:joint.parent=arm.edit_bones[parent]
            self.points[name]=V(a)
        bone('root',None,(0,0,0),(0,0,58))
        hubs=(485,574,659,764,805,887)
        for j,key in enumerate(('hips','spine','chest','neck','head')):
            bone(key,('root','hips','spine','chest','neck')[j],(0,0,hubs[j]),(0,0,hubs[j+1]))
        bone('Seat','hips',(0,43,439),(0,43,482))
        for s,d in SIDES:
            a,b,c=V((s*103,1,self.shoulder)),V((s*144,6,self.elbow)),V((s*184,-6,self.wrist))
            bone('shoulder'+d,'chest',(s*35,0,736),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((0,-7,-75)))
            grip=c+V((-s*21,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-43,-11)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,k in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,k),start.lerp(end,k+.25))
            knee=(s*75,-5,290)
            ankle=(s*65,0,58)
            bone('thigh'+d,'hips',(s*51,1,485),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            bone('foot'+d,'shin'+d,ankle,(s*72,-58,17))
            bone('toe'+d,'foot'+d,(s*72,-58,17),(s*77,-116,13))
            bone('Sole'+d,'foot'+d,(s*66,-30,0),(s*66,-52,0))
            bone('ruff'+d,'neck',(s*35,0,765),(s*139,0,746))
            bone('hood'+d,'head',(s*59,22,856),(s*59,35,811))
            bone('fold'+d,'hood'+d,(s*59,35,811),(s*54,55,771))
            bone('band'+d,'shin'+d,(s*67,2,171),(s*67,1,128))
        bone('apron','hips',(0,-88,575),(0,-160,309))
        # Two pivots let a freed strip travel outward, then hang vertically.
        # With both pivots neutral the edges match along the entire curved seam.
        bone('release','apron',(0,-128,524),(0,-153,307))
        bone('strip','release',(0,-153,307),(0,-154,218))
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or not name.startswith('Right ') and x>0 else '.R'
        if name==MASK:return {'head':1}
        if name==RUFF:
            side=ease((abs(x)-58)/50)
            return {k:w for k,w in (('chest',.28*(1-side)),('neck',.72*(1-side)),('ruff'+d,side)) if w>0}
        if name=='Head and ears':return chain(['chest','neck','head'],(z-736)/29)
        if name in (COWL,HOOD):
            side=ease((abs(x)-19)/30)*ease((y+45)/64)
            stage=ease((862-z)/56)
            tip=ease((815-z)/46)
            return {k:w for k,w in (('head',1-side*stage),('hood'+d,side*stage*(1-tip)),
                    ('fold'+d,side*stage*tip)) if w>0}
        if name==STRIP:return {'strip':1}
        if name in (APRON,'Gold apron stripe'):return mix('hips','apron',ease((575-z)/52))
        if name.endswith(' removable ankle braid'):return {'band'+d:1}
        if name.endswith(' shoe'):return {'foot'+d:1}
        if name.endswith(' stocking'):return mix('foot'+d,'shin'+d,ease((z-51)/40))
        if name.endswith(' gathered trouser leg'):
            if z>=389:return mix('thigh'+d,'hips',ease((z-389)/102))
            return mix('shin'+d,'thigh'+d,ease((z-238)/105))
        if name.endswith((' slashed sleeve',' hand and forearm')):
            return super().weights(name+' sleeve',p)
        return chain(['hips','spine','chest'],(z-568)/71)

    def reach(self,s,d,m,raise_arm):
        # Follow the outer end of the released seam with the inside of the thumb.
        a,b,c=(self.points[key+d] for key in ('upper_arm','forearm','hand'))
        def around(p,pivot):
            return self.points[pivot]+m[pivot]@(p-self.points[pivot])
        shoulder=around(around(a,'chest'),'spine')
        grip=around(around(around(V((s*145.2634,-105.2556+s*1.0946,343)),'strip'),'release'),'apron')
        palm=rot(-7,-s*12,0)
        wrist=grip+V((s*7.45,3.4+.78*s,2.45))-palm@(self.points['Grip'+d[1:]]-c)
        path=wrist-shoulder
        l,h=(b-a).length,(c-b).length
        r=min(path.length,l+h-.1)
        line=path.normalized()
        along=(r*r+l*l-h*h)/(2*r)
        pole=V((s*.8,1,0))
        out=(pole-line*pole.dot(line)).normalized()
        elbow=line*along+out*sqrt(max(0,l*l-along*along))
        upper=(b-a).rotation_difference(elbow)
        fore=(c-b).rotation_difference(line*r-elbow)
        for key,dest in [('upper_arm',(m['spine']@m['chest']).inverted()@upper),
                         ('forearm',upper.inverted()@fore),('hand',fore.inverted()@palm)]:
            m[key+d]=m[key+d].slerp(dest,raise_arm)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        wave=sin(p)
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        raise_arm=pulse(t,.02,.28,.74,.98) if work else 0
        free=pulse(t,.31,.48,.59,.72) if work else 0
        # Clear the elbows on approach and release, then settle during the hold.
        lift=(22*pulse(t,.11,.225,.795,.91)-5*pulse(t,.26,.38,.64,.76)) if work else 0
        yaw=90*ease(t) if turn else 0
        lean=(7 if run else 3.8 if gait else 1.4)+60*raise_arm
        delta=V((0,0,-4+1.3*wave))
        if gait:
            delta.x=6*cos(p)
            delta.z=(-23 if run else -12)-(7 if run else 3)*cos(2*p)
        if turn:delta+=V((11*wave,0,-16*sin(pi*t)**2))
        if work:delta+=V((0,32,-14))*raise_arm
        glance=14*wave if turn else 2*wave
        m={'hips':rot(z=yaw),'spine':rot(.72*lean+.65*wave,0,wave),
           'chest':rot(.28*lean+.51*sin(p-.32),0,wave),
           'neck':rot(-.17*lean+cos(p),0,.38*glance),
           'head':rot(-.13*lean+sin(p-.5)+9*raise_arm,0,.62*glance)}
        forward=0
        for s,d in SIDES:
            progress=(t+(.5 if s<0 else 0))%1
            q=tau*progress
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                span=94 if run else 62
                contact=.42 if run else .59
                if progress<contact:
                    end.y+=span*(2*progress/contact-1)
                else:
                    flight=(progress-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(55 if run else 34)*sin(pi*flight)**2
            if turn:
                local=4*t-(0 if s==1 else 1)
                beat=max(0,min(1,local))+max(0,min(1,local-2))
                angle=45*(ease(beat)+ease(beat-1))
                sole=rot(z=angle-yaw)
                end=sole@end
                end.z+=34*sin(pi*beat)**2
            a,b,c=self.leg(d,delta,end,V((s*.22,-1,0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            forward=min(forward,degrees(a.to_euler().x))
            swing=(19 if run else 11)*cos(q) if gait else 1.65*sin(q)
            elbow=(25 if run else 9)+(5 if gait else 1)*sin(q)
            m['upper_arm'+d]=rot(swing,-s*6)
            m['forearm'+d]=rot(-elbow)
            m['hand'+d]=rot(3*sin(q),-s*2*sin(q-.31))
            for i,factor in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.75*sin(q-.4)*factor)
                m['forearm_twist'+str(i)+d]=rot(z=-s*1.8*sin(q-.2)*factor)
            m['ruff'+d]=rot(y=-s*lift)
            m['hood'+d]=rot(1.7*sin(q-.4),s*1.6*cos(q))
            m['fold'+d]=rot(2.4*sin(q-.8),2*cos(q-.74))
            m['band'+d]=rot(z=s*1.7*sin(q-.72))
        m['apron']=rot(min(0,forward+5)*.8-3-7*raise_arm+1.4*sin(p-.51),.7*wave)
        m['release']=rot(-21*free)
        m['strip']=rot(15*free)
        if work:
            for s,d in SIDES:self.reach(s,d,m,raise_arm)
        return delta,m


if __name__=='__main__':
    actor=CandleMaker()
    actor.animate()
    actor.save()
