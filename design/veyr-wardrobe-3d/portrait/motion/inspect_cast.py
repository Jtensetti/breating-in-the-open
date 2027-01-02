"""Independent QA of the exported cast. Run with the rigged folder and report path.

No generator functions are imported. Ground measurements use the actual skinned
foot, including footwear, claws, and mixed influences across the ankle. All lengths
are glTF metres, reported in millimetres. Arm angles are screening measurements
for this stylised cast, not a medical assessment or an approval of the poses.
"""
import os
for _var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_var] = '1'
import hashlib
import json
import sys
import traceback
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.spatial.transform import Rotation
from rig import Rig

CLIPS = {'idle-loop':'source-idle', 'walk-loop':'source-walk', 'run-loop':'source-run',
         'turn':'source-turn', 'greeting':'source-idle'}
JOINTS = ['hips','spine','chest','neck','head'] + [
    b+'.'+s for s in 'LR' for b in ('shoulder','upper_arm','forearm','hand',
                                     'thigh','shin','foot','toe')]
LIMITS = {'upper_arm':165., 'elbow':155., 'wrist':85.}

def fmt(x):
    return round(float(x), 6)

def fmax(x):
    return fmt(np.max(x))

def fmin(x):
    return fmt(np.min(x))

def phases(r, clip):
    """Union of skeletal key times and midpoints, ignoring independent blink clocks."""
    anim = r.actions[clip]
    inputs = {anim['samplers'][c['sampler']]['input'] for c in anim['channels']
              if c['target']['path'] != 'weights'}
    t = np.unique(np.concatenate([r.get(k)[:,0].astype(float) for k in inputs]))
    if t.size < 2 or not np.isfinite(t).all() or t[0] < -1e-6 or t[-1] <= 0:
        raise ValueError(f'Bad key times: {clip}')
    x = np.empty(2*len(t)-1)
    x[::2] = t
    x[1::2] = (t[:-1]+t[1:])*.5
    return x / r.duration[clip]

def sample_checked(r,clip,phase):
    world = r.sample(clip,phase)
    m = np.stack(list(world.values()))
    if not np.isfinite(m).all() or (np.linalg.det(m[:,:,:3,:3]) <= 0).any():
        raise ValueError(f'Non-finite or degenerate world transform: {clip}')
    return world

def angles(a,b):
    b = np.broadcast_to(b,a.shape)
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1), (a*b).sum(-1)))

def arm_ranges(r,w):
    # The upper arm and forearm vectors use joint centres, independent of twist helpers.
    # Hand +Y points along the palm. The chest's bind-relative down vector follows its lean.
    down = (w['chest'][:,:3,:3] @ np.linalg.inv(r.rest['chest'][:3,:3]))[:,:,1]*-1
    out = {}
    for s in 'LR':
        arm, elbow, hand = [w[b+'.'+s] for b in ('upper_arm','forearm','hand')]
        upper = elbow[:,:3,3] - arm[:,:3,3]
        lower = hand[:,:3,3] - elbow[:,:3,3]
        values = (angles(upper,down), angles(upper,lower), angles(lower,hand[:,:3,1]))
        out[s] = {k:[fmin(v),fmax(v)] for k,v in zip(LIMITS,values)}
    return out

def motion(r,clip):
    # Sample the same phase grid for every actor. Rotation increments use neither
    # translations, bone length, frame count, absolute rest pose nor clip duration.
    m = r.local(clip, np.linspace(0,1,33))
    mats = np.stack([m[k][:,:3,:3] for k in JOINTS])
    relative = np.linalg.inv(mats[:,:1]) @ mats[:,1:]
    vec = Rotation.from_matrix(relative.reshape(-1,3,3)).as_rotvec()
    deg = np.degrees(vec).reshape(len(JOINTS),32,3)
    if not np.isfinite(deg).all():
        raise ValueError('Non-finite signature')
    return deg

def signature(deg):
    return hashlib.sha256(np.rint(deg*100).astype('<i4').tobytes()).hexdigest()

def feet(r,side):
    """Construct exact linear blend skinning factors for distal mesh vertices."""
    foot = 'foot.'+side
    group = {foot}
    for b in r.order:
        if r.parent[b] in group:
            group.add(b)
    # Include complete footwear mesh sections, even boot tops weighted to the shin.
    # Split a joined mesh between left and right by bind position and leg influences.
    mask = np.isin(r.primary, list(group))
    if not mask.any():
        raise ValueError('No foot mesh: '+side)
    mesh = np.isin(r.mesh_ids, np.unique(r.mesh_ids[mask]))
    side_mask = (1 if side == 'L' else -1)*r.vertices[:,0] > 0
    mask |= mesh & side_mask & np.isin(r.primary, ['shin.'+side, 'tarsus.'+side])
    v = r.vertices[mask].astype(float)
    ids = r.indices[mask].astype(int)
    weights = r.weights[mask].astype(float)
    weights /= weights.sum(1,keepdims=True)
    if not np.isfinite(weights).all():
        raise ValueError('Invalid skin weights')
    unique = np.unique(ids[weights>0])
    factors = []
    v4 = np.column_stack([v, np.ones(len(v))])
    for i in unique:
        w = (weights*(ids==i)).sum(1)
        factors.append((r.ibm[i] @ v4.T) * w)
    # Some single-mesh characters also carry facial morphs. Verify that every
    # position delta actually affecting the selected foot is zero.
    for node in r.targets:
        m=r.nodes[node]['mesh']
        for j,prim in enumerate(r.d['meshes'][m]['primitives']):
            selected=mask[r.slices[m,j]]
            if not selected.any():
                continue
            for target in prim.get('targets',[]):
                if 'POSITION' in target and np.any(r.get(target['POSITION'])[selected]):
                    raise ValueError('Unexpected nonzero foot morph: '+side)
    return dict(names=[r.joints[i] for i in unique], factors=np.concatenate(factors),
                count=len(v), low=np.flatnonzero(v[:,1]-v[:,1].min()<.002), joint=foot)

def skin(f,w):
    # [time, xyz, joint*4] @ [joint*4, vertex] gives all 3 coordinates.
    transforms = np.concatenate([w[k][:,:3,:] for k in f['names']],axis=-1)
    xyz = transforms @ f['factors']
    if not np.isfinite(xyz).all():
        raise ValueError('Non-finite skinned vertex')
    return xyz*1000

def floor_stats(xyz):
    y = xyz[:,1].min(1)
    return {'min_key_mm':fmin(y[::2]), 'min_mid_mm':fmin(y[1::2]),
            'peak_clearance_mm':fmax(y),'penetration_mm':fmt(max(0,-y.min())),
            'min_key_or_half_index':float(np.argmin(y)*.5)}

def idle_stats(f,w,src):
    xyz = skin(f,w)
    result = floor_stats(xyz)
    ref = skin(f,src)
    result['source'] = floor_stats(ref)
    diff = xyz[:,:,f['low']]-ref[:,:,f['low']]
    err = np.linalg.norm(diff,axis=1)
    offset = xyz[:,1].min(1)-ref[:,1].min(1)
    result.update(contact_vs_source_mm=fmax(err), floor_vs_source_mm=fmax(abs(offset)),
                  foot_origin_vs_source_mm=fmax(np.linalg.norm(
                      w[f['joint']][:,:3,3]-src[f['joint']][:,:3,3], axis=1)*1000))
    return result

def gait_stats(f,w,phase,side,run,stride):
    xyz = skin(f,w)
    result = floor_stats(xyz)
    v = (phase + (0.5 if side=='R' else 0))%1.
    v[np.isclose(v,1,atol=2e-7,rtol=0)] = 0.
    order = np.argsort(v)
    order = order[np.r_[True, np.diff(v[order])>1e-7]]
    contact = order[v[order] <= (.36 if run else .58) + 1e-7]
    flat_a,flat_b = (.068,.186) if run else (.092,.416)
    flat = contact[(v[contact]>=flat_a) & (v[contact]<=flat_b)]
    if len(flat) < 2:
        raise ValueError('Insufficient flat-stance samples')
    soles = xyz[:,1].min(1)
    result['max_stance_gap_mm'] = fmt(max(0.,soles[contact].max()))
    result['max_stance_error_mm'] = fmax(np.abs(soles[contact]))
    result['stance_samples'] = len(contact)
    xyz[:,2] += v[:,None]*stride*1000
    points = xyz[flat][:,(0,2)][:,:,f['low']]
    result['flat_drift_mm'] = fmax(np.linalg.norm(points-points[:1],axis=1))
    # During roll the ground support moves from heel to toe. Do not confuse
    # changing contact identity with slip. Compare displacement of the same
    # vertex across each interval, choosing the one lowest at the midpoint.
    c = xyz[contact]
    pivot = np.argmin(c[1:,1]+c[:-1,1],axis=1)
    i = np.arange(len(pivot))
    disp = c[i+1,:,pivot] - c[i,:,pivot]
    slip = np.linalg.norm(disp[:,(0,2)],axis=1)
    result['roll_inclusive_slip_mm'] = fmt(slip.sum())
    result['peak_interval_slip_mm'] = fmax(slip)
    return result

def inspect_file(path):
    r = Rig(path.read_bytes())
    # A glTF importer may quietly omit invalid weight samplers. Check the
    # serialized layout, including neutral channels in the archived clips.
    for name,anim in r.actions.items():
        seen = set()
        for ch in anim['channels']:
            if ch['target']['path'] != 'weights':
                continue
            node = ch['target']['node']
            sm = anim['samplers'][ch['sampler']]
            vals = r.get(sm['output'])
            count = len(r.get(sm['input'])) * len(r.targets[node])
            if sm.get('interpolation') == 'CUBICSPLINE':
                count *= 3
            if node in seen or vals.size != count or not np.isfinite(vals).all():
                raise ValueError(f'{name} malformed morph track for node {node}: expected {count}, found {vals.size}')
            seen.add(node)
        if seen != set(r.targets):
            raise ValueError(f'{name} missing morph tracks: {sorted(set(r.targets)-seen)}')
    profile = r.roles
    if 'stride' not in profile:
        profile = next((p for p in r.d['asset'].get('extras',{}).values()
                        if isinstance(p,dict) and 'stride' in p),profile)
    stride = float(profile['stride']) * r.rest['hips'][1,3]
    if not np.isfinite(stride) or stride <= 0:
        raise ValueError('Invalid stride')
    out = {'id':path.stem,'stride_m':fmt(stride),'clips':{}, 'review':[], 'inherited':[]}
    feet_by_side = {s:feet(r,s) for s in 'LR'}
    out['foot_vertices'] = {s:f['count'] for s,f in feet_by_side.items()}
    vectors = {}
    source_arms = {}
    for clip, source in CLIPS.items():
        t = phases(r,clip)
        w = sample_checked(r,clip,t)
        if source not in source_arms:
            source_arms[source] = arm_ranges(r,sample_checked(r,source,phases(r,source)))
        arm = arm_ranges(r,w)
        vectors[clip] = motion(r,clip)
        data = {'keys':len(t)//2+1,'midpoints':len(t)//2,'seconds':fmt(r.duration[clip]),
                'angles_deg':arm,'signature':signature(vectors[clip]),
                'max_motion_deg':fmax(np.linalg.norm(vectors[clip],axis=-1))}
        if data['max_motion_deg'] < .05:
            raise ValueError('Stationary clip '+clip)
        out['clips'][clip] = data
        for s in 'LR':
            for joint,limit in LIMITS.items():
                peak = arm[s][joint][1]
                prior = source_arms[source][s][joint][1]
                if peak>limit:
                    out['inherited' if prior>limit and peak<=prior+1 else 'review'].append(
                        f'{clip} {s} {joint} {peak:.1f} deg, {source} {prior:.1f} deg')
        if clip == 'idle-loop':
            ref = sample_checked(r,source,t)
            data['feet'] = {s:idle_stats(f,w,ref) for s,f in feet_by_side.items()}
            for s,e in data['feet'].items():
                if e['source']['penetration_mm'] > 1:
                    out['inherited'].append(f"{s} source-idle penetration {e['source']['penetration_mm']:.2f} mm")
                if e['floor_vs_source_mm'] > 1:
                    out['review'].append(f"{s} idle floor change {e['floor_vs_source_mm']:.2f} mm")
        elif clip in ('walk-loop','run-loop'):
            run = clip == 'run-loop'
            travel = stride*(1.66 if run else 1.)
            data['travel_m'] = fmt(travel)
            data['feet'] = {s:gait_stats(f,w,t,s,run,travel) for s,f in feet_by_side.items()}
            for s,e in data['feet'].items():
                for measure,limit in [('penetration_mm',1.),('max_stance_gap_mm',3.),
                                      ('flat_drift_mm',1.),('roll_inclusive_slip_mm',10.)]:
                    if e[measure]>limit:
                        out['review'].append(f'{clip} {s} {measure} {e[measure]:.3f}')
    out['source_angles_deg'] = source_arms
    return out,vectors

def job(path):
    try:
        return inspect_file(path)
    except Exception:
        return {'id':path.stem, 'error':traceback.format_exc()},None

def summarize(records, vectors):
    summary = {}
    for clip in CLIPS:
        ids = sorted(records)
        if not ids:
            continue
        data = [records[k]['clips'][clip] for k in ids]
        groups = {}
        for k,d in zip(ids,data):
            groups.setdefault(d['signature'],[]).append(k)
        stats = dict(unique=len(groups), duplicates=[v for v in groups.values() if len(v)>1],
                     keys=sum(d['keys'] for d in data),midpoints=sum(d['midpoints'] for d in data))
        summary[clip] = stats
        if len(ids)>1:
            # RMS of rotation vector differences, degrees per joint per phase.
            a = np.stack([vectors[k][clip] for k in ids]).reshape(len(ids),-1)
            norm = np.sum(a*a,axis=1)
            dist = np.sqrt(np.maximum(0,(norm[None,:]+norm[:,None]-2*a@a.T)/(a.shape[1]/3)))
            np.fill_diagonal(dist,np.inf)
            nearest = dist.argmin(1)
            for i,j in enumerate(nearest):
                data[i]['nearest'] = {'id':ids[j],'rms_deg':fmt(dist[i,j])}
            stats['min_nearest_rms_deg'] = fmin(dist)
            stats['median_nearest_rms_deg'] = fmt(np.median(dist.min(1)))
        stats['arm_peaks_deg'] = {joint:max((d['angles_deg'][s][joint][1],k,s)
                                              for k,d in zip(ids,data) for s in 'LR') for joint in LIMITS}
        if 'feet' in data[0]:
            stats['worst_feet'] = {}
            for field in data[0]['feet']['L']:
                if not field.endswith('_mm'):
                    continue
                op = min if field.startswith('min_') else max
                stats['worst_feet'][field] = op((d['feet'][s][field],k,s) for k,d in zip(ids,data) for s in 'LR')
    return summary

def main(folder, output):
    paths = sorted(Path(folder).glob('*.glb'))
    records = {}
    vectors = {}
    errors = {}
    if not paths:
        raise SystemExit('No GLBs in '+folder)
    with ProcessPoolExecutor(max_workers=min(len(paths),int(os.environ.get('CAST_WORKERS','3')))) as pool:
        for i,(record,vec) in enumerate(pool.map(job,paths)):
            code = record['id']
            if vec is None:
                errors[code] = record['error']
            else:
                records[code] = record
                vectors[code] = vec
            if (i+1)%25==0:
                print(i+1, 'checked,', len(errors), 'errors', flush=True)
    summary = summarize(records,vectors)
    review = {k:v['review'] for k,v in records.items() if v['review']}
    inherited = {k:v['inherited'] for k,v in records.items() if v['inherited']}
    ok = not errors and all(not row['duplicates'] for row in summary.values())
    report = dict(ok=ok,files=len(paths),checked=len(records),summary=summary,
                  errors=errors,review=review,inherited=inherited,actors=records,
                  method=dict(
                    sampling='All skeleton keys and interval midpoints. Rotation interpolation uses shortest-arc normalized linear blends. Headless player checked separately.',
                    geometry='Four-weight linear skinning of vertices assigned to distal foot joints and their footwear cuffs. Negative Y penetrates the floor at zero. No scene collider or physics.',
                    gait='Left strike 0, right 0.5. Stance through .58 walk and .36 run. Root travel from exported stride times hip height, x1.66 for run. Flat drift uses the lowest bind vertices. Roll-inclusive slip sums support-point horizontal motion across adjacent intervals.',
                    idle='Compared with the archived idle at matched normalized phase. Contact vertices are within 2 mm of the lowest bind vertex. Foot-origin and floor offsets are also measured separately.',
                    arm_angles='Unsigned geometric bends. Upper arm relative to torso down, elbow along upper arm to forearm, wrist along forearm to palm. Review heuristics in degrees, not automatic failures.',
                    review_above=dict(angles_deg=LIMITS,penetration_mm=1,stance_gap_mm=3,flat_drift_mm=1,roll_inclusive_slip_mm=10,idle_floor_change_mm=1),
                    signature='32 phase-normalized local rotation vectors relative to the first pose for 21 shared joints. No scale, translation or duration. Hash quantized at 0.01 degree. Nearest RMS uses unrounded rotation vectors and is not a perceptual score.',
                    ok='Computed all records, finite transforms, active motion and distinct sampled signatures. Review flags and inherited source deviations are reported separately.'))
    path = Path(output)
    path.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(f'{len(records)}/{len(paths)} checked, {len(errors)} errors, {len(review)} actors for review')
    for k,row in summary.items():
        print(k,row['unique'],row.get('worst_feet',{}),row['arm_peaks_deg'])
    if errors:
        print(next(iter(errors.values())),file=sys.stderr)
    return 0 if ok else 1

if __name__ == '__main__':
    if len(sys.argv)!=3:
        raise SystemExit('Usage: python inspect_cast.py <rigged> <check.json>')
    sys.exit(main(*sys.argv[1:]))
