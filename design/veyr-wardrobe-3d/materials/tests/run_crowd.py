"""Reproduce the CPU cohort measurements or collect a distinct renderer report."""
from pathlib import Path
import argparse, hashlib, json, os, platform, re, subprocess, time

HERE = Path(__file__).resolve().parent
MATERIALS = HERE.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(command):
    peak_kib = 0
    start = time.monotonic()
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    status = Path("/proc") / str(proc.pid) / "status"
    try:
        while True:
            if platform.system() == "Linux":
                try:
                    fields = re.findall(r"^Vm(?:RSS|HWM):\s+(\d+)", status.read_text(), re.M)
                    peak_kib = max([peak_kib] + [int(value) for value in fields])
                except (FileNotFoundError, ProcessLookupError, PermissionError):
                    pass
                if peak_kib > 2800000:
                    raise SystemExit("Stopped for host memory limit")
            if time.monotonic() - start > 900:
                raise SystemExit("Crowd benchmark exceeded 900 seconds")
            try:
                output = proc.communicate(timeout=0.1)[0]
                break
            except subprocess.TimeoutExpired:
                continue
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    return proc.returncode, output, peak_kib


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rigged", type=Path, default=MATERIALS.parent / "rigged")
    cli.add_argument("--out", type=Path)
    cli.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    cli.add_argument("--render", action="store_true", help="Use a real display and record renderer counters")
    cli.add_argument("--rendering-method", help="Optional Godot rendering-method argument for --render")
    args = cli.parse_args()
    if args.rendering_method and not args.render:
        cli.error("--rendering-method requires --render")
    files = sorted(args.rigged.glob("*.glb"))
    if len(files) != 213:
        raise SystemExit("Expected 213 close rigs")
    inputs = [MATERIALS / "skin_batch.gd", MATERIALS / "library.gd",
              MATERIALS / "wardrobe_material.gdshader", MATERIALS / "profiles.json",
              HERE / "crowd_benchmark.gd", HERE / "run_crowd.py",
              *sorted((MATERIALS / "bindings").glob("close-*.json")),
              *sorted((MATERIALS / "maps").glob("*.png"))]
    hashes = {str(f.relative_to(MATERIALS)): digest(f) for f in inputs}
    mode = "render" if args.render else "cpu"
    options = ["--disable-vsync"] if args.render else ["--headless", "--fixed-fps", "60"]
    if args.rendering_method:
        options += ["--rendering-method", args.rendering_method]
    code, output, peak = measure([args.godot, *options, "--script", str(HERE / "crowd_benchmark.gd"),
                                  "--", str(args.rigged.resolve()), "--" + mode])
    reports = [json.loads(x.removeprefix("CROWD_RESULT ")) for x in output.splitlines() if x.startswith("CROWD_RESULT ")]
    errors = re.findall(r"(?m)^\s*(?:SCRIPT ERROR|ERROR|FAIL|Parse Error|SHADER ERROR):?.*$", output)
    if code or errors or len(reports) != 1:
        raise SystemExit(output[:10000])
    report = reports[0]
    cases = report["cases"]
    if (len(cases) != 6 or {(x["actors"], x["mode"]) for x in cases} !=
            {(n, m) for n in (30, 100, 213) for m in ("original", "merged")} or
            set(report["cohort_order"]) != {f.stem for f in files}):
        raise SystemExit("Unexpected cohort coverage")
    for row in cases:
        observed = row["manual_animation_cpu_wall_ms"]
        if (row["motion_checked"] != row["actors"] or observed["samples"] != 180 or
                not 0 < observed["p50"] <= observed["p95"] <= observed["max"]):
            raise SystemExit("Unexpected motion or timing result")
        if args.render != ("frame_interval_ms" in row and "renderer_draw_calls" in row):
            raise SystemExit("Renderer scope mismatch")
    if any(digest(f) != hashes[str(f.relative_to(MATERIALS))] for f in inputs):
        raise SystemExit("Scripts or bindings changed during run")
    report["input_sha256"] = hashes
    report["host"] = {"os": platform.system(), "machine": platform.machine(), "logical_cpus": os.cpu_count()}
    if platform.system() == "Linux":
        models = re.findall(r"(?m)^model name\s*:\s*(.+)", Path("/proc/cpuinfo").read_text())
        if models:
            report["host"]["cpu"] = models[0]
    if peak:
        report["observed_process_peak_rss_kib"] = peak
    report["caveat"] = ("One run on a shared host. CPU-region percentiles include scheduler delays. "
                        "A renderer frame interval includes presentation and scheduling. No isolated GPU time.")
    target = args.out or MATERIALS / "evidence" / ("crowd-" + mode + ".json")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(cases, indent=2))
    print("Observed process peak RSS KiB:", peak or "unavailable")


if __name__ == "__main__":
    run()
