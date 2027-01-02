"""Re-cut the Copper Heiress at playing scale. No static assets are written."""
from pathlib import Path
from math import sin, cos, pi, tau
import sys
import bpy
from mathutils import Vector as V

sys.path.insert(0,str(Path(__file__).resolve().parent))
import horn_women as h
from horn_women import b, form, shape, orb, pipe, section, sheet, on
from finish_horn_women import Horn, CUT, pulse, SIDES, rot, ease
from surface import prepare

CUT['V405']=(1.74/900,52,87,114,142,'lift')
DARK='421e1c'
RUST='9e351a'
FIRE='be4b21'
GILT='e9ab5d'
VELVET='752016'
CALF='392125'


def court():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    form.reset()
    h.portrait(1)
    section('Coiled knot')
    orb((0,48,811),(35,30,31),'3a201f',14,8)
    for i in range(5):
        a=tau*i/5
        orb((21*sin(a),64,811+19*cos(a)),(14,14,13),'482821',8,5)
    section('Fitted torso')
    body=[(449,73,55,0,3),(472,84,66,0,3),(503,82,62),(528,72,56),
          (547,62,49),(568,56,45),(587,56,46),(611,63,51,0,-1),
          (629,72,61,0,-6),(648,79,68,0,-10),(666,82,65,0,-9),
          (683,83,60,0,-6),(701,88,49),(714,76,44),(721,54,38),(729,32,31)]
    def cloth(i,j):
        a=min(j,31-j)
        return '4a2824' if a<2 or (a<3 and 7<=i<=11) else RUST if a<9 else '862b16'
    shape(body,cloth,32)
    section('Raised collar')
    shape([(700,56,43),(719,40,37),(740,34,32),(756,37,35),(763,39,36)],
          lambda i,j:GILT if i==3 else VELVET,24,cap=False)
    section('Center embroidery')
    for s in (-1,1):
        pipe([on(body,s*x,z,1.8) for z,x in [(458,25),(521,22),(563,18),(612,28),
             (647,42),(672,40),(703,26),(723,12)]],1.7,GILT,5)
        for z in [622,649,675,696]:
            pipe([on(body,s*x,z+dz,1.7) for x,dz in [(1,-8),(14,1),(18,9),(8,6),(4,3)]],
                 [.9,1.5,2.4,1.2,.5],GILT,4)
    pipe([on(body,0,z,1.5) for z,*_ in body],1.6,GILT,5)
    for z in (536,581):
        section('Clasp '+str(z))
        x,y,_=on(body,0,z,3)
        b.buckle((x,y,z),31,13,2.45)
        for s in (-1,1):
            orb((s*19,y+1,z),(9,5,11),b.brass,8,4)
            orb((s*19,y-4,z),(4,3,6),'d45b23',6,3)
    h.arms(1,RUST,GILT)
    for s,side in h.SIDES:
        section(side+' puff sleeve')
        rows=[(612,23,26,110),(621,34,38,109),(643,45,46,105),(666,54,55,100),
              (690,50,53,97),(714,43,44,95),(731,27,29,92),(735,11,12,89)]
        def fold(i,a,x,y,z):
            k=.14*sin(8*a+i*.47)*sin(i*pi/7)
            return x+k*(x-s*rows[i][3]),y*(1+k),z+16*k
        shape([(z,w,d,s*x) for z,w,d,x in rows],
              lambda i,j:GILT if i==0 else FIRE if (j+i//3)%4==1 else RUST,32,warp=fold)
        section(side+' cuff sleeve')
        shape([(463,18,19,s*143,-22),(469,20,20,s*142,-21),(507,24,25,s*136,-14),
               (513,24,25,s*134,-13)],lambda i,j:GILT if i!=1 or j%4==0 else VELVET,16,cap=False)
        section(side+' leg')
        shape([(168,23,25,s*49,4),(215,29,33,s*48,3),(246,28,30,s*46,1),
               (264,27,30,s*45,-3),(277,27,32,s*45,-6),(292,30,35,s*44,-4),
               (324,35,41,s*43,0),(365,39,48,s*42,0),(400,42,53,s*41,1),
               (437,45,58,s*41,2),(464,42,56,s*40,3),(493,35,49,s*38,2)],
               '322326',16)
        section(side+' riding boot')
        boot=[(0,27,61,52,-24),(7,30,65,52,-24),(13,30,66,52,-24),(24,30,61,52,-21),
              (35,26,47,52,-13),(47,23,33,52,-5),(62,22,25,52,0),(90,23,27,52,0),
              (134,29,34,51,3),(180,34,39,49,6),(205,34,39,48,5),(210,35,40,48,5)]
        shape([(z,w,d,s*x,y) for z,w,d,x,y in boot],
              lambda i,j:GILT if i in (1,10) else CALF if i else '24181c',16,.83)
        for j in (1,-1):
            pipe([(s*50+j*(-1)**k*10,-26-k,86+14*k) for k in range(9)],1.2,GILT,4)
        section(side+' pivot')
        orb((s*56,-26,545),(7.5,6,9),b.brass,8,4)
        section(side+' flounces')
        # Each bank turns as one wired assembly about a separate hip pin.
        # The last narrow face strip returns over the edge of each of six tiers.
        def lining(t,u):
            start=.47+.61*t
            a=start+u*(pi-.025-start)
            r=65+108*t**.68+18*sin(t*pi)+6*sin(2*t*pi)
            return s*r*sin(a),6+26*t-r*.89*cos(a),555-475*t
        sheet(lining,10,20,VELVET)
        for k in range(6):
            def tier(v,u):
                f=(k-1.10+2.10*v)/6 if k>=2 else (k+1)*v/6
                start=.29+.21*sin(.83*pi*f)+.18*f
                a=start+u*(pi-start-.024)
                w=sin(9*pi*u+.39*k+.52*v)
                r=(66+115*f**.71+20*sin(pi*f))*(1+(.025+.05*v)*w)+36*v*v
                z=557-503*f+(13*w+20*sin(4*pi*u+.55*k))*v*v*(.34 if k==5 else 1)
                return s*r*sin(a),7+28*f-r*(.83+.08*f)*cos(a),z-7*f*u
            sheet(lambda t,u:tier((0,.34,.65,.84,.961,1)[round(5*t)],u),5,26,
                  lambda i,j:GILT if i==4 or j in (0,25) else
                  FIRE if (j+k)%6==0 else [RUST,VELVET,'a9381b'][k%3])
            # Raise stitched leaves on the sloping facets, below the overlap.
            for j in (2,7,12,17,22):
                a=V(tier(.84,j/26))
                v=V(tier(.961,j/26))-a
                u=V(tier(.84,(j+1)/26))-a
                n=u.cross(v).normalized()*(-s)
                for sideward in (-1,1):
                    mid=a+.29*u+(.32+.11*sideward)*v+n*.75
                    x=u.normalized()*2.9
                    y=(v.normalized()*.76+sideward*u.normalized()*.48)*7
                    points=[mid+x,mid+y,mid-x,mid-y,mid+n*.8]
                    form.mesh([b.xyz(pt) for pt in points],[(i,(i+1)%4,4) for i in range(4)],GILT)
    group=bpy.data.collections.new('The Copper Heiress')
    bpy.context.scene.collection.children.link(group)
    root=bpy.data.objects.new('V405',None)
    root['plate']='V405'
    group.objects.link(root)
    parts=form.finish(group)
    prepare(parts)
    for ob in parts:ob.parent=root
    bpy.context.view_layer.update()
    print('TRIANGLES',sum(len(o.data.loop_triangles) for o in parts),flush=True)
    return root


class Heiress(Horn):
    def accessories(self,bone):
        for s,d in SIDES:
            bone('hinge'+d,'hips',(s*12,2,557),(s*56,-26,545))
            bone('bank'+d,'hinge'+d,(s*56,-26,545),(s*110,9,142))

    def weights(self,name,p):
        if name.endswith('pivot'):
            return {'hinge.L' if name.startswith('Left') else 'hinge.R':1.}
        if name.endswith('flounces'):
            return {'bank.L' if name.startswith('Left') else 'bank.R':1.}
        if 'riding boot' in name:name=name.replace('riding boot','shoe')
        if name.startswith('Clasp'):return {'hips' if name.endswith('536') else 'spine':1.}
        return super().weights(name,p)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        delta,pose=super().motion(clip,t)
        p=t*tau
        if work:
            delta=V((11*pulse(t,.18,.4,.65,.92),0,-9))
            pose['head']=rot(x=9*pulse(t,.02,.22,.71,.86),z=11*sin(p))
            pose['spine']=rot(x=3,z=2*sin(p))
        for s,d in SIDES:
            stage=.125 if s>0 else 0
            lift=pulse(t,.08+stage,.32+stage,.68+.64*stage,.91+.56*stage) if work else 0
            flare={'walk-loop':4,'run-loop':8,'turn':5}.get(clip,1)
            pose['hinge'+d]=rot(x=.34*flare+1.9*lift,y=-s*(flare+18*lift))
            pose['bank'+d]=rot(y=-s*(.65*sin(p*s-.35)+3*lift))
            pose['upper_arm'+d]=pose['upper_arm'+d]@rot(y=-s*(4+22*lift+(9 if clip=='run-loop' else 0)))
            if work:
                pose['forearm'+d]=rot(x=-9-24*lift)
                foot=self.points['foot'+d].copy()
                if s<0:
                    foot.y-=205*pulse(t,.28,.46,.54,.73)
                    foot.z+=(.16/self.unit)*pulse(t,.112,.26,.75,.9)
                    foot.z+=17*(pulse(t,.175,.273,.366,.46)+pulse(t,.54,.64,.74,.825))
                a,b,c=self.leg(d,delta,foot,V((s*.08,-1,0)))
                pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c})
        return delta,pose


if __name__=='__main__':
    actor=Heiress('V405',court())
    actor.animate()
    actor.save()
