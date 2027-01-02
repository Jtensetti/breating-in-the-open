"""Knellworm • the three chimes of the Underfold.

Run in an empty scene with Blender 4.3.2:
    blender -b --factory-startup --python-exit-code 1 --python knellworm.py

See docs/BESTIARY.md B-02. Local movement only. The caller owns travel,
heat, wall contact and sound. No world kind ID is reserved by this study.
"""
from functools import lru_cache
from math import cos, sin, tau, pi, floor
from pathlib import Path
import bpy
from mathutils import Vector as V, Quaternion

OUT = Path(__file__).with_name("Knellworm.glb")
X, Y, Z = (V(a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
# Left, forward, height and radius in metres. Blender -Y becomes glTF +Z.
PROFILE = [
    (-.14, -2.40, .063, .011), (-.34, -2.20, .099, .088),
    (-.45, -1.96, .147, .146), (-.43, -1.73, .186, .186),
    (-.28, -1.50, .226, .226), (-.05, -1.29, .263, .263),
    ( .17, -1.05, .295, .295), ( .31, -.79, .317, .317),
    ( .32, -.50, .334, .334), ( .21, -.19, .346, .346),
    ( .07,  .10, .392, .370), ( .00,  .35, .553, .367),
    ( .00,  .51, .808, .350), ( .00,  .66, 1.060, .356),
    ( .00,  .85, 1.270, .396), ( .00, 1.115, 1.382, .485),
    ( .00, 1.360, 1.414, .546),
]
K = [V((x, -f, h, r)) for x, f, h, r in PROFILE]
PIVOT = 7
GILLS = ("LowBell", "MiddleBell", "HighBell")
SHALE, JADE, INK, SURF = "164355", "298184", "142235", "6cc7b1"
CHALK, OCHRE, ROOT = "ffe7b7", "de9350", "784237"
OXIDE, WINE, TONGUE = "cb4925", "431c32", "ff8738"
verts, paint, binding, faces, slots = [], [], [], [], []


def srgb(code):
    def linear(c):
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return V([linear(int(code[i:i+2], 16) / 255) for i in (0, 2, 4)])


def blend(c1, c2, amount):
    return srgb(c1).lerp(srgb(c2), amount)


def spline(t):
    i = min(15, max(0, floor(t)))
    a, b, c, d = (K[max(0, min(16, j))] for j in range(i - 1, i + 3))
    u = t - i
    return b + .5 * u * ((c - a) + u * (
        2*a - 5*b + 4*c - d + u * (3*b - a - 3*c + d)))


@lru_cache(maxsize=256)
def section(t):
    p = spline(t)
    # The long secant smooths the collar at the two high-curvature bends.
    axis = (spline(min(16, t + 1.45)) - spline(max(0, t - 1.45))).xyz.normalized()
    up = axis.cross(X).normalized()
    left = up.cross(axis)
    return p.xyz, axis, left, up, p.w


def skin(t, a, scale=1):
    p, axis, left, up, radius = section(t)
    rr = radius * scale
    q = p + rr * (left * cos(a) + up * sin(a))
    # Broad soft belly in contact with the floor.
    if t < 11:
        q.z = max(0, q.z - .042 * radius * max(0, -sin(a))**4)
    return q


def spine(i):
    return "Body" if i == PIVOT else f"Vertebra{i:02}"


def weights(t):
    if isinstance(t, str):
        return [(t, 1.)]
    s = min(15, max(t, 0))
    i = floor(s)
    return [(spine(j), w) for j, w in ((i, 1+i-s), (i+1, s-i)) if w > 1e-6]


def vertex(p, c, t):
    n = len(verts)
    verts.append(p)
    paint.append(tuple(srgb(c) if isinstance(c, str) else c) + (1.,))
    binding.append(weights(t))
    return n


def join(a, b, mat=0, wrap=True, reverse=False):
    """Bridge loops with CCW winding about their direction of extrusion."""
    n = max(len(a), len(b))
    for j in range(n - (not wrap)):
        A, B = len(a), len(b)
        poly = tuple(dict.fromkeys((a[j % A], a[(j+1) % A],
                                    b[(j+1) % B], b[j % B])))
        faces.append(poly[::-1] if reverse else poly)
        slots.append(mat)


def spindle(path, wide, bone, sides=6, mat=0):
    """Elliptical cross sections along a hooked tooth, feeler or pearl."""
    old = None
    for j, (p, width, depth, colour) in enumerate(path):
        axis = (path[min(len(path)-1, j+1)][0] - path[max(0, j-1)][0]).normalized()
        local = axis.cross(wide).normalized()
        across = local.cross(axis)
        if width == 0:
            row = [vertex(p, colour, bone)]
        else:
            row = [vertex(p + across * (width*cos(tau*i/sides))
                          + local * (depth*sin(tau*i/sides)), colour, bone)
                   for i in range(sides)]
        if old is not None:
            join(old, row, mat)
        old = row


def body():
    # A continuous tapered surface with a darker ventral line between scutes.
    previous = [vertex(section(0)[0], SHALE, 0)]
    for k in range(65):
        t = k / 4
        row = []
        for j in range(32):
            a = tau*j / 32
            shade = .1 + .6 * (sin(a)+1)/2
            c = blend(INK, JADE, shade) * (1.-.33*cos(tau*t))
            if sin(a) < -.7:
                c = blend(SHALE, "aa8b68", .48 * (-sin(a))**3)
            row.append(vertex(skin(t, a), c, t))
        join(previous, row)
        previous = row
    # Roll the lip inwards. Recessed pleats and a closed acoustic chamber.
    p, axis, left, up, r = section(16)
    for d, radius, col in ((.043,.535, OCHRE), (.061,.509, ROOT),
                           (.022,.479,WINE), (-.027,.400,"8b2930"),
                           (-.068,.339,WINE), (-.094,.275,"852438"),
                           (-.133,.220,WINE), (-.154,.180,OXIDE),
                           (-.181,.153,WINE), (-.21,.096,"1c1425"),
                           (-.22,.050, "130d20")):
        row = []
        for j in range(32):
            a = tau*j / 32
            q = p + axis*d + (left*cos(a) + up*sin(a))*radius
            shade = .82 if j % 2 else 1.
            row.append(vertex(q, srgb(col)*shade, 15))
        join(previous, row)
        previous = row
    join(previous, [vertex(p-.222*axis, "100b18", 15)])


def mantle():
    # Tile the spine with overlapping, bevelled sections. The two lateral
    # pearl seams are inspired by the beads the animal leaves in limestone.
    for i in range(1, 16):
        for lane in (-1, 0, 1):
            middle = pi/2 + lane*.948
            span = .464 if lane == 0 else .449
            prev = None
            mineral = (i + abs(lane)) % 3 == 0
            plate = blend("13566a", "388f89", .46+.35*cos(i*2.53+lane))
            layers = [(-.42, .97, srgb(INK)), (-.39, 1.10, srgb(SHALE)),
                      (-.29, 1.15, srgb("feae5d" if mineral else "84cbb0")),
                      (-.22, 1.15, srgb("fdd883" if mineral else "66af9a")),
                      (-.16, 1.14, plate), (.42, 1.064, plate*.62),
                      (.64, .98, srgb(INK))]
            for j, (dt, bulge, col) in enumerate(layers):
                row = []
                for s in range(-4, 5):
                    w = s / 4
                    t = i + dt + .23*abs(w)**1.5 - (.18 if lane else 0)
                    a = middle + w*span
                    flare = 1 + (bulge-1)*(1-w*w*.55) - .07*(abs(w)**8)
                    c = col * (1.-.78*w*w) * (1.+.15*cos(3*s))
                    row.append(vertex(skin(t, a, flare), c, t))
                if prev:
                    join(prev, row, 0, False)
                prev = row
        p, axis, left, up, r = section(i)
        for side in (-1, 1):
            n = (.974*left*side - .226*up).normalized()
            centre = p+n*r
            b = r*(.142 if i % 3 else .186)
            spindle([(centre - axis*b*1.6,0,0,SHALE),
                     (centre - axis*b*.64,b*.89,b*.8,OCHRE),
                     (centre + axis*b*.36,b,b,CHALK),
                     (centre + axis*b*1.25,0,0,ROOT)], up, i, 7)
        # Pleated ventral pads under the elevated throat. Deepen the teal
        # on the borders and let limestone dust catch on their raised edges.
        if i >= 11:
            last = None
            for dt, rise, col in ((-.48,.95,INK),(-.36,1.04,"4f3238"),
                                  (-.19,1.078,"c78045"),(.03,1.080,"e7ba77"),
                                  (.48,1.00,"6d5448"),(.60,.97,INK)):
                row = []
                for j in range(-6,7):
                    w = j/6
                    t = i + dt - .32*w*w
                    a = 1.5*pi + 1.21*w
                    row.append(vertex(skin(t, a, rise - .083 * w**6),
                                      srgb(col) * (1-.7*w*w), t))
                if last:
                    join(last, row, wrap=False)
                last = row
        # A low chalk comb runs up the neck, splitting into spurs at the hood.
        if i >= 3:
            h = r * (.38 + .29*(i % 3 == 0) + .28*(i > 11))
            base = p + up*(r*1.05)
            spindle([(base-.12*r*up, 0,0, INK),
                     (base, .155*r,.30*r, SHALE),
                     (base+.17*h*up-.09*h*axis, .144*r,.24*r,OCHRE),
                     (base+.6*h*up-.38*h*axis, .07*r,.135*r,CHALK),
                     (base+.88*h*up-.89*h*axis, 0,0,"f7f5de")], left, i)


def mouth():
    p, axis, left, up, r = section(16)
    # Independent bell lips with 16, 12 and 8 curved mineral teeth. Each
    # bell has a different projection and a small amber resonator on its rim.
    for k, (bone, radius, offset, width, count) in enumerate((
        (GILLS[0],.464,.066,.059,16), (GILLS[1],.309,.011,.051,12),
        (GILLS[2],.173,-.053,.040,8))):
        centre = p + offset*axis
        prev = start = None
        for j, colour in enumerate((ROOT, WINE, ROOT, OXIDE, TONGUE, OCHRE,
                                    "903325", WINE)):
            # Start on the inner edge and arc over the front of the lip.
            phi = tau * j/8 - pi
            row = []
            for v in range(count*3):
                a = tau*v/(count*3)
                n = left*cos(a)+up*sin(a)
                crown = width*(1.+.105*cos(count*a))
                q = centre + n*(radius+crown*cos(phi)) - axis*crown*sin(phi)
                row.append(vertex(q, colour, bone))
            if prev:
                join(prev, row, reverse=True)
            else:
                start = row
            prev = row
        join(prev, start, reverse=True)
        for i in range(count):
            angle = tau*i/count + pi/2 + (.13 if k == 1 else 0)
            n = left*cos(angle)+up*sin(angle)
            side = axis.cross(n)
            base = centre + n*radius + axis*.28*width
            h = width * (1.66+.35*(i % 2 == 0))
            spindle([(base - .4*width*axis,0,0,ROOT),
                     (base + .32*width*axis,.85*width,.51*width, OXIDE),
                     (base + .83*width*axis,.73*width,.47*width, OCHRE),
                     (base + .79*h*axis - .38*width*n,.49*width,.38*width, CHALK),
                     (base + h*axis - 1.19*width*n + .26*width*side, 0,0,"fffceb")],
                    side, bone, 7)
            if i % 2 == 0:
                q = centre + n*(radius + width*.90)
                spindle([(q - axis*.62*width,0,0,OXIDE),
                         (q, .46*width,.36*width,TONGUE),
                         (q + axis*.72*width,0,0,CHALK)], side, bone, 6, 1)
    # Three groups of paired swept-back protective spines on either cheek.
    for sign in (-1, 1):
        for j in range(6):
            a = -.85 + j*.386
            n = sign*left*cos(a) + up*sin(a)
            side = axis.cross(n)
            base = p + n*(r*.94) - axis*.038
            h = (.28 + j*.037)*(.76 if j % 2 else 1.)
            spindle([(base - n*.115,0,0,INK),
                     (base - axis*.025,.103,.086, SHALE),
                     (base + n*.067-axis*.079,.091,.092,JADE),
                     (base + n*h*.35-axis*h*.56,.052,.066,SURF),
                     (base + n*h*.41-axis*h*.91,.027,.039,OCHRE),
                     (base + n*h*.43-axis*h*1.26,0,0,CHALK)], side, 15, 8)


def material(name, glow=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nodes = m.node_tree.nodes
    surface = nodes.get("Principled BSDF")
    colour = nodes.new("ShaderNodeVertexColor")
    colour.layer_name = "Pigment"
    m.node_tree.links.new(colour.outputs["Color"], surface.inputs["Base Color"])
    surface.inputs["Roughness"].default_value = .58 if not glow else .39
    if glow:
        surface.inputs["Emission Color"].default_value = (.86, .16, .025, 1)
        surface.inputs["Emission Strength"].default_value = .92
    return m


def create_model():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body()
    mantle()
    mouth()
    data = bpy.data.armatures.new("Knellworm")
    rig = bpy.data.objects.new("Knellworm", data)
    sc = bpy.context.scene
    sc.collection.objects.link(rig)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for i in [PIVOT, *range(PIVOT - 1, -1, -1), *range(PIVOT + 1, 16)]:
        b = data.edit_bones.new(spine(i))
        b.head = K[i].xyz
        b.tail = b.head + .18*Y
        if i != PIVOT:
            b.parent = data.edit_bones[spine(i + (1 if i < PIVOT else -1))]
    for j, name in enumerate(GILLS):
        b = data.edit_bones.new(name)
        b.head = K[16].xyz + (.066,.011,-.053)[j] * section(16)[1]
        b.tail = b.head + .11*Y
        b.parent = data.edit_bones[spine(15)]
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = bpy.data.meshes.new("Limestone mantle")
    mesh.from_pydata(verts, [], faces)
    assert not mesh.validate(), "Geometry needed repair"
    geo = bpy.data.objects.new("KnellwormSurface", mesh)
    sc.collection.objects.link(geo)
    mesh.materials.append(material("Verdigris and chalk"))
    mesh.materials.append(material("Resonators", True))
    colours = mesh.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="POINT")
    for d, c in zip(colours.data, paint):
        d.color = c
    for polygon, mat in zip(mesh.polygons, slots):
        polygon.use_smooth = True
        polygon.material_index = mat
    groups = {b.name: geo.vertex_groups.new(name=b.name) for b in data.bones}
    for i, bind in enumerate(binding):
        for name, weight in bind:
            groups[name].add([i], weight, "REPLACE")
    geo.parent = rig
    geo.modifiers.new(name="Skin", type="ARMATURE").object = rig
    geo.select_set(True)
    sc.render.fps = 24
    sc.frame_start = 0
    sc.frame_end = 96
    return rig


def key(bone, frame, turn, offset=None, size=1.):
    bone.rotation_mode = "QUATERNION"
    bone.rotation_quaternion = turn
    bone.location = offset if offset is not None else (0.,0.,0.)
    bone.scale = (size, size, size)
    for channel in ("rotation_quaternion", "location", "scale"):
        bone.keyframe_insert(channel, frame=frame, group=bone.name)


def animate(rig):
    axis = section(16)[1]
    rig.animation_data_create()
    for name, duration in (("Idle", 96), ("Crawl", 60), ("Bore", 72)):
        clip = bpy.data.actions.new(name)
        rig.animation_data.action = clip
        for frame in range(0, duration+1, 2):
            u = frame/duration
            t = tau*u
            # A single gathering motion, a downward drive, a recoil and release.
            def pulse(start, end):
                if start < u < end and name == "Bore":
                    return sin(pi*(u-start)/(end-start))**2
                return 0.
            gather, thrust = pulse(.01,.47), pulse(.34,.88)
            for i in range(16):
                yaw = pitch = twist = 0.
                offset = V((0., 0., 0.))
                if i < PIVOT:
                    yaw = (.085 if name == "Crawl" else .027) * sin(t + i*.79)
                elif i <= 10:
                    if name == "Crawl":
                        yaw = .120*sin(t + (14-i)*.8)
                        # Contract successive segments behind the head.
                        offset.y = .024*cos(t + i*.95)
                    else:
                        yaw = .012*sin(t + i*.46)
                        offset.y = (.023*gather-.031*thrust)
                else:
                    pitch = (.013 if name == "Idle" else .020)*sin(2*t-i*.55)
                    yaw = .035*sin(t - (i-10)*.45)
                    twist = .016*sin(t*2 - i*.83)
                    if name == "Bore":
                        pitch += (.147 if i <= 12 else .040)*thrust - .056*gather
                        offset.y = -.044*thrust
                        offset.z = -.016*thrust
                        yaw *= 1.-thrust
                rotation = Quaternion(Z,yaw) @ Quaternion(X,pitch) @ Quaternion(Y,twist)
                key(rig.pose.bones[spine(i)], frame, rotation, offset)
            for j, ring in enumerate(GILLS):
                phase = (j+2)*t - j*1.6
                strike = pulse(.15+j*.081, .59+j*.081)
                turn = (-1)**j * (.068*sin(phase) + (.17+j*.04)*strike)
                displacement = .008*cos(phase) + .032*strike - .013*thrust
                key(rig.pose.bones[ring], frame, Quaternion(axis, turn),
                    axis*displacement, 1.+.014*sin(phase) + .034*strike)
        for curve in clip.fcurves:
            for point in curve.keyframe_points:
                point.interpolation = "LINEAR"
    rig.animation_data.action = bpy.data.actions["Idle"]
    bpy.context.scene.frame_set(0)


def main():
    rig = create_model()
    animate(rig)
    bpy.ops.export_scene.gltf(
        filepath=str(OUT), export_format="GLB", export_yup=True,
        export_animation_mode="ACTIONS", export_animations=True,
        export_skins=True, export_materials="EXPORT", export_frame_step=2,
        export_optimize_animation_keep_anim_armature=False,
        export_vertex_color="MATERIAL", export_texcoords=False)
    print(f"{OUT.name} • {len(verts)} vertices, {len(rig.data.bones)} deform joints")


if __name__ == "__main__":
    main()
