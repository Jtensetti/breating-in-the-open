"""Y-up, +Z travel. Absolute transforms, no root motion, left strike at cycle 0.

The IK target is the actual rolled ankle. In Birdfolk the tarsus is solved
backwards from it before the thigh and shin are solved. The pitch envelope
comes from the individual's shoe/hoof/talon geometry, including attachments.
"""
import numpy as np
from scipy.interpolate import CubicHermiteSpline

_W=2*np.pi
_FOOT=('foot','toe','toe_inner','toe_outer','hallux','Sole','Inner','Outer','claw','coil','stud')

def _rot(axis,a):
    c=np.cos(np.deg2rad(a));s=np.sin(np.deg2rad(a))
    mat=np.zeros((len(a),3,3))
    j=(axis+1)%3;k=(axis+2)%3
    mat[:,axis,axis]=1;mat[:,j,j]=c;mat[:,k,k]=c
    mat[:,j,k]=-s;mat[:,k,j]=s
    return mat

def _apply(rot,offset):
    return np.einsum('ijk,k->ij',rot,offset)

def _swing(a,b):
    # Shortest swing. Retains the neutral roll and artist's local axes.
    u=a/np.linalg.norm(a);v=b/np.linalg.norm(b,axis=1)[:,None]
    x,y,z=np.cross(u,v).T
    hat=np.zeros((len(v),3,3))
    hat[:,0,1]=-z;hat[:,1,0]=z;hat[:,0,2]=y;hat[:,2,0]=-y;hat[:,1,2]=-x;hat[:,2,1]=x
    return np.eye(3)+hat+(hat@hat)/(1+v@u)[:,None,None]

def _matrix(bind,rot,pos):
    m=np.empty((len(pos),4,4));m[:,3]=[0.,0.,0.,1.]
    m[:,:3,3]=pos;m[:,:3,:3]=rot@bind[:3,:3]
    return m

def _foot_path(rig,profile,run,side,phase,stride,H):
    r=rig.rest
    sign=1 if side=='L' else -1
    lead=1 if side==profile['support'] else -1
    v=(phase+(0. if sign>0 else .5))%1.
    foot='foot.'+side;ank=r[foot][:3,3]
    group=[b+'.'+side for b in _FOOT if b+'.'+side in r]
    pts=(rig.vertices[np.isin(rig.primary,group)]-ank)/H
    h=-pts[:,1].min()
    low=pts[pts[:,1]<-h+.005]
    heel=low[:,2].min();tip=low[:,2].max()
    # Long feet, especially bears and Knytlings, need less pitch to achieve
    # the same heel lift. The rear talon also favours a flatter arrival.
    bird='tarsus.'+side in r
    energy=np.clip((profile['energy']-5.)/5.,-1.,1.)
    power=np.clip((.285/max(.16,tip-heel))**.61,.64,1.17)
    power*=(.73+.27*profile['roll']+.044*energy+.021*lead)*(.78 if bird else 1.)
    if run:
        off=.36
        pitch=CubicHermiteSpline(
            [0,.068,.186,.265,off,.506,.681,.775,.906,1],
            [-6,0,0,8,32,55,26,1,-11,-6],
            [73,0,0,184,212,0,-280,-191,0,73])
    else:
        off=.58
        pitch=CubicHermiteSpline(
            [0,.092,.416,.49,off,.657,.78,.901,.963,1],
            [-10,0,0,5,20,23,4,-10.25,-11.8,-10],
            [72,0,0,127,120,0,-169,-45,0,72])
    angle=power*pitch(v)
    # Calculate the height of the actual lowest vertex for each pitch.
    # A virtual flat sole would put the protruding ice claws underground.
    a=np.deg2rad(angle)
    y=(np.sin(a)[:,None]*pts[None,:,2]-np.cos(a)[:,None]*pts[None,:,1]).max(axis=1)
    # Integrate the rolling radius of the actual contact hull. A fixed pivot
    # slips where curved soles change contact from tread to rim or toe.
    polar=np.deg2rad(np.arange(-21,81,.25))
    hull=(np.sin(polar)[:,None]*pts[None,:,2]-np.cos(polar)[:,None]*pts[None,:,1]).max(axis=1)
    arc=np.r_[0,np.cumsum((hull[1:]+hull[:-1])*.5*np.diff(polar))]
    arc-=np.interp(0.,polar,arc)
    z0=stride*(.158 if run else .273)
    z=z0-stride*v+np.interp(a,polar,arc)
    frac=np.clip((v-off)/(1-off),0.,1.)
    lift=np.sin(np.pi*frac)**2
    # Interpolate horizontal heel recovery through passing and reach.
    # Hermite end tangents match both the roll and travel of the plant.
    def contact(t):
        aa=np.deg2rad(power*pitch(t)); da=np.deg2rad(power*pitch(t,1))
        return (z0-stride*t+np.interp(aa,polar,arc),
                -stride+da*np.interp(aa,polar,hull))
    za,va=contact(off);zb,vb=contact(0)
    shape=.85+.15*profile['bounce']+.033*lead
    if run:
        # Begin the return behind the body, fold the knee for recovery,
        # then reach past the contact before sweeping back for touchdown.
        swing=CubicHermiteSpline([off,.468,.625,.78,.916,1.],
                 [za, min(za-.035,-stride*.222),-stride*.139,stride*.076,zb+.064,zb],
                 [va,0,1.19*stride,1.35*stride,0,vb])
        clear=CubicHermiteSpline([off,.434,.529,.651,.778,.904,1.],
                     [0,.102,.219,.177,.117,.060,0],[0,1.83,0,-.52,-.30,-.91,-.33])
    else:
        swing=CubicHermiteSpline([off,.628,.782,.879,.954,1.],
                 [za,za-.006,.005*stride,.176*stride,zb+.016,zb],
                 [va,0,2.29*stride,1.51*stride,0,vb])
        clear=CubicHermiteSpline([off,.662,.80,.9,.962,1.],
                     [0,.026,.043,.027,.013,0],[0,.067,0,-.18,-.34,-.16])
    z=np.where(v>off,swing(v),z)
    clearance=shape*np.maximum(0,clear(np.maximum(off,v)))
    # Smooth the sharp change of lowest vertex while the foot is airborne.
    # The correction vanishes both during roll and at impact.
    smooth=.031*lift
    y+=clearance+(np.sqrt((y-h)**2+smooth**2)-np.abs(y-h))*.65
    step_width=(.84 if not run else .76)*abs(ank[0])/H*profile['width']
    width=max(step_width,-(pts[:,0]*sign).min()+.023,abs(r['thigh.'+side][0,3])/H*.81)
    x=sign*(width+(.017 if run else .011)*lift)
    ankle=H*np.column_stack((x,y,z))
    R=_rot(0,angle)
    result={foot:_matrix(r[foot],R,ankle)}
    for bone in group:
        if bone==foot:continue
        toeR=R
        if bird and bone.startswith(('toe_inner','toe_outer')):
            # Fold the splayed digits inward for swing. They flatten before contact.
            toeR=R@_rot(1,sign*lift*(10 if bone.startswith('toe_inner') else -10))
        result[bone]=_matrix(r[bone],toeR,ankle+_apply(R,r[bone][:3,3]-ank))
    end=ankle;lower=foot
    if bird:
        lower='tarsus.'+side
        a=(-3.-6.*np.sin(_W*v)+4.*np.cos(2*_W*v)
           -lift*(25. if run else 16.))
        tarsus=_rot(0,a)
        end=ankle+_apply(tarsus,r[lower][:3,3]-ank)
        result[lower]=_matrix(r[lower],tarsus,end)
    return result,lower,end

def steps(rig,profile,phase,run=False):
    """Output hip, leg and foot world transforms. Advance +Z externally by
    profile['stride'] * bind hip height per cycle (times 1.66 on a run).
    Contact lasts through phase .58 in walk, .36 in run, alternating every .5.
    """
    r=rig.rest;phase=np.asarray(phase,dtype=float)%1.;u=_W*phase
    H=r['hips'][1,3];stride=profile['stride']*(1.66 if run else 1.)
    favor=1. if profile['support']=='L' else -1.
    sway=profile['sway'];roll=profile['roll'];bounce=profile['bounce']
    energy=np.clip((profile['energy']-5.)/5.,-1.,1.)
    # Pelvis advances on the side of the striking foot; peak lateral
    # transfer falls under the loaded hip rather than at initial contact.
    yaw=-(7.6 if run else 5.5)*roll*np.cos(u+.145+.065*energy)
    bank=(3.6 if run else 2.6)*roll*np.sin(u-(.24 if run else .49))+.28*favor
    tilt=(5.8 if run else 1.7)+(.95 if run else .57)*bounce*np.sin(2*u-.53)
    hiprot=_rot(1,yaw)@_rot(2,bank)@_rot(0,tilt)
    x=(.021 if run else .033)*sway*np.sin(u+(.32 if run else -.235))+.0027*favor
    if run:
        y=.936-.041*bounce*np.cos(2*u-2.06)+.003*favor*np.sin(u+.18)
    else:
        y=.985+.0058*bounce*np.cos(2*u-3.896)+.0018*np.cos(4*u+.754)+.0017*favor*np.sin(u)
    z=-(.015 if run else .006)-(.008 if run else .004)*np.sin(2*u-.12)
    hips=H*np.column_stack((x,y,z))
    out={};chains=[]
    for side in ('L','R'):
        mats,lower,end=_foot_path(rig,profile,run,side,phase,stride,H)
        out.update(mats)
        thigh='thigh.'+side;shin='shin.'+side
        top=r[thigh][:3,3];k=r[shin][:3,3];ank=r[lower][:3,3]
        L=np.linalg.norm(k-top);M=np.linalg.norm(ank-k)
        rel=_apply(hiprot,top-r['hips'][:3,3])
        # Lower the pelvis if needed. Soft reach limit prevents knee popping,
        # with no stretching or horizontal movement of the planted shoe.
        d=hips+rel-end
        ymax=end[:,1]-rel[:,1]+np.sqrt(np.maximum(0,((L+M)*.99785)**2-d[:,0]**2-d[:,2]**2))
        hips[:,1]-=.0023*H*np.logaddexp(0.,(hips[:,1]-ymax)/(.0023*H))
        chains.append((side,thigh,shin,rel,end,k-top,ank-k,L,M))
    out['hips']=_matrix(r['hips'],hiprot,hips)
    for side,thigh,shin,rel,end,upper,lower,L,M in chains:
        start=hips+rel
        line=end-start
        D=np.linalg.norm(line,axis=1)
        line/=D[:,None]
        along=(L*L-M*M+D*D)/(2*D)
        pole=np.zeros_like(line);pole[:,0]=(.158 if side=='L' else -.158)*profile['width'];pole[:,2]=1.
        pole-=line*np.sum(line*pole,axis=1)[:,None]
        pole/=np.linalg.norm(pole,axis=1)[:,None]
        knee=start+along[:,None]*line+np.sqrt(np.maximum(0,L*L-along*along))[:,None]*pole
        out[thigh]=_matrix(r[thigh],_swing(upper,knee-start),start)
        out[shin]=_matrix(r[shin],_swing(lower,end-knee),knee)
    return out
