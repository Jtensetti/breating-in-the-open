"""Motion copies of the ropemaker, herdsman, coppersmith and ferryman."""
from math import sin,cos,tau,pi,sqrt
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from finish_nave_women import form, draft, Nave, trim, sample
from finish_fox import SIDES,rot,ease,mix,chain
from finish_bear import Bear

# Pattern units. Floor, ankle x, knee, hip, waist, chest, shoulder, elbow,
# wrist, neck, mask pivot and plate-specific action.
CUT={
    '412':(716,40,492,337,278,194,(72,0,139),(81,2,239),(107,-15,346),115,78,'pull'),
    '422':(926,65,652,465,408,301,(111,0,260),(146,4,365),(168,-22,484),226,182,'saddle'),
    '432':(927,82,671,444,366,254,(119,0,213),(146,6,320),(175,-17,456),164,114,'carry'),
    '442':(926,76,635,447,401,264,(90,0,188),(107,5,316),(133,-24,452),151,110,'catch'),
}
MASKS=('Mask seat','Carved mask','Azure sockets','Violet mask seat','Ivory mask','Tactile ridges',
       'Winter spire','Swept brim','Crimson chevron band','Horn mask seat','Blue pin lights',
       'Dark mask seat','Oval mask with two tactile crests','Inlaid lenses')
PANELS=('Carrying face','Rear apron')


def pattern(code,g):
    # The 412 and 432 studies use the panel/body dialect of the pattern functions.
    drawn='panel' in g
    if drawn:
        mesh=g['mesh']
        grid=g['panel']
        shape=g['body']
        def skinmesh(pts,faces,c):
            mesh([g['point'](p) for p in pts],faces,c)
        g.update(grid=grid,b=g['bead'],l=g['cord'],shape=shape,skinmesh=skinmesh)
    else:grid=g['grid']
    original_ball=g['b']
    original_line=g['l']
    trim(code,g)
    if drawn:
        def body(rows,c,n=32,sub=2,fold=None):
            name=form._current
            count=22 if name in MASKS or 'head' in name else 16
            g['panel']=grid
            try:return shape(rows,c,count,1,fold)
            finally:g['panel']=panel
        g.update(body=body)
    compact,compact_line,skin,compact_ball=[g[k] for k in ('grid','l','skinmesh','b')]
    counter={}
    def keep(n):
        k=form._current
        counter[k]=counter.get(k,0)+1
        return counter[k]%n==0
    def panel(f,n,m,c,loop=False,seal=False):
        name=form._current
        if name=='Horn mask seat':return grid(f,9,3,c,loop,seal)
        if name in MASKS:
            return grid(f,14,9 if m>9 else 4 if m>4 else 1,c,loop,seal)
        if name in PANELS:
            return grid(f,1 if n==1 else 21,1 if m==1 else 14,c,loop,seal)
        if name=='Right vine mantle' and (n,m)==(3,6):return grid(f,2,3,c,loop,seal)
        if name=='Striped sash':return grid(f,18,5,c,loop,seal)
        return compact(f,n,m,c,loop,seal)
    def ball(p,r,c,n=12,m=7,rot=None):
        name=form._current
        if name=='Curled fleece collar' or name.endswith(' boot fleece'):
            if not keep(3):return
            return original_ball(p,r,c,5,3,rot)
        if name.endswith(' side lacing'):
            return original_ball(p,r,c,5,3,rot)
        if name in MASKS and isinstance(r,(int,float)) and r>=1.2:
            return original_ball(p,r,c,6,3,rot)
        return compact_ball(p,r,c,n,m,rot)
    def line(pts,r,c,n=6,cl=False,k=1,**kwargs):
        if 'closed' in kwargs:cl=kwargs['closed']
        name=form._current
        width=max(r) if isinstance(r,(list,tuple)) else r
        if name=='Curled fleece collar' or name.endswith(' boot fleece'):
            if width<8:return
            return original_line(sample(list(pts),20),r,c,5,cl,1)
        if name.endswith(' side lacing') and cl:return
        if name.endswith(' side lacing') or name in ('Gusseted thigh pocket','Flap and stud'):
            return original_line(sample(list(pts),6),r,c,4,cl,1)
        if name=='Horn mask seat' and width<3:return
        if name=='Crimson chevron band' and len(pts)==7:return original_line(sample(list(pts),3),r,c,3,cl,1)
        if name in MASKS and 1.3<width<1.85:
            return original_line(sample(list(pts),10),sample(r,10) if isinstance(r,(list,tuple)) else r,c,4,cl,1)
        if name.endswith(('scarlet shoots','cuff shoots')):
            if width<1.6:return
            return original_line(sample(list(pts),10),sample(r,10),c,4,cl,1)
        if name.endswith('skirt piping'):return original_line(sample(list(pts),17),r,c,4,cl,1) if width>2 else None
        return compact_line(pts,r,c,n,cl,k)
    def skinmesh(pts,faces,c):
        if form._current.endswith('lined skirt') and len(pts)==2450:
            # One two-sided layer. Keep both seam columns at the riding split.
            panel_pts=[pts[i+70*j] for j in range(0,35,2) for i in range(0,35,2)]
            cells=[(a,a+1,a+19,a+18) for j in range(17) for a in range(j*18,j*18+17)]
            return skin(panel_pts,cells,c[0])
        return skin(pts,faces,c)
    if code=='412':
        def section(name):
            # That plate uses viewer sides. Name joints and meshes from the wearer.
            if name.startswith('Left '):name='Right '+name[5:]
            elif name.startswith('Right '):name='Left '+name[6:]
            form.section(name)
        g['section']=section
    g['link']=lambda *args:None
    if drawn:g.update(cord=line,panel=panel,bead=ball)
    else:g.update(l=line,grid=panel,b=ball,skinmesh=skinmesh)


class Diver(Nave):
    def __init__(self,code):
        super().__init__(code,CUT,pattern)

    def hip_width(self):
        return [32,48,54,44][self.k-1]

    def auxiliary(self,bone):
        h=self.hip
        if self.k==1:
            bone('gusset','thigh.L',(63,-31,344),(66,-16,268))
            bone('nape','chest',(0,16,623),(0,56,592))
        if self.k in (2,3):
            for s,d in SIDES:
                bone('face'+d,'hips',(s*54,(-29 if self.k==2 else -47),h+14),(s*85,-96,h-145))
                bone('tail'+d,'hips',(s*54,68,h+14),(s*93,101,h-145))
                bone('tip'+d,'face'+d,(s*85,-96,h-145),(s*91,-123,h-285))
                bone('rear'+d,'tail'+d,(s*93,101,h-145),(s*122,109,h-285))
        if self.k==2:
            bone('spire','head',(0,22,856),(-4,57,911))
            for s,d in SIDES:
                bone('wool'+d,'chest',(s*82,0,699),(s*137,0,650))
        if self.k in (3,4):
            bone('tuck','hips',(59,-73,h+73),(65,-90,h+14))
            bone('fringe','tuck',(65,-90,h+14),(88,-105,h-111))
        if self.k==4:
            bone('mantle','upper_arm.R',(-97,-18,738),(-152,15,638))
            bone('nape','chest',(0,35,754),(0,65,698))

    def fit(self):
        for obj in self.parts:
            name=obj.name
            for v in obj.data.vertices:
                x,y,z=v.co/self.unit
                s=1 if x>0 else -1
                f=ease((self.waist-4-z)/112)
                if name in PANELS or name.endswith(('side lacing','lined skirt','skirt piping','scarlet shoots')) or (name=='Five hammered buttons' and z<500):
                    if self.k==2:
                        x*=1+.23*f
                        y*=1+.47*ease((self.hip+58-z)/72)
                    else:
                        x*=1+.26*f
                        y*=1+.42*f
                elif name=='Knotted sash ends':
                    y=y*(1+.45*f)-13
                    x+=61*f
                elif name=='Tucked cowl':
                    # The collar clears the mask at its centre while its outer rolls
                    # cover the bright edges of the vest at both shoulders.
                    outer=ease((abs(x)-14)/23)
                    z-=9*ease((-y-8)/18)
                    z+=outer*(6+10*ease((abs(x)-38)/25))
                    y*=1+.27*outer*ease((-y-12)/17)
                    x*=1+.065*outer
                elif name=='Crossed throat cloth':
                    z-=14
                elif name=='Curled fleece collar':
                    rim=ease((abs(x)-71)/61)
                    x*=1+.09*rim
                    z+=-11+29*rim
                    y*=1+.09*rim
                elif self.k==2 and name.endswith(' sleeve'):
                    z-=10*ease((z-632)/62)
                elif name=='Rust folded hood':
                    z+=-17+24*ease((abs(x)-34)/45)
                    y*=1+.11*ease((-y-35)/31)
                elif name=='Charcoal work jacket':
                    f=ease((z-696)/69)
                    y*=1-.19*f
                    x*=1-.08*f
                elif name=='Folded ochre cowl':
                    f=ease((abs(x)-23)/40)
                    z+=-16+18*f
                    y*=1+.1*f
                    x*=1+.1*f
                elif name.endswith(' tied linen vest'):
                    f=ease((z-714)/41)
                    z-=13*f
                    y*=1-.18*f
                    x*=1-.07*f
                elif name=='Right vine mantle':
                    y*=1+.29*ease((779-z)/82)
                    x*=1+.14*ease((-x-62)/57)
                elif name.endswith(('leg','gathered breeches')):
                    s=-1 if name.startswith('Right') else 1
                    x=(x-s*55)*.86+s*55
                    y*=.82
                elif name.endswith('bare calf'):
                    x=s*64+(x-s*64)*(.87+.13*ease((161-z)/60))
                    y*=1-.15*ease((z-98)/80)
                elif name=='Riding breeches':
                    z+=112*ease((491-z)/168)
                elif name=='Left hip knot and lozenge fringe':
                    y-=32*f
                elif name in ('Gusseted thigh pocket','Flap and stud'):
                    y-=4
                    x+=4
                else:continue
                v.co=V((x,y,z))*self.unit

    def weights(self,name,p):
        x,y,z=p
        d='.L' if x>=0 else '.R'
        if name.startswith('Right '):d='.R'
        if name.startswith('Left '):d='.L'
        if name=='Winter spire':return mix('head','spire',ease((z-841)/42))
        if name in MASKS or ' ear' in name:return {'head':1.}
        if name in ('Raised ochre hood','Nape and speckled head','Nape and crown','Stardust'):
            return chain(['chest','neck','head'],(z-self.neck+15)/(26 if self.k==1 else 34))
        if name in ('Gusseted thigh pocket','Flap and stud'):return mix('thigh.L','gusset',ease((345-z)/71))
        if name=='Right vine mantle':return mix('chest','mantle',ease((-x-43)/48)*ease((792-z)/42))
        if name in ('Folded ochre cowl','Tucked cowl'):return mix('chest','nape',ease((y-15)/30))
        if name=='Curled fleece collar':return mix('chest','wool'+d,ease((abs(x)-58)/91))
        if name.endswith(('sleeve','cuff','cuff shoots','hand','bare arm','crescent')):return Bear.weights(self,'sleeve',p)
        if name.endswith(('buckle boot','shoe','sandal','toes')):return {'foot'+d:1.}
        if name.endswith(('leg','gathered breeches','bare calf','boot fleece','boot','trouser','trousers','bindings')):
            if z>=self.hip-76:return mix('hips','thigh'+d,ease((self.hip+40-z)/74))
            if z<103:return mix('foot'+d,'shin'+d,ease((z-52)/48))
            return mix('shin'+d,'thigh'+d,ease((z-self.knee+30)/62))
        if name.endswith(('fringe','sash ends')):return chain(['hips','tuck','fringe'],(self.hip+62-z)/92)
        if name in ('Seat','Trouser seat','Gathered waist and fly','Riding breeches','Saddle belt',
                    'Rolled brass buckle','Violet hip wrap','Striped sash'):return {'hips':1.}
        if name in PANELS or name.endswith(('side lacing','lined skirt','skirt piping','scarlet shoots')) or (name=='Five hammered buttons' and z<500):
            front=ease((75-y)/150)
            drop=ease((self.hip+54-z)/95)
            hem=ease((self.hip-129-z)/101)
            if drop<1:return {'hips':1-drop,'face'+d:front*drop,'tail'+d:(1-front)*drop}
            return {'face'+d:front*(1-hem),'tip'+d:front*hem,'tail'+d:(1-front)*(1-hem),'rear'+d:(1-front)*hem}
        return chain(['hips','spine','chest'],(z-self.waist)/((self.chest-self.waist)*.5))

    def motion(self,clip,t):
        work=clip.startswith('action_')
        pull,saddle,carry,catch=[work and self.k==i for i in range(1,5)]
        run=clip=='run-loop'
        gait=run or clip=='walk-loop' or saddle
        turn=clip=='turn'
        p=t*tau
        progress=ease(t) if turn else 0
        reach=90*progress
        delta=V((0,0,-4+1.6*sin(p)))
        if gait:
            delta.x=9*cos(p)
            delta.z-=(21 if run else 12)+(5 if run else 4)*cos(2*p)
        if turn:
            delta.x=-10*sin(tau*progress)
            delta.z-=10*sin(pi*progress)**2
        w=sin(pi*t)**2 if work else 0
        low=ease((t-.26)/.65) if saddle else 0
        heave=ease((t-.31)/.36) if pull else 0
        grasp=ease(t/.4) if catch else 0
        pivot=ease((t-.42)/.43) if catch else 0
        lift=ease((t-.07)/.56) if carry else 0
        if saddle:delta=delta.lerp(V((0,129,-132)),low)
        if pull:delta=V((8*sin(p),-36+61*heave,-11-14*w))
        if carry:delta=V((0,4*lift,-8-6*w))
        if catch:delta=V((-16*pivot,-14*w,-5-21*grasp))
        lean=11 if run else 3.5 if gait else 1.4
        torso=(9 if run else 4)*sin(p)
        if saddle:lean=3+9*w+3*low
        if pull:lean=12-17*heave
        if carry:
            torso=0
            lean=1.6-2*lift
        if catch:torso=12*grasp-52*pivot
        pose={'hips':rot(z=reach),
              'spine':rot(x=.54*lean+.53*sin(p),z=.42*torso),
              'chest':rot(x=.46*lean+.72*sin(p-.32),z=.58*torso),
              'neck':rot(x=-.31*lean+cos(p)+6*pull,z=2.3*sin(p)),
              'head':rot(x=-.36*lean+sin(p-.55)+pull*(13+5*heave)+5*carry*lift,
                         z=(11 if turn else 3)*sin(p)+catch*(18*grasp-8*pivot))}
        for s,d in SIDES:
            u=(t+(.5 if s==-1 else 0))%1
            q=u*tau
            end=self.points['foot'+d].copy()
            sole=rot()
            pole=V((s*.09,-1,0))
            if gait:
                contact=.42 if run else .60
                span=(95 if run else 62)*(.76 if self.k==1 else 1)
                if u<contact:end.y+=span*(2*u/contact-1)
                else:
                    flight=(u-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(52 if run else 29)*sin(pi*flight)**2
            if turn:
                phase=min(1.,max(0.,2*progress-(0 if s==1 else 1)))
                foot_angle=90*ease(phase)-reach
                end.x+=s*25*sin(pi*progress)**2
                end=rot(z=foot_angle)@end
                end.z+=16*sin(pi*phase)**2
                sole=rot(z=foot_angle)
            if saddle:
                end=end.lerp(V((s*134,-36,53)),low)
                pole=V((s*(.12+.55*low),-1,0))
            if pull:end.y+=s*48
            if catch:end.x+=s*38
            a,b,c=self.leg(d,delta,end,pole)
            pose.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            swing=(19 if run else 13)*cos(q) if gait else 2*sin(q)
            bend=(20 if run else 7)+(5 if gait else 1.2)*sin(q)
            spread=[12,15,16,13][self.k-1]
            roll=3*sin(q-.15)
            yaw=0
            if pull:
                swing=-47+66*heave
                bend=25+68*heave
                spread=2
                yaw=-s*25
            if saddle:
                swing=swing*(1-low)-38*low
                bend+=24*low
            if carry:
                spread=13-10*lift
                swing=-8*lift
                bend=9+22*lift
                yaw=-s*6*lift
            if catch:
                if s>0:
                    swing-=61*grasp-39*pivot
                    bend+=9*grasp+44*pivot
                    spread+=21*grasp-24*pivot
                    yaw=-29*pivot
                else:
                    spread+=15*grasp
                    swing+=17*grasp-32*pivot
            pose['upper_arm'+d]=rot(swing,-s*spread)
            pose['forearm'+d]=rot(-bend,0,yaw-s*.44*roll)
            pose['hand'+d]=rot(1.7*sin(q),0,-s*.56*roll)
            for i,f in enumerate((.27,.68),1):
                pose['upper_arm_twist'+str(i)+d]=rot(z=-s*.18*roll*f)
                pose['forearm_twist'+str(i)+d]=rot(z=-s*.46*roll*f)
            wave=sin(q-.5)
            if self.k in (2,3):
                front=14 if run else 9 if gait else 4
                back=7 if gait else 3
                if carry:
                    front=6
                    wave*=1-lift
                pose['face'+d]=rot(x=-front-58*low**.7+1.3*wave,y=-s*22*low)
                pose['tail'+d]=rot(x=back+13*low+1.8*wave,y=-s*11*low)
                pose['tip'+d]=rot(x=2*wave+31*low)
                pose['rear'+d]=rot(x=3*wave)
                if self.k==2:pose['wool'+d]=rot(x=.23*swing,y=-s*2.7*sin(q-.38))
        if self.k==1:
            pose['gusset']=rot(x=1.8*sin(p-.56))
            pose['nape']=rot(x=1.7*sin(p-.47))
        if self.k==2:pose['spire']=rot(x=4*sin(p-.26),y=3*cos(p-.63))
        if self.k in (3,4):
            pose['tuck']=rot(x=-12 if gait else -7,y=-4*lift+2*sin(p-.17))
            pose['fringe']=rot(x=3*sin(p-.66),y=4*sin(p-.52))
        if self.k==4:
            pose['mantle']=rot(x=1.7*sin(p-.41),y=1.8)
            pose['nape']=rot(x=3.6*sin(p-.3))
        return delta,pose


if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        wearer=Diver(plate)
        wearer.animate()
        wearer.save()
