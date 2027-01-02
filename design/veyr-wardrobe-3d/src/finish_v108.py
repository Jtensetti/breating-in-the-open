"""V108 · The Cold Store by the Harbour: rebuilt, skinned and animated bear in one run.

    blender -b --factory-startup --python-exit-code 1 -P src/finish_v108.py

Run from design/veyr-wardrobe-3d. Targets Blender 5.3. Reads no study files and writes only:
    rigged/V108.glb            the figure with five clips
    rigged/V108.blend          the editable rig
    rigged/V108.rig.json       attachments, contact pairs, wind and fur controls, ground speeds
    rigged/evidence/V108/      pose sheet rendered from the re-imported GLB, contact and validator reports

Shapes use plate units (the painted figure is 906 units tall), Z up, face towards -Y, left side at +X.

View conflicts, settled once:
  * Five belt cases: one in front, two at the front corners, two flanking the rear buckle.
  * The round dial sits on the RIGHT rear case (right profile). The static study has it on the left.
  * The button line runs from the wearer's left collar to the centre of the belt (front view).
  * The storm flap exists only on the back. The front view's shoulder flaps become moss sleeve panels.
  * The strap patch is on the right sleeve, the plain patch on the left, the shin patch on the left leg.
"""
import json
import sys
from math import atan2, cos, degrees, pi, radians, sin, sqrt, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
DIR = HERE.parent if HERE.name == "src" else HERE
OUT = DIR / "rigged"
EVIDENCE = OUT / "evidence" / "V108"
U = 2.12 / 906
FPS = 30
BUDGET = 18000
ELBOW_LIMIT = 100.0             # degrees of flexion from the hanging arm
WIND = 2.5                      # m/s2 of gust baked into the free ends, 0 turns it off
WIND_DIR = Vector((.25, 1., 0.)).normalized()
FUR_SWAY = 1.0                  # multiplies the baked tail and ear motion
SFX = {1: ".L", -1: ".R"}


# ---------------------------------------------------------------- small helpers

def ss(a, b, x):
    t = min(1., max(0., (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def spow(x, e):
    return abs(x) ** e * (1 if x >= 0 else -1)


def V3(*p):
    return Vector(p)


def rx(a): return Quaternion((1, 0, 0), radians(a))
def ry(a): return Quaternion((0, 1, 0), radians(a))
def rz(a): return Quaternion((0, 0, 1), radians(a))


def table(rows, z):
    """Interpolate rows sorted by falling z. Returns the remaining columns."""
    if z >= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if z >= b[0]:
            t = (a[0] - z) / (a[0] - b[0])
            return tuple(lerp(p, q, t) for p, q in zip(a[1:], b[1:]))
    return rows[-1][1:]


# ---------------------------------------------------------------- texture atlas, 4 x 4 cells

CELLS = ["sage", "sagep", "mossp", "deepp", "knit", "fur", "wheat", "rubber",
         "steel", "plate", "orange", "web", "tan", "sole", "bits", "tin"]
RECT = {}
for _i, _name in enumerate(CELLS):
    _x, _y = (_i % 4) / 4, (_i // 4) / 4
    RECT[_name] = (_x + .004, _y + .004, _x + .246, _y + .246)
_x, _y = RECT["bits"][0] - .004, RECT["bits"][1] - .004
for _name, _a, _b in (("eye", 0, 0), ("nose", 1, 0), ("claw", 0, 1), ("dark", 1, 1)):
    RECT[_name] = (_x + _a / 8 + .004, _y + _b / 8 + .004, _x + _a / 8 + .121, _y + _b / 8 + .121)


def hexc(s):
    return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def atlas():
    c = 512
    yy, xx = np.mgrid[0:c, 0:c] / c

    def noise(fx, fy, seed):
        r = np.random.default_rng(seed).random((fy, fx))
        x, y = xx * fx, yy * fy
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        i1, j1 = (i + 1) % fx, (j + 1) % fy
        return ((r[j, i] * (1 - u) + r[j, i1] * u) * (1 - v) + (r[j1, i] * (1 - u) + r[j1, i1] * u) * v)

    def fbm(fx, fy, seed):
        return sum(noise(fx << k, fy << k, seed + k) * .5 ** k for k in range(4)) / 1.875

    def mix(a, b, m):
        return a + (b - a) * np.clip(np.asarray(m, float), 0, 1)[..., None]

    def flat(color):
        return np.ones((c, c, 3)) * hexc(color)

    edge = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy))
    dash = np.where(np.minimum(xx, 1 - xx) < np.minimum(yy, 1 - yy), yy, xx)

    def cloth(color, seed, seams=(), border=False):
        fold, stroke, fine = fbm(3, 4, seed), noise(26, 9, seed + 9), noise(90, 90, seed + 5)
        crease = 1 - np.abs(2 * fbm(3, 5, seed + 20) - 1)
        shade = 1 + .34 * (fold - .5) + .13 * (stroke - .5) - .28 * np.clip(crease - .82, 0, 1) * 4
        rgb = flat(color) * shade[..., None]
        rgb = mix(rgb, hexc("c6b388"), (fine > .83) * .22)
        h = .9 * fold - .5 * np.clip(crease - .8, 0, 1) + .03 * fine
        for u in seams:
            d = np.abs(xx - u)
            rgb = mix(rgb, hexc("4f5b48"), (d < .005) * .85)
            rgb = mix(rgb, hexc("c9a878"), ((d > .012) & (d < .018) & ((yy * 60) % 1 < .62)) * .9)
            h = h - .12 * np.exp(-(d / .008) ** 2)
        if border:
            rgb = mix(rgb, hexc("b59b6c"), edge < .028)
            rgb = mix(rgb, hexc("4f5140"), (edge > .028) & (edge < .04))
            rgb = mix(rgb, hexc("d0b27e"), (edge > .06) & (edge < .075) & ((dash * 26) % 1 < .62))
            h = h + .16 * np.exp(-(edge / .03) ** 2)
        return rgb, np.full((c, c), .82), np.zeros((c, c)), h

    def worn(color, chip, seed, rough, metal, border=None):
        n, s = fbm(4, 4, seed), noise(70, 6, seed + 3)
        rgb = flat(color) * (1 + .3 * (n - .5) + .1 * (s - .5))[..., None]
        scratch = np.clip(noise(6, 80, seed + 7) * noise(40, 40, seed + 8) - .52, 0, 1) * 5
        scratch = scratch + np.clip(.05 - edge, 0, 1) * 14 * (noise(24, 24, seed + 4) > .42)
        rgb = mix(rgb, hexc(chip), np.clip(scratch, 0, 1) * .8)
        if border:
            rgb = mix(rgb, hexc(border), edge < .035)
        return (rgb, np.clip(rough + .22 * (n - .5), .05, 1), np.full((c, c), metal),
                .12 * n - .1 * np.clip(scratch, 0, 1))

    def hair(color, dark, light, seed, fx=64):
        s = .6 * noise(fx, 6, seed) + .4 * noise(fx // 2, 3, seed + 1)
        rgb = mix(mix(flat(color), hexc(dark), (.5 - s) * 2.6), hexc(light), (s - .56) * 2.4)
        return rgb, np.full((c, c), .9), np.zeros((c, c)), .5 * s

    def knit():
        rib = np.abs(np.sin(pi * 26 * xx))
        purl = np.abs(np.sin(pi * 34 * yy + 2.2 * np.abs(((xx * 26) % 1) - .5)))
        rgb = mix(flat("191d33"), hexc("3d4870"), rib * (.55 + .45 * purl))
        return rgb, np.full((c, c), .93), np.zeros((c, c)), .5 * rib + .1 * purl

    def rubber():
        n = fbm(5, 5, 71)
        return flat("393233") * (1 + .4 * (n - .5))[..., None], .55 + .2 * n, np.zeros((c, c)), .1 * n

    def web():
        w = .5 + .5 * np.sin(tau * 40 * xx) * np.sin(tau * 40 * yy)
        rgb = mix(flat("3b322e"), hexc("6a5644"), w * .6)
        rgb = mix(rgb, hexc("8d7450"), ((yy > .1) & (yy < .13)) | ((yy > .87) & (yy < .9)))
        return rgb, np.full((c, c), .8), np.zeros((c, c)), .15 * w

    def sole():
        lug, n = ((xx * 20) % 1 < .66).astype(float), fbm(5, 5, 88)
        rgb = flat("352e2b") * (.62 + .5 * lug + .3 * (n - .5))[..., None]
        return rgb, np.full((c, c), .88), np.zeros((c, c)), .5 * lug

    def bits():
        rgb, rough = flat("120d0d"), np.full((c, c), .5)
        x, y = (xx * 2) % 1, (yy * 2) % 1
        d = np.hypot(x - .5, y - .5)
        eye = (xx < .5) & (yy < .5)
        rgb = mix(rgb, hexc("5e3018"), eye & (d < .36))
        rgb = mix(rgb, hexc("9a5a2a"), eye & (d < .30) & (d > .19) & (y < .5))
        rgb = mix(rgb, hexc("0c0808"), eye & (d < .19))
        rgb = mix(rgb, hexc("fff3dc"), eye & (np.hypot(x - .4, y - .64) < .055))
        rough[eye] = .12
        nose = (xx >= .5) & (yy < .5)
        rgb = mix(rgb, hexc("2c2324"), nose)
        rough[nose] = .3
        rgb = mix(rgb, hexc("30221f"), (xx < .5) & (yy >= .5))
        rgb = mix(rgb, hexc("221c1c"), (xx >= .5) & (yy >= .5))
        return rgb, rough, np.zeros((c, c)), np.zeros((c, c))

    paint = [cloth("9bb093", 11, seams=(.25, .375, .75, .875)), cloth("a6b99b", 23, border=True),
             cloth("656546", 31, border=True), cloth("5f7763", 43), knit(),
             hair("6b3b24", "3d2016", "9a5f38", 51), hair("d3a873", "a97a4c", "ecd0a0", 57, 90), rubber(),
             worn("b9b3a8", "6b5a48", 61, .36, .85), worn("453d3c", "8a6547", 63, .5, .25, "7a5a40"),
             worn("d0641f", "6d3a22", 65, .52, .05), web(), worn("a78a68", "6f553c", 67, .72, 0.),
             sole(), bits(), worn("77706a", "4a3a30", 69, .45, .7)]
    size = 4 * c
    base, orm, nor = (np.ones((size, size, 4), np.float32) for _ in range(3))
    for k, (rgb, rough, metal, h) in enumerate(paint):
        at = np.s_[(k // 4) * c:(k // 4 + 1) * c, (k % 4) * c:(k % 4 + 1) * c]
        base[at][..., :3] = np.clip(rgb, 0, 1)
        orm[at][..., 1], orm[at][..., 2] = rough, metal
        gy, gx = np.gradient(h * 9)
        n = np.dstack([-gx, -gy, np.ones((c, c))])
        nor[at][..., :3] = n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

    def image(name, data, color):
        img = bpy.data.images.new(name, data.shape[1], data.shape[0], alpha=False)
        img.colorspace_settings.name = "sRGB" if color else "Non-Color"
        img.pixels.foreach_set(np.ascontiguousarray(data, np.float32).ravel())
        img.update()
        img.pack()
        return img

    return (image("V108_base", base, True), image("V108_orm", orm[::2, ::2], False),
            image("V108_normal", nor[::2, ::2], False))


def material():
    base, orm, nor = atlas()
    m = bpy.data.materials.new("V108 cold store")
    m.use_nodes = True
    m.use_backface_culling = False          # the storm flap is a single layer
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(img):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = img
        return node.outputs["Color"]

    nt.links.new(tex(base), bsdf.inputs["Base Color"])
    split = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(orm), split.inputs[0])
    nt.links.new(split.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(split.outputs["Blue"], bsdf.inputs["Metallic"])
    bump = nt.nodes.new("ShaderNodeNormalMap")
    bump.inputs["Strength"].default_value = .8
    nt.links.new(tex(nor), bump.inputs["Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


# ---------------------------------------------------------------- mesh accumulator

VERTS, WEIGHTS, MASK = [], [], []           # plate units, {bone: weight}, (wind, fur)
FACES, FACE_UV, SMOOTH, PART = [], [], [], []


def clean(w):
    top = sorted(((v, k) for k, v in w.items() if v > .015), reverse=True)[:4]
    total = sum(v for v, _ in top)
    return {k: v / total for v, k in top}


def add(part, co, faces, uvs, cell, wt, smooth=True, out=None, wind=0., fur=0.):
    """Append one consistently wound surface and turn it outwards. part, cell: name or one per face."""
    co = [Vector(p) for p in co]
    mid = sum(co, Vector()) / len(co)
    score = 0.
    for f in faces:
        for a, b in zip(f[1:], f[2:]):
            p, q, r = co[f[0]], co[a], co[b]
            score += (out.dot((q - p).cross(r - p)) if out is not None
                      else (p - mid).dot((q - mid).cross(r - mid)))
    base = len(VERTS)
    for i, p in enumerate(co):
        VERTS.append(p)
        WEIGHTS.append(clean({wt: 1.} if isinstance(wt, str) else wt[i] if isinstance(wt, list) else wt(p)))
        MASK.append((wind[i] if isinstance(wind, list) else wind, fur))
    for k, (f, uv) in enumerate(zip(faces, uvs)):
        u0, v0, u1, v1 = RECT[cell if isinstance(cell, str) else cell[k]]
        # Raised rims and hidden closing strips use the inner half of the 0.004
        # cell margin. Clamping these coordinates folds the border to a line.
        uv = [(lerp(u0, u1, u), lerp(v0, v1, v)) for u, v in uv]
        if any(not (u0 - .002 <= u <= u1 + .002 and v0 - .002 <= v <= v1 + .002) for u, v in uv):
            raise ValueError(f"Outside the inset of the atlas cell at face {len(FACES)}")
        f = [base + i for i in f]
        if score < 0:
            f.reverse()
            uv.reverse()
        FACES.append(f)
        FACE_UV.append(uv)
        SMOOTH.append(smooth)
        PART.append(part if isinstance(part, str) else part[k])
    return base


def cap_uv(points):
    lo = [min(p[k] for p in points) for k in range(3)]
    size = [max(p[k] for p in points) - lo[k] for k in range(3)]
    thin = size.index(min(size))
    # A shallow case lid at the side of the belt is wider than it is high in
    # both horizontal axes. Keep the existing projection unless it is edge-on.
    n = sum(((a - points[0]).cross(b - points[0]) for a, b in zip(points[1:], points[2:])), Vector())
    if abs(n[thin]) < 1e-4 * n.length:
        thin = max(range(3), key=lambda k: abs(n[k]))
    a, b = [k for k in range(3) if k != thin]
    return [((p[a] - lo[a]) / (size[a] or 1), (p[b] - lo[b]) / (size[b] or 1)) for p in points]


def loft(part, rings, cell, wt, caps=(True, True), smooth=True, closed=False, wind=0., fur=0.):
    """Quads between rings. cell and part may be functions of (ring, column)."""
    n, m = len(rings[0]), len(rings)
    pick = lambda what, j, i: what(j, i) if callable(what) else what
    faces, uvs, cells, parts = [], [], [], []
    for j in range(m if closed else m - 1):
        a, b = j * n, ((j + 1) % m) * n
        v0, v1 = 1 - j / max(1, m - 1), 1 - (j + 1) / max(1, m - 1)
        if closed and j == m - 1:
            v1 = -1 / 128  # Return to the first ring in the collar or strap lining.
        for i in range(n):
            h = (i + 1) % n
            faces.append((a + i, a + h, b + h, b + i))
            uvs.append([(i / n, v0), ((i + 1) / n, v0), ((i + 1) / n, v1), (i / n, v1)])
            cells.append(pick(cell, j, i))
            parts.append(pick(part, j, i))
    for end, on in enumerate(caps):
        if on and not closed:
            ids = list(range((m - 1) * n, m * n)) if end else list(reversed(range(n)))
            faces.append(ids)
            uvs.append(cap_uv([rings[i // n][i % n] for i in ids]))
            cells.append(pick(cell, m - 2 if end else 0, 0))
            parts.append(pick(part, m - 2 if end else 0, 0))
    return add(parts, [p for r in rings for p in r], faces, uvs, cells, wt, smooth, None, wind, fur)


def ring(c, a, b, n, ax=Vector((1, 0, 0)), ay=Vector((0, 1, 0)), e=1., wr=0., ph=0.):
    """Ellipse from the front (-ay), through +ax, to the back. wr adds shallow folds."""
    out = []
    for i in range(n):
        t = tau * i / n
        k = 1 + wr * (sin(2 * t + ph) + .6 * sin(3 * t - 1.7 * ph))
        out.append(Vector(c) + ax * (a * k * spow(sin(t), e)) - ay * (b * k * spow(cos(t), e)))
    return out


def ball(part, p, r, cell, wt, n=10, m=6, q=None, planar=False, **kw):
    q = q or Quaternion()
    rings = []
    for j in range(m):
        t = lerp(.22, pi - .22, j / (m - 1))
        rings.append([Vector(p) + q @ Vector((r[0] * sin(t) * sin(tau * i / n), -r[1] * sin(t) * cos(tau * i / n),
                                              r[2] * cos(t))) for i in range(n)])
    start = len(FACES)
    loft(part, rings, cell, wt, **kw)
    if planar:                                              # front projection, used for the eyes
        u0, v0, u1, v1 = RECT[cell]
        def eye_uv(v):
            # Leave the iris at its original texels. A shallow perspective on
            # the caps and rear separates points sharing the same front view.
            x, y, z = ((v[k] - p[k]) / r[k] for k in range(3))
            scale = .48 / (1 + .04 * y) if y > 0 or abs(z) > .95 else .48
            return lerp(u0, u1, .5 + scale * x), lerp(v0, v1, .5 + scale * z)

        for k in range(start, len(FACES)):
            FACE_UV[k] = [eye_uv(VERTS[i]) for i in FACES[k]]


def slab(part, p, q, w, d, h, cell, wt, bevel=2., corner=0.):
    """Hard block whose decorated face points along local -Y."""
    def outline(k):
        a, b, c = w / 2 - k, h / 2 - k, corner
        if c <= 0:
            return [(-a, -b), (a, -b), (a, b), (-a, b)]
        return [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c),
                (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
    rings = [[Vector(p) + q @ Vector((x, y, z)) for x, z in outline(k)]
             for y, k in ((d / 2, 0), (-d / 2 + bevel, 0), (-d / 2, bevel))]
    loft(part, rings, cell, wt, smooth=False)


def stud(part, p, q, r, depth, cell, wt, n=8):
    rings = [[Vector(p) + q @ Vector((k * r * sin(tau * i / n), y, k * r * cos(tau * i / n))) for i in range(n)]
             for y, k in ((0, 1), (-depth * .6, 1), (-depth, .55))]
    loft(part, rings, cell, wt, caps=(False, True), smooth=False)


def rod(part, pts, radii, n, cell, wt, **kw):
    pts, rings = [Vector(p) for p in pts], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ax = d.cross(Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((0, 0, 1))).normalized()
        rings.append(ring(p, radii[i], radii[i], n, ax, ax.cross(d)))
    loft(part, rings, cell, wt, **kw)


def tuft(part, p, d, w, length, wt, cell="fur", wind=.6):
    p, d = Vector(p), Vector(d).normalized()
    a = d.cross(Vector((p.x, p.y, 0.01))).normalized()
    b = d.cross(a)
    co = [p + a * w, p - a * w, p + b * w * .7, p + d * length]
    add(part, co, [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [[(.2, 1), (.4, 1), (.3, 0)]] * 3, cell, wt,
        wind=[0., 0., 0., wind], fur=1.)


def panel(part, f, nu, nv, cell, wt, off=4., back=-3., smooth=True, wind=None):
    """Raised cloth or shell on a surface f(u, v, offset), with its rim turned back into that surface."""
    grid = [(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    lift = off if callable(off) else lambda u, v: off
    co = [f(u, v, lift(u, v)) for u, v in grid]
    uv = list(grid)
    at = lambda i, j: j * (nu + 1) + i
    faces = [(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)) for j in range(nv) for i in range(nu)]
    loop = ([at(i, 0) for i in range(nu)] + [at(nu, j) for j in range(nv)] +
            [at(i, nv) for i in range(nu, 0, -1)] + [at(0, j) for j in range(nv, 0, -1)])
    base = len(co)
    for k in loop:
        co.append(f(*grid[k], back))
        uv.append(grid[k])
    for k in range(len(loop)):
        h = (k + 1) % len(loop)
        faces.append((loop[h], loop[k], base + k, base + h))
    out = f(.5, .5, 10.) - f(.5, .5, 0.)
    weights = wt if isinstance(wt, str) else [wt(p, u, v) for p, (u, v) in zip(co, uv)]
    # Unfold only the underside. Keep the front stitching, rig weights and
    # WindFur inputs tied to the unmodified construction grid.
    rim = 1 / 128
    tex = grid + [((1 + 2 * rim) * u - rim, (1 + 2 * rim) * v - rim) for u, v in uv[base:]]
    add(part, co, faces, [[tex[i] for i in q] for q in faces], cell, weights, smooth, out,
        [wind(u, v) for u, v in uv] if wind else 0.)


# ---------------------------------------------------------------- measured form

# z, centre y, half width, half depth, slope towards the raised back of the collar
TORSO = [(748, 16, 84, 78, .34), (736, 13, 98, 88, .30), (720, 9, 109, 97, .22), (704, 5, 114, 104, .14),
         (687, 1, 114, 111, .07), (667, -3, 110, 117, 0), (645, -6, 105, 121, 0), (622, -7, 104, 122, 0),
         (598, -7, 106, 120, 0), (576, -6, 109, 115, 0), (558, -3, 109, 106, 0), (540, 0, 107, 98, 0)]
SEAT = [(549, 0, 107, 96), (530, 2, 112, 101), (508, 2, 119, 107), (482, 2, 126, 115), (455, 2, 131, 120),
        (428, 2, 132, 120), (404, 2, 130, 116)]
# z, centre x, centre y, half width, half depth. The first two rows only serve the pocket panels.
LEG = [(430, 67, 2, 66, 120), (404, 66, 2, 65, 116), (384, 67, 2, 65, 109), (362, 70, 2, 65, 104),
       (340, 74, 1, 67, 99), (318, 78, -2, 70, 94), (300, 82, -5, 72, 90), (284, 85, -7, 73, 87),
       (270, 88, -9, 73, 85), (256, 90, -9, 74, 84), (242, 92, -7, 75, 83), (222, 96, -3, 78, 84),
       (202, 100, 0, 82, 87), (182, 103, 1, 83, 88), (164, 105, 1, 79, 84), (149, 107, 1, 71, 77),
       (138, 108, 2, 61, 67), (130, 109, 2, 54, 60)]
CROTCH_DROP = (30, 18, 8)       # lowers the inner side of the first leg loops below the crotch seam
GAITER = [(127, 109, 2, 54, 60), (124, 109, 2, 58, 64), (98, 111, 3, 57, 62), (93, 111, 3, 52, 57), (100, 111, 3, 44, 50)]
# Arm centre line for the left side, half width, half depth
SLEEVE = [((99, 8, 709), 24, 27), ((110, 5, 705), 36, 38), ((121, 2, 698), 47, 52), ((136, 0, 685), 52, 60),
          ((149, -2, 665), 52, 61), ((158, -3, 646), 51, 60), ((164, -5, 631), 51, 58), ((166, -6, 625), 45, 47)]
BELLOWS = ((167, -6, 621), (177, -10, 537))
FORE = [((178, -11, 531), 44, 46), ((180, -12, 526), 55, 59), ((184, -14, 510), 58, 62), ((187, -17, 495), 56, 59),
        ((189, -20, 482), 49, 52), ((190, -22, 474), 40, 43)]
CUFF = [((190, -22, 471), 39, 42), ((190, -24, 452), 37, 40), ((190, -24, 449), 33, 36), ((190, -23, 460), 27, 29)]
BELT = (123., 112.)
COLLAR_C, COLLAR_Q = Vector((0, 0, 768)), Quaternion((1, 0, 0), .34)


def cape_at(a, t, off=0.):
    r = Vector((sin(a), cos(a), .3))
    p = Vector(((76 + 38 * t) * sin(a), 9 + (93 + 34 * t) * cos(a) + 32 * sin(a)**2 * t, 752 + 30 * cos(a) - t * (32 + 86 * cos(a))))
    return p + r * off


# ---------------------------------------------------------------- skeleton

BONES, HEAD, TAIL, PARENT = [], {}, {}, {}


def bone(name, parent, head, tail):
    BONES.append(name)
    PARENT[name], HEAD[name], TAIL[name] = parent, Vector(head), Vector(tail)


def skeleton():
    bone("root", None, (0, 0, 0), (0, 0, 70))
    bone("hips", "root", (0, 2, 452), (0, 0, 535))
    bone("spine", "hips", (0, 0, 535), (0, 0, 612))
    bone("chest", "spine", (0, 0, 612), (0, 8, 712))
    bone("neck", "chest", (0, 10, 712), (0, 4, 785))
    bone("head", "neck", (0, 4, 785), (0, -4, 900))
    bone("jaw", "head", (0, -34, 812), (0, -108, 806))
    bone("tail", "hips", (0, 116, 446), (0, 156, 440))
    bone("cape_a", "chest", cape_at(0, .2), cape_at(0, .6))
    bone("cape_b", "cape_a", cape_at(0, .6), cape_at(0, 1))
    for s, x in SFX.items():
        m = lambda p: (s * p[0], p[1], p[2])
        bone("ear" + x, "head", m((48, -4, 866)), m((60, -8, 900)))
        bone("cape_a" + x, "chest", cape_at(s * .95, .2), cape_at(s * .95, .6))
        bone("cape_b" + x, "cape_a" + x, cape_at(s * .95, .6), cape_at(s * .95, 1))
        bone("shoulder" + x, "chest", m((34, 12, 712)), m((121, 2, 700)))
        # The elbow axis lies about 12 units ahead of the sleeve centre: the folds open more than they crush.
        a, b, c = Vector(m((121, 2, 700))), Vector(m((172, -20, 579))), Vector(m((190, -26, 462)))
        bone("upper_arm" + x, "shoulder" + x, a, b)
        bone("upper_arm_twist1" + x, "upper_arm" + x, a.lerp(b, .05), a.lerp(b, .45))
        bone("upper_arm_twist2" + x, "upper_arm" + x, a.lerp(b, .45), a.lerp(b, .9))
        bone("elbow" + x, "upper_arm" + x, b, b + (c - b) * .3)
        bone("forearm" + x, "upper_arm" + x, b, c)
        bone("forearm_twist1" + x, "forearm" + x, b.lerp(c, .3), b.lerp(c, .62))
        bone("forearm_twist2" + x, "forearm" + x, b.lerp(c, .62), b.lerp(c, .97))
        bone("hand" + x, "forearm" + x, c, m((191, -36, 410)))
        bone("fingers" + x, "hand" + x, m((190, -40, 414)), m((189, -45, 376)))
        bone("thigh" + x, "hips", m((62, 2, 445)), m((90, -14, 262)))
        bone("knee" + x, "thigh" + x, m((90, -14, 262)), m((94, -14, 215)))
        bone("shin" + x, "thigh" + x, m((90, -14, 262)), m((112, 6, 86)))
        bone("foot" + x, "shin" + x, m((112, 6, 86)), m((118, -62, 12)))
        bone("toe" + x, "foot" + x, m((118, -62, 12)), m((123, -118, 12)))
        bone("flap" + x, "thigh" + x, leg_at(s, 90, 390, 6), leg_at(s, 90, 352, 6))


def w_torso(p, tilt=0.):
    z = p.z - tilt * p.y
    a, b = ss(548, 600, z), ss(600, 665, z)
    c = .4 * ss(82, 114, abs(p.x)) * ss(660, 705, z)
    k = 1 - c
    return {"hips": k * (1 - a), "spine": k * a * (1 - b), "chest": k * a * b,
            "shoulder" + SFX[1 if p.x > 0 else -1]: c}


def w_leg(p, s=0):
    """Trousers and everything sewn to them. s fixes the side below the crotch."""
    z = p.z
    h = max(ss(360, 445, z), .85 * (1 - ss(4, 48, abs(p.x))) * ss(335, 372, z))
    left = 1. if s > 0 else 0. if s < 0 else ss(-38, 38, p.x)
    w = {"hips": h}
    # Seat the shield against the knee pivot across the padded front. Preserve
    # a softer flexion gradient behind the joint.
    b = min(1., max(0., (306 - z) / 88))
    b = lerp(b, .5, ss(-20, -64, p.y) * ss(170, 223, z) * ss(353, 301, z))
    for side, share in ((1, left), (-1, 1 - left)):
        x, k = SFX[side], share * (1 - h)
        w["thigh" + x] = k * (1 - ss(0, .5, b))
        w["knee" + x] = k * (ss(0, .5, b) - ss(.5, 1, b))
        w["shin" + x] = k * ss(.5, 1, b)
    return w


def leg_at(s, phi, z, off=0.):
    cx, cy, a, b = table(LEG, z)
    t = radians(phi)
    return Vector((s * (cx + (a + off) * sin(t)), cy - (b + off) * cos(t), z))


def arm_axes(line):
    """Cross-section axes along a list of centres on the left arm."""
    out = []
    for i in range(len(line)):
        d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
        ax = d.cross(Vector((0, 1, 0))).normalized()
        out.append((ax, ax.cross(d)))
    return out


def arm_weight(x, zone, t):
    """zone 0 upper sleeve by station, 1 bellows 0..1, 2 forearm by station, 3 cuff."""
    if zone == 0:
        names = ("shoulder", "upper_arm_twist1", "upper_arm_twist2", "upper_arm")
        rows = [(1, 0, 0, 0), (.75, .25, 0, 0), (.38, .62, 0, 0), (.1, .8, .1, 0),
                (0, .5, .5, 0), (0, .1, .6, .3), (0, 0, .3, .7), (0, 0, 0, 1)]
        i = min(int(t), len(rows) - 2)
        return {n + x: lerp(a, b, t - i) for n, a, b in zip(names, rows[i], rows[i + 1])}
    if zone == 1:
        a, b = ss(0, .55, t), ss(.45, 1, t)
        return {"upper_arm" + x: 1 - a, "elbow" + x: a - b, "forearm" + x: b}
    if zone == 2:
        a, b = ss(1, 3, t), ss(3, 5, t)
        return {"forearm" + x: 1 - a, "forearm_twist1" + x: a - b, "forearm_twist2" + x: b}
    return {"forearm_twist2" + x: 1.}


SLEEVE_RINGS = {}           # vertex rings of the padded upper sleeve, for the volume comparison
CASES = []                  # centre, rotation, width, depth, height for the reach solver
ATTACH = []                 # name, bone, position, rotation


# ---------------------------------------------------------------- modelling

def build_suit():
    n = 32
    rings = []
    for k, (z, cy, a, b, tilt) in enumerate(TORSO):
        r = ring((0, cy, z), a, b, n, wr=.012 if k > 3 else 0, ph=k * .9)
        rings.append([Vector((p.x, p.y, p.z + tilt * p.y)) for p in r])
    weights = [w_torso(p, TORSO[j][4]) for j, r in enumerate(rings) for p in r]
    # Dark side panels under the arms, as in both profiles.
    loft("torso", rings, lambda j, i: "deepp" if j in (4, 5, 6, 7) and i in (5, 6, 25, 26) else "sage",
         weights, caps=(False, False))
    seal = [[COLLAR_C + COLLAR_Q @ Vector((r * sin(tau * i / 24), -r * cos(tau * i / 24), h)) for i in range(24)]
            for r, h in ((82, -10), (70, -17), (58, -34))]
    loft("neck_seal", seal, "rubber", "chest", caps=(False, False))

    def front(x, z, off):
        cy, a, b, tilt = table(TORSO, z)
        y = cy - (b + off) * sqrt(max(.02, 1 - (x / (a + off)) ** 2))
        return Vector((x, y, z + tilt * y))

    def flap(u, v, off):
        return front(lerp(-58 + 14 * v, 72 - 60 * v, u), lerp(716, 560, v), off)
    slope = lambda v: table(TORSO, lerp(716, 560, v))[3]
    panel("front_flap", flap, 6, 9, "sagep", lambda p, u, v: w_torso(p, slope(v)), off=6)
    for v in (.14, .45, .86):
        p = flap(.9, v, 6)
        out = Vector((p.x * .9, p.y, 0)).normalized()
        stud("front_flap", p, Vector((0, -1, 0)).rotation_difference(out), 8, 6, "steel", [w_torso(p, slope(v))] * 24)

    # Trousers: one surface that divides at the crotch.
    co, faces, uvs, cells, parts = [], [], [], [], []
    for k, (z, cy, a, b) in enumerate(SEAT):
        co += ring((0, cy, z), a, b, n, wr=.01, ph=k)
    for j in range(len(SEAT) - 1):
        for i in range(n):
            h = (i + 1) % n
            faces.append((j * n + i, j * n + h, j * n + n + h, j * n + n + i))
            v = [1 - .25 * k / (len(SEAT) - 1) for k in (j, j + 1)]
            uvs.append([(i / n, v[0]), ((i + 1) / n, v[0]), ((i + 1) / n, v[1]), (i / n, v[1])])
            cells.append("sage")
            parts.append("seat")
    split = (len(SEAT) - 1) * n
    crotch = []
    z, cy, a, b = SEAT[-1]
    for k in range(1, 6):
        t = k / 6
        crotch.append(len(co))
        co.append(Vector((0, lerp(cy + b, cy - b, t), z - 36 * sin(pi * t) ** .6)))
    angle = [-45 + 270 * i / 16 for i in range(17)] + [225 + 15 * k for k in range(1, 6)]
    rows = LEG[2:] + GAITER
    for s in (1, -1):
        if s > 0:
            top, order = [split + i for i in range(17)] + crotch, list(range(22))
        else:
            top = [split + i % n for i in range(16, 33)] + crotch[::-1]
            order = [32 - i for i in range(16, 33)] + [16 + k for k in range(5, 0, -1)]
        above = top
        for j, (z, cx, cy, a, b) in enumerate(rows):
            gaiter = j >= len(LEG) - 2
            amp = 0 if gaiter else .012 + .022 * ss(250, 190, z)
            drop = CROTCH_DROP[j] if j < len(CROTCH_DROP) else 0
            here = []
            for i in order:
                t = radians(angle[i])
                r = 1 + amp * (sin(2 * t + z * .083) + .6 * sin(3 * t - z * .11))
                here.append(len(co))
                co.append(Vector((s * (cx + a * r * sin(t)), cy - b * r * cos(t), z - drop * max(0., -sin(t)))))
            for i in range(22):
                h = (i + 1) % 22
                faces.append((above[i], above[h], here[h], here[i]))
                v = [.75 * (1 - q / len(rows)) for q in (j, j + 1)]
                uvs.append([(i / 22, v[0]), ((i + 1) / 22, v[0]), ((i + 1) / 22, v[1]), (i / 22, v[1])])
                cells.append("deepp" if gaiter else "sage")
                parts.append(("gaiter" if gaiter else "leg") + SFX[s])
            above = here
    add(parts, co, faces, uvs, cells, lambda p: w_leg(p, 0 if p.z > 366 else (1 if p.x > 0 else -1)))

    for s, x in SFX.items():
        side = lambda p, u, v, s=s: w_leg(p, s)
        panel("pocket" + x, lambda u, v, o: leg_at(s, lerp(64, 116, u), lerp(384, 296, v), o), 4, 4, "mossp", side, off=9)
        panel("flap" + x, lambda u, v, o: leg_at(s, lerp(60, 120, u), lerp(390, 352, v), o + 7), 4, 3, "sagep",
              lambda p, u, v, s=s, x=x: {**{k: w * (1 - ss(.05, .6, v)) for k, w in w_leg(p, s).items()},
                                         "flap" + x: ss(.05, .6, v)}, off=8, wind=lambda u, v: v)
        if s > 0:
            panel("shin_patch", lambda u, v, o: leg_at(1, lerp(44, 82, u), lerp(226, 176, v), o), 3, 3, "mossp", side, off=5)

        # Wrap webbing around each knee to support the rigid shell at both edges.
        for level in (232, 293):
            rings = [[leg_at(s, j * 15, z, offset) for j in range(24)]
                     for z, offset in ((level - 7, -3), (level - 7, 4), (level + 7, 4), (level + 7, -3))]
            loft("strap" + x, rings, "web", lambda v: w_leg(v, s), closed=True)

        # Knee shell: fitted to the trouser surface, whole weight on the half-angle bone.
        def shell(u, v, off, s=s, z0=332, z1=212, wide=43):
            q = 2 * u - 1
            pinch = (1 - .16 * (2 * v - 1) ** 4) * (1 - .22 * v * v)
            z = lerp(z0, z1, v) + (6 if v < .5 else -8) * (1 - q * q)
            return leg_at(s, -6 + wide * q * pinch, z, off)
        bow = lambda t: max(0., sin(pi * min(1., max(0., t)))) ** .5
        dome = lambda u, v: 7 + 13 * bow(u) * bow(v)
        panel("knee" + x, shell, 8, 8, "plate", "knee" + x, off=dome, back=-2)
        panel("knee" + x, lambda u, v, o: shell(u, v, o, z0=221, z1=190, wide=35), 6, 2, "plate", "knee" + x,
              off=lambda u, v: 5 + 7 * bow(u), back=-2)
        for u, v in ((.15, .13), (.85, .13), (.17, .83), (.83, .83)):
            p = shell(u, v, dome(u, v) - 1)
            out = (shell(u, v, 30) - shell(u, v, 0)).normalized()
            stud("knee" + x, p, Vector((0, -1, 0)).rotation_difference(out), 5, 4, "steel", "knee" + x, 6)
        slab("gaiter" + x, (s * 155, -38, 111), rz(s * 50), 40, 9, 22, "web", "shin" + x)
        slab("gaiter" + x, (s * 159, -41, 111), rz(s * 50), 20, 10, 25, "steel", "shin" + x)
        slab("gaiter" + x, (s * 110, 67, 111), rz(180), 17, 9, 38, "sagep", "shin" + x)

    # Storm flap across the back, free at its lower edge.
    def cape_w(p, u, v):
        q = (2 * u - 1) * 1.2 / .95
        lateral = {".L": ss(0, 1, q), ".R": ss(0, 1, -q)}
        lateral[""] = 1 - sum(lateral.values())
        a, b = ss(.08, .4, v), ss(.5, .95, v)
        w = {"chest": 1 - a}
        for x, k in lateral.items():
            w["cape_a" + x], w["cape_b" + x] = k * (a - b), k * b
        return w
    panel("cape", lambda u, v, o: cape_at(lerp(-1.2, 1.2, u), v, max(o, -1)), 16, 6, "sagep", cape_w, off=2,
          wind=lambda u, v: v)
    for s, x in SFX.items():
        stud("cape", cape_at(s * .62, .8, 3), Vector((0, -1, 0)).rotation_difference(Vector((s * .55, .83, 0))),
             7, 6, "steel", "cape_b" + x)


def build_arms():
    n = 20
    for s, x in SFX.items():
        spec = [(Vector(c), a, b, 0, k) for k, (c, a, b) in enumerate(SLEEVE)]
        p0, p1 = (Vector(p) for p in BELLOWS)
        folds = 9
        for k in range(2 * folds + 1):
            t = k / (2 * folds)
            r = 0 if k % 2 else -6                       # valley, ridge, valley
            spec.append((p0.lerp(p1, t), lerp(50, 49, t) + r, lerp(55, 54, t) + r, 1, t))
        spec += [(Vector(c), a, b, 2, k) for k, (c, a, b) in enumerate(FORE)]
        spec += [(Vector(c), a, b, 3, k) for k, (c, a, b) in enumerate(CUFF)]
        axes = arm_axes([c for c, *_ in spec[:-2]])
        axes += [axes[-1]] * 2                           # the cuff lining runs back up the sleeve
        rings, weights = [], []
        for k, ((c, a, b, zone, t), (ax, ay)) in enumerate(zip(spec, axes)):
            r = ring(c, a, b, n, ax, ay, wr=.014 if zone in (0, 2) and k > 1 else 0, ph=k * 1.3)
            rings.append([Vector((s * p.x, p.y, p.z)) for p in r])
            weights += [arm_weight(x, zone, t)] * n
        names = ("sleeve_upper", "bellows", "sleeve_fore", "cuff")
        looks = ("sage", "rubber", "sage", "mossp")

        def cell(j, i):
            if spec[j][3] == 0 and j in (1, 2) and 2 <= i <= 7:
                return "mossp"                            # shoulder panel
            return looks[spec[j][3]]
        base = loft(lambda j, i: names[spec[j][3]] + x, rings, cell, weights, caps=(True, False))
        SLEEVE_RINGS[x] = [[base + j * n + i for i in range(n)] for j in range(2, len(SLEEVE))]

        def on_arm(rows, t, phi, off):
            i = min(int(t), len(rows) - 2)
            (c0, a0, b0), (c1, a1, b1) = rows[i], rows[i + 1]
            c0, c1, k = Vector(c0), Vector(c1), t - i
            d = (c1 - c0).normalized()
            ax = d.cross(Vector((0, 1, 0))).normalized()
            ay, w = ax.cross(d), radians(phi)
            p = c0.lerp(c1, k) + ax * ((lerp(a0, a1, k) + off) * sin(w)) - ay * ((lerp(b0, b1, k) + off) * cos(w))
            return Vector((s * p.x, p.y, p.z))
        panel("sleeve_upper" + x, lambda u, v, o: on_arm(SLEEVE, lerp(2.9, 5.7, v), lerp(52, 112, u), o), 4, 4,
              "mossp" if s < 0 else "sagep", lambda p, u, v: arm_weight(x, 0, lerp(2.9, 5.7, v)), off=6)
        if s < 0:                                         # strap patch, right sleeve only
            panel("sleeve_upper" + x, lambda u, v, o: on_arm(SLEEVE, lerp(2.7, 5.2, v), lerp(68, 86, u), o), 1, 4,
                  "web", lambda p, u, v: arm_weight(x, 0, lerp(2.7, 5.2, v)), off=10)
        panel("sleeve_fore" + x, lambda u, v, o: on_arm(FORE, lerp(1.2, 3.8, v), lerp(66, 112, u), o), 3, 3,
              "deepp", lambda p, u, v: arm_weight(x, 2, lerp(1.2, 3.8, v)), off=5)
        slab("cuff" + x, (s * 209, -57, 461), rz(s * 30), 25, 9, 23, "steel", "forearm_twist2" + x)

        hand, digits, paw = "hand" + x, "fingers" + x, "paw" + x
        loft(paw, [ring((s * cx, cy, z), a, b, 12) for z, cx, cy, a, b in
                   ((470, 190, -24, 22, 22), (452, 190, -29, 25, 25), (434, 191, -31, 30, 27), (418, 189, -32, 28, 25),
                    (406, 188, -33, 20, 17))], "fur", hand, fur=.4)
        for j in range(4):
            fx, tip = 172 + 11.5 * j, (398, 390, 390, 397)[j]
            weights = [{hand: .6, digits: .4}] * 6 + [{digits: 1.}] * 12
            rod(paw, [(s * fx, -38, 420), (s * (fx + 1.5), -46, 406), (s * (fx + .5), -46, tip)], [9.5, 9, 6.8], 6,
                "fur", weights)
            rod(paw, [(s * (fx + .5), -46, tip + 2), (s * fx, -46, tip - 9), (s * (fx - 1), -43, tip - 17)],
                [4.6, 3.4, .5], 5, "claw", digits)
        rod(paw, [(s * 174, -36, 438), (s * 164, -47, 420), (s * 164, -49, 409)], [12, 10, 7], 6, "fur", hand)
        rod(paw, [(s * 164, -49, 411), (s * 164, -48, 401), (s * 165, -45, 395)], [4.4, 3, .5], 5, "claw", hand)
        for j in range(9):
            a = tau * j / 9
            tuft(paw, (s * 190 + 22 * sin(a), -27 - 22 * cos(a), 456), (.35 * sin(a), -.35 * cos(a), -1), 7, 27, hand, wind=.2)


def build_head():
    skull = [(716, 6, 57, 55), (744, 4, 62, 61), (766, 1, 68, 67), (786, -2, 77, 74), (804, -4, 79, 76), (822, -6, 74, 74),
             (840, -7, 67, 68), (856, -6, 62, 63), (871, -2, 56, 58), (883, 2, 44, 47), (890, 4, 18, 20)]
    rings = []
    for z, cy, a, b in skull:
        r = ring((0, cy, z), a, b, 24)
        # Room for the raised rear of the pressure seal.
        rings.append([Vector((p.x, cy + (p.y - cy) * (.9 if p.y > cy and z < 830 else 1), p.z)) for p in r])
    nod = lambda p: {"neck": 1 - ss(752, 800, p.z), "head": ss(752, 800, p.z), "chest": .5 * (1 - ss(716, 740, p.z))}
    loft("head", rings, "fur", nod, fur=.5)
    for z, a, b, count, size, length in ((824, 71, 71, 16, 11, 36), (806, 76, 72, 19, 12, 38), (790, 73, 69, 17, 11, 32)):
        for i in range(count):
            t = tau * (i + (z % 3) / 3) / count
            if cos(t) > (.72 if z > 800 else .8):
                continue                                  # leave the muzzle and jaw free
            back = .88 if cos(t) < 0 else 1
            tuft("head", (a * sin(t), -4 - b * back * cos(t), z), (.55 * sin(t), -.38 * cos(t), -1), size, length, nod)
    for i in range(7):                                    # beard, carried by the jaw
        x = (i - 3) * 9
        tuft("jaw", (x, -58 - 8 * cos(x * .06), 797), (x * .012, -.12, -1), 8, 20, "jaw")

    along = lambda rows: [[Vector((a * sin(tau * i / 14), y, z - b * cos(tau * i / 14))) for i in range(14)]
                          for y, z, a, b in rows]
    loft("muzzle", along([(-46, 834, 42, 30), (-66, 832, 35, 26), (-86, 830, 28, 21), (-103, 830, 24, 17), (-115, 831, 18, 12)]),
         "wheat", "head", caps=(False, True))
    loft("jaw", along([(-40, 808, 33, 15), (-62, 807, 29, 13), (-84, 808, 23, 11), (-101, 811, 16, 8)]), "wheat", "jaw")
    loft("muzzle", along([(-60, 813, 29, 3), (-88, 814, 20.5, 3), (-108, 817, 13, 3)]), "dark", "head")
    ball("muzzle", (0, -116, 839), (13, 8, 9), "nose", "head", 10, 6)
    for s, x in SFX.items():
        ball("head", (s * 26, -64, 852), (8, 6.5, 8), "eye", "head", 10, 6, planar=True)
        ball("head", (s * 28, -62, 862), (15, 8, 5), "fur", "head", 8, 5, q=ry(s * 16))
        ball("head", (s * 28, -62, 843), (13, 7, 4), "fur", "head", 8, 5, q=ry(s * -8))
        ball("ear" + x, (s * 54, -5, 881), (20, 11, 22), "fur", "ear" + x, 12, 7, q=ry(s * 18), fur=.5)
        ball("ear" + x, (s * 55, -13, 881), (13, 6, 15), "wheat", "ear" + x, 8, 5, q=ry(s * 18))

    q, c = Quaternion((1, 0, 0), -.34), Vector((0, 2, 859))
    brim = [(-9, 60, 62), (-11, 66, 68), (-6, 70, 72), (9, 70, 72), (13, 66, 68), (14, 63, 65), (22, 61, 63), (32, 52, 54),
            (39, 37, 39), (43, 19, 20), (44, 4, 4)]
    loft("cap", [[c + q @ p for p in ring((0, 0, z), a, b, 26)] for z, a, b in brim], "knit", "head", caps=(False, True))


def build_hardware():
    around = lambda r, h, a: COLLAR_C + COLLAR_Q @ Vector((r * sin(a), -r * cos(a), h))
    profile = [(79, -15), (83, -20), (99, -20), (104, -16), (104, 9), (100, 14), (86, 14), (80, 9)]
    looks = ("tin", "tin", "steel", "steel", "steel", "steel", "tin", "rubber")
    loft("collar", [[around(r, h, tau * i / 32) for i in range(32)] for r, h in profile],
         lambda j, i: looks[j], "chest", closed=True)
    for k in range(8):
        t = k * tau / 8
        q, w = COLLAR_Q @ Quaternion((0, 0, 1), t), 50 if k % 4 == 0 else 24
        slab("collar", around(107, -2, t), q, w, 12, 34, "steel", "chest", 3)
        slab("collar", around(114, -2, t), q, w * .55, 5, 17, "tin", "chest", 1.5)

    a, b = BELT
    loft("belt", [ring((0, 1, z), a + d, b + d, 32) for z, d in ((549, -8), (548, 0), (507, 0), (505, -8))],
         "web", "hips", caps=(False, False))

    def spot(t, off):
        return Vector((a * sin(t), 1 - b * cos(t), 0)) + Vector((sin(t), -cos(t), 0)) * off
    for t in (.52, -.52, 1.5, -1.5, 1.95, -1.95, 2.78, -2.78):
        slab("belt", spot(t, 3) + V3(0, 0, 526), rz(degrees(t)), 19, 9, 52, "tin", "hips")
    slab("belt", spot(pi, 4) + V3(0, 0, 526), rz(180), 38, 11, 48, "steel", "hips", 3)
    slab("belt", spot(pi, 10) + V3(0, 0, 526), rz(180), 9, 5, 26, "dark", "hips", 1)

    def case(name, t, w, h, d, z):
        q, c = rz(degrees(t)), spot(t, d / 2 + 8) + V3(0, 0, z)
        at = lambda lx, ly, lz: c + q @ Vector((lx, ly, lz))
        slab(name, at(0, d / 2 + 2, h * .32), q, w * .5, 12, 18, "tin", "hips")
        slab(name, c, q, w, d, h, "orange", "hips", 5, 8)
        slab(name, at(0, -2, h * .33), q, w + 5, d + 6, h * .38, "orange", "hips", 5, 7)
        slab(name, at(0, -d / 2 - 1, -h * .06), q, w * .2, 6, h * .8, "web", "hips", 1.5)
        slab(name, at(0, -d / 2 - 6, h * .08), q, w * .24, 6, h * .36, "steel", "hips", 2)
        CASES.append((c, q, w + 5, d + 16, h + 4))
        ATTACH.append(("attach_" + name, "hips", at(0, -d / 2 - 9, 0), q))
        return at
    case("case_front", 0., 108, 65, 42, 512)
    for s, x in SFX.items():
        case("case_side" + x, s * .9, 54, 58, 33, 511)
    for s, x in SFX.items():
        at = case("case_rear" + x, s * 2.35, 70, 67, 36, 501)
        if s < 0:                                         # dial: right rear case, from the right profile
            q = rz(s * degrees(2.35))
            stud("case_rear" + x, at(-22, -19, -10), q, 17, 9, "steel", "hips", 12)
            stud("case_rear" + x, at(-22, -27, -10), q, 7, 4, "tin", "hips", 8)
            ATTACH.append(("attach_dial", "hips", at(-22, -32, -10), q))


def build_boots():
    for s, x in SFX.items():
        q, c = rz(s * 6), Vector((s * 112, 0, 0))
        n = 20
        rows = [(0, 51, 88, -30), (7, 57, 95, -30), (25, 57, 94, -30), (28, 55, 92, -30), (44, 53, 90, -29), (57, 50, 82, -23),
                (68, 47, 65, -11), (82, 45, 53, -1), (114, 39, 43, 3)]
        rings = []
        for k, (z, a, b, cy) in enumerate(rows):
            r = ring((0, cy, z), a, b, n, e=.7)
            if k == 0:                                    # shallow lugs along the outline
                r = [Vector((p.x * (.94 if i % 2 else 1), cy + (p.y - cy) * (.95 if i % 2 else 1), z))
                     for i, p in enumerate(r)]
            rings.append([c + q @ p for p in r])

        def cell(j, i):
            toe = min(i, n - 1 - i) < 3
            return "sole" if j < 2 else "steel" if toe and j in (3, 4) else "tan" if j < 5 else "web"

        def weight(p):
            t = ss(-52, -76, p.y) * (1 - ss(60, 80, p.z))
            # Match the gaiter's shin space above the ankle. Keep the sole rigid.
            shaft = ss(47, 68, p.z)
            return {"foot" + x: (1 - t) * (1 - shaft), "toe" + x: t * (1 - shaft), "shin" + x: shaft}
        loft("boot" + x, rings, cell, weight)
        for k in range(3):
            slab("boot" + x, c + q @ Vector((0, -72 + 15 * k, 66 + 7 * k)), q @ rx(-62), 50 - 3 * k, 7, 9, "web", "foot" + x)
        slab("boot" + x, c + q @ Vector((0, 63, 44)), q @ rz(180), 56, 8, 24, "steel", "foot" + x)


def build_tail():
    ball("tail", (0, 135, 443), (21, 20, 23), "fur", "tail", 12, 7, fur=1., wind=.5)
    for i in range(16):
        t, k = tau * i / 8 + .4 * (i // 8), i // 8
        tuft("tail", (15 * sin(t), 141 + 3 * k, 443 + 16 * cos(t)), (sin(t), .75, cos(t) - .55), 7, 19, "tail")


# ---------------------------------------------------------------- forward kinematics, in plate units

ONE = Quaternion()
SHORT = {}                  # largest distance a leg failed to reach, per clip


def fk(q, loc, only=None):
    """Bone deltas are rotations about armature axes at the bone head. Returns {bone: (rotation, offset)}."""
    g = {}
    for b in only or BONES:
        r0, t0 = g[PARENT[b]] if PARENT[b] else (ONE, Vector())
        h = HEAD[b]
        r = r0 @ q.get(b, ONE)
        g[b] = r, r0 @ (h + loc.get(b, Vector())) + t0 - r @ h
    return g


def basis(d, n):
    return Matrix((d, n, d.cross(n))).transposed()


def knee_pole(x):
    a, b, c = HEAD["thigh" + x], HEAD["shin" + x], HEAD["foot" + x]
    d = (c - a).normalized()
    p = b - a
    return (p - d * p.dot(d)).normalized()


def solve_legs(q, loc, feet, clip):
    """feet: {side: (ankle, foot rotation, yaw of the knee)}. Exact two-bone solution, so planted feet stay put."""
    g = fk(q, loc, ["root", "hips"])["hips"]
    for s, (goal, rot, yaw) in feet.items():
        x = SFX[s]
        a0, b0, c0 = HEAD["thigh" + x], HEAD["shin" + x], HEAD["foot" + x]
        la, lb = (b0 - a0).length, (c0 - b0).length
        a1 = g[0] @ a0 + g[1]
        d = goal - a1
        reach_ = min(d.length, .9995 * (la + lb))
        SHORT[clip] = max(SHORT.get(clip, 0.), d.length - reach_)
        d.normalize()
        pole = rz(yaw + (4 * s if clip=="run-loop" else 0)) @ knee_pole(x)
        pole = (pole - d * pole.dot(d)).normalized()
        along = (la * la - lb * lb + reach_ * reach_) / (2 * reach_)
        b1 = a1 + d * along + pole * sqrt(max(0., la * la - along * along))
        c1 = a1 + d * reach_
        d0 = (c0 - a0).normalized()
        n0, n1 = -d0.cross(knee_pole(x)), -d.cross(pole)
        n0.normalize()
        n1.normalize()
        upper = (basis((b1 - a1).normalized(), n1) @ basis((b0 - a0).normalized(), n0).transposed()).to_quaternion()
        lower = (basis((c1 - b1).normalized(), n1) @ basis((c0 - b0).normalized(), n0).transposed()).to_quaternion()
        q["thigh" + x] = g[0].inverted() @ upper
        q["shin" + x] = upper.inverted() @ lower
        q["foot" + x] = lower.inverted() @ rot


def roll_of(q, axis):
    a = 2 * atan2(Vector((q.x, q.y, q.z)).dot(axis), q.w)
    return (a + pi) % tau - pi


def helpers(q):
    """Half-angle joints and distributed roll."""
    for x in SFX.values():
        q["elbow" + x] = ONE.slerp(q.get("forearm" + x, ONE), .5)
        q["knee" + x] = ONE.slerp(q.get("shin" + x, ONE), .5)
        a = (HEAD["forearm" + x] - HEAD["upper_arm" + x]).normalized()
        r = roll_of(q.get("upper_arm" + x, ONE), a)
        q["upper_arm_twist1" + x], q["upper_arm_twist2" + x] = Quaternion(a, -r * .67), Quaternion(a, -r * .33)
        a = (HEAD["hand" + x] - HEAD["forearm" + x]).normalized()
        r = roll_of(q.get("hand" + x, ONE), a)
        q["forearm_twist1" + x], q["forearm_twist2" + x] = Quaternion(a, r * .33), Quaternion(a, r * .67)


# ---------------------------------------------------------------- clips

def plant(s, back=0., lift=0., pitch=0., yaw=0.):
    """Ankle position for a sole that rocks on its heel (pitch < 0) or on the ball of the foot."""
    a = HEAD["foot" + SFX[s]]
    pivot = Vector((a.x, 58 if pitch < 0 else -62, 0))
    p = pivot + rx(pitch) @ (a - pivot) + Vector((0, back, lift))
    return rz(yaw) @ p, rz(yaw) @ rx(pitch), yaw


def step(p, stride, stance, height, strike, push):
    """Foot at phase p: distance behind the hip, lift, pitch, toe flex. The planted part moves at constant speed."""
    p %= 1.
    if p < stance:
        u = p / stance
        pitch = -strike * (1 - ss(0, .18, u)) if u < .18 else push * ss(.6, 1, u)
        return stride * (2 * u - 1), 0., pitch, max(0., pitch)
    v = (p - stance) / (1 - stance)
    m = 2 * stride * (1 - stance) / stance
    y = ((2 * v ** 3 - 3 * v * v + 1) * stride + (v ** 3 - 2 * v * v + v) * m
         + (3 * v * v - 2 * v ** 3) * -stride + (v ** 3 - v * v) * m)
    lift = height * max(0., sin(pi * v)) ** 1.15
    return y, lift, lerp(push, -strike, ss(0, .85, v)), push * (1 - ss(0, .45, v))


ARM_REST = (0., 0., 5., 0., 8., 0., 0.)     # protraction, flexion, abduction, roll, elbow, wrist x, wrist z


def arm(q, s, pose):
    x = SFX[s]
    pro, flex, abduct, roll, elbow, wx, wz = pose
    axis = (HEAD["forearm" + x] - HEAD["upper_arm" + x]).normalized()
    q["shoulder" + x] = rz(-s * pro)
    q["upper_arm" + x] = rx(-flex) @ ry(-s * abduct) @ Quaternion(axis, radians(roll))
    q["forearm" + x] = rx(-elbow)
    q["hand" + x] = rx(wx) @ rz(wz)


GAIT = {"walk-loop": dict(frames=36, stride=98., stance=.62, height=40., strike=15., push=26.),
        "run-loop": dict(frames=26, stride=128., stance=.42, height=83., strike=9., push=34.)}


def gait(clip, p):
    run, g = clip == "run-loop", GAIT[clip]
    q, feet = {}, {}
    c, sway = cos(tau * p), sin(tau * (p - (-.04 if run else .06)))
    if run:
        loc = {"hips": Vector((9 * sway, -6, -36 - 9 * cos(2 * tau * (p - .21))))}
    else:
        loc = {"hips": Vector((15 * sway, -3, -21 - 6 * cos(2 * tau * (p - .06))))}
    yaw, lean = (9, 5) if run else (6, 2)
    q["hips"] = rz(-yaw * c) @ ry(-3 * sway) @ rx(lean)
    q["spine"] = rz(yaw * .8 * c) @ ry(2 * sway) @ rx(lean * .8)
    q["chest"] = rz(yaw * 1.1 * c) @ ry(2.4 * sway) @ rx(lean * .8 + 1.2 * cos(2 * tau * p))
    q["neck"] = rz(-yaw * .5 * c) @ rx(-lean * .9)
    q["head"] = rz(-yaw * .4 * c) @ ry(-1.4 * sway) @ rx(-lean * 1.2 - 1.2 * cos(2 * tau * p - .7))
    q["jaw"] = rx(4 + 3 * sin(2 * tau * p) if run else 1 + sin(tau * p))
    for s, x in SFX.items():
        back = s * cos(tau * (p - .03))                   # each arm trails when the leg on its side leads
        if run:
            arm(q, s, (-3 * back, 6 - 25 * back, 17, 0, 58 - 14 * back, 0, 0))
        else:
            arm(q, s, (-2 * back, 1 - 14 * back, 11, 0, 17 - 8 * back, 3 * back, 0))
        q["fingers" + x] = rx(24 if run else 10)
        y, lift, pitch, flex = step(p + (0 if s > 0 else .5), g["stride"], g["stance"], g["height"], g["strike"], g["push"])
        feet[s] = plant(s, y, lift, pitch)
        q["toe" + x] = rx(-flex)
    return q, loc, feet


def idle(clip, t):
    w, b = sin(tau * t), sin(2 * tau * t - .5)
    q = {"hips": rz(2.5 * w) @ ry(-2.2 * w), "spine": ry(2 * w) @ rx(.8 * b),
         "chest": ry(1.6 * w) @ rz(-2 * w) @ rx(-1.5 * b), "neck": rx(1 + .8 * b),
         "head": rz(8 * sin(tau * t + .9)) @ ry(-1.5 * w) @ rx(2 * sin(2 * tau * t)), "jaw": rx(1 + b)}
    for s, x in SFX.items():
        arm(q, s, (0, 2 + 1.5 * b, 7 + 1.2 * b - 1.5 * s * w, 0, 10 + 2 * s * w, 0, 0))
        q["fingers" + x] = rx(8 + 5 * sin(tau * t + s))
    return q, {"hips": Vector((17 * w, 0, -12 + 2.5 * cos(2 * tau * t)))}, {s: plant(s) for s in SFX}


def turn(clip, t):
    window = lambda a, b: sin(pi * min(1., max(0., (t - a) / (b - a)))) ** 2
    body = 90 * ss(.1, .92, t)
    foot = {1: 52 * ss(.08, .34, t) + 38 * ss(.66, .94, t), -1: 90 * ss(.36, .64, t)}
    lift = {1: 24 * (window(.08, .34) + window(.66, .94)), -1: 30 * window(.36, .64)}
    lead = window(.0, .7)
    side = -17 * window(.02, .38) + 17 * window(.32, .68) - 13 * window(.62, .98)
    q = {"hips": rz(body) @ ry(-.14 * side), "spine": rz(4 * lead) @ rx(2 * lead), "chest": rz(7 * lead) @ ry(.12 * side),
         "neck": rz(8 * lead), "head": rz(12 * lead) @ rx(2 * lead), "jaw": rx(1)}
    for s, x in SFX.items():
        arm(q, s, (0, 3 - 7 * s * lead, 7 + 5 * lead, 0, 10 + 8 * lead, 0, 0))
        q["fingers" + x] = rx(8)
    loc = {"hips": rz(body) @ Vector((side, 0, 0)) + Vector((0, 0, -12 - 7 * window(.05, .95)))}
    feet = {}
    for s in SFX:
        a, r, _ = plant(s, 0, lift[s], 9 * lift[s] / 30, foot[s])
        feet[s] = a, r, .5 * (foot[s] + body)
    return q, loc, feet


FOLD = [None]


def reach(clip, t):
    """The right elbow folds to its limit in front of the belt and holds there."""
    via = (12., 34., 34., FOLD[0][3] * .35, 58., 0., 0.)
    keys = [(0., ARM_REST), (.08, ARM_REST), (.30, via), (.50, FOLD[0]), (.66, FOLD[0]), (.84, via), (1., ARM_REST)]
    pose = ARM_REST
    for (a, p), (b, r) in zip(keys, keys[1:]):
        if t <= b:
            pose = tuple(lerp(u, v, ss(a, b, t)) for u, v in zip(p, r))
            break
    k = ss(.1, .48, t) * (1 - ss(.68, .97, t))
    q = {"hips": ry(1.2 * k), "spine": rx(2 * k), "chest": rz(3 * k) @ ry(-1 * k), "neck": rx(4 * k),
         "head": rx(9 * k) @ rz(5 * k), "jaw": rx(1)}
    arm(q, -1, pose)
    arm(q, 1, (0, 0, 5 + 3 * k, 0, 8 + 4 * k, 0, 0))
    q["fingers.R"], q["fingers.L"] = rx(8 + 20 * k), rx(8)
    return q, {"hips": Vector((7 * k, 0, -10 - 2 * k))}, {s: plant(s) for s in SFX}


def solve_fold():
    """Find the folded arm with sample spheres kept outside torso, belt and cases. Elbow angle stays at the limit."""
    chain = ["root", "hips", "spine", "chest", "shoulder.R", "upper_arm.R", "forearm.R", "hand.R"]
    e, w, h = HEAD["forearm.R"], HEAD["hand.R"], TAIL["hand.R"]
    a = HEAD["upper_arm.R"]
    samples = [("upper_arm.R", a.lerp(e, .85), 44, .2), ("forearm.R", e.lerp(w, .45), 62, 1), ("forearm.R", e.lerp(w, .7), 60, 1),
               ("forearm.R", e.lerp(w, .95), 43, 1), ("hand.R", w.lerp(h, .5), 33, 1), ("hand.R", h, 34, 1),
               ("hand.R", h + (h - w) * .45, 22, 1)]
    target = Vector((-8, -166, 590))

    def outside(p):
        d = 1e3
        if 506 <= p.z <= 730:
            cy, wide, deep, _ = table(TORSO, p.z)
            if p.z < 552:
                cy, wide, deep = 1, BELT[0] + 6, BELT[1] + 6
            dx, dy = p.x, p.y - cy
            k = sqrt((dx / wide) ** 2 + (dy / deep) ** 2)
            d = sqrt(dx * dx + dy * dy) * (1 - 1 / max(k, .05))
        for c, q, sx, sy, sz in CASES:
            v = q.inverted() @ (p - c)
            o = Vector((max(0, abs(v.x) - sx / 2), max(0, abs(v.y) - sy / 2), max(0, abs(v.z) - sz / 2)))
            d = min(d, o.length if o.length > 0 else -12.)
        return d

    low, high = (0, 0, -8, -110, -28, -28), (28, 75, 60, 110, 28, 28)

    def cost(v):
        q = {}
        arm(q, -1, (v[0], v[1], v[2], v[3], ELBOW_LIMIT, v[4], v[5]))
        g = fk(q, {}, chain)
        total = 0.
        for b, p, r, k in samples:
            total += k * 60 * min(0., outside(g[b][0] @ p + g[b][1]) - r - 7) ** 2
        palm = g["hand.R"][0] @ h + g["hand.R"][1]
        return total + (palm - target).length_squared + .02 * (v[2] - 12) ** 2 + .02 * (v[4] ** 2 + v[5] ** 2)

    best = None
    for roll in (-70, -30, 0, 30, 70):
        v, size = [18., 35., 15., float(roll), 0., 0.], 16.
        c = cost(v)
        while size > .1:
            moved = False
            for i in range(6):
                for sign in (1, -1):
                    t = list(v)
                    t[i] = min(high[i], max(low[i], t[i] + sign * size))
                    k = cost(t)
                    if k < c - 1e-6:
                        v, c, moved = t, k, True
            if not moved:
                size *= .5
        if best is None or c < best[0]:
            best = c, v
    c, v = best
    print("FOLD", [round(k, 1) for k in v], "cost", round(c, 1), flush=True)
    return v[0], v[1], v[2], v[3], ELBOW_LIMIT, v[4], v[5]


CLIPS = {"idle-loop": (idle, 120), "walk-loop": (gait, GAIT["walk-loop"]["frames"]),
         "run-loop": (gait, GAIT["run-loop"]["frames"]), "turn": (turn, 54), "action_v108_reach": (reach, 96)}


# ---------------------------------------------------------------- free ends: tail, ears, storm flap, pocket flaps

def free_ends():
    """bone: frequency in Hz, damping ratio, gain, lower and upper limits in degrees about X, Y, Z."""
    out = {"tail": (2.6, .22, .55 * FUR_SWAY, (-15, -3, -20), (15, 3, 20)),
           "cape_a": (2.1, .4, .5, (-1, -7, -6), (20, 7, 6)), "cape_b": (2.9, .3, .6, (-2, -9, -6), (24, 9, 6))}
    for s, x in SFX.items():
        out["ear" + x] = (5. + .4 * s, .25, .5 * FUR_SWAY, (-8, -8, -6), (8, 8, 6))
        out["cape_a" + x] = (2.3 + .15 * s, .38, .5, (-1, -7, -6), (18, 7, 6))
        out["cape_b" + x] = (3.2 - .2 * s, .28, .6, (-2, -10, -6), (24, 10, 6))
        out["flap" + x] = (3. + .25 * s, .3, .6, (-5, -26 if s > 0 else -1, -3), (5, 1 if s > 0 else 26, 3))
    return out


def add_secondary(frames, loop):
    """Drive each free bone as a damped pendulum from the movement of its own root, plus periodic gusts."""
    count = len(frames) - 1
    poses = [fk(q, loc) for q, loc in frames]
    seconds = count / FPS
    gravity = Vector((0, 0, -9.81))
    for index, (b, (hz, zeta, gain, low, high)) in enumerate(free_ends().items()):
        parent = PARENT[b]
        path = [(g[parent][0] @ HEAD[b] + g[parent][1]) * U for g in poses]
        axis = (TAIL[b] - HEAD[b]).normalized()
        length = max(.07, (TAIL[b] - HEAD[b]).length * U)
        k = (tau * hz) ** 2
        damp = 2 * zeta * tau * hz
        theta, speed, result = Vector(), Vector(), {}
        for f in range(count * 5 if loop else count + 1):
            i = f % count if loop else f
            before, after = ((i - 1) % count, (i + 1) % count) if loop else (max(0, i - 1), min(count, i + 1))
            a = (path[after] - 2 * path[i] + path[before]) * FPS * FPS
            if a.length > 25:
                a = a * (25 / a.length)
            unturn = poses[i][parent][0].inverted()
            clock = i / count
            gust = (.5 + .5 * sin(tau * (max(1, round(seconds * .6)) * clock + index * .37))
                    + .35 * sin(tau * ((round(seconds * 1.7) + 1) * clock + index * .61)))
            force = unturn @ (gravity - a + WIND_DIR * (WIND * gust)) - gravity
            push = axis.cross(force) * (gain / length)
            for _ in range(8):
                speed += (push - theta * k - speed * damp) / (FPS * 8)
                theta += speed / (FPS * 8)
                for n in range(3):
                    lo, hi = radians(low[n]), radians(high[n])
                    if not lo <= theta[n] <= hi:
                        theta[n] = min(hi, max(lo, theta[n]))
                        speed[n] = 0.
            result[i] = theta.copy()
        if loop:
            result[count] = result[0]
        for f, (q, _) in enumerate(frames):
            v = result[f] * (1. if loop else ss(0, .08, f / count) * (1 - ss(.9, 1, f / count)))
            q[b] = Quaternion(v.normalized(), v.length) if v.length > 1e-7 else Quaternion()


def bake():
    clips = {}
    for name, (make, count) in CLIPS.items():
        frames = []
        for f in range(count + 1):
            q, loc, feet = make(name, f / count)
            solve_legs(q, loc, feet, name)
            helpers(q)
            frames.append((q, loc))
        add_secondary(frames, name.endswith("-loop"))
        clips[name] = frames
    return clips


# ---------------------------------------------------------------- Blender objects

def make_objects():
    data = bpy.data.armatures.new("V108_rig")
    rig = bpy.data.objects.new("V108_rig", data)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for b in BONES:
        e = data.edit_bones.new(b)
        e.head, e.tail = HEAD[b] * U, TAIL[b] * U
        if PARENT[b]:
            e.parent = data.edit_bones[PARENT[b]]
        flat = abs((e.tail - e.head).normalized().y) > .8
        e.align_roll(Vector((0, 0, 1)) if flat else Vector((0, -1, 0)))
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"

    me = bpy.data.meshes.new("V108_body")
    me.from_pydata([tuple(v * U) for v in VERTS], [], FACES)
    me.polygons.foreach_set("use_smooth", SMOOTH)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", [c for f in FACE_UV for p in f for c in p])
    # Second UV set: x is wind response, y is fur. The exporter flips V, so 1 - fur is stored here.
    me.uv_layers.new(name="WindFur").data.foreach_set(
        "uv", [c for f in FACES for i in f for c in (MASK[i][0], 1 - MASK[i][1])])
    me.uv_layers.active_index = 0
    me.materials.append(material())
    me.update()
    if me.validate(verbose=True):
        print("WARNING mesh.validate() removed invalid geometry", flush=True)
    body = bpy.data.objects.new("V108_body", me)
    bpy.context.scene.collection.objects.link(body)
    body.parent = rig
    used = {b for w in WEIGHTS for b in w}
    groups = {b: body.vertex_groups.new(name=b) for b in BONES if b in used}
    for i, w in enumerate(WEIGHTS):
        for b, k in w.items():
            groups[b].add([i], k, "REPLACE")
    body.modifiers.new("Rig", "ARMATURE").object = rig
    me.calc_loop_triangles()
    triangles = len(me.loop_triangles)
    atlas_uv = me.uv_layers["UVMap"].data
    for tri in me.loop_triangles:
        (u, v), (x, y), (a, b) = [atlas_uv[i].uv for i in tri.loops]
        if not abs((x - u) * (b - v) - (y - v) * (a - u)) > 2e-12:
            raise ValueError(f"Collapsed atlas UV on triangle {tri.index} of {PART[tri.polygon_index]}")
    print("GEOMETRY", len(VERTS), "vertices", triangles, "triangles", len(BONES), "bones", flush=True)
    if triangles > BUDGET:
        raise RuntimeError(f"{triangles} triangles exceed the budget of {BUDGET}")

    for s, x in SFX.items():
        ATTACH.append(("attach_knee" + x, "knee" + x, leg_at(s, -6, 270, 20), rz(0)))
        ATTACH.append(("attach_grip" + x, "hand" + x, Vector((s * 184, -52, 412)), rz(0)))
    ATTACH.append(("attach_collar_front", "chest", COLLAR_C + COLLAR_Q @ Vector((0, -118, -2)), COLLAR_Q))
    ATTACH.append(("attach_collar_back", "chest", COLLAR_C + COLLAR_Q @ Vector((0, 118, -2)), COLLAR_Q @ rz(180)))
    ATTACH.append(("attach_buckle_rear", "hips", Vector((0, 127, 526)), rz(180)))
    empties = []
    for name, b, p, q in ATTACH:
        e = bpy.data.objects.new(name, None)
        e.empty_display_size = .04
        bpy.context.scene.collection.objects.link(e)
        e.parent, e.parent_type, e.parent_bone = rig, "BONE", b
        bpy.context.view_layer.update()
        e.matrix_world = Matrix.Translation(Vector(p) * U) @ q.to_matrix().to_4x4()
        empties.append(e)
    return rig, body, empties, triangles


def key_clips(rig, clips):
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 0, max(n for _, n in CLIPS.values())
    rest = {b: rig.data.bones[b].matrix_local.to_quaternion() for b in BONES}
    ad = rig.animation_data_create()
    actions, worst = [], 0.
    for name, frames in clips.items():
        action = bpy.data.actions.new(name)
        action.use_fake_user = True
        ad.action = action                                 # the first key creates the layer and the slot
        last = {}
        for f, (q, loc) in enumerate(frames):
            for b in BONES:
                pb = rig.pose.bones[b]
                k = rest[b].inverted() @ q.get(b, ONE) @ rest[b]
                if b in last and last[b].dot(k) < 0:
                    k.negate()
                last[b] = k
                pb.rotation_quaternion = k
                pb.keyframe_insert("rotation_quaternion", frame=f, group=b)
                if b == "hips":
                    pb.location = rest[b].inverted() @ (loc.get(b, Vector()) * U)
                    pb.keyframe_insert("location", frame=f, group=b)
        # Blender's evaluated pose must agree with the solver that produces the contact report.
        for f in (0, len(frames) // 3, len(frames) // 2, len(frames) - 1):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            g = fk(*frames[f])
            for b in BONES:
                for mine, theirs in ((HEAD[b], rig.pose.bones[b].head), (TAIL[b], rig.pose.bones[b].tail)):
                    worst = max(worst, ((g[b][0] @ mine + g[b][1]) * U - theirs).length)
        actions.append(action)
    print(f"FK CHECK largest difference {worst * 1000:.3f} mm", flush=True)
    if worst > .001:
        raise RuntimeError("Blender pose and solver disagree")
    ad.action = None
    for action in actions:
        track = ad.nla_tracks.new()
        track.name = action.name
        strip = track.strips.new(action.name, 0, action)
        if hasattr(strip, "action_slot") and strip.action_slot is None and len(action.slots):
            strip.action_slot = action.slots[0]
    scene.frame_set(0)
    for pb in rig.pose.bones:
        pb.rotation_quaternion, pb.location = Quaternion(), Vector()
    return worst


# ---------------------------------------------------------------- contact and volume review

def pairs():
    out = [("jaw", "collar"), ("muzzle", "collar"), ("head", "collar"), ("leg.L", "leg.R"), ("knee.L", "knee.R"),
           ("boot.L", "boot.R"), ("tail", "seat"), ("seat", "case_front")]
    for x in SFX.values():
        out += [("sleeve_upper" + x, "sleeve_fore" + x), ("sleeve_upper" + x, "torso"), ("sleeve_upper" + x, "cape"),
                ("sleeve_upper" + x, "collar"), ("bellows" + x, "torso"), ("sleeve_fore" + x, "torso"), ("sleeve_fore" + x, "belt"),
                ("cuff" + x, "torso"), ("cuff" + x, "belt"), ("paw" + x, "torso"), ("paw" + x, "belt"), ("paw" + x, "leg" + x),
                ("paw" + x, "flap" + x), ("leg" + x, "case_front"), ("leg" + x, "case_side" + x), ("leg" + x, "case_rear" + x),
                ("knee" + x, "boot" + x), ("knee" + x, "case_front"), ("gaiter" + x, "boot" + x)]
        for case in ("case_front", "case_side" + x, "case_rear" + x):
            out += [("sleeve_fore" + x, case), ("cuff" + x, case), ("paw" + x, case)]
    out += [("sleeve_fore.R", "case_side.L"), ("paw.R", "case_side.L"), ("front_flap", "paw.R"), ("front_flap", "sleeve_fore.R")]
    return out


def skinner():
    co = np.array([tuple(v) for v in VERTS])
    where = {b: k for k, b in enumerate(BONES)}
    w = np.zeros((len(VERTS), len(BONES)))
    for i, row in enumerate(WEIGHTS):
        for b, k in row.items():
            w[i, where[b]] = k

    def pose(q, loc):
        g = fk(q, loc)
        r = np.array([[tuple(line) for line in g[b][0].to_matrix()] for b in BONES])
        t = np.array([tuple(g[b][1]) for b in BONES])
        return np.einsum("nij,nj->ni", np.tensordot(w, r, 1), co) + w @ t
    return pose


def ring_volume(points, rings):
    p = points[np.array(rings)]
    p = p - p.mean(axis=(0, 1))
    a, b = p[:-1], p[1:]
    a1, b1 = np.roll(a, -1, axis=1), np.roll(b, -1, axis=1)
    tri = lambda u, v, w: float(np.sum(u * np.cross(v, w)))
    total = tri(a, a1, b1) + tri(a, b1, b)
    for end, sign in ((p[0], -1), (p[-1], 1)):
        c = np.broadcast_to(end.mean(axis=0), end.shape)
        total += sign * tri(c, end, np.roll(end, -1, axis=0))
    return abs(total) / 6


def review(clips):
    pose = skinner()
    parts = {}
    for f, name in zip(FACES, PART):
        parts.setdefault(name, []).append(f)
    shape = {}
    for name, faces in parts.items():
        ids = sorted({i for f in faces for i in f})
        where = {v: k for k, v in enumerate(ids)}
        shape[name] = ids, [[where[i] for i in f] for f in faces]

    def depths(points):
        trees, found = {}, {}

        def tree(n):
            if n not in trees:
                ids, faces = shape[n]
                trees[n] = BVHTree.FromPolygons([tuple(p) for p in points[ids]], faces)
            return trees[n]
        for a, b in pairs():
            deep = 0.
            if tree(a).overlap(tree(b)):
                deep = .01
                for one, two in ((a, b), (b, a)):
                    for p in points[shape[one][0]]:
                        p = Vector(p)
                        hit, normal, _, distance = tree(two).find_nearest(p, 40)
                        if hit is not None and distance > deep and (p - hit).dot(normal) < -.5 * distance:
                            deep = distance
            found[a, b] = deep
        return found

    still = pose({}, {})
    rest = depths(still)
    report, ground = {}, {}
    worst = (0., "action_v108_reach", 55, "none")
    soles = sorted({i for x in SFX.values() for i in shape["boot" + x][0]})
    for name, frames in clips.items():
        rows, low = {}, 0.
        for f in sorted(set(range(0, len(frames), 2)) | {len(frames) - 1}):
            points = pose(*frames[f])
            low = min(low, float(points[soles, 2].min()))
            for pair, d in depths(points).items():
                new = (d - rest[pair]) * U * 1000
                if new > rows.get(pair, (0, 0))[0]:
                    rows[pair] = new, f
                if new > worst[0]:
                    worst = new, name, f, " / ".join(pair)
        ground[name] = round(-low * U * 1000, 1)
        report[name] = [dict(pair=list(p), new_depth_mm=round(d, 1), frame=f, within_5_mm=d <= 5)
                        for p, (d, f) in sorted(rows.items(), key=lambda r: -r[1][0]) if d > .5]
    hold = round(.58 * CLIPS["action_v108_reach"][1])
    folded = pose(*clips["action_v108_reach"][hold])
    before, after = (ring_volume(p, SLEEVE_RINGS[".R"]) for p in (still, folded))
    summary = dict(
        method="BVH overlap, then vertex depth along the nearest face normal, every second frame, minus the rest pose. "
               "Vertex sampling can miss edge-on-edge crossings and misread open edges: use with the pose sheet.",
        rest_overlap_mm={" / ".join(p): round(d * U * 1000, 1) for p, d in rest.items() if d > 0},
        new_contact=report, sole_below_ground_mm=ground,
        leg_short_of_target_mm={k: round(v * U * 1000, 2) for k, v in SHORT.items()},
        elbow=dict(limit_deg=ELBOW_LIMIT, hold_frame=hold, arm_pose_deg=[round(v, 1) for v in FOLD[0]],
                   upper_sleeve_volume_ratio=round(after / before, 4)),
        worst=dict(new_depth_mm=round(worst[0], 1), clip=worst[1], frame=worst[2], pair=worst[3]))
    for name, rows in report.items():
        over = [r for r in rows if not r["within_5_mm"]]
        print("CONTACT", name, "over 5 mm:", len(over),
              [(" / ".join(r["pair"]), r["new_depth_mm"], r["frame"]) for r in over[:6]])
    print("SLEEVE volume folded / relaxed", summary["elbow"]["upper_sleeve_volume_ratio"], "GROUND mm", ground, flush=True)
    return summary, pose


# ---------------------------------------------------------------- output

def supported(op, **wanted):
    known = set(op.get_rna_type().properties.keys())
    dropped = sorted(set(wanted) - known)
    if dropped:
        print("NOTE operator has no option", dropped, flush=True)
    return {k: v for k, v in wanted.items() if k in known}


def export(rig, body, empties, glb):
    bpy.ops.object.select_all(action="DESELECT")
    for o in [rig, body] + empties:
        o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    op = bpy.ops.export_scene.gltf
    op(**supported(op, filepath=str(glb), export_format="GLB", use_selection=True, export_yup=True, export_extras=True,
                   export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_range=False,
                   export_skins=True, export_all_influences=False, export_influence_nb=4, export_def_bones=False,
                   export_rest_position_armature=True, export_morph=False, export_cameras=False, export_lights=False,
                   export_draco_mesh_compression_enable=False, export_image_format="AUTO"))


def controls(rig, triangles):
    speed = {name: round(2 * g["stride"] * U / (g["stance"] * g["frames"] / FPS), 3) for name, g in GAIT.items()}
    springs = [dict(bone=b, parent=PARENT[b], frequency_hz=round(v[0], 2), damping_ratio=v[1], gain=v[2],
                    min_deg=v[3], max_deg=v[4]) for b, v in free_ends().items()]
    rig["plate"], rig["title"] = "V108", "The Cold Store by the Harbour"
    rig["wind_strength"], rig["fur_sway"] = WIND, FUR_SWAY
    rig["walk_speed_mps"], rig["run_speed_mps"] = speed["walk-loop"], speed["run-loop"]
    return dict(
        plate="V108", triangles=triangles, bones=len(BONES), materials=1, fps=FPS, ground_speed_mps=speed,
        turn=dict(yaw_deg=90, direction="left", carried_by="hips"),
        attachments=[dict(node=n, bone=b, position_m=[round(c * U, 4) for c in p]) for n, b, p, _ in ATTACH],
        attachment_space="Blender rest pose: Z up, face -Y. The GLB nodes hold the converted transforms.",
        contact_pairs=[list(p) for p in pairs()],
        rigid={"hips": "belt, all cases, dial, rear buckle", "chest": "pressure seal", "knee.L / knee.R": "knee shells and rivets",
               "forearm_twist2": "cuff buckles", "shin": "ankle buckles"},
        wind=dict(baked_strength_mps2=WIND, direction_blender=[round(c, 3) for c in WIND_DIR], chains=springs,
                  mask="TEXCOORD_1.x: 0 fixed, 1 free. Change WIND and rebuild, or drive the listed bones live.",
                  rule="A chain is baked or live during a clip, never both."),
        fur=dict(baked_sway=FUR_SWAY, mask="TEXCOORD_1.y: 0 cloth or metal, 1 loose fur", bones=["tail", "ear.L", "ear.R"]))


def activate(rig, action):
    ad = rig.animation_data or rig.animation_data_create()
    ad.use_nla = False
    ad.action = action
    if hasattr(ad, "action_slot") and ad.action_slot is None:
        slots = list(ad.action_suitable_slots)
        if slots:
            ad.action_slot = slots[0]


def pose_sheet(glb, clips, pose, worst):
    """Open the delivered GLB in an empty scene and photograph it. Nothing here uses the source rig."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = FPS
    op = bpy.ops.import_scene.gltf
    op(**supported(op, filepath=str(glb), disable_bone_shape=True))
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    skins = [o for o in scene.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
    for o in scene.objects:
        if o.type == "MESH" and o not in skins:
            o.hide_render = True
    w, h = 320, 384
    r = scene.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGB"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = 5, True, 2
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("Sheet")
    world.use_nodes = True
    next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.62, .64, .66, 1)
    scene.world = world
    cam = bpy.data.objects.new("Sheet camera", bpy.data.cameras.new("Sheet camera"))
    cam.data.type, cam.data.ortho_scale = "ORTHO", 2.62
    scene.collection.objects.link(cam)
    scene.camera = cam
    sun = bpy.data.objects.new("Key", bpy.data.lights.new("Key", "SUN"))
    sun.data.energy, sun.data.angle = 2.4, .15
    sun.parent, sun.rotation_euler = cam, (-.75, .6, 0)
    scene.collection.objects.link(sun)
    text = bpy.data.curves.new("Caption", "FONT")
    text.size = .085
    ink = bpy.data.materials.new("Ink")
    ink.use_nodes = True
    next(n for n in ink.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0, 0, 0, 1)
    text.materials.append(ink)
    caption = bpy.data.objects.new("Caption", text)
    caption.parent, caption.location = cam, (-1.04, 1.2, -1)
    caption.visible_shadow = False
    scene.collection.objects.link(caption)
    ground = bpy.data.meshes.new("Ground")
    ground.from_pydata([(-6, -6, -.0005), (6, -6, -.0005), (6, 6, -.0005), (-6, 6, -.0005)], [], [(0, 1, 2, 3)])
    scene.collection.objects.link(bpy.data.objects.new("Ground", ground))

    hold = round(.58 * CLIPS["action_v108_reach"][1])
    wanted = [("rest", 0), ("idle-loop", 30), ("walk-loop", 0), ("walk-loop", 9), ("walk-loop", 27), ("run-loop", 0), ("run-loop", 6),
              ("run-loop", 12), ("turn", 14), ("turn", 27), ("turn", 44), ("action_v108_reach", 29), ("action_v108_reach", hold),
              (worst["clip"], worst["frame"])]
    if "--extended" not in sys.argv:
        wanted = [wanted[i] for i in (0, 1, 2, 6, 9, 11, 12, 13)]
    views = [("front", 0), ("left", 90), ("back", 180), ("three-quarter right", -40)]
    tiles = EVIDENCE / "tiles"
    tiles.mkdir(parents=True, exist_ok=True)
    sheet = np.ones((h * len(wanted), w * len(views), 4), np.float32)
    legend, drift = [], 0.
    for row, (name, f) in enumerate(wanted):
        if name == "rest":
            rig.data.pose_position = "REST"
            expected = pose({}, {})
        else:
            rig.data.pose_position = "POSE"
            action = bpy.data.actions.get(name) or next(a for a in bpy.data.actions if a.name.startswith(name))
            activate(rig, action)
            scene.frame_set(int(round(action.frame_range[0])) + f)
            expected = pose(*clips[name][f])
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        corners = []
        for o in skins:
            e = o.evaluated_get(graph)
            m = e.to_mesh()
            co = np.empty(len(m.vertices) * 3, np.float32)
            m.vertices.foreach_get("co", co)
            mat = np.array([tuple(line) for line in e.matrix_world])
            corners.append(co.reshape(-1, 3) @ mat[:3, :3].T + mat[:3, 3])
            e.to_mesh_clear()
        got = np.vstack(corners)
        gap = float(max(np.abs(got.min(0) - expected.min(0) * U).max(), np.abs(got.max(0) - expected.max(0) * U).max()))
        drift = max(drift, gap)
        for col, (label, angle) in enumerate(views):
            a = radians(angle)
            cam.location = (6 * sin(a), -6 * cos(a), 1.06)
            cam.rotation_euler = (pi / 2, 0, a)
            text.body = f"{name}  f{f}  {label}"
            path = tiles / f"{row:02d}-{name}-f{f:03d}-{label.split()[0]}.png"
            r.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(str(path))
            px = np.empty(w * h * 4, np.float32)
            img.pixels.foreach_get(px)
            top = h * (len(wanted) - 1 - row)
            sheet[top:top + h, col * w:(col + 1) * w] = px.reshape(h, w, 4)
            bpy.data.images.remove(img)
        legend.append(dict(row=row + 1, clip=name, frame=f, bounds_difference_mm=round(gap * 1000, 2)))
    img = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=False)
    img.pixels.foreach_set(sheet.ravel())
    img.filepath_raw, img.file_format = str(EVIDENCE / "V108-poses.png"), "PNG"
    img.save()
    print(f"EXPORT CHECK imported bounds differ by at most {drift * 1000:.2f} mm", flush=True)
    return dict(source=glb.name, views=[v for v, _ in views], rows=legend, largest_bounds_difference_mm=round(drift * 1000, 2))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    skeleton()
    build_suit()
    build_arms()
    build_head()
    build_hardware()
    build_boots()
    build_tail()
    rig, body, empties, triangles = make_objects()
    FOLD[0] = solve_fold()
    clips = bake()
    # Resolve the few millimetres of sole penetration introduced by curved boot lugs.
    # A common offset preserves the leg solution, contact clearances and airborne frames.
    sample = skinner()
    soles = sorted({i for face, part in zip(FACES, PART) if part.startswith("boot.") for i in face})
    for frames in clips.values():
        for q, loc in frames:
            low = float(sample(q, loc)[soles, 2].min())
            if low < 0:
                loc["hips"] = loc["hips"] + Vector((0, 0, -low))
    fk_error = key_clips(rig, clips)
    sidecar = controls(rig, triangles)
    glb = OUT / "V108.glb"
    export(rig, body, empties, glb)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "V108.blend"), compress=True)
    write(OUT / "V108.rig.json", sidecar)

    summary, pose = review(clips)
    summary["blender_pose_vs_solver_mm"] = round(fk_error * 1000, 4)
    write(EVIDENCE / "contacts.json", summary)

    errors = []
    sys.path.insert(0, str(HERE))
    try:
        import validate_rig
    except ImportError:
        print("NOTE validate_rig.py is not beside this script, run it separately", flush=True)
    else:
        result = validate_rig.check(glb)
        errors = result["errors"]
        result["file"] = "rigged/V108.glb"
        write(EVIDENCE / "validator.json", result)
        print("VALIDATOR", "FAIL" if errors else "PASS", errors, result["warnings"], flush=True)

    if "--measure" in sys.argv:
        return
    summary["pose_sheet"] = pose_sheet(glb, clips, pose, summary["worst"])
    write(EVIDENCE / "contacts.json", summary)
    print("WORST CONTACT", summary["worst"], flush=True)
    if errors:
        raise RuntimeError("validate_rig.py reported errors")


if __name__ == "__main__":
    main()
