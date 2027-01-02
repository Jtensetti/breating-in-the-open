"""Rig four Cinderweald guardians using the adult Hornfolk core and saved cuts."""
from pathlib import Path
from math import sin,cos,tau,pi,degrees
import sys
import bpy
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from horn_garden import CUT
import finish_horn_women as base
from finish_horn_women import Horn,SIDES,rot,ease,mix,chain,pulse
from finish_bear import Bear

base.CUT.update(CUT)


class Guardian(Horn):
    def accessories(self,bone):
        self.rig['lineage']='Forest guardians'
        self.leaves={}
        for s,d in SIDES:
            # One blade has seven vertices in the original editable mesh.
            # Derive the pivot from its petiole instead of swinging an entire spray.
            for group in (' inner leaves',' outer leaves'):
                name=('Left' if s>0 else 'Right')+group
                obj=bpy.data.objects[name]
                verts=obj.data.vertices
                n=3 if 'inner' in group else 4
                assert len(verts)>=7*n
                self.leaves[name]=[]
                for j in range(0,7*n,7):
                    key='leaf_'+group.split()[0]+str(j//7)+d
                    a,b=[obj.matrix_world@verts[i].co/self.unit for i in (j,j+3)]
                    bone(key,'head',a,b)
                    self.leaves[name].append(key)
            if self.plate=='V117':
                bone('tab'+d,'hips',(s*74,0,532),(s*97,0,420))
            if self.plate=='V217':
                bone('streamer'+d,'head',(s*7,95,814),(s*14,123,705))
                bone('ribbon'+d,'streamer'+d,(s*14,123,705),(s*20,134,585))
                bone('ribbon_end'+d,'ribbon'+d,(s*20,134,585),(s*24,135,472))
            if self.plate=='V317':
                bone('fold'+d,'hips',(s*103,0,266),(s*106,0,345))
                if s>0:
                    bone('fold_tip.L','fold.L',(103,0,383),(87,0,481))
            if self.plate=='V417':
                bone('tress'+d,'head',(s*42,8,809),(s*50,26,743))
        if self.plate=='V117':
            bone('bangs','head',(-36,-31,845),(-50,-32,762))
            bone('panel','hips',(0,-73,526),(0,-87,412))
            bone('tail','hips',(0,73,526),(0,87,412))
            self.rig['tool_slot']='GripR'
        if self.plate in ('V217','V317'):
            bone('locks','head',(0,53,831),(0,79,712))
            bone('ends','locks',(0,79,712),(0,90,579))
        if self.plate=='V317':
            bone('braid','head',(0,77,831),(0,106,702))
            bone('braid_tip','braid',(0,106,702),(0,115,544))
            bone('ties','hips',(53,-42,562),(79,-78,388))
        if self.plate in ('V317','V417'):
            bone('front','hips',(0,-55,538),(0,-126,105))
            bone('rear','hips',(0,55,538),(0,126,105))
        if self.plate=='V417':
            for j in range(11):
                a=tau*(j*3+1)/33
                bone('hem%02d'%j,'hips',(0,-55*cos(a),538),(189*sin(a),-172*cos(a),127))

    def bind(self):
        super().bind()
        for name,keys in self.leaves.items():
            obj=bpy.data.objects[name]
            obj.vertex_groups.clear()
            for j,key in enumerate(keys):
                group=obj.vertex_groups.new(name=key)
                group.add(list(range(j*7,j*7+7)),1,'REPLACE')
            # The right spray can share its section with the opposite cheek stitch.
            # Only the 7-vertex blades receive breeze keys.
            if len(obj.data.vertices)>7*len(keys):
                group=obj.vertex_groups.new(name='head')
                group.add(list(range(7*len(keys),len(obj.data.vertices))),1,'REPLACE')

    def weights(self,name,p):
        x,y,z=p
        d='.L' if name.startswith('Left ') or not name.startswith('Right ') and x>0 else '.R'
        if name in ('Nape','Cheeks and nose bridge'):
            return chain(['chest','neck','head'],(z-705)/37)
        if name.endswith(' ear plait'):return {'tress'+d:1}
        if name in ('Mycelium markings','Combed hair','Brows and mouth','Gathered locks',
                    'Nape cords','Open green crown','Curved green brim','Wheat hat piping',
                    'Red hat knot') or name.endswith((' swept locks',' antler',' forks',' leaves',
                    ' earring',' tapered ear',' brow braid')):return {'head':1}
        if name=='Loose locks':return mix('head','bangs',ease((849-z)/72))
        if name=='Back locks':return chain(['head','locks','ends'],(832-z)/121)
        if name.endswith(' ribbon'):return chain(['head','streamer'+d,'ribbon'+d,'ribbon_end'+d],(816-z)/110)
        if name=='Heavy plait':return chain(['head','braid','braid_tip'],(841-z)/137)
        if name=='Right silver bracer':return {'forearm.R':1}
        if name.endswith(' hand'):return mix('hand'+d,'forearm'+d,ease((z-449)/30))
        if name.endswith((' sleeve',' sleeve garden',' shoulder flower',' sleeve stitch',' sleeve filigree')):
            return Bear.weights(self,name+' sleeve',p)
        if name.endswith(' raised ridges'):
            return mix('chest','upper_arm'+d,ease((abs(x)-58)/55))
        if name.endswith((' shoe',' fastenings',' boot vine')):
            return mix('foot'+d,'shin'+d,ease((z-54)/44))
        if name.endswith((' leg',' trouser seams',' floral stripe')):
            if z>=379:return mix('thigh'+d,'hips',ease((z-379)/99))
            return mix('shin'+d,'thigh'+d,ease((z-225)/93))
        if name=='Field case':return {'tab.L':1}
        if name.endswith(' hip panel'):return mix('hips','tab'+d,ease((535-z)/55))
        if name=='Crossed kilt':return mix('hips','panel' if y<0 else 'tail',ease((530-z)/41))
        if name in ('Cross belts','Geometric sash'):return {'hips':1}
        if name=='Hanging ties':return mix('hips','ties',ease((569-z)/65))
        if name=='Left turned fold':return mix('fold.L','fold_tip.L',ease((z-331)/104))
        if name=='Right turned fold':return {'fold.R':1}
        if name.startswith('Enamel '):return {'hem'+name.split()[1]:1}
        if z<552 and (name in ('Fluted skirt','Hem flowers','Rust placket','Placket stitch',
                              'Front buckles','Spine tree') or name.endswith((' hip kerchief',' falling waves'))):
            f=ease((552-z)/124)
            front=ease((52-y)/104)
            return {key:w for key,w in [('hips',1-f),('front',f*front),('rear',f*(1-front))] if w>0}
        if z>709:return mix('chest','neck',ease((z-711)/65))
        return chain(['hips','spine','chest'],(z-551)/65)

    def motion(self,clip,t):
        work=clip.startswith('action_')
        p=t*tau
        walk=clip=='walk-loop'
        run=clip=='run-loop'
        gait=walk or run
        turn=clip=='turn'
        dress=self.plate in ('V317','V417')
        reach=pulse(t,.05,.49,.63,.96) if work and self.plate=='V117' else 0
        listen=pulse(t,.03,.38,.52,.86) if work and self.plate=='V217' else 0
        seed=work and self.plate=='V317'
        pour=pulse(t,.17,.50,.61,.89) if seed else 0
        clear=pulse(t,.02,.28,.74,.98) if seed else 0
        breeze=work and self.plate=='V417'
        gust=pulse(t,.04,.45,.61,.93) if breeze else 0
        wave=sin(p)
        bob=sin(pi*t)**2
        yaw=90*ease(t) if turn else 0
        lean=(7 if run else 3.8 if walk else 1.4)+14*reach
        delta=V((0,0,-6+1.4*wave))
        if gait:
            delta.x=7*cos(p)
            delta.z=(-21 if run else -12)-(7 if run else 3)*cos(2*p)
        if turn:delta+=V((9*wave,0,-17*bob))
        if reach:delta+=V((-13,-28,3))*reach
        if seed:delta+=V((16,0,-4))*pour
        twist=0 if seed or breeze else 1.7*wave
        gaze=11*wave if turn else 2*wave+42*listen+18*pour
        m={'hips':rot(z=yaw),'spine':rot(.57*lean+.51*wave,0,twist),
           'chest':rot(.43*lean+.52*sin(p-.32),0,twist),
           'neck':rot(-.34*lean+cos(p)-9*reach+6*pour,0,.42*gaze),
           'head':rot(-.32*lean+sin(p-.5)-16*reach+10*pour-6*gust,0,.58*gaze)}
        angles=[]
        for s,d in SIDES:
            progress=(t+(.5 if s<0 else 0))%1
            q=tau*progress
            end=self.points['foot'+d].copy()
            sole=rot()
            if gait:
                span=(104 if run else 70)*(.74 if dress else 1)
                contact=.42 if run else .59
                if progress<contact:
                    end.y+=span*(2*progress/contact-1)
                else:
                    flight=(progress-contact)/(1-contact)
                    end.y+=span*cos(pi*flight)
                    end.z+=(45 if run else 31)*sin(pi*flight)**2
            if turn:
                local=4*t-(0 if s==1 else 1)
                beat=max(0,min(1,local))+max(0,min(1,local-2))
                angle=45*(ease(beat)+ease(beat-1))
                sole=rot(z=angle-yaw)
                end=sole@end
                end.z+=32*sin(pi*beat)**2
            a,b,c=self.leg(d,delta,end,V((s*.19,-1,0)))
            m.update({'thigh'+d:a,'shin'+d:b,'foot'+d:c@sole})
            angles.append(degrees(a.to_euler().x))
            swing=(19 if run else 11)*cos(q) if gait else 1.6*sin(q)
            elbow=(25 if run else 8)+(5 if gait else 1)*sin(q)
            spread=9 if dress else 6
            if s<0:
                swing-=146*reach
                elbow+=5*reach
            else:
                spread+=41*clear
                swing-=13*clear
            if breeze:spread+=6*gust
            m['upper_arm'+d]=rot(swing,-s*spread)
            m['forearm'+d]=rot(-elbow)
            m['hand'+d]=rot(3*sin(q),-s*2*sin(q-.31))
            for i,factor in enumerate((.27,.68),1):
                m['upper_arm_twist'+str(i)+d]=rot(z=-s*.75*sin(q-.4)*factor)
                m['forearm_twist'+str(i)+d]=rot(z=-s*1.8*sin(q-.2)*factor)
            if self.plate=='V117':m['tab'+d]=rot(angles[-1]*.45,-s*4)
            if self.plate=='V217':
                m['streamer'+d]=rot(2+1.55*sin(q-.35),s*2*cos(q),-9*listen)
                m['ribbon'+d]=rot(3+2.2*sin(q-.75),s*3*sin(q-.2),-7*listen)
                m['ribbon_end'+d]=rot(3+3.1*sin(q-1.11),s*4*sin(q-.44))
            if self.plate=='V317':
                m['fold'+d]=rot(y=68*pour if s>0 else 0)
                if s>0:
                    m['fold_tip.L']=rot(y=54*pulse(t,.24,.50,.61,.82) if seed else 0)
            if self.plate=='V417':m['tress'+d]=rot(2*sin(q-.53),-7*gust+2*sin(q-.67))
        for keys in self.leaves.values():
            for j,key in enumerate(keys):
                lag=.41*j+(.38 if key.endswith('.R') else 0)
                m[key]=rot(2*sin(p-lag)+gust*7*cos(2*p-lag),
                           1.8*cos(p-lag)+(22+6*sin(3*p-lag))*gust,3*sin(p-lag))
        if self.plate=='V117':
            m['bangs']=rot(-3+2*sin(p-.53),2*cos(p))
            m['panel']=rot(min(angles)*.72-3)
            m['tail']=rot(max(angles)*.72+3)
        if self.plate in ('V217','V317'):
            m['locks']=rot(2+1.1*sin(p-.51),1.2*cos(p-.63),-11*listen)
            m['ends']=rot(2+1.6*sin(p-.8),1.7*cos(p-.92),-7*listen)
        if self.plate=='V317':
            m['braid']=rot(3+1.5*sin(p-.6),2*cos(p-.5))
            m['braid_tip']=rot(2+1.8*sin(p-.9),2.6*cos(p-.8))
            m['ties']=rot(-1+1.6*sin(p-.5),2*cos(p-.87))
        if dress:
            front=(min(0,min(angles)+7)*.74-2+1.3*sin(p-.46)) if not seed else 0
            rear=(max(0,max(angles)-3)*.51+2+sin(p-.72)) if not seed else 0
            m['front']=rot(front)
            m['rear']=rot(rear)
            if self.plate=='V417':
                for j in range(11):
                    a=tau*(j*3+1)/33
                    f=ease((52+172*cos(a))/104)
                    m['hem%02d'%j]=rot(f*front+(1-f)*rear,-.55*gust)
        return delta,m


if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        rig=Guardian(code)
        rig.animate()
        rig.save()
