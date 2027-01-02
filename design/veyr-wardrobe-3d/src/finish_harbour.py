"""Rig the four harbour Knytlings on working copies. Landmark units are millimetres."""
from math import sin, cos, pi, tau, exp
from pathlib import Path
import sys
import bpy
import bmesh
from mathutils import Vector as V, Quaternion as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bear import Bear
from finish_fox import SIDES, ease, rot, chain, mix
from finish_knyt_men import pulse
from finish_quay import tailor
from surface import prepare

# Hip, stance, knee, ankle, lower neck, shoulder, elbow, wrist, work clip.
CUTS={
    '211':(486,95,257,61,799,(133,0,744),(187,-3,638),(218,-23,536),'reach_rail'),
    '221':(506,98,282,68,841,(151,0,793),(214,-2,668),(235,-32,545),'saddle_grip'),
    '231':(510,76,281,85,831,(148,0,799),(186,2,657),(213,-9,551),'squat'),
    '241':(509,72,270,77,936,(115,0,854),(170,-6,720),(197,-37,583),'signal')
}
TAIL=['Tail socket and upward coil','Spiral tail','Prehensile tail','Curled tail']


def spline(k):
    # Reconstruct the centre lines in the coordinate system of each pattern.
    if k==1:
        points=[(0,103,377),(1,132,363),(-1,152,349),(-6,172,334),(-11,191,326)]
        for i in range(76):
            a=-3.11+i*.116
            r=50*exp(-i*.023)
            points.append((-22+.9*r*sin(a),211-.94*r*sin(a),372+r*cos(a)))
        return [V(v)*1120/900 for v in points]
    if k==2:
        points=[(0,72,375),(0,107,357),(0,135,334),(-4,146,304),(-5,152,275)]
        for i in range(82):
            a=pi+.111*i
            r=58*exp(-.027*i)
            points.append((37+.74*r*cos(a),207+.90*r*cos(a),247+1.01*r*sin(a)))
        return [V(v)*1160/865 for v in points]
    if k==3:
        points=[(-90,94,554),(-96,119,567),(-99,136,587),(-97,150,609),(-98,163,632)]
        for i in range(81):
            a=-2.43+.116*i
            r=54*exp(-i*.023)
            points.append((-136-.83*r*cos(a),215+.78*r*cos(a),609-r*sin(a)))
        return [V((x,y,923-z))*1.278 for x,y,z in points]
    points=[(0,84,397),(6,137,355),(32,184,314)]
    for i in range(91):
        t=i/90
        a=t*2.35*pi
        r=98*(1-.879*t)
        points.append((58+59*t+.51*r*sin(a),258+.858*r*sin(a),395-r*cos(a)))
    return list(map(V,points))


def breeches(ob):
    """Continue the jam maker's hidden shin loops through the knee into the hip."""
    tr=ob.matrix_world.copy()
    inv=tr.inverted()
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    top=max(bm.faces,key=lambda f: (tr@f.calc_center_median()).z if len(f.verts)>10 else -1)
    assert len(top.verts)==24
    start=tr@top.calc_center_median()
    ring=list(top.verts)
    mat=top.material_index
    bm.faces.remove(top)
    for z,r in [(274,.90),(289,.95),(321,1.04),(404,1.12),(492,1.09),(530,.91)]:
        row=[]
        for v in ring:
            pos=start+(tr@v.co-start)*r
            pos.z=z*.001
            row.append(bm.verts.new(inv@pos))
        if z==274:prev=ring
        for i in range(len(ring)):
            face=bm.faces.new((prev[i-1],prev[i],row[i],row[i-1]))
            face.material_index=mat
            face.smooth=True
        prev=row
    bm.faces.new(row).material_index=mat
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data)
    bm.free()


def reweave(ob):
    """Align the warp with strip boundaries so reduction cannot smear it diagonally."""
    rear=ob.name=='Striped back panel'
    vertices=[]
    faces=[]
    inv=ob.matrix_world.inverted()
    rows=[(645,89,85),(605,108,124),(562,124,151),(502,136,177),
          (444,144,191),(385,151,195),(318,154,199),(275,156,202),(259,157,202)]
    for j,(z,w,h) in enumerate(rows):
        for i in range(12):
            a=2*i/11-1
            x=w*a
            y=h*(1-.226*a*a)+2*cos(3*i+.4*j)
            if rear:x,y=x*.82+12,y+15
            else:y=-y
            vertices.append(inv@(V((x,y,z+12*a*a*j/8))*.001))
            if i and j:
                n=len(vertices)-1
                face=(n-13,n-12,n,n-1)
                faces.append(face if rear else face[::-1])
    mesh=bpy.data.meshes.new(ob.name)
    mesh.from_pydata(vertices,[],faces)
    for name in ('Ochre linen','Olive serge'):
        mesh.materials.append(bpy.data.materials[name])
    for f in mesh.polygons:
        f.material_index=f.index%11%2
        f.use_smooth=True
    ob.data=mesh


class Harbour(Bear):
    cuts=CUTS
    spline=staticmethod(spline)

    def plan_tail(self,k):
        self.path=self.spline(k)
        self.steps=[0,2,4,8,14,21,28,36,45,56,len(self.path)-1]
        if k==2:self.steps=[0,2,4,6,10,14,18,27,37,48,len(self.path)-1]

    def __init__(self,plate):
        self.plate=plate
        self.k=k=int(plate[1])
        self.unit=.001
        self.hip,stance,self.knee,self.ankle,self.neck,shoulder,elbow,wrist,self.verb=self.cuts[plate]
        self.shoulder,self.elbow,self.wrist=shoulder[2],elbow[2],wrist[2]
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blend'/(plate+'.blend')),load_ui=False,use_scripts=False)
        self.root=root=bpy.data.objects[plate]
        self.parts=list(root.children)
        for o in self.parts:
            if k==3 and o.name.endswith(' ankle'):breeches(o)
        tailor(self.parts,plate)
        if k==3:
            for o in self.parts:
                if o.name.startswith('Striped '):reweave(o)
        prepare(self.parts)
        self.refit()
        bpy.context.view_layer.update()
        arm=bpy.data.armatures.new('Knytling')
        self.rig=bpy.data.objects.new('Knytling',arm)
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
        hip=self.hip
        bone('hips','root',(0,0,hip),(0,0,hip+93))
        bone('spine','hips',(0,0,hip+93),(0,0,hip+184))
        bone('chest','spine',(0,0,hip+184),(0,0,self.neck))
        bone('neck','chest',(0,0,self.neck),(0,0,self.neck+63))
        bone('head','neck',(0,0,self.neck+63),(0,0,self.neck+202))
        bone('Seat','hips',(0,18,hip-51),(0,18,hip-21))
        self.plan_tail(k)
        self.tails=[]
        for j,(a,b) in enumerate(zip(self.steps,self.steps[1:])):
            key='tail_'+str(j)
            bone(key,self.tails[-1] if j else 'hips',self.path[a],self.path[b])
            self.tails.append(key)
        bone('TailGrip',self.tails[-1],self.path[-1],self.path[-1]+V((0,18,0)))
        for s,d in SIDES:
            a,b,c=(V((s*x,y,z)) for x,y,z in (shoulder,elbow,wrist))
            bone('shoulder'+d,'chest',(s*29,0,self.shoulder+15),a)
            bone('upper_arm'+d,'shoulder'+d,a,b)
            bone('forearm'+d,'upper_arm'+d,b,c)
            bone('hand'+d,'forearm'+d,c,c+V((s*5,-12,-77)))
            grip=c+V((s*2,-10,-42))
            bone('Grip'+d[1:],'hand'+d,grip,grip+V((0,-34,0)))
            for name,start,end in [('upper_arm',a,b),('forearm',b,c)]:
                for i,f in enumerate((.27,.68)):
                    bone(name+'_twist'+str(i+1)+d,name+d,start.lerp(end,f),start.lerp(end,f+.25))
            knee=(s*stance,-4,self.knee)
            ankle=(s*stance,0,self.ankle)
            bone('thigh'+d,'hips',(s*(stance-7),0,hip),knee)
            bone('shin'+d,'thigh'+d,knee,ankle)
            toe=(s*(stance+6),-77,23)
            bone('foot'+d,'shin'+d,ankle,toe)
            bone('toe'+d,'foot'+d,toe,(toe[0],-123,12))
            bone('Sole'+d,'foot'+d,(s*stance,-24,0),(s*stance,-55,0))
            self.side_controls(bone,k,s,d)
        self.controls(bone,k)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.rest={bone.name:bone.matrix_local.to_quaternion() for bone in arm.bones}
        self.bind()
        self.rig.animation_data_create()
        bpy.context.scene.render.fps=30

    def side_controls(self,bone,k,s,d):
        if k==1:bone('earflap'+d,'head',(s*113,0,994),(s*136,-42,826))
        if k==2:bone('point'+d,'hips',(s*76,116,602),(s*83,198,349))

    def controls(self,bone,k):
        if k==3:
            bone('apron','hips',(0,-124,570),(0,-188,325))
            bone('border','apron',(0,-188,325),(0,-186,249))
            bone('gather','hips',(0,97,514),(0,136,203))
        if k==4:
            bone('cape_a','chest',(-124,0,880),(-209,38,542))
            bone('cape_b','cape_a',(-209,38,542),(-222,83,99))
            bone('coat','hips',(0,-105,601),(0,-139,239))

    def refit(self):
        for o in self.parts:
            tr=o.matrix_world.copy()
            inv=tr.inverted()
            name=o.name
            if 'shoe' in name or 'boot' in name:
                o.location.z-=min((tr@v.co).z for v in o.data.vertices)
                continue
            for v in o.data.vertices:
                x,y,z=tr@v.co/self.unit
                if name=='Canvas line satchel':z+=26
                elif self.k==3 and name=='Olive skirt':
                    z+=37*ease((330-z)/135)
                    y*=.954
                elif self.k==4 and name.endswith('coat panels'):
                    x+=49*(1 if name.startswith("Left") else -1)*ease((577-z)/133)*ease((y-57)/57)*ease((142-abs(x))/78)
                elif self.k==3 and name=='Striped back panel':
                    x+=42*ease((y-78)/50)*ease((560-z)/101)*ease((-x-15)/88)
                else:continue
                v.co=inv@(V((x,y,z))*self.unit)

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '):d='.R'
        if name.startswith('Left '):d='.L'
        if name==TAIL[self.k-1]:
            if self.k==1 and y<146:return {'hips':1.}
            j=min(range(len(self.path)),key=lambda i:(self.path[i]-p).length_squared)
            i=next(i for i,end in enumerate(self.steps[1:]) if j<=end)
            f=(j-self.steps[i])/(self.steps[i+1]-self.steps[i])
            return chain(self.tails,i+f-.5)
        if name in ('Muzzle and throat','Head and throat','Throat and chin'):
            return chain(['chest','neck','head'],(z-self.neck+28)/43)
        if name=='Peak and leather ear guards':
            return mix('head','earflap'+d,ease((974-z)/85))
        if name in ('Saddler portrait','Smile and eyes','Panelled flight cap','Knotted kerchief',
                    'Crown spines','Turned straw brim','Woven crown and band') or 'facial scales' in name.lower():
            return {'head':1.}
        if 'sleeve' in name or 'forearm' in name:
            if self.k==4 and d=='.L' and z>self.shoulder-42:
                return mix('shoulder.L','upper_arm.L',ease((self.shoulder+34-z)/58))
            return Bear.weights(self,'sleeve',p)
        if 'hand' in name:return Bear.weights(self,'paw',p)
        if 'shoe' in name:return {'foot'+d:1.}
        if any(s in name for s in ('ankle','puttees','breeches','pleated trousers','quilted knee')):
            if z>=self.hip-92:return mix('hips','thigh'+d,ease((self.hip+34-z)/117))
            if z<self.ankle+49:return mix('foot'+d,'shin'+d,ease((z-self.ankle+14)/56))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+50)/99))
        if name in ('Canvas line satchel','Waist belt and pocket','Leather seat panel','Ballooned trouser seat',
                    'Tail opening','Round saddle buckle','Laced saddle waistpiece'):
            return {'hips':1.}
        if self.k==2 and name in ('Teal swallowtail coat','Embroidered poppies') and z<628:
            return mix('hips','point'+d,ease((627-z)/128)*ease((y-22)/84))
        if self.k==3:
            if name in ('Striped front apron','Olive skirt','Claret underskirt') or 'gather' in name:
                front=ease((66-y)/132)*ease((591-z)/129)
                rear=ease((y+66)/132)*ease((514-z)/168)
                hem=ease((337-z)/116)
                return {'hips':max(0.,1-front-rear),'apron':front*(1-hem),'border':front*hem,'gather':rear}
            if name=='Striped back panel':return mix('hips','gather',ease((514-z)/168))
        if name=='Royal half cape':
            return chain(['chest','cape_a','cape_b'],(888-z)/272)
        if 'coat panels' in name or name=='Silk waist knot':
            return mix('hips','coat',ease((618-z)/139)*ease((52-y)/112))
        return chain(['hips','spine','chest'],(z-self.hip-79)/89)

    def reach(self,pose,work,phase):
        # Transport the tangent frame down the curve. Only the proximal arc
        # straightens on 221 so the distal coil can still surround a saddle grip.
        k=self.k
        basis=Q()
        for i,key in enumerate(self.tails):
            a,b=self.steps[i:i+2]
            tangent=(self.path[b]-self.path[a]).normalized()
            if k in (1,2) and i<(8 if k==1 else 6):
                if k==1:
                    target=V((-.08-min(.88,.26*i),.91,-.45 if i<2 else -.09))
                else:
                    target=V((.15+min(.45,i*.11),1,-.65 if i<2 else -.18))
                desired=(basis@tangent).rotation_difference(target.normalized())@basis
                relative=basis.inverted()@desired
                basis=desired
                pose[key]=Q().slerp(relative,work)
            else:
                pose[key]=Q()
            if i<3:
                pose[key]=pose[key]@rot(x=(1-work)*1.6*sin(phase-i*.63),z=(1-work)*2*cos(phase-i*.61))
            if k==3 and i==0:pose[key]=rot(x=21*work,z=12*work)@pose[key]
            if k==4 and i==0:pose[key]=rot(x=1,z=3*work)@pose[key]

    def motion(self,clip,t):
        k=self.k
        work=pulse(t,.05,.41,.61,.96) if clip.startswith('action_') else 0
        squat=work if k==3 else 0
        wave=work if k==4 else 0
        reach=work if k<3 else 0
        run=clip=='run-loop'
        gait=run or clip=='walk-loop'
        turn=clip=='turn'
        p=t*tau
        progress=ease(t) if turn else 0
        delta=V((0,112*squat,-5+1.6*sin(p)-148*squat))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(26 if run else 16)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=21*sin(pi*progress)**2
        lean=(9 if run else 4 if gait else 1.4)+14*squat
        twist=sin(p)*(7 if run else 2)+12*reach
        pose={'hips':rot(z=90*progress),'spine':rot(x=lean*.45,z=twist*.36),
              'chest':rot(x=lean*.55,z=twist*.64),'neck':rot(x=-.35*lean,y=-10*wave,z=-.36*twist),
              'head':rot(x=-.42*lean+sin(p-.55)-6*wave,z=5*sin(p)+19*reach+11*wave)}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            if gait:
                contact=.42 if run else .60
                span=112 if run else 76
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(52 if run else 25)*sin(pi*flight)**2
            if turn:
                if k>=3:end.x+=s*41*sin(pi*progress)**2
                step=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(step)-90*progress
                end=rot(z=foot_angle)@end
                end.x+=s*15*sin(pi*progress)**2 if k>=3 else 0
                end.z+=32*sin(pi*step)**2
            a,b,c=self.leg(d,delta,end,V((s*(.12+.27*squat),-1,0)))
            if turn:c=c@rot(z=foot_angle)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
            swing=(19 if run else 12)*cos(q) if gait else 1.3*sin(q)
            bend=(19 if run else 6)+(5 if gait else 1.1)*sin(q)
            spread=[0,12,10,14,9][k]
            roll=3*sin(q-.15)
            swing-=29*squat+13*reach
            bend+=14*squat+11*reach
            spread+=7*squat+8*reach
            if k==4 and s==1:
                pose['shoulder.L']=rot(y=-15*wave)
                spread+=103*wave
                bend-=2*wave
                swing-=13*wave
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,-20*wave if s==1 else 0,-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),(-13+12*sin(p*3))*wave if s==1 else 0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            if k==1:pose['earflap'+d]=rot(x=3*sin(q-.37),y=-s*4)
            if k==2:pose['point'+d]=rot(x=10+2*sin(q-.36)+work*(27+9*s*sin(p+1)),y=-s*7*work)
        if k==3:
            pose['apron']=rot(x=-(21 if run else 15 if gait or turn else 6)-45*squat+2*sin(2*p))
            pose['border']=rot(x=4*sin(p-.58)+6*squat)
            pose['gather']=rot(x=(6 if gait else 3)+2*cos(p)+20*squat)
        if k==4:
            pose['cape_a']=rot(x=11+4*sin(p),y=8+2*sin(p))
            pose['cape_b']=rot(x=5+4*sin(p-.7),y=4*cos(p-.3))
            pose['coat']=rot(x=-(19 if run else 13 if gait or turn else 6)+2*sin(p))
        self.reach(pose,work,p)
        if turn:pose["tail_0"]=rot(z=-4*sin(pi*progress))@pose["tail_0"]
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        rig=Harbour(plate)
        rig.animate()
        rig.save()
