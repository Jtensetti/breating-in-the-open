"""Synthetic camera observations. None count as a completed journey."""
import contextlib
import io
import json
import math
import tempfile
import unittest
from pathlib import Path

import survey_camera as survey


def fixture(back=False, rendered=False):
    rows = []
    now = 0.
    for tag in survey.TRIGGERS[::-1] if back else survey.TRIGGERS:
        station = min(368.26, tag)
        now += 20
        for stem in ("road", "foundry"):
            now += .5
            rows.append(dict(
                name=f"{'reverse_' if back else ''}{stem}_{tag:03d}", trigger_m=tag,
                rendered=rendered, direction="return" if back else "outbound",
                world_s=now, elapsed_us=int(now * 1e6), build="test",
                settings=dict(tempo=1, quality=1, view_distance=1, follow_m=4.45, motion_blur=0,
                              reduced_motion=False, scale_3d=1),
                viewport=[800, 400], pixels=[1600, 800] if rendered else [0, 0],
                camera_m=[-300, 44.5, 800 + station], player_m=[-300, 42, 798 + station],
                fov_deg=90, basis_columns=[[1, 0, 0], [0, 1, 0], [0, 0, 1]],
                near_m=.1, far_m=1000, pitch_deg=0, keep_aspect=1, projection=0,
                station_m=station, offset_m=0, camera_above_feet_m=2.5, camera_above_terrain_m=2.5,
                height_above_terrain_m=0, velocity_mps=[0]*3, approach_velocity_mps=[0, 0, -3],
                speed_mps=0, wind_xz=[0, 0], pressure=0, clock_override=-1, fog_density=.001, sun_energy=1,
            ))
    return rows


class CameraTests(unittest.TestCase):
    def test_vertical_horizontal_and_rotated_camera(self):
        row = dict(fixture()[0], camera_m=[3, 5, 2])
        target = [4, 6, 0]
        self.assertAlmostEqual(survey.project(row, target)["xy"][0], 500)
        self.assertAlmostEqual(survey.project(row, target)["xy"][1], 100)
        row["keep_aspect"] = 0
        self.assertAlmostEqual(survey.project(row, target)["xy"][0], 600)
        row["basis_columns"] = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]
        self.assertEqual(survey.project(row, [4, 5, 2])["xy"], [400, 200])

    def test_pour_starts_at_mould_and_falls_to_bell(self):
        points = list(survey.pour_samples())
        self.assertEqual(len(points), 25000)
        self.assertEqual(points[12], survey.SITES["mould"])
        self.assertLess(math.dist(points[-13], survey.SITES["bell"]), .05)
        self.assertTrue(all(a[1] >= b[1] for a, b in zip(points, points[1:])))
        self.assertAlmostEqual(math.dist(points[0], points[24]), 2 * (2.28 + .48))

    def test_pour_uses_recorded_aspect_and_excludes_inspection_turn(self):
        # Leave space for the banks. At 741 m the centreline fits the
        # wide frustum but the upper lip near the mould is already clipped.
        rows = [dict(fixture()[0], name="road_208", trigger_m=208,
                     camera_m=[-230, 7, 746], viewport=[400, 400]),
                dict(fixture()[1], name="foundry_208", trigger_m=208)]
        report = {"plates": [{}, {}]}
        survey.add_pour(report, rows)
        counts = report["plates"][0]["pour"]
        self.assertLess(counts["recorded"], counts["wide_16_9"])
        self.assertEqual(counts["wide_16_9"], 25000)
        self.assertNotIn("pour", report["plates"][1])
        rows[0]["camera_m"][2] = 741
        survey.add_pour(report, rows)
        self.assertEqual(report["plates"][0]["pour"]["wide_16_9"], 24775)

    def test_depth_and_lateral_clipping(self):
        row = dict(fixture()[0], camera_m=[0]*3)
        for target in ([0, 0, 0], [0, 0, 1], [0, 0, -.01], [0, 0, -1001], [5, 0, -2], [0, -2, -1]):
            self.assertFalse(survey.project(row, target)["in_frame"])
        self.assertIsNone(survey.project(row, [0, 0, 1])["xy"])

    def test_real_target_geometry_and_distinct_units(self):
        self.assertEqual(survey.TARGETS["master"], (-299.02, 44.5, 760.74))
        self.assertEqual(survey.TARGETS["short"], (-300.98, 41., 759.26))
        a = survey.analyse(fixture())
        b = survey.analyse(fixture(True, True))
        self.assertEqual(a["units"], "viewport")
        self.assertEqual(b["units"], "pixels")
        self.assertEqual(a["in_frame"]["master"], 20)
        self.assertGreater(a["plates"][0]["tip_separation"], 0)
        self.assertAlmostEqual(b["plates"][-1]["tip_separation"], 2*a["plates"][0]["tip_separation"])

    def test_incomplete_pairs_clocks_motion_and_projection(self):
        with self.assertRaisesRegex(ValueError, "expected 20"):
            survey.analyse(fixture()[:-1])
        for index, key, value in [
                (1, "name", "road_070"), (2, "trigger_m", 105), (3, "direction", "return"),
                (1, "world_s", 0), (2, "world_s", 21.01), (3, "elapsed_us", 10),
                (0, "station_m", 95), (3, "player_m", [3, 42, 4]), (0, "approach_velocity_mps", [23, 0, 0]),
                (0, "camera_m", [float("nan"), 44.5, 790]), (0, "far_m", math.inf), (0, "fov_deg", 0),
                (0, "basis_columns", [[1, 0, 0], [0, 1, 0], [0, 0, -1]]), (0, "projection", 1),
                (0, "rendered", True), (0, "viewport", [0, 0]), (0, "offset_m", 24),
                (1, "pitch_deg", 31), (0, "settings", {})]:
            with self.subTest(key=key, index=index), self.assertRaises(ValueError):
                rows = fixture()
                rows[index][key] = value
                survey.analyse(rows)

    def test_invalid_last_line_is_not_silently_discarded(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "foundry-camera.jsonl"
            rows = fixture()
            content = "".join(json.dumps(r) + "\n" for r in rows)
            path.write_text(content)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(survey.main(["--json", str(path)]), 0)
            self.assertEqual(len(json.loads(out.getvalue())["surveys"][0]["plates"]), 20)
            path.write_text(content + "{")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(survey.main([str(path)]), 1)
