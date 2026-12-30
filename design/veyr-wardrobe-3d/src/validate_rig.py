#!/usr/bin/env python3
"""Check exported wardrobe GLBs for a working rig and moving clips. Standard library only.

    python3 src/validate_rig.py glb/V108.glb
    python3 src/validate_rig.py glb --catalog ../veyr-wardrobe/catalog.json --json report.json

The file stem is the plate ID. Required clips, with an optional -loop or _loop suffix:
idle, walk, run, turn (or turn_left / turn_right), and action_<plate>[_<verb>], such as action_v108_reach.
With --catalog every plate must have a GLB. Exit codes: 0 all pass, 1 a check failed, 2 bad usage.
"""
import argparse, bisect, json, math, re, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

FORMATS = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}
SCALE = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
PATHS = {"translation": 3, "rotation": 4, "scale": 3}
# Smallest change in distance between body points that counts as movement, as a fraction of height.
MOVE = {"idle": .001, "walk": .02, "run": .02, "turn": .01, "action": .01}
STEPS = 24          # poses sampled per clip
IDENTITY = (1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1., 0.)


class Bad(Exception):
    """The file cannot be inspected any further."""


class Glb:
    def __init__(self, path):
        raw = Path(path).read_bytes()
        if len(raw) < 20 or raw[:4] != b"glTF":
            raise Bad("not a GLB file")
        version, length = struct.unpack_from("<II", raw, 4)
        if version != 2 or length != len(raw):
            raise Bad(f"GLB version {version}, header length {length}, file length {len(raw)}")
        chunks, at = {}, 12
        while at + 8 <= length:
            size, kind = struct.unpack_from("<II", raw, at)
            if at + 8 + size > length:
                raise Bad("truncated GLB chunk")
            chunks.setdefault(kind, raw[at + 8:at + 8 + size])
            at += 8 + size
        self.json = json.loads(chunks.get(0x4E4F534A, b"{}"))
        self.bin = chunks.get(0x004E4942, b"")
        self.cache = {}

    def get(self, key):
        return self.json.get(key, [])

    def _read(self, view, offset, count, code, width):
        view = self.get("bufferViews")[view]
        if any("meshopt" in e for e in view.get("extensions", {})) or self.get("buffers")[view["buffer"]].get("uri"):
            raise Bad("compressed or external buffers: validate the uncompressed, self-contained export")
        item = struct.Struct("<%d%s" % (width, FORMATS[code]))
        stride = view.get("byteStride", item.size)
        start = view.get("byteOffset", 0)
        end = offset + (stride * (count - 1) + item.size if count else 0)
        if view["buffer"] or min(start, offset) < 0 or end > view["byteLength"] or start + end > len(self.bin):
            raise Bad("accessor reads outside its buffer")
        if stride == item.size:
            return list(item.iter_unpack(self.bin[start + offset:start + end]))
        return [item.unpack_from(self.bin, start + offset + i * stride) for i in range(count)]

    def accessor(self, index):
        if index not in self.cache:
            a = self.get("accessors")[index]
            code, width, count = a["componentType"], WIDTH[a["type"]], a["count"]
            rows = (self._read(a["bufferView"], a.get("byteOffset", 0), count, code, width)
                    if "bufferView" in a else [(0,) * width] * count)
            if "sparse" in a:
                s = a["sparse"]
                where = self._read(s["indices"]["bufferView"], s["indices"].get("byteOffset", 0), s["count"],
                                   s["indices"]["componentType"], 1)
                what = self._read(s["values"]["bufferView"], s["values"].get("byteOffset", 0), s["count"], code, width)
                for (i,), row in zip(where, what):
                    rows[i] = row
            if a.get("normalized"):
                rows = [tuple(max(x / SCALE[code], -1.) for x in r) for r in rows]
            if code == 5126 and not all(math.isfinite(x) for r in rows for x in r):
                raise Bad(f"accessor {index} contains NaN or infinity")
            self.cache[index] = rows
        return self.cache[index]


def mul(a, b):
    """Product of two affine matrices stored as three rows of four."""
    out = []
    for r in (0, 4, 8):
        x, y, z, w = a[r:r + 4]
        out += [x * b[0] + y * b[4] + z * b[8], x * b[1] + y * b[5] + z * b[9],
                x * b[2] + y * b[6] + z * b[10], x * b[3] + y * b[7] + z * b[11] + w]
    return out


def put(m, p):
    x, y, z = p
    return (m[0] * x + m[1] * y + m[2] * z + m[3], m[4] * x + m[5] * y + m[6] * z + m[7],
            m[8] * x + m[9] * y + m[10] * z + m[11])


def rows_of(m):
    return tuple(m[c * 4 + r] for r in range(3) for c in range(4))


def trs(t, q, s):
    n = math.hypot(*q) or 1.
    x, y, z, w = (v / n for v in q)
    return ((1 - 2 * (y * y + z * z)) * s[0], 2 * (x * y - z * w) * s[1], 2 * (x * z + y * w) * s[2], t[0],
            2 * (x * y + z * w) * s[0], (1 - 2 * (x * x + z * z)) * s[1], 2 * (y * z - x * w) * s[2], t[1],
            2 * (x * z - y * w) * s[0], 2 * (y * z + x * w) * s[1], (1 - 2 * (x * x + y * y)) * s[2], t[2])


def value(track, t):
    """Evaluate one animation channel at time t."""
    path, mode, times, out = track
    cubic = mode == "CUBICSPLINE"
    key = lambda i, part=1: out[i * 3 + part] if cubic else out[i]
    i = bisect.bisect_right(times, t) - 1
    if i < 0 or i >= len(times) - 1:
        return key(0 if i < 0 else -1 % len(times))
    a, b, dt = key(i), key(i + 1), times[i + 1] - times[i]
    f = (t - times[i]) / dt
    if mode == "STEP":
        return a
    if cubic:
        m, n = key(i, 2), key(i + 1, 0)
        return tuple((2*f**3 - 3*f*f + 1) * p + dt * (f**3 - 2*f*f + f) * u + (3*f*f - 2*f**3) * q + dt * (f**3 - f*f) * v
                     for p, u, q, v in zip(a, m, b, n))
    if path == "rotation":
        dot = sum(x * y for x, y in zip(a, b))
        if dot < 0:
            a, dot = tuple(-x for x in a), -dot
        if dot < .9995:
            angle = math.acos(dot)
            u, v = math.sin((1 - f) * angle) / math.sin(angle), math.sin(f * angle) / math.sin(angle)
            return tuple(u * x + v * y for x, y in zip(a, b))
    return tuple(x + (y - x) * f for x, y in zip(a, b))


class Rig:
    """Scene graph, skins and a small set of body points that every weighted joint contributes to."""

    def __init__(self, glb, errors, warnings):
        self.glb, self.errors, self.warnings = glb, errors, warnings
        self.nodes, self.parent, self.order = glb.get("nodes"), {}, []
        for i, node in enumerate(self.nodes):
            for child in node.get("children", []):
                if child in self.parent or not 0 <= child < len(self.nodes):
                    raise Bad(f"node {child} is missing or has two parents")
                self.parent[child] = i
        scenes = glb.get("scenes")
        queue = list(scenes[glb.json.get("scene", 0)].get("nodes", [])) if scenes else []
        while queue:                                    # parents always precede children
            self.order.append(queue.pop())
            queue += self.nodes[self.order[-1]].get("children", [])
            if len(self.order) > len(self.nodes):
                raise Bad("the node hierarchy contains a loop")
        self.skins = [self._skin(i, s) for i, s in enumerate(glb.get("skins"))]
        self.joints = {j for joints, _ in self.skins for j in joints}
        if not self.joints:
            errors.append("no armature: the file has no skin with joints")
        self.points = self._points()

    def name(self, i):
        return self.nodes[i].get("name", f"node {i}")

    def _skin(self, index, skin):
        joints = skin.get("joints", [])
        if not joints or len(set(joints)) != len(joints) or not set(joints) <= set(self.order):
            self.errors.append(f"skin {index}: joints are empty, repeated or outside the scene")
            return [], []
        inverse = [IDENTITY] * len(joints)
        if "inverseBindMatrices" in skin:
            raw = self.glb.accessor(skin["inverseBindMatrices"])
            if len(raw) < len(joints) or len(raw[0]) != 16:
                self.errors.append(f"skin {index}: {len(raw)} inverse bind matrices for {len(joints)} joints")
                return [], []
            inverse = [rows_of(m) for m in raw]
            for joint, m, r in zip(joints, raw, inverse):
                det = (r[0] * (r[5] * r[10] - r[6] * r[9]) - r[1] * (r[4] * r[10] - r[6] * r[8])
                       + r[2] * (r[4] * r[9] - r[5] * r[8]))
                if abs(det) < 1e-12 or any(abs(a - b) > 1e-4 for a, b in zip(m[3::4], (0, 0, 0, 1))):
                    self.errors.append(f"skin {index}: invalid inverse bind matrix for {self.name(joint)}")
        else:
            self.warnings.append(f"skin {index}: no inverse bind matrices, identity assumed")
        return joints, inverse

    def _weights(self, label, primitive, count, joints):
        """Return per-vertex [(joint slot, weight)], or None after reporting why it is unusable."""
        attributes, lanes = primitive["attributes"], []
        for k in range(8):
            pair = [attributes.get(f"{a}_{k}") for a in ("JOINTS", "WEIGHTS")]
            if pair == [None, None]:
                break
            if None in pair:
                self.errors.append(f"{label}: JOINTS_{k} and WEIGHTS_{k} must come together")
                return None
            for index, codes in zip(pair, ((5121, 5123), (5121, 5123, 5126))):
                a = self.glb.get("accessors")[index]
                quantised = codes[-1] == 5126 and a["componentType"] != 5126
                if a["type"] != "VEC4" or a["componentType"] not in codes or a["count"] != count or (
                        quantised and not a.get("normalized")):
                    self.errors.append(f"{label}: set {k} has the wrong type or vertex count")
                    return None
            lanes.append([self.glb.accessor(i) for i in pair])
        if not lanes:
            self.errors.append(f"{label}: skinned mesh has no vertex weights")
            return None
        neutral = {s for s, j in enumerate(joints) if self.name(j).startswith("neutral_bone")}
        bad = dict.fromkeys(("joint index out of range", "negative weight", "weights do not sum to 1",
                             "same joint weighted twice", "unweighted in Blender (neutral_bone)"), 0)
        result = []
        for i in range(count):
            if len(lanes) == 1:
                slots, weights = lanes[0][0][i], lanes[0][1][i]
            else:
                slots, weights = (sum((lane[k][i] for lane in lanes), ()) for k in (0, 1))
            used = [(s, w) for s, w in zip(slots, weights) if w > 0]
            bad["joint index out of range"] += max(slots) >= len(joints)
            bad["negative weight"] += min(weights) < 0
            bad["weights do not sum to 1"] += abs(sum(weights) - 1) > 1e-3
            bad["same joint weighted twice"] += len({s for s, _ in used}) < len(used)
            bad["unweighted in Blender (neutral_bone)"] += any(s in neutral for s, _ in used)
            result.append(used)
        for fault, n in bad.items():
            if n:
                self.errors.append(f"{label}: {n} of {count} vertices, {fault}")
        if len(lanes) > 1:
            self.warnings.append(f"{label}: more than four influences per vertex")
        return None if bad["joint index out of range"] else result

    def _points(self):
        """Keep the vertices furthest along each axis for every joint, as [(weight, node, local point)]."""
        extremes, self.meshes, self.vertices = {}, 0, 0
        for n in self.order:
            node = self.nodes[n]
            if "mesh" not in node:
                continue
            self.meshes += 1
            label, skin, carrier = self.name(n), node.get("skin"), n
            while skin is None and carrier is not None and carrier not in self.joints:
                carrier = self.parent.get(carrier)
            if skin is None and carrier is None and self.joints:
                self.errors.append(f"{label}: neither skinned nor attached to a joint")
            for k, primitive in enumerate(self.glb.get("meshes")[node["mesh"]]["primitives"]):
                if "KHR_draco_mesh_compression" in primitive.get("extensions", {}):
                    raise Bad("Draco compression: validate the uncompressed export")
                places = self.glb.accessor(primitive["attributes"]["POSITION"])
                self.vertices += len(places)
                joints, inverse = self.skins[skin] if skin is not None else ([n], [IDENTITY])
                if not joints:
                    continue
                weights = (self._weights(f"{label}[{k}]", primitive, len(places), joints)
                           if skin is not None else [[(0, 1.)]] * len(places))
                for p, used in zip(places, weights or []):
                    for slot, w in used:
                        if w < .2:
                            continue
                        best = extremes.setdefault(joints[slot], [None] * 6)
                        for axis in range(6):
                            reach = p[axis // 2] * (-1 if axis % 2 else 1)
                            if best[axis] is None or reach > best[axis][0]:
                                best[axis] = (reach, p, used, joints, inverse)
        self.weighted = len(set(extremes) & self.joints)
        unique = {(e[1], tuple(e[2])): e for best in extremes.values() for e in best}
        return [[(w, joints[s], put(inverse[s], p)) for s, w in used]
                for _, p, used, joints, inverse in unique.values()]

    def pose(self, tracks, t):
        world = {}
        for i in self.order:
            node, moving = self.nodes[i], tracks.get(i, {})
            if "matrix" in node:
                local = rows_of(node["matrix"])
            else:
                local = trs(*(value(moving[p], t) if p in moving else node.get(p, rest) for p, rest in
                              (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1)), ("scale", (1, 1, 1)))))
            up = self.parent.get(i)
            world[i] = mul(world[up], local) if up in world else local
        found = []
        for influences in self.points:
            total, sums = sum(w for w, _, _ in influences), [0., 0., 0.]
            for w, joint, p in influences:
                for axis, x in enumerate(put(world[joint], p)):
                    sums[axis] += w / total * x
            found.append(tuple(sums))
        return found

    def tracks(self, animation):
        """Read and check the channels of one clip. Returns {node: {path: track}} and its time range."""
        found, start, end = {}, math.inf, -math.inf
        for channel in animation.get("channels", []):
            node, path = channel["target"].get("node"), channel["target"]["path"]
            if node is None or path not in PATHS:
                continue                                # morph and pointer channels do not move the rig
            sampler = animation["samplers"][channel["sampler"]]
            times = [r[0] for r in self.glb.accessor(sampler["input"])]
            out, mode = self.glb.accessor(sampler["output"]), sampler.get("interpolation", "LINEAR")
            fault = ("target node outside the scene" if node not in self.order else
                     "animated node uses a matrix" if "matrix" in self.nodes[node] else
                     "duplicate channel" if path in found.get(node, {}) else
                     "key times must increase from zero or later" if not times or times[0] < 0 or any(
                         b <= a for a, b in zip(times, times[1:])) else
                     "wrong number of key values" if len(out) != len(times) * (3 if mode == "CUBICSPLINE" else 1)
                     or len(out[0]) != PATHS[path] else
                     "rotation keys are not unit quaternions" if path == "rotation" and any(
                         abs(math.hypot(*q) - 1) > .01 for q in (out[1::3] if mode == "CUBICSPLINE" else out)) else "")
            if fault:
                raise Bad(f"{self.name(node) if node in self.order else node}.{path}: {fault}")
            found.setdefault(node, {})[path] = path, mode, times, out
            start, end = min(start, times[0]), max(end, times[-1])
        return found, start, end


def spread(points, n=8):
    """Indices of n points that lie far apart, used as anchors for measuring deformation."""
    chosen = [0]
    while len(chosen) < min(n, len(points)):
        chosen.append(max(range(len(points)), key=lambda i: min(math.dist(points[i], points[c]) for c in chosen)))
    return chosen


def clip_kind(name, plate):
    name = re.sub(r"[-_]loop$", "", name.lower())
    if re.fullmatch(rf"action_{re.escape(plate.lower())}(_\w+)?", name):
        return "action"
    return "turn" if name in ("turn_left", "turn_right") else name if name in MOVE and name != "action" else None


def check_clips(rig, plate, errors, warnings):
    clips, seen, shapes = {}, {}, {}
    ready = len(rig.points) >= 4 and rig.joints
    if ready:
        rest = rig.pose({}, 0)
        low, high = min(p[1] for p in rest), max(p[1] for p in rest)
        height, anchors = high - low, spread(rest)
        if not .3 < height < 5:
            errors.append(f"rest pose is {height:.3f} m tall, check armature scale and bind pose")
            ready = False
        middle = sum(p[0] for p in rest) / len(rest)
        feet = [i for i, p in enumerate(rest) if p[1] < low + .1 * height] if ready else []
        sides = [[i for i in feet if (rest[i][0] > middle) == side] for side in (False, True)]
    for index, animation in enumerate(rig.glb.get("animations")):
        name = animation.get("name", f"animation {index}")
        kind = clip_kind(name, plate)
        if kind:
            seen.setdefault(kind, name)
        else:
            warnings.append(f"clip {name}: not one of the required names")
        try:
            tracks, start, end = rig.tracks(animation)
        except Bad as fault:
            errors.append(f"clip {name}: {fault}")
            continue
        if not tracks or end <= start:
            errors.append(f"clip {name}: does not move, it has no joint channels or a single key time")
            continue
        if not ready:
            continue
        poses = [rig.pose(tracks, start + (end - start) * i / STEPS) for i in range(STEPS + 1)]
        shape = [[math.dist(p, pose[a]) for p in pose for a in anchors] for pose in poses]
        gap = lambda a, b: max(abs(x - y) for x, y in zip(a, b))
        deform = max(gap(shape[0], s) for s in shape)
        shift = max(math.dist(a, b) for pose in poses for a, b in zip(poses[0], pose))
        clips[name] = dict(seconds=round(end - start, 3), deform_m=round(deform, 4), shift_m=round(shift, 4))
        need = MOVE.get(kind, MOVE["idle"]) * height
        if shift < 1e-4 * height:
            errors.append(f"clip {name}: does not move any weighted vertex")
        elif deform < need:
            errors.append(f"clip {name}: figure deforms {deform:.4f} m, needs {need:.4f} m "
                          f"(whole-body travel {shift:.4f} m does not count)")
        elif kind in ("walk", "run") and all(sides):
            stride = max(abs(math.dist(q[a], q[b]) - math.dist(poses[0][a], poses[0][b]))
                         for q in poses for a in sides[0] for b in sides[1])
            if stride < need:
                errors.append(f"clip {name}: feet never move apart ({stride:.4f} m, needs {need:.4f} m)")
        for other, theirs in shapes.items():
            if shift >= 1e-4 * height and max(map(gap, shape, theirs)) < 1e-4 * height:
                errors.append(f"clip {name}: same poses as {other}")
        shapes[name] = shape
        if kind in ("idle", "walk", "run") and gap(shape[0], shape[-1]) > .01 * height:
            warnings.append(f"clip {name}: last pose differs from the first, the loop will pop")
        if kind == "turn":
            yaw = 0.
            for pose in poses:
                centre = [[sum(p[k] for p in q) / len(q) for k in (0, 2)] for q in (poses[0], pose)]
                cross = dot = 0.
                for a, b in zip(poses[0], pose):
                    ax, az, bx, bz = (a[0] - centre[0][0], a[2] - centre[0][1], b[0] - centre[1][0], b[2] - centre[1][1])
                    cross, dot = cross + az * bx - ax * bz, dot + ax * bx + az * bz
                yaw = max(yaw, abs(math.degrees(math.atan2(cross, dot))))
            clips[name]["yaw_deg"] = round(yaw, 1)
            if yaw < 15:
                warnings.append(f"clip {name}: body yaws only {yaw:.1f} degrees")
    for kind in MOVE:
        if kind not in seen:
            errors.append(f"missing clip: {'action_' + plate.lower() if kind == 'action' else kind}")
    return clips


def check(path):
    path, errors, warnings = Path(path), [], []
    report = dict(plate=path.stem, file=str(path), errors=errors, warnings=warnings)
    try:
        glb = Glb(path)
        labels = {str(n["extras"]["plate"]) for n in glb.get("nodes")
                  if isinstance(n.get("extras"), dict) and "plate" in n["extras"]}
        if labels - {path.stem}:
            errors.append(f"root is labelled {sorted(labels)}, file is {path.stem}")
        rig = Rig(glb, errors, warnings)
        report.update(joints=len(rig.joints), weighted_joints=rig.weighted, meshes=rig.meshes, vertices=rig.vertices)
        if not rig.meshes:
            errors.append("no mesh in the active scene")
        report["clips"] = check_clips(rig, path.stem, errors, warnings)
    except Bad as fault:
        errors.append(str(fault))
    except (KeyError, IndexError, TypeError, ValueError, AttributeError, OverflowError, struct.error, OSError) as fault:
        errors.append(f"malformed or unreadable GLB: {type(fault).__name__} {fault}")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+", type=Path, help="GLB files or folders of GLB files")
    parser.add_argument("--catalog", type=Path, help="wardrobe catalogue: every plate must have a GLB")
    parser.add_argument("--json", type=Path, dest="report", help="write the full report here")
    args = parser.parse_args(argv)
    files = [f for p in args.paths for f in (sorted(p.glob("*.glb")) if p.is_dir() else [p])]
    expected = set()
    if args.catalog:
        try:
            data = json.loads(args.catalog.read_text(encoding="utf-8"))
            expected = {str(p.get("id") or p["code"]) for p in (data["plates"] if isinstance(data, dict) else data)}
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as fault:
            parser.error(f"cannot read catalogue: {fault}")
    if not files and not expected:
        parser.error("no GLB files found")
    with ProcessPoolExecutor() as pool:
        reports = list(pool.map(check, files))
    if args.catalog:
        for r in reports:
            if r["plate"] not in expected:
                r["errors"].append("plate is not in the catalogue")
        reports += [dict(plate=p, file=None, errors=["no GLB for this plate"], warnings=[])
                    for p in sorted(expected - {f.stem for f in files})]
    for r in reports:
        print("FAIL" if r["errors"] else "PASS", r["plate"], "|", r.get("joints", 0), "joints |",
              r.get("vertices", 0), "vertices |", len(r.get("clips", {})), "clips measured")
        for level in ("errors", "warnings"):
            for text in r[level][:12]:
                print(f"  {level[:-1]}: {text}")
            if len(r[level]) > 12:
                print(f"  ... {len(r[level]) - 12} more {level}, see --json")
    failed = sum(bool(r["errors"]) for r in reports)
    print(f"{len(reports) - failed} passed, {failed} failed")
    if args.report:
        args.report.write_text(json.dumps(reports, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
