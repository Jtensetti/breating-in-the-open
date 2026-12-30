"""Resting body language for the 213 Veyr rigs, sampled in the root frame.

Change only existing idle channels. Resolve each leg analytically to the original
ankle transform (the tarsus on birds), so the foot and every attached sole inherit
the source contact. All angles are in degrees and distances in metres.
"""
from hashlib import sha256
import numpy as np
from build import arr, extra_view


def _profile(code):
    # Stable variations, independent of catalogue order and Python's hash seed.
    u = np.frombuffer(sha256(('rest-v1/' + code).encode()).digest(), np.uint8)/255.
    if code == 'V115':
        return 1, 0., 1., 1.
    return (1 if u[0] > .5 else -1), u[1], .61 + .31*u[2], .56 + .48*u[3]


def glance(code, phase):
    """Signed look impulse. Positive is +X. Eyes can lead via phase + .045."""
    side, offset, _, _ = _profile(code)
    t = (np.asarray(phase) - offset) % 1
    def ease(x):
        x = np.clip(x, 0., 1.)
        return x*x*(3 - 2*x)
    return side * ease((t - .48)/.12) * ease((.91 - t)/.14)


def _length(x):
    return np.linalg.norm(x, axis=-1, keepdims=True)


def _unit(x):
    return x / np.maximum(_length(x), 1e-12)


def _dot(a, b):
    return (a*b).sum(-1, keepdims=True)


def _mul(a, b):
    """Quaternion composition in glTF x,y,z,w order."""
    v, w, u, s = a[:, :3], a[:, 3:], b[:, :3], b[:, 3:]
    return np.hstack((w*u + s*v + np.cross(v, u), w*s - _dot(v, u)))


def _inverse(a):
    return a * [-1., -1., -1., 1.]


def _rotate(q, v):
    t = 2*np.cross(q[:, :3], v)
    return v + q[:, 3:]*t + np.cross(q[:, :3], t)


def _aim(a, b):
    a, b = _unit(a), _unit(b)
    return _unit(np.hstack((np.cross(a,b), 1 + _dot(a,b))))


def _angles(x=0., y=0., z=0.):
    # Exponential coordinates avoid dependence on each exported bone roll.
    v = np.deg2rad(np.column_stack(np.broadcast_arrays(x,y,z))) * .5
    mag = _length(v)
    return np.hstack((v*np.sinc(mag/np.pi), np.cos(mag)))


def _read_clip(d, b, clip):
    names = [n.get('name') for n in d['nodes']]
    track = {(names[c['target']['node']], c['target']['path']): c['sampler']
             for c in clip['channels'] if c['target']['path'] in ('translation','rotation','scale')}
    source = clip['samplers']
    time_id = source[track['hips','translation']]['input']
    times = arr(d,b,time_id)[:,0].astype(float)
    if times[0] != 0 or len(times) < 3 or np.any(np.diff(times) <= 0):
        raise ValueError('Expected sampled, increasing idle times')
    joints = ['hips','spine','chest','neck','head']
    for suffix in ('.L','.R'):
        joints.extend(q+suffix for q in ('shoulder','upper_arm','forearm','hand','thigh','shin'))
        joints.append(('tarsus' if ('tarsus'+suffix,'rotation') in track else 'foot')+suffix)
    parents = {names[j]:names[i] for i,n in enumerate(d['nodes']) for j in n.get('children',[])}
    n = len(times)
    def values(joint,kind):
        s = source[track[joint,kind]]
        a = arr(d,b,s['output']).astype(float)
        if len(a)==2 and np.allclose(a[0],a[1],atol=1e-6):
            return np.broadcast_to(a[:1], (n,a.shape[1]))
        if (len(a)!=n or s.get('interpolation','LINEAR')!='LINEAR'
                or not np.array_equal(arr(d,b,s['input'])[:,0],times)):
            raise ValueError(f'Unsupported idle sampling for {joint} {kind}')
        return a
    pos = {'root':np.zeros((n,3))}
    ori = {'root':np.broadcast_to([0.,0.,0.,1.],(n,4))}
    for joint in joints:
        parent = parents[joint]
        if not np.allclose(values(joint,'scale'),1,atol=.00005):
            raise ValueError('Scaled idle bones require a different leg solve')
        pos[joint] = pos[parent] + _rotate(ori[parent],values(joint,'translation'))
        ori[joint] = _mul(ori[parent],_unit(values(joint,'rotation')))
    return track,time_id,times,joints,parents,pos,ori


def _legs(pos, ori, dst, movement, hip_delta):
    # Moving the pelvis can put the unloaded leg just beyond reach. Reserve one
    # constant amount of vertical slack over the loop so the knee never snaps.
    legs = []
    lower = 0.
    for suffix in ('.L','.R'):
        a, b = 'thigh'+suffix, 'shin'+suffix
        c = ('tarsus' if 'tarsus'+suffix in pos else 'foot')+suffix
        old = pos[c] - pos[a]
        upper, lower_link = pos[b]-pos[a], pos[c]-pos[b]
        u,v = _length(upper), _length(lower_link)
        start = pos['hips'] + _rotate(hip_delta, pos[a]-pos['hips']) + movement
        distance = pos[c]-start
        max_drop = np.sqrt(np.maximum(0., ((u+v)*.997)**2 - distance[:,0:1]**2 - distance[:,2:3]**2))
        lower = max(lower, float(np.max(-distance[:,1:2] - max_drop)))
        legs.append((a,b,c,upper,lower_link,u,v,old,start))
    movement[:,1] -= lower
    errors = []
    for a,b,c,upper,lower_link,u,v,old,start in legs:
        start[:,1] -= lower
        goal = pos[c]-start
        dist = _length(goal)
        direction = _unit(goal)
        # Transport the original knee plane. This preserves anatomy on both
        # plantigrade and reverse-jointed rigs, including the character's splay.
        pole = _rotate(_aim(old,goal), _unit(upper - _unit(old)*_dot(upper,_unit(old))))
        along = (u*u - v*v + dist*dist)/(2*dist)
        bend = np.sqrt(np.maximum(u*u - along*along,0.))
        new_upper = direction*along + pole*bend
        new_lower = goal - new_upper
        q1,q2 = _aim(upper,new_upper), _aim(lower_link,new_lower)
        dst[a],dst[b] = _mul(q1,ori[a]),_mul(q2,ori[b])
        dst[c] = ori[c]
        end = start + _rotate(q1,upper) + _rotate(q2,lower_link)
        errors.append(float(np.max(_length(end-pos[c]))))
    if max(errors) > .00001:
        raise ValueError('Ankle drift in idle solve')
    return lower


def apply(d,b,code):
    """Mutate an in-memory GLB before build.pack. Use pristine input once."""
    clip = next(a for a in d['animations'] if a['name']=='idle-loop')
    track,tid,times,joints,parent,pos,ori = _read_clip(d,b,clip)
    side,offset,strength,energy = _profile(code)
    t = times / times[-1]
    theta = 2*np.pi*(t-offset)
    breath = np.sin(theta-.63) + .13*np.sin(2*theta+.2)
    shift = np.sin(theta-.47)
    look = glance(code,t)
    delayed = glance(code,t-.045)
    # Respect more elaborate native weight transfer on authored idles.
    span = np.mean(_length(pos['thigh.L']-pos['thigh.R']))
    planted = np.clip(1.-np.ptp(pos['hips'][:,0])/span*2.7,.18,1.)
    amount = strength*planted
    half = .5*span
    hip_offset = side*amount*half*(.31+.087*shift)
    if code == 'V115':
        hip_offset *= 1.25
    movement = np.column_stack((hip_offset, -.009*half*amount*(1.-breath), -.032*half*amount*shift))
    hip_delta = _angles(.52*amount*breath, side*amount*(3.8+.65*shift), side*amount*(2.45+.53*shift))
    dst = {'root':ori['root'], 'hips':_mul(hip_delta,ori['hips'])}
    lower = _legs(pos,ori,dst,movement,hip_delta)
    def turn(joint,x,y,z):
        original = ori[joint]
        if code=='V115' and joint.split('.')[0] in ('upper_arm','forearm','hand'):
            # Remove most of the marching swing from the relaxed idle.
            middle = _unit(original[0:1]+original[len(t)//2:len(t)//2+1])
            original = _unit(.3*original+.7*middle)
        dst[joint] = _mul(_angles(x,y,z),original)
    lean = side*strength*(1.+.21*np.sin(theta-.85))
    turn('spine',.42*energy*breath, -side*strength*.85, -.48*lean)
    turn('chest',-.74*energy*breath, -side*strength*2.55 + 1.4*delayed, -2.95*lean)
    if code == 'V115':
        turn('chest',1.8-1.0*breath,-6.8+1.9*delayed,-4.75*lean)
    turn('neck',-.37*energy*breath, -side*strength + 2.3*delayed, .75*lean)
    # Keep the original posture but damp the metronomic sweep on Snowdrift.
    if code=='V115':
        base = _unit(ori['head'][0:1] + ori['head'][len(t)//2:len(t)//2+1])
        dst['head'] = _mul(_angles(1.7 + .54*breath - 1.8*look,
                                    1.2 + 8.45*look + .95*np.sin(theta+.29),
                                    3.9 - 2.65*look + .59*shift),base)
    else:
        turn('head',.47*energy*breath-1.08*side*look, 3.3*look, 2.63*lean-1.7*look)
    for sign,suffix in ((1,'.L'),(-1,'.R')):
        loaded = sign==side
        wave = np.sin(theta - (1.3 if loaded else .18))
        # Fold the elbows and unbrace the wrists. Preserve hand clearance on
        # narrow idles and asymmetric work poses. Grip nodes inherit the change.
        arm = pos['hand'+suffix] - pos['upper_arm'+suffix]
        spread = np.mean(arm[:,0]*sign) / np.mean(_length(arm))
        freedom = strength*np.clip((spread-.22)/.23,.15,1.)
        if code=='V115':
            # Let the loaded wrist lie alongside the coat, the other slightly
            # forward with room for the tool pouch and a loose crook in the arm.
            turn('shoulder'+suffix, -.7*breath, -6.8, -5.*lean + sign*(.8*breath-1.2))
            turn('upper_arm'+suffix, (11.9 if loaded else 4.1)+1.2*wave,
                 (-5. if loaded else 1.95), -sign*(19.4 if loaded else 14.1)+.6*wave)
            turn('forearm'+suffix, (-2.8 if loaded else -4.7)+1.5*wave,
                 sign*(4.2 if loaded else -3.), -sign*(21.1 if loaded else 18.4)+.8*wave)
            turn('hand'+suffix, (.5 if loaded else -1.)+1.6*wave,
                 sign*(9.3 if loaded else 4.3), -sign*(14.3 if loaded else 12.0)+wave)
            continue
        turn('shoulder'+suffix, -.5*breath, -2.35*side*strength,
             -3.2*lean + sign*(.58*energy*breath-.76*strength))
        turn('upper_arm'+suffix, (5.7 if loaded else -1.6)*strength + 1.2*wave,
             (-4.2 if loaded else 1.95)*side*strength,
             -sign*(6.55 if loaded else 4.7)*freedom + .6*wave)
        turn('forearm'+suffix, (-10.9 if loaded else -6.3)*strength + 1.36*wave,
             sign*strength*(4.2 if loaded else -3.), -sign*(8.1 if loaded else 6.35)*freedom+.8*wave)
        turn('hand'+suffix, (-5. if loaded else -3.2)*strength+1.6*wave,
             sign*strength*(8.7 if loaded else 4.3), -sign*4.4*freedom+1.*wave)

    def store(name,prop,values):
        k = track[name,prop]
        sampled = np.array(values,dtype='<f4',order='C')
        if prop=='rotation':
            # Stabilize the double cover before interpolation.
            flips = np.sign(_dot(sampled[1:],sampled[:-1]))
            sampled[1:] *= np.cumprod(np.where(flips<0.,-1.,1.),axis=0)
            if np.dot(sampled[-1],sampled[0])<0:
                raise ValueError(f'Nontrivial spin in {name}')
        sampled[-1] = sampled[0]
        if not np.isfinite(sampled).all():
            raise ValueError('Nonfinite idle channel')
        accessor = {'bufferView':extra_view(d,b,sampled.tobytes()),'componentType':5126,
                    'count':len(t),'type':'VEC'+str(sampled.shape[1])}
        d['accessors'].append(accessor)
        clip['samplers'][k] = {'input':tid,'output':len(d['accessors'])-1,'interpolation':'LINEAR'}

    store('hips','translation',pos['hips']+movement)
    for j in joints:
        store(j,'rotation',_unit(_mul(_inverse(dst[parent[j]]),dst[j])))
    return dict(idle_keys=len(t), changed_tracks=len(joints)+1,
                weight_side='L' if side>0 else 'R',
                lateral_offset_mm=round(float(np.max(abs(hip_offset)))*1000,2),
                hip_settle_mm=round(lower*1000,2))
