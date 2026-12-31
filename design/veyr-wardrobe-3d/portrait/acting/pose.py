"""Role-directed idle performance, sampled in each Veyr rig's root frame.

All direction values use the actor's left (+X) and right (-X). Joint angles in
degrees, times in fractions of a loop, positions in metres. Only existing idle
channels change. Solve the legs to the original ankle or tarsus transform.
"""
from hashlib import sha256
from pathlib import Path
from functools import lru_cache
import json
import numpy as np
from build import arr, extra_view


ROLES = json.loads(Path(__file__).with_name('roles.json').read_text(encoding='utf-8'))

# Pelvis offset in half hip widths, counter-roll, yaw, head roll, turn amplitude.
# The actor's cue selects a body line, two independent gestures and a gaze beat.
_LINES = {
    'climb':   (.37, 5.,  7.,  1.,  8.),
    'easy':    (.52, 5.,  8.,  4.,  8.),
    'shelter': (.32, 7., 10.,  3.,  6.),
    'turn':    (.43, 4., 12.,  4., 11.),
    'perch':   (.32, 4.,  6.,  5.,  8.),
    'lift':    (.24, 2.,  4.,  2.,  6.),
    'work':    (.34, 3.,  8.,  4.,  6.),
    'bow':     (.18, 2.,  4.,  2.,  4.),
    'watch':   (.44, 4., 10.,  2., 12.),
    'peek':    (.46, 6.,  8.,  7.,  9.),
    'balance': (.31, 7.,  8.,  5.,  7.),
    'glide':   (.28, 4.,  8.,  3.,  9.),
    'stand':   (.27, 2.,  8.,  1.,  9.),
    'listen':  (.46, 5.,  7.,  9., 10.),
    'lead':    (.37, 4., 10.,  3., 10.),
}
# Upper and lower arm angles out from vertical and toward the front, then
# forearm pronation and the additional elbow flex on the character's beat.
_ARMS = {
    'loose':  (12,-10,  6, 15,  4,  4),
    'wheel':  (18,-14, -8, 43,  7,  7),
    'low':    (10, -5,  5, 17, -4,  3),
    'trail':  (14,-15,  6,  8, 10,  5),
    'haul':   (14, -5,-20, 74, 12, 13),
    'gather': (20,-11,-10, 39,  6,  7),
    'tuck':   (14,  2,-30, 82, 16, 11),
    'shield': (21, 17,-29, 88, 14, 14),
    'float':  (23, -8, 18, 53,-18,  8),
    'sweep':  (33, -5, 28, 27,-12,  9),
    'reach':  (16, 20,  6, 46, 12,  7),
    'reins':  (15,  5, -9, 57, -5, 10),
    'carry':  (19,  3, -9, 65,-19,  6),
    'brace':  (15,  6, -2, 39,  6,  5),
    'scoop':  (17, -1,-13, 61,-23,  8),
    'tool':   (16, -3,-13, 56, 12, 11),
    'signal': (28,  9, 18, 71, 16, 16),
    'count':  (13,  0, -6, 69, -8, 13),
    'inspect':(14,  8,-19, 87,-20, 10),
    'grip':   (21, -1,-11, 52,  1,  8),
    'cue':    (20,  3,  7, 88, -9, 15),
    'spread': (39,-12, 36, 16, -7,  4),
}
# Birdfolk wings on arm chains. Keep the primary tips behind the wrist line.
_WINGS = {
    'float': (34,-11,27,-16, 0, 3),
    'sweep': (40,-10,36,-16, 0, 4),
    'spread':(46, -8,41,-14, 0, 5),
    'fold':  (26,-15,17,-22, 0, 2),
    'guard': (30,-13,22,-18, 0, 3),
    'trail': (29,-19,21,-24, 0, 2),
    'signal':(49, -6,42,-10, 0, 5),
}


def _sign(letter):
    return {'L':1, 'R':-1}[letter]


@lru_cache(maxsize=256)
def _profile(code):
    # Stable phase spacing for crowds. Staging and support are chosen per plate.
    role = ROLES[code]
    offset = int.from_bytes(sha256(code.encode()).digest()[:2], 'big') / 65536.
    if code == 'V115':
        offset = 0.
    return _sign(role['watch']), offset, _LINES[role['stance']][0], role['energy'] / 10.


def glance(code, phase):
    """Signed look impulse. The expression layer calls this before the head."""
    side, offset, _, energy = _profile(code)
    t = (np.asarray(phase) - offset) % 1
    def ease(x):
        x = np.clip(x, 0., 1.)
        return x*x*(3 - 2*x)
    return side * ease((t - .43 - .06*energy)/(.185-.095*energy)) * ease((.93 - t)/(.19-.07*energy))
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


def _direction(abduction, flexion, sign):
    a,f = np.deg2rad(np.broadcast_arrays(abduction,flexion))
    return np.column_stack((sign*np.sin(a), -np.cos(a)*np.cos(f), np.cos(a)*np.sin(f)))


def _steady(q, keep):
    rest = _unit(np.sum(q*np.where(_dot(q,q[:1])<0,-1.,1.),axis=0,keepdims=True))
    return _unit(keep*q+(1-keep)*rest*np.where(_dot(q,rest)<0,-1.,1.))


def apply(d,b,code):
    """Replace idle transforms only. The named action remains on the original timeline."""
    role = ROLES[code]
    if not any(a['name'].lower()=='action_'+code.lower()+'_'+role['action'].lower() for a in d['animations']):
        raise ValueError('Role and action disagree on '+code)
    clip = next(a for a in d['animations'] if a['name']=='idle-loop')
    track,tid,times,joints,parent,pos,ori = _read_clip(d,b,clip)
    watch,offset,strength,energy = _profile(code)
    stance = role['stance']
    side,twist = _sign(role['support']),_sign(role['turn'])
    _,roll,yaw,tilt,scan = _LINES[stance]
    t = times / times[-1]
    theta = 2*np.pi*(t-offset)
    breath = np.sin(theta-.63) + .13*np.sin(2*theta+.2)
    shift = np.sin(theta-.47)
    look = glance(code,t)
    delayed = glance(code,t-.045)
    # The shoulders follow the gaze. The hands, on a separate beat, lead the
    # torso for a cue, count or signal and lag it for a load-bearing gesture.
    anticipation = np.sin(theta-.7)**2 * (.5+.5*np.sin(theta-.7))
    span = np.mean(_length(pos['thigh.L']-pos['thigh.R']))
    planted = np.clip(1.-np.ptp(pos['hips'][:,0])/span*2.7,.25,1.)
    half = .5*span
    hip_offset = side*strength*half*planted*(1 + (.14+.23*energy)*shift)
    forward = role['lean_deg']
    dip = .04 if stance in ('perch','lift','balance','climb') else .009
    movement = np.column_stack((hip_offset, half*(.013*breath-dip*(1.+.6*anticipation)),
                                -half*(.014*forward+.036*shift)))
    hip_delta = _angles(.52*energy*breath, -twist*(.41*yaw+.65*shift), side*(2.3+.53*shift))
    dst = {'root':ori['root'], 'hips':_mul(hip_delta,ori['hips'])}
    lower = _legs(pos,ori,dst,movement,hip_delta)
    lean = side*(1.+.21*np.sin(theta-.85))
    chest_yaw = twist*(yaw+.95*shift)+2.25*delayed
    bow = 3.*anticipation if stance=='bow' else 0.
    chest = _angles(forward-(.6+energy)*breath+bow,chest_yaw,-roll*lean)
    dst['spine'] = _mul(_angles(.54*forward+.42*breath, .26*twist*yaw, -.28*roll*lean), ori['spine'])
    dst['chest'] = _mul(chest,_steady(ori['chest'],.56))
    nod = role['chin_deg']
    chin = nod+.8*breath+bow*1.6-2.1*watch*look
    dst['neck'] = _mul(_angles(.49*nod+.25*forward+bow, .32*chest_yaw+3.*look, .21*tilt*watch),
                       _steady(ori['neck'],.57))
    # A sustained shift of attention with a small compensating roll on return.
    dst['head'] = _mul(_angles(chin, .16*twist*yaw+scan*look+.81*np.sin(theta+.29),
                                tilt*watch+.8*shift-1.6*look),_steady(ori['head'],.21))
    bird = role['people']=='Birdfolk'
    for sign,suffix in ((1,'.L'),(-1,'.R')):
        gesture = role['left'] if sign==1 else role['right']
        a,f,c,g,pronation,bend = (_WINGS if bird else _ARMS)[gesture]
        active = gesture in ('signal','cue','count','reach','inspect','haul','sweep','tool','shield')
        wave = np.sin(theta-(.21 if active else 1.08)-(.3 if sign!=side else 0))
        beat = (np.cos(theta+(.66 if active else -.52))*.5+.5)**3
        motion = (.43+.68*energy)*beat
        shoulder,upper,lower_arm,wrist = (name+suffix for name in ('shoulder','upper_arm','forearm','hand'))
        lift = (2.9 if active else 1.25)*motion
        dst[shoulder] = _mul(_angles(-.7*breath, chest_yaw, -roll*lean+sign*(lift-.9)),
                             _steady(ori[shoulder],.77))
        u = pos[lower_arm]-pos[upper]
        v = pos[wrist]-pos[lower_arm]
        # Wider sleeves and full skirts need room at the elbow. Allow narrower
        # bodies to drop the wrist rather than keeping an export A-pose.
        spread = np.mean(np.rad2deg(np.arcsin(_unit(u)[:,0]*sign)))
        flare = np.mean(np.rad2deg(np.arcsin(_unit(v)[:,0]*sign)))
        room = np.clip((spread-25)*.46+(flare-20)*.36,-4.,15.)
        if role['people']=='Bearfolk':
            room += 4.
        if bird:
            room = np.clip(.4*(spread-40),-4,2)
        # Per-outfit ease in degrees, fitted independently at each sleeve.
        room += role["left_ease" if sign==1 else "right_ease"]
        a += room + (4 if bird or gesture in ('sweep','spread','float') else 1.55)*motion
        f += (.6 if bird else 1.1)*wave+1.6*motion
        c += room*.54 + .9*wave
        g += bend*motion+1.2*wave
        # Carry the yaw of the trunk into both arms, but let gravity keep the
        # elbows down. Align in anatomical space independent of bone roll.
        follow = _angles(.22*forward,chest_yaw,-.21*roll*lean)
        up_target = _rotate(follow, _direction(a,f,sign))
        low_target = _rotate(follow, _direction(c,g,sign))
        q_up = _aim(u,up_target)
        q_fore = _aim(v,low_target)
        twist_arm = low_target*np.deg2rad(sign*(pronation+2.6*wave))[:,None]*.5
        twist_arm = np.hstack((twist_arm*np.sinc(_length(twist_arm)/np.pi),np.cos(_length(twist_arm))))
        q_fore = _mul(twist_arm,q_fore)
        dst[upper] = _mul(q_up,ori[upper])
        dst[lower_arm] = _mul(q_fore,ori[lower_arm])
        # Drop the hand gently at the wrist. Limit the bend for wing tips.
        relax = _angles(np.clip(.14*g,0.,11.)+1.7*wave,sign*1.65*wave,-sign*(1.6+.9*wave))
        dst[wrist] = _mul(relax,_mul(q_fore,ori[wrist]))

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
    return dict(stance=stance,cue=role['cue'],left=role['left'],right=role['right'],watch=role['watch'],idle_keys=len(t), changed_tracks=len(joints)+1,
                weight_side='L' if side>0 else 'R',
                lateral_offset_mm=round(float(np.max(abs(hip_offset)))*1000,2),
                hip_settle_mm=round(lower*1000,2))
