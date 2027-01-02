"""Directed travel. Positions use metres, world Y up, forward +Z."""
import re
import numpy as np
from steps import steps
from gesture import _rot
sin,cos=np.sin,np.cos

def swing_arms(p,rig,u,pace,lean,yaw,roll,run,turn):
    """Absolute delta rotations in the actor frame. Flexion follows shoulder travel."""
    out={}
    for s,side in [(1,'L'),(-1,'R')]:
        hand=p['left' if s==1 else 'right']
        fav=1 if side==p['support'] else -1
        reach=p['left_ease' if s==1 else 'right_ease']
        loaded=hand in ('grip','carry','tool','shield','tuck','brace','haul','reins','guard')
        outstretched=hand in ('reach','cue','sweep','spread','float')
        amp=(1+fav*p['asymmetry'])*p['swing']*(.66 if loaded else 1.)*(.44 if turn else 1.)
        w=u-(0 if s==1 else np.pi)-p['offset']*fav
        lag=p['drag']*(.8 if run else 1)
        alpha=amp*(22.7 if run else 11.6)
        air=3 if p['train'] else 0
        if p['people']=='Birdfolk':air+=7
        if p['cargo']:air+=2
        if p['people']=='Knytlings':air+=2.6
        if rig.name=='V405':air+=7.2
        sh=2.15*pace*sin(w+.76)+.42*reach+1.9*loaded
        # The relaxed arm angles are offsets from each mesh's own bind line.
        lift=air+.83*reach+2.7*outstretched-1.6+1.52*sin(w-.31)
        elbow=(42+min(21,p['elbow']*.8) if run else p['elbow']*.75)+5.7*loaded
        elbow+=1.3*sin(2*w-lag)-(.18 if run else .54)*alpha*cos(w-lag*1.63)
        upper=(14 if run else 5.3)+alpha*cos(w-lag)+1.2*sin(2*w)+.30*lean
        fore=upper-elbow+alpha*.29*sin(w-lag*1.21)
        wrist=fore+(3 if run else 1.65)+alpha*.35*sin(w-2*lag)+2.5*loaded
        if p['people']=='Birdfolk':
            upper*=.62;fore=upper-.42*elbow;wrist=fore*.84
        out['shoulder.'+side]=_rot(lean,yaw+s*1.55*sin(w+.27),roll+s*sh)
        out['upper_arm.'+side]=_rot(upper,yaw+s*(1.4+1.8*loaded),s*lift)
        out['forearm.'+side]=_rot(fore,yaw-s*(5.2+4*cos(w)),s*(lift-5+2.2*sin(w-.57)))
        out['hand.'+side]=_rot(wrist,yaw-s*(8+5.33*sin(w+.25)+1.8*loaded),s*(lift-3.8-3.34*sin(w-.46)))
    return out

def secondary(k,p,u,run,turn):
    """Add local lag to existing accessory, wing and cloth channels, never to sockets."""
    direction=-1 if k.endswith('.R') else 1
    amp=p['bounce']*(1.34 if run else 1.)*(.68 if turn else 1.)
    j=re.search(r'(\d+)',k)
    i=int(j[0]) if j else 0
    phase=u-p['drag']-.31*i
    if k.startswith('ear'):
        return _rot(amp*(3.4 if 'tip' in k else 2.45)*sin(2*phase+.37*direction),0,1.6*sin(phase+.54*direction))
    if k.startswith(('feel','crest','hair','braid','plait','lock','curls')):
        return _rot(amp*2.7*sin(2*phase),.83*cos(phase),amp*1.81*sin(phase))
    if k.startswith(('fore_root','fore_mid','hind_root','hind_mid')):
        return _rot(amp*3.48*sin(2*phase+direction*.2),direction*3.15*cos(phase),direction*amp*3.28*sin(2*phase-.65))
    if k.startswith(('brush_','tail_','tail0','tail1')):
        return _rot(amp*1.61*sin(2*phase-.35),.52*cos(phase),amp*2.22*sin(phase-.65))
    if k.startswith(('panel.','hem.','cape','vent.','front.','sash','train','fringe','braid','tassel','ribbon','fall.','skirt','wrap.','flap.','ends','border')):
        return _rot(amp*(1.25*sin(2*phase)+direction*2.2*cos(phase)),amp*1.55*sin(phase),direction*amp*.92*cos(2*phase-.72))
    return None

def travel(rig,p,t,kind):
    run=kind=='run-loop';turn=kind=='turn'
    watch=1 if p['watch']=='L' else -1
    favour=1 if p['support']=='L' else -1
    if turn:
        t=t+p['offset']*.31*sin(t*np.pi)**2
    src=rig.local(kind,t)
    if turn:
        # Keep each species' authored turn contacts. Change the lead, clearance
        # and timing of head, trunk and arms rather than rotating the whole rig.
        world=rig.sample(kind,t)
        legs={k:m for k,m in world.items() if k.startswith(('hips','thigh.','shin.','foot.','toe','tarsus','hallux','Sole.','claw.'))}
        turnmat=legs['hips'][:,:3,:3]@np.linalg.inv(rig.rest['hips'][:3,:3])
        facing=np.rad2deg(np.unwrap(np.arctan2(turnmat[:,0,2],turnmat[:,2,2])))
        u=2*np.pi*t+np.pi*.5
    else:
        legs=steps(rig,p,t,run)
        facing=0
        u=2*np.pi*t
    b=p['bounce']; lag=p['drag'];sway=p['sway']
    lean=(9.4 if run else 2.27)+.48*p['lean_deg']-b*(1.64 if run else .8)*cos(2*u-lag)
    tilt=-sway*(3.67 if run else 2.77)*sin(u-.55)+.51*favour
    twist=p['roll']*(10.35 if run else 6.18)*cos(u-lag)+.73*watch
    head_yaw=watch*p['scan']*(.59 if run else .93)+p['delay']*1.85*cos(u-lag*2.7)
    if turn:
        lead=np.sin(np.pi*t)**2
        twist=twist*.42+7.7*lead
        head_yaw=watch*p['scan']*.4+np.sin(np.pi*t)**1.4*(12+18.5*cos(t*np.pi))*p['amplitude']
        tilt=tilt*.54
    arm=swing_arms(p,rig,u,b,lean*.71,facing+twist,tilt,run,turn)
    orient={'spine':_rot(.69*lean,facing+.17*twist,.22*tilt),
            'chest':_rot(lean,facing+twist,tilt),
            'neck':_rot(lean*.53+1.6+.58*b*cos(2*u-lag*2),facing+.42*twist+.48*head_yaw,tilt*.43),
            'head':_rot(.24*lean+.42*p['chin_deg']+1.08*b*cos(2*u-lag*4.1),facing+head_yaw,
                        p['head_tilt']*.63+.75*sway*sin(u-.91)),**arm}
    m={}
    for k in rig.order:
        par=rig.parent[k]
        if k in legs:m[k]=legs[k];continue
        if k in orient:
            bind=rig.rest[k];bp=rig.rest[par]
            a=m[par]@np.linalg.solve(bp,bind)
            a[:,:3,:3]=orient[k]@bind[:3,:3]
        else:
            a=m[par]@src[k] if par else src[k]
            lagrot=secondary(k,p,u,run,turn)
            if lagrot is not None:a[:,:3,:3]=a[:,:3,:3]@lagrot
        m[k]=a
    if rig.name=='V405':
        # The two fans are rigid flounces on oblique hinge axes. Set their
        # orientation in the travel frame. A local pitch flings one bank inward.
        for side,sign in [('L',1),('R',-1)]:
            k='bank.'+side; hinge='hinge.'+side
            ph=u-(0 if sign==1 else np.pi)
            back=.5-.5*cos(ph-.42)
            splay=(5.4 if run else 3.25)+1.4*back
            pitch=(6.3+6.6*back if run else 2.45+3.86*back)
            if turn:pitch=3.0+2.25*back
            rot=_rot(pitch,facing+1.7*sin(u-.58),sign*splay+1.1*sin(u-.61))
            m[hinge]=m['hips']@np.linalg.solve(rig.rest['hips'],rig.rest[hinge])
            m[k]=m[hinge]@np.linalg.solve(rig.rest[hinge],rig.rest[k])
            m[k][:,:3,:3]=rot@rig.rest[k][:3,:3]
            if run:m[k][:,1,3]+=.046+.032*cos(2*u-2.06)
    face=rig.face(kind,t)
    for i,labels in rig.targets.items():
        if 'Blink' not in labels:continue
        # Avoid a repeated blink on every single walking stride.
        gaze=(.28*watch+.085*sin(u+p['eye_lead'])) if not turn else .81*np.sin(t*np.pi)**2+.07*watch
        for j,name in enumerate(labels):
            if name in ('LookLeft','LookRight'):
                face[i][:,j]=np.maximum(0,gaze if name=='LookLeft' else -gaze)
            if name=='Blink' and turn:face[i][:,j]=np.exp(-((t-.203-p['offset']*.19)/.042)**2)
    return m,face
