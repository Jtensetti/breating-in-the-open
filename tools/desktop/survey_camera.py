#!/usr/bin/env python3
"""Audit one or both Old Kettle camera surveys, without loading the game.

python3 tools/desktop/survey_camera.py foundry-camera.jsonl reverse-camera.jsonl
Use --json for per-plate camera-space depth, projected coordinates and flags.
"""
import argparse
import json
import math
import sys
from pathlib import Path


TRIGGERS = (70, 104, 130, 170, 208, 235, 256, 300, 360, 372)
# karna::varld::hojd at the foundry and the three foundry::SPILL positions.
# The two cloth heads are sodra._sail_point(m, +/-1, 0, 0), below the finials.
# The site samples are the inspection aim points in coast.gd, not mesh bounds.
ORIGIN = (-300., 12., 760.)
SITES = {"cart": (-82., 6.65, 637.), "mould": (-154., 7.5, 696.), "bell": (-201., 6.67, 712.)}
TARGETS = {
    name: (ORIGIN[0] + side * (.6 * 1.18 + .8 * .34), ORIGIN[1] + height,
           ORIGIN[2] + side * (.8 * 1.18 - .6 * .34))
    for name, side, height in (("master", 1, 32.5), ("short", -1, 29.))
}
TARGETS.update({name: (x, y + .9, z) for name, (x, y, z) in SITES.items()})
LIMITS = ("In frame means a projected point inside the camera frustum. Terrain, vegetation, "
          "other geometry, fog and recognition are untested. Headless units are viewport "
          "coordinates only. They are not rendered pixels.")


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def project(row, point):
    """Godot perspective camera looks along -Z. Origin in the image is top left."""
    relative = [p - c for p, c in zip(point, row["camera_m"])]
    x, y, z = [dot(relative, axis) for axis in row["basis_columns"]]
    depth = -z
    result = {"depth_m": depth, "xy": None, "in_frame": False}
    if depth <= 0:
        return result
    w, h = row["pixels"] if row["rendered"] else row["viewport"]
    # KEEP_WIDTH fixes horizontal FOV, KEEP_HEIGHT fixes vertical FOV.
    focal = (w if row["keep_aspect"] == 0 else h) / (2 * math.tan(math.radians(row["fov_deg"]) / 2))
    u, v = w / 2 + x * focal / depth, h / 2 - y * focal / depth
    result.update(xy=[u, v], in_frame=row["near_m"] <= depth <= row["far_m"]
                  and 0 <= u <= w and 0 <= v <= h)
    return result


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def number(x):
    return type(x) in (float, int) and math.isfinite(x)


def vector(value, n, field):
    require(isinstance(value, list) and len(value) == n and all(map(number, value)), "invalid " + field)


def validate(row):
    require(isinstance(row, dict), "expected an object")
    for key in ("elapsed_us", "world_s", "station_m", "offset_m", "pitch_deg", "fov_deg", "near_m", "far_m",
                "camera_above_feet_m", "camera_above_terrain_m", "height_above_terrain_m", "speed_mps",
                "pressure", "clock_override", "fog_density", "sun_energy"):
        require(number(row[key]), "invalid " + key)
    for key in ("camera_m", "player_m", "velocity_mps", "approach_velocity_mps"):
        vector(row[key], 3, key)
    for key in ("wind_xz", "viewport", "pixels"):
        vector(row[key], 2, key)
    require(type(row["rendered"]) is bool and min(row["viewport"]) > 0, "missing display mode or viewport")
    require(min(row["pixels"]) > 0 if row["rendered"] else row["pixels"] == [0, 0], "invalid image size")
    require(row["projection"] == 0 and row["keep_aspect"] in (0, 1), "unsupported projection")
    require(0 < row["fov_deg"] < 180 and 0 < row["near_m"] < row["far_m"], "invalid camera frustum")
    settings = row["settings"]
    require(isinstance(settings, dict), "missing settings")
    for key in ("quality", "view_distance", "follow_m", "motion_blur", "scale_3d", "tempo"):
        require(number(settings[key]), "invalid setting " + key)
    require(type(settings["reduced_motion"]) is bool and settings["tempo"] > 0
            and settings["scale_3d"] > 0, "invalid settings")
    axes = row["basis_columns"]
    require(isinstance(axes, list) and len(axes) == 3, "missing basis columns")
    for axis in axes:
        vector(axis, 3, "basis")
    a, b, c = axes
    cross = [a[i-2] * b[i-1] - a[i-1] * b[i-2] for i in range(3)]
    require(all(abs(dot(axis, axis)-1) < .001 for axis in axes)
            and abs(dot(a, b)) < .001 and math.dist(cross, c) < .001, "invalid camera basis")
    pitch = math.degrees(math.asin(min(1., max(-1., -c[1]))))
    require(abs(row["pitch_deg"] - pitch) < .01, "pitch disagrees with basis")
    require(abs(row["camera_m"][1] - row["player_m"][1] - row["camera_above_feet_m"]) < .01,
            "inconsistent camera height")
    require(abs(math.hypot(*row["velocity_mps"]) - row["speed_mps"]) < .01, "inconsistent speed")
    # Horizontal speed only. A change in the ground slope adds a vertical component.
    for key in ("approach_velocity_mps", "velocity_mps"):
        require(math.hypot(*row[key][::2]) <= 7., "implausible foot speed")


def analyse(rows):
    require(len(rows) == 20, f"incomplete or duplicated survey, expected 20 poses, got {len(rows)}")
    first = rows[0]
    require(isinstance(first, dict) and first.get("direction") in ("outbound", "return"), "invalid direction")
    back = first["direction"] == "return"
    prefix = "reverse_" if back else ""
    triggers = TRIGGERS[::-1] if back else TRIGGERS
    plates = []
    for i, row in enumerate(rows):
        trigger = triggers[i // 2]
        name = f"{prefix}{('road', 'foundry')[i % 2]}_{trigger:03d}"
        try:
            validate(row)
            require(row["name"] == name and row["trigger_m"] == trigger, "wrong or missing plate")
            for key in ("direction", "build", "rendered", "pixels", "viewport", "settings"):
                require(row[key] == first[key], "changed " + key)
            # Triggers use a cottage detour and a 4 m arrival radius. The 372 m
            # trigger lies past the end of the canonical 368.26 m centre line.
            require(0 <= row["station_m"] <= 368.27 and abs(row["station_m"] - trigger) <= 9
                    and 0 <= row["offset_m"] <= 14, "off the survey route")
            if i:
                prev = rows[i-1]
                dt = row["world_s"] - prev["world_s"]
                require(row["elapsed_us"] > prev["elapsed_us"] and dt >= 0, "clock went backwards")
                travel = math.dist(row["player_m"][::2], prev["player_m"][::2])
                require(travel <= dt * 6.7 + 1, "impossible displacement for elapsed game time")
                if i % 2:
                    require(travel <= 1, "observer moved during inspection")
                else:
                    gain = (row["station_m"] - prev["station_m"]) * (-1 if back else 1)
                    require(gain > 0 and travel > 1, "no progress along the road")
            points = {k: project(row, point) for k, point in TARGETS.items()}
            tips = [points[k] for k in ("master", "short")]
            separation = math.dist(*(p["xy"] for p in tips)) if all(p["in_frame"] for p in tips) else None
            plates.append({"name": name, "station_m": row["station_m"], "points": points,
                           "tip_separation": separation})
        except (ValueError, KeyError, TypeError, OverflowError) as error:
            raise ValueError(f"{name}: {error}") from error
    return {"build": first["build"], "direction": first["direction"], "rendered": first["rendered"],
            "units": "pixels" if first["rendered"] else "viewport",
            "size": first["pixels"] if first["rendered"] else first["viewport"],
            "in_frame": {k: sum(p["points"][k]["in_frame"] for p in plates) for k in TARGETS},
            "plates": plates}


def pour_samples():
    """Designed fall line from foundry::relief before terrain triangulation.

    Each cross-section gets the same number of points, irrespective of width.
    The fraction in frame is neither an area estimate nor an occlusion test.
    """
    x, y, z = SITES["mould"]
    bx, by, bz = SITES["bell"]
    dx, dz = bx - x, bz - z
    run = math.hypot(dx, dz)
    for i in range(1000):
        t = i / 1000
        u = min(1., max(0., (t - .08) / .84))
        level = y + (by - y) * u * u * (3 - 2 * u)
        half = 2.28 + .38 * math.sin(t * 31) + .48 * math.cos(t * 16)
        for j in range(-12, 13):
            side = j * half / (12 * run)
            yield (x + dx * t - dz * side, level, z + dz * t + dx * side)


def add_pour(report, rows):
    """Compare the recorded aspect with a wide crop at the same camera pose."""
    samples = list(pour_samples())
    for row, plate in zip(rows, report["plates"]):
        if row["trigger_m"] not in (170, 208, 235, 256) or "road_" not in row["name"]:
            continue
        wide = dict(row, rendered=False, viewport=[1280, 720])
        plate["pour"] = {
            "samples": len(samples),
            "recorded": sum(project(row, p)["in_frame"] for p in samples),
            "wide_16_9": sum(project(wide, p)["in_frame"] for p in samples),
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", type=Path, nargs="+")
    parser.add_argument("--json", action="store_true", help="full coordinate report in JSON")
    parser.add_argument("--pour", action="store_true", help="sample the fall line in the approach frames")
    args = parser.parse_args(argv)
    surveys = []
    for path in args.logs:
        try:
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            report = analyse(rows)
            if args.pour:
                add_pour(report, rows)
            surveys.append(report)
        except (ValueError, OSError) as exc:
            print(f"{path}: {exc}", file=sys.stderr)
            return 1
    if args.json:
        print(json.dumps({"limits": LIMITS, "targets_m": TARGETS, "surveys": surveys}, allow_nan=False))
    else:
        print(LIMITS)
        for report in surveys:
            print(report["direction"], report["build"], report["units"], report["size"], report["in_frame"])
            for p in report["plates"]:
                gap = p["tip_separation"]
                points = [f"{k}=({v['xy'][0]:.1f},{v['xy'][1]:.1f})" for k, v in p["points"].items() if v["in_frame"]]
                if "pour" in p:
                    counts = p["pour"]
                    points.append("pour recorded={recorded}/{samples} wide={wide_16_9}/{samples}".format(**counts))
                print(p["name"], f"{p['station_m']:.1f}m", *points, f"gap={gap:.2f}" if gap is not None else "gap=—")
    return 0


if __name__ == "__main__":
    sys.exit(main())
