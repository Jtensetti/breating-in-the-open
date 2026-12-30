"""Tests for validate_rig.py. Standard library only. From design/veyr-wardrobe-3d:

    python3 -m unittest discover -s src -p 'test_validate_rig.py' -v

Each negative test changes one thing in a figure that passes. The eight static studies are the real-file controls.
"""
import contextlib, io, json, math, struct, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_rig

STUDIES = Path(__file__).resolve().parents[1] / "glb"
#         name     parent  joint position    box half size
BONES = [("hips",  None, (0, .9, 0),        (.18, .10, .12)),
         ("chest", 0,    (0, 1.2, 0),       (.20, .25, .12)),
         ("head",  1,    (0, 1.6, 0),       (.12, .15, .12)),
         ("arm.L", 1,    (.25, 1.4, 0),     (.05, .30, .05)),
         ("arm.R", 1,    (-.25, 1.4, 0),    (.05, .30, .05)),
         ("leg.L", 0,    (.1, .85, 0),      (.07, .42, .07)),
         ("leg.R", 0,    (-.1, .85, 0),     (.07, .42, .07))]


def turn(axis, degrees):
    half = math.radians(degrees) / 2
    return tuple(math.sin(half) * (axis == a) for a in "xyz") + (math.cos(half),)


def swing(axis, *degrees):
    return [turn(axis, d) for d in degrees]


def figure():
    """A plain description of a valid rigged figure. Tests edit it before it is packed."""
    vertices, joints, weights = [], [], []
    for j, (name, _, (x, y, z), (a, b, c)) in enumerate(BONES):
        drop = -b if name[:3] in ("arm", "leg") else b if name == "head" else 0
        for k in range(8):
            vertices.append((x + a * (k & 1 or -1), y + drop + b * (k >> 1 & 1 or -1), z + c * (k >> 2 or -1)))
            joints.append((j, BONES[j][1] or 0, 0, 0) if BONES[j][1] else (j, 0, 0, 0))
            weights.append((.75, .25, 0, 0) if BONES[j][1] else (1, 0, 0, 0))
    gait = lambda d: {"leg.L": swing("x", 0, d, 0, -d, 0), "leg.R": swing("x", 0, -d, 0, d, 0),
                      "arm.L": swing("x", 0, -d, 0, d, 0), "arm.R": swing("x", 0, d, 0, -d, 0)}
    return dict(vertices=vertices, joints=joints, weights=weights, inverse=None, skin=True, nodes={},
                clips={"idle-loop": {"chest": swing("x", 0, 1.5, 0)}, "walk-loop": gait(25), "run-loop": gait(45),
                       "turn": {"hips": swing("y", 0, 45, 90), "leg.L": swing("x", 0, -20, 0)},
                       "action_t1_reach": {"arm.R": swing("x", 0, -120, 0)}})


def pack(f):
    blob, views, accessors = bytearray(), [], []

    def add(rows, kind, code, letter):
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(rows) * len(rows[0]) * struct.calcsize(letter)))
        for row in rows:
            blob.extend(struct.pack(f"<{len(row)}{letter}", *row))
        blob.extend(b"\0" * (-len(blob) % 4))
        accessors.append(dict(bufferView=len(views) - 1, componentType=code, count=len(rows), type=kind))
        return len(accessors) - 1

    slot = {b[0]: i for i, b in enumerate(BONES)}
    nodes = []
    for name, parent, place, _ in BONES:
        origin = BONES[parent][2] if parent is not None else (0, 0, 0)
        nodes.append(dict(name=name, translation=[a - b for a, b in zip(place, origin)],
                          children=[i for i, b in enumerate(BONES) if b[1] == slot[name]]))
    nodes = [{k: v for k, v in n.items() if v != []} for n in nodes]
    nodes += [dict(name="Body", mesh=0, skin=0), dict(name="T1", extras=dict(plate="T1"), children=[0, len(BONES)])]
    attributes = dict(POSITION=add(f["vertices"], "VEC3", 5126, "f"))
    if f["joints"]:
        attributes["JOINTS_0"] = add(f["joints"], "VEC4", 5121, "B")
    if f["weights"]:
        attributes["WEIGHTS_0"] = add(f["weights"], "VEC4", 5126, "f")
    inverse = f["inverse"] or [(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, *(-x for x in b[2]), 1) for b in BONES]
    skin = dict(joints=list(range(len(BONES))), inverseBindMatrices=add(inverse, "MAT4", 5126, "f"))
    animations = []
    for clip, tracks in f["clips"].items():
        channels, samplers = [], []
        for bone, keys in tracks.items():
            path = "rotation" if len(keys[0]) == 4 else "translation"
            times = add([(i * .25,) for i in range(len(keys))], "SCALAR", 5126, "f")
            samplers.append(dict(input=times, output=add(keys, "VEC4" if len(keys[0]) == 4 else "VEC3", 5126, "f")))
            channels.append(dict(sampler=len(samplers) - 1, target=dict(node=slot[bone], path=path)))
        animations.append(dict(name=clip, channels=channels, samplers=samplers))
    data = dict(asset=dict(version="2.0"), scene=0, scenes=[dict(nodes=[len(BONES) + 1])], nodes=nodes, skins=[skin],
                meshes=[dict(primitives=[dict(attributes=attributes)])], animations=animations,
                bufferViews=views, accessors=accessors, buffers=[dict(byteLength=len(blob))])
    if not f["skin"]:
        del data["skins"], nodes[len(BONES)]["skin"]
    for index, change in f["nodes"].items():
        nodes[index].update(change)
    text = json.dumps(data).encode()
    text += b" " * (-len(text) % 4)
    return (struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A)
            + text + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))


class ValidateRig(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "T1.glb"

    def report(self, f, raw=None):
        self.path.write_bytes(raw if raw is not None else pack(f))
        return validate_rig.check(self.path)

    def rejects(self, f, *texts, raw=None):
        errors = self.report(f, raw)["errors"]
        for text in texts:
            self.assertTrue(any(text in e for e in errors), f"{text!r} not in {errors}")
        return errors

    def test_valid_figure_passes(self):
        r = self.report(figure())
        self.assertEqual((r["errors"], r["warnings"]), ([], []))
        self.assertEqual((r["joints"], r["weighted_joints"], len(r["clips"])), (7, 7, 5))
        self.assertAlmostEqual(r["clips"]["turn"]["yaw_deg"], 90, delta=5)

    def test_missing_armature(self):
        f = figure(); f["skin"] = False
        self.rejects(f, "no armature")

    def test_invalid_inverse_bind_matrix(self):
        f = figure(); f["inverse"] = [(0,) * 15 + (1,)] * len(BONES)
        self.rejects(f, "invalid inverse bind matrix for hips")

    def test_too_few_inverse_bind_matrices(self):
        f = figure(); f["inverse"] = [(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)]
        self.rejects(f, "1 inverse bind matrices for 7 joints")

    def test_wrong_scale(self):
        f = figure(); f["nodes"][len(BONES) + 1] = dict(scale=[.01] * 3)
        self.rejects(f, "m tall, check armature scale")

    def test_missing_weights(self):
        f = figure(); f["joints"] = f["weights"] = None
        self.rejects(f, "skinned mesh has no vertex weights")

    def test_unpaired_weights(self):
        f = figure(); f["weights"] = None
        self.rejects(f, "must come together")

    def test_joint_index_out_of_range(self):
        f = figure(); f["joints"][3] = (0, 7, 0, 0)
        self.assertEqual(sum("out of range" in e for e in self.rejects(f, "1 of 56 vertices, joint index")), 1)

    def test_bad_weights(self):
        f = figure()
        f["weights"][0], f["weights"][1], f["weights"][2] = (0, 0, 0, 0), (1.5, -.5, 0, 0), (.5, 0, 0, 0)
        self.rejects(f, "2 of 56 vertices, weights do not sum to 1", "1 of 56 vertices, negative weight")

    def test_nan_weight(self):
        f = figure(); f["weights"][0] = (math.nan, 0, 0, 0)
        self.rejects(f, "NaN")

    def test_blender_neutral_bone(self):
        f = figure(); f["nodes"][6] = dict(name="neutral_bone")
        self.rejects(f, "unweighted in Blender")

    def test_loose_mesh(self):
        f = figure(); f["nodes"][len(BONES) + 1] = dict(mesh=0)
        self.rejects(f, "T1: neither skinned nor attached to a joint")

    def test_rigid_mesh_on_joint_is_allowed(self):
        f = figure(); f["nodes"][2] = dict(mesh=0)
        self.assertEqual(self.report(f)["errors"], [])

    def test_each_required_clip(self):
        for clip, kind in zip(list(figure()["clips"]), ("idle", "walk", "run", "turn", "action_t1")):
            f = figure(); del f["clips"][clip]
            self.assertEqual(self.report(f)["errors"], [f"missing clip: {kind}"])

    def test_action_of_another_plate(self):
        f = figure(); f["clips"]["action_t2"] = f["clips"].pop("action_t1_reach")
        self.rejects(f, "missing clip: action_t1")

    def test_constant_keys(self):
        f = figure(); f["clips"]["idle-loop"] = {"chest": swing("x", 5, 5, 5)}
        self.rejects(f, "clip idle-loop: does not move any weighted vertex")

    def test_single_key(self):
        f = figure(); f["clips"]["turn"] = {"hips": swing("y", 90)}
        self.rejects(f, "single key time")

    def test_sliding_figure(self):
        f = figure(); f["clips"]["walk-loop"] = {"hips": [(0, .9, 0), (0, .9, 1), (0, .9, 2)]}
        self.rejects(f, "clip walk-loop: figure deforms 0.0000 m")

    def test_walk_without_legs(self):
        f = figure(); f["clips"]["walk-loop"] = {"arm.L": swing("x", 0, 40, 0)}
        self.rejects(f, "clip walk-loop: feet never move apart")

    def test_run_copied_from_walk(self):
        f = figure(); f["clips"]["run-loop"] = f["clips"]["walk-loop"]
        self.rejects(f, "clip run-loop: same poses as walk-loop")

    def test_warnings_for_loop_and_yaw(self):
        f = figure()
        f["clips"]["walk-loop"]["leg.L"].pop(); f["clips"]["walk-loop"]["leg.L"].append(turn("x", 30))
        f["clips"]["turn"] = {"leg.L": swing("x", 0, -40, 0)}
        text = " ".join(self.report(f)["warnings"])
        self.assertIn("the loop will pop", text)
        self.assertIn("clip turn: body yaws only", text)

    def test_plate_label(self):
        f = figure(); f["nodes"][len(BONES) + 1] = dict(extras=dict(plate="V999"))
        self.rejects(f, "root is labelled ['V999'], file is T1")

    def test_damaged_files(self):
        good = pack(figure())
        self.rejects(None, "not a GLB", raw=b"")
        self.rejects(None, "file length", raw=good[:-40])
        self.rejects(None, "malformed", raw=good.replace(b'"asset"', b'?asset"', 1))
        self.rejects(None, "outside its buffer", raw=good.replace(b'"count": 56', b'"count": 99'))

    def test_command_line_and_catalogue(self):
        self.path.write_bytes(pack(figure()))
        folder = Path(self.folder.name)
        catalogue, out = folder / "catalog.json", folder / "report.json"
        run = lambda *a: validate_rig.main([str(folder), *map(str, a)])
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run(), 0)
            catalogue.write_text(json.dumps(dict(plates=[dict(id="T1")])))
            self.assertEqual(run("--catalog", catalogue), 0)
            catalogue.write_text(json.dumps(dict(plates=[dict(id="T1"), dict(id="T2")])))
            self.assertEqual(run("--catalog", catalogue, "--json", out), 1)
        self.assertEqual(json.loads(out.read_text())[1]["errors"], ["no GLB for this plate"])

    @unittest.skipUnless(STUDIES.is_dir(), "static studies are not in this checkout")
    def test_static_studies_fail(self):
        files = sorted(STUDIES.glob("*.glb"))
        self.assertTrue(files)
        for path in files:
            r = validate_rig.check(path)
            if r.get("joints"):
                continue                                # this study has since been rigged
            with self.subTest(path.stem):
                self.assertGreater(r["vertices"], 0)
                self.assertTrue(any("no armature" in e for e in r["errors"]))
                self.assertEqual(sum("missing clip" in e for e in r["errors"]), 5)


if __name__ == "__main__":
    unittest.main()
