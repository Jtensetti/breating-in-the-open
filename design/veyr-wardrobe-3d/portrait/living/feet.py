"""Measure changes in joint contact relative to each GLB's original resting pose.

Example: python3 feet.py original/ candidate/ --report foot-contact.json
The two folders must contain matching GLB filenames. Uses NumPy and SciPy.
This measures joint transforms, not actual sole vertices or terrain contact.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from build import arr, glb_read

MANDATORY = ('foot.L', 'foot.R', 'toe.L', 'toe.R')
OPTIONAL = ('Sole.L', 'Sole.R')
LIMIT_MM = .1


def transforms(path):
    """Independent forward kinematics at all authored keys and every midpoint."""
    doc, blob, _ = glb_read(path)
    if len(doc['skins']) != 1:
        raise ValueError('Expected one skeleton')
    clips = [a for a in doc['animations'] if a['name'] == 'idle-loop']
    if len(clips) != 1:
        raise ValueError('Expected one idle-loop')
    clip = clips[0]
    nodes = doc['nodes']
    joint_ids = doc['skins'][0]['joints']
    joints = {nodes[i]['name']: i for i in joint_ids}
    if len(joints) != len(joint_ids):
        raise ValueError('Ambiguous joint names')
    channels = {}
    for c in clip['channels']:
        prop = c['target']['path']
        if prop not in ('rotation', 'translation', 'scale'):
            continue
        key = (c['target']['node'], prop)
        if key in channels:
            raise ValueError('Duplicate transform channel')
        channels[key] = clip['samplers'][c['sampler']]
    hip_sampler = channels[joints['hips'], 'translation']
    times = arr(doc, blob, hip_sampler['input'])[:, 0].astype(float)
    if (len(times) < 3 or times[0] != 0 or np.any(np.diff(times) <= 0)
            or not np.isfinite(times).all()):
        raise ValueError('Invalid idle timeline')
    count = 2 * len(times) - 1
    parents = {child: i for i, n in enumerate(nodes) for child in n.get('children', [])}
    cache = {}

    def track(i, prop, default):
        sampler = channels.get((i, prop))
        if sampler is None:
            return np.broadcast_to(nodes[i].get(prop, default), (count, len(default)))
        values = arr(doc, blob, sampler['output']).astype(float)
        clock = arr(doc, blob, sampler['input'])[:, 0]
        if (len(values) != len(clock) or not np.isfinite(values).all()
                or values.shape[1] != len(default)):
            raise ValueError('Invalid ' + prop + ' track')
        if len(values) <= 2 and np.array_equal(values[0], values[-1]):
            return np.broadcast_to(values[0], (count, values.shape[1]))
        if (sampler.get('interpolation', 'LINEAR') != 'LINEAR'
                or not np.array_equal(clock, times)):
            raise ValueError(f'Unsupported sampling on {nodes[i].get("name")} {prop}')
        sampled = np.empty((count, values.shape[1]))
        sampled[::2] = values
        stop = values[1:]
        if prop == 'rotation':
            # For unit quaternions the normalized halfway sum is exact SLERP
            # at t = 0.5. Select the short arc before normalizing below.
            norm = np.linalg.norm(values, axis=1)
            if np.max(abs(norm - 1)) > .0001:
                raise ValueError('Non-unit rotation')
            start = values[:-1] / norm[:-1, None]
            stop = stop / norm[1:, None]
            stop = stop * np.where((start * stop).sum(1, keepdims=True) < 0, -1., 1.)
        else:
            start = values[:-1]
        sampled[1::2] = .5 * (start + stop)
        return sampled

    def world(i):
        if i not in cache:
            node = nodes[i]
            if 'matrix' in node:
                local = np.broadcast_to(np.array(node['matrix']).reshape(4, 4).T, (count, 4, 4))
            else:
                local = np.broadcast_to(np.eye(4), (count, 4, 4)).copy()
                local[:, :3, 3] = track(i, 'translation', [0, 0, 0])
                rotation = Rotation.from_quat(track(i, 'rotation', [0, 0, 0, 1]).copy()).as_matrix()
                local[:, :3, :3] = rotation * track(i, 'scale', [1, 1, 1])[:, None, :]
            cache[i] = world(parents[i]) @ local if i in parents else local
        return cache[i]

    labels = MANDATORY + tuple(k for k in OPTIONAL if k in joints)
    matrices = np.stack([world(joints[k]) for k in labels])
    if not np.isfinite(matrices).all():
        raise ValueError('Nonfinite joint matrix')
    return times, labels, matrices


def compare(src, dst):
    times, labels, before = transforms(src)
    candidate_times, names, after = transforms(dst)
    if not np.array_equal(times, candidate_times) or names != labels:
        raise ValueError('Changed idle timeline or contact joints')
    delta = np.linalg.norm((before - after)[:, :, :3, 3], axis=-1) * 1000
    # Also sample three 10 cm basis vectors at every contact joint to catch
    # a rotated ankle even when its origin is perfectly planted.
    basis = np.linalg.norm((before - after)[:, :, :3, :3], axis=2) * 100
    loop = np.linalg.norm((after[:, 0] - after[:, -1])[:, :3, 3], axis=1) * 1000
    joint, instant = np.unravel_index(np.argmax(delta), delta.shape)
    maximum = max(delta.max(), basis.max(), loop.max())
    return dict(code=src.stem, keys=len(times), contacts=len(labels),
                max_mm=round(float(delta.max()), 8),
                max_key_mm=round(float(delta[:, ::2].max()), 8),
                max_basis_mm=round(float(basis.max()), 8),
                loop_mm=round(float(loop.max()), 8),
                worst_joint=labels[joint], worst_frame=float(instant * .5),
                passed=bool(maximum <= LIMIT_MM))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('final', type=Path)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    originals = {path.name: path for path in args.source.glob('*.glb')}
    finals = {path.name: path for path in args.final.glob('*.glb')}
    if not originals or originals.keys() != finals.keys():
        parser.error('Expected matching nonempty folders. Missing ' +
                     str(sorted(originals.keys() - finals.keys())) + ', extra ' +
                     str(sorted(finals.keys() - originals.keys())))
    rows, errors = [], {}
    for filename in sorted(originals):
        try:
            rows.append(compare(originals[filename], finals[filename]))
        except (ValueError, KeyError, IndexError, AssertionError, OSError) as exc:
            errors[filename] = str(exc) or type(exc).__name__
    report = dict(clip='idle-loop', limit_mm=LIMIT_MM, total=len(originals),
                  passed=sum(r['passed'] for r in rows),
                  keys=sum(r['keys'] for r in rows),
                  midpoints=sum(r['keys'] - 1 for r in rows), errors=errors)
    for k in ('max_mm', 'max_key_mm', 'max_basis_mm', 'loop_mm'):
        report[k] = max((r[k] for r in rows), default=None)
    print(json.dumps(report, sort_keys=True))
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(dict(**report, models=rows), indent=2) + '\n')
    if report['passed'] != report['total']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
