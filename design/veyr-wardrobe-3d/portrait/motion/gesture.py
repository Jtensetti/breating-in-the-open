"""Performance direction for the close cast. All rotations here are world deltas.

The plated idle supplies weight transfer, planted feet, equipment and the neutral
arm pose. A greeting has three independently timed beats: noticing a visitor,
answering, and taking up the original activity again. The free arm travels via
a forward clearance pose. Attached meshes and twist bones follow their parent.
"""
import numpy as np
from scipy.spatial.transform import Rotation

TAU = np.pi * 2
GESTURES = ('bow','salute','nod','offer','wave','startle','beckon','tilt','hand-heart','sweep')


# Left upper arms clear the Harvest apron, wheat-green skirt and mourning stole.
ARM_GAP = {'131':9, 'V217':7, 'V412':11}


def _axis(n, degrees):
    a = np.radians(np.asarray(degrees))
    s, c = np.sin(a), np.cos(a)
    out = np.zeros(a.shape + (3,3))
    j,k = (n+1)%3, (n+2)%3
    out[...,n,n] = 1
    out[...,j,j] = out[...,k,k] = c
    out[...,k,j],out[...,j,k] = s,-s
    return out


def _rot(pitch=0, yaw=0, roll=0):
    return _axis(1,yaw) @ _axis(2,roll) @ _axis(0,pitch)


def _ease(v):
    u = np.clip(v,0,1)
    return u*u*(3-2*u)


def _pulse(v, center, span):
    return np.exp(-((v-center)/span)**2)


def _blend(a,b,w):
    # Log-space interpolation round the shortest local arc.
    d = Rotation.from_matrix(b @ np.swapaxes(a,-1,-2)).as_rotvec()
    return Rotation.from_rotvec(d * w[:,None]).as_matrix() @ a


def _apply(rig, source, deltas, target=None):
    """Propagate the relative source transforms even through unusual hierarchies."""
    target = target or {}
    out = {}
    def place(name):
        if name in out:
            return out[name]
        parent = rig.parent.get(name)
        value = source[name]
        if parent in source:
            p = place(parent)
            if p is not source[parent]:
                # Posed changes rotate about the joint, leaving all scales alone.
                basis = p[:,:3,:3] @ np.linalg.inv(source[parent][:,:3,:3])
                w = value.copy()
                w[:,:3,:3] = basis @ value[:,:3,:3]
                offset = value[:,:3,3:] - source[parent][:,:3,3:]
                w[:,:3,3:] = p[:,:3,3:] + basis @ offset
                value = w
        if name in deltas or name in target:
            value = value.copy()
            if name in deltas:
                value[:,:3,:3] = deltas[name] @ value[:,:3,:3]
            if name in target:
                via,goal,k = target[name]
                # Ease through the anterior arc even with an initially folded arm.
                bind = rig.rest[name][:3,:3]
                direction = value[:,:3,:3] @ np.linalg.inv(bind)
                first = _blend(direction,via,_ease(k/.66))
                value[:,:3,:3] = _blend(first,goal,_ease((k-.23)/.77)) @ bind
        out[name] = value
        return value
    for name in source:
        place(name)
    return out


def _appendages(delta, source, p, beat, turn, wave, clock):
    """Use only the chains present, keeping mounted objects rigid."""
    for side,sign in [('L',1),('R',-1)]:
        side_beat = beat * (1 if side == p['watch'] else .62)
        delta['ear.'+side] = _rot(7*side_beat, -sign*4*side_beat, -sign*9*side_beat)
        delta['ear_tip.'+side] = _rot(-3*side_beat+wave,sign*side_beat,sign*wave)
        delta['feel.'+side] = _rot(-5*side_beat+wave,sign*6*side_beat,sign*wave)
        delta['feel_tip.'+side] = _rot(3*side_beat+wave,0,-sign*wave)
        for tag,strength in [('fore',1.),('hind',.72)]:
            delta[tag+'_root.'+side] = _rot(-2*side_beat,sign*(5*wave+4*beat)*strength,sign*1.6*turn)
            delta[tag+'_mid.'+side] = _rot(wave,-sign*1.8*side_beat,sign*wave)
            delta[tag+'_tip.'+side] = _rot(-1.5*wave,sign*1.5*wave,0)
    delta['crest'] = _rot(-9*beat+2*wave,0,1.3*turn)
    for count,prefix,fmt in [(7,'brush_','02'),(21,'tail_','d'),(4,'hair','d')]:
        for j in range(count):
            name = prefix+format(j,fmt)
            if name not in source:
                continue
            weight = 1/(1+j*.14)
            flex = np.sin(clock-.31*j)
            # Long tails occupy a much larger arc than locks of hair.
            a = (.78 if prefix=='tail_' else 1.5)*weight
            delta[name] = _rot(a*flex,0,a*(1.9*turn+wave+flex))


def idle(rig, profile, phase):
    """Closed variation, using the existing blink, gaze, grip and cloth tracks."""
    p = profile
    rng = np.random.default_rng(p['seed'])
    phase = np.asarray(phase)
    r = rng.uniform(0, TAU,3)
    # A monotone cyclic clock. Preserve the reference pose on the loop boundary.
    u = phase*TAU
    w = rng.uniform(.048,.15)
    f = phase + w*(np.sin(u+r[0])-np.sin(r[0]))/TAU
    f = np.clip(f,0,1)
    src = rig.sample('idle-loop',f)
    face = rig.face('idle-loop',f)
    breath = np.sin(u+r[1]) * p['amplitude']
    turn = (1 if p['watch']=='L' else -1)*_pulse(1-np.cos(u+r[0]),0,.52)
    beat = _pulse(1-np.cos(u+r[0]+.43),0,.085)
    wave = np.sin(u*2+r[2])
    d = {
        'spine': _rot(.88*breath,.57*turn,.71*breath),
        'chest': _rot(-1.26*breath,1.19*turn,-.27*breath),
        'neck': _rot(.62*wave,1.75*turn,-.49*breath),
        'head': _rot(-.8*breath-1.42*beat,1.22*turn,1.54*turn),
    }
    for i,side in enumerate(('L','R')):
        s = 1-2*i
        relax = .3 if p[['left','right'][i]] in ('carry','tool','grip','reins','brace','haul') else 1.
        d['shoulder.'+side] = _rot(0,.82*breath,s*breath*1.17)
        d['upper_arm.'+side] = _rot(relax*1.3*np.sin(u+r[1]-.42+i),0,-s*.7*breath)
        if side=='L' and rig.name in ARM_GAP:
            d['upper_arm.L'] = _axis(2,ARM_GAP[rig.name]) @ d['upper_arm.L']
        d['hand.'+side] = _rot(relax*1.6*np.sin(u+r[1]-.95+i),s*.7*wave,0)
    _appendages(d,src,p,beat,turn,wave,u+r[0])
    out = _apply(rig,src,d)
    if phase[0]==0 and phase[-1]==1:
        for a in list(out.values()) + list(face.values()):
            a[-1] = a[0]
    return out, face


def _answer(tag,s,angle,amp,beats,follow,people):
    """Art directs the elbow, forearm and palm separately per response."""
    # (pitch, outward angle, pronation) in the actor's chest frame.
    ready = [(-17,11,-4),(-55,4,-12),(-48,3,-11)]
    if tag=='wave':
        pose = [(-41,24+beats*2,-9),(-130,-3+beats*9,-53),(-155,-3+follow*18,-79)]
    elif tag=='salute':
        pose = [(-42,30,-12),(-144,31,-53),(-154,42,-55)]
    elif tag=='offer':
        pose = [(-27,6,-3),(-82,13,39),(-84,20,61)]
    elif tag=='beckon':
        pose = [(-38,5,-4),(-98+13*beats,4,36),(-113+32*follow,9,65)]
    elif tag=='hand-heart':
        pose = [(-22,13,0),(-149,79,35),(-171,87,72)]
    elif tag=='sweep':
        pose = [(-12,39+beats*8,-7),(-55,53+beats*12,32),(-52,64+follow*12,65)]
    elif tag=='startle':
        pose = [(-27,12,-7),(-88,-9,-37),(-112,-12,-52)]
    else:
        raise ValueError(tag)
    # A Knytling's muzzle and round coat project further than the elbows.
    # Lift the palm in front of the coat and keep the salute by the temple.
    if people=='Knytlings' and tag=='hand-heart':
        pose = [(-48,11,-4),(-117,61,24),(-155,79,64)]
    if people=='Knytlings' and tag=='salute':
        pose = [(-50,30,-12),(-137,21,-53),(-149,23,-55)]
    def orient(spec):
        pitch,roll,twist = spec
        return _axis(1,angle) @ _axis(2,s*roll*amp) @ _axis(0,pitch) @ _axis(1,s*twist)
    return [(orient(a),orient(b)) for a,b in zip(ready,pose)]


def greeting(rig, profile, phase):
    """One response to a visitor, settling back into the authored idle stance."""
    p = profile
    tag = p['gesture']
    if tag not in GESTURES:
        raise ValueError(tag)
    rng = np.random.default_rng(p['seed'])
    phase = np.asarray(phase)
    duration = p['greeting_s']
    u = TAU*phase
    amt = p['amplitude']
    variation = rng.uniform(-.041,.041)
    timing = rng.uniform(.85,1.15)*p['delay']**.53
    t = phase + variation*np.sin(phase*np.pi)
    # Different questions, hesitations and follow-through. A lead hand is chosen
    # according to its job in the plate. Avoid lifting the hand bearing a tool.
    sign = 1 if p['watch']=='L' else -1
    occupied = {'grip','tool','carry','reins','brace','haul','wheel','gather'}
    lead = (1 if p['turn']=='L' else -1)
    if (p['left'] in occupied) != (p['right'] in occupied):
        lead = -1 if p['left'] in occupied else 1
    fast = tag in ('nod','startle','salute')
    speed = (.79 if fast else 1.)*timing
    watch = .135 + rng.uniform(-.018,.016)
    onset = .274 + .05*(timing-1) + rng.uniform(-.022,.031)
    settle = .622 + rng.uniform(-.042,.057)
    phase0 = (2*phase + rng.uniform(-.055,.055)*np.sin(u)) % 1.
    src = rig.sample('idle-loop',phase0)
    face = rig.face('idle-loop',phase0)
    def pulse(c,w):
        return _pulse(t,c,w*speed)
    def occupy(a,b,rise,fall,lag=0):
        return _ease((t-a-lag)/(rise*speed)) * (1-_ease((t-b-lag)/(fall*speed)))
    focus = occupy(watch,settle+.105,.091,.119)
    orient = occupy(watch+.054,settle+.137,.131,.121)
    joining = occupy(onset,settle,.144,.158)
    turn = sign*(orient-.37*pulse(.063,.106))
    flick = pulse(watch-.054,.032)-.61*pulse(watch+.006,.04)
    tick = pulse(watch+.088,.06)-.47*pulse(watch+.184,.071)
    wait = pulse(onset-.038,.072)
    centre = onset+.154
    nod = pulse(centre,.064)-.32*pulse(centre-.09,.06)-.23*pulse(centre+.096,.05)
    if tag=='nod':
        nod = nod+(.61 if p['energy']>=6 else .19)*pulse(centre+.143,.061)
    period = rng.uniform(.113,.156)
    pulses = np.sin(TAU*(t-centre)/period)
    wave = pulses*joining
    tip = np.sin(TAU*(t-centre-.033)/period)*joining
    sweep = np.sin((t-centre-.016)*np.pi*3.48)
    if tag=='sweep':
        wave,tip = sweep*joining,np.sin((t-centre-.05)*np.pi*3.48)*joining
    breath = np.sin(2*u + rng.uniform(0,TAU))
    # Divide a bow across the spine so collars and shoulder gear travel together.
    dip = {'bow':17,'hand-heart':8,'salute':-3.1,'offer':6,'nod':3.3,
           'tilt':3,'wave':-1.2,'beckon':3,'startle':-4,'sweep':4}[tag]
    recoil = pulse(.28,.071) if tag=='startle' else 0
    pitch = amt*(dip*joining+2.7*nod-2*wait+1.24*breath-7*recoil)
    yaw = turn*(7.6+1.8*amt) - lead*joining*(4.4 if tag=='sweep' else 2.4)
    roll = p['sway']*(-sign*1.3*orient+lead*(3.25*joining-.9*wait))
    look = sign*(amt*(22*focus+5.9*tick-10*joining-8.6*pulse(.055,.108)))
    chin = amt*((15.8 if tag=='nod' else 8.7)*nod-5*tick-5*recoil)
    cant = sign*amt*((12.5 if tag=='tilt' else 5.2)*joining-4.1*tick)
    d = {
        'spine': _rot(pitch*.53,yaw*.46,roll*.43),
        'chest': _rot(pitch*.47,yaw*.54,roll*.57),
        'neck': _rot(.45*chin,.53*(look-yaw),.48*cant),
        'head': _rot(.55*chin-.35*pitch,.47*(look-yaw),.52*cant-.5*roll),
    }
    targets = {}
    for hand,side,s in [('left','L',1),('right','R',-1)]:
        active = (lead==s or tag=='startle') and tag not in ('bow','nod','tilt')
        relax = .27 if p[hand] in occupied else 1.
        life = s*(3.7*joining-2.7*wait+1.5*breath)
        d['shoulder.'+side] = _rot(0,-s*orient*2,life+s*(5.6*joining*active+8*recoil))
        d['upper_arm.'+side] = _rot(relax*(.86*breath-.43*pitch+2.2*wait),0,
                                  s*relax*(2.5*joining-1.42*wait))
        if side=='L' and rig.name in ARM_GAP:
            d['upper_arm.L'] = _axis(2,ARM_GAP[rig.name]) @ d['upper_arm.L']
        d['forearm.'+side] = _rot(-relax*(3.1*joining+1.22*breath),s*1.5*wait,0)
        d['hand.'+side] = _rot(relax*3.45*np.sin(2*u-.53),0,-life*.63)
        if active:
            offset = (.038 if s!=lead else 0)
            end = (settle-.17 if tag=='startle' else settle)
            reach = _answer(tag,s,yaw,1+.47*(amt-1),wave,tip,p['people'])
            for i,part in enumerate(('upper_arm','forearm','hand')):
                delay = offset + (.046*i/duration)
                k = occupy(onset,end,.17,.195,delay)
                targets[part+'.'+side] = (*reach[i],k)
    _appendages(d,src,p,flick+.44*tick+.29*nod,turn,breath*.8+wave*.3,2*u)
    # The eyes shift before the head. Blinks are specified in seconds, so that
    # a deliberate bow does not stretch a blink into a conspicuous stare.
    eye = sign*(.88*occupy(watch-.043,watch+.05,.028,.088)-.28*joining
               +.37*pulse(centre+.162,.049)-.64*occupy(settle+.061,settle+.165,.033,.08))
    blink = np.zeros_like(phase)
    for instant in [watch+.042,centre+.017,settle+.187]:
        tick_time = instant+rng.uniform(-.015,.015)
        blink = np.maximum(blink,_pulse(t,tick_time,.071/duration))
    blink = np.minimum(1,1.16*blink)
    channels = {'LookLeft':np.maximum(0,eye),'LookRight':np.maximum(0,-eye),
                'Lift':np.clip(.24+.44*focus+.25*tick,0,1)*(1-blink),
                'Blink':blink,'HalfSmile':.14+.7*joining}
    for node,a in face.items():
        for i,name in enumerate(rig.targets[node]):
            if name in channels:
                a[:,i] = channels[name]
    return _apply(rig,src,d,targets),face
