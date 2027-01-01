"""Package retained V124 evidence and bind it to exact read-only inputs."""
from pathlib import Path
import hashlib,json,shutil,sys
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
WORK=Path(sys.argv[1])
OUT=BASE/"V124-evidence"
OUT.mkdir(parents=True,exist_ok=True)
copies={
    WORK/"final-audit-gust.json":"V124_audit_gust.json",
    WORK/"final-audit-reverse.json":"V124_audit_reverse.json",
    WORK/"final-audit-still.json":"V124_audit_still.json",
    WORK/"final-audit-unguarded.json":"V124_audit_unguarded.json",
    WORK/"final-audit-overdrive.json":"V124_audit_overdrive.json",
    WORK/"final-lifecycle.json":"V124_lifecycle.json",
    WORK/"final-action.json":"V124_action.json",
    WORK/"final-visual"/"V124_visual_pose.json":"V124_visual_pose.json",
    WORK/"final-comparison"/"V124_authored_live_montage.jpg":"V124_authored_live_montage.jpg",
    WORK/"final-comparison"/"V124_concept_comparison.jpg":"V124_concept_comparison.jpg",
    WORK/"final-comparison"/"V124_visual_review.json":"V124_visual_review.json",
}
for p in (WORK/"final-visual").glob("*.jpg"):
    copies[p]="V124_"+p.name.lower().replace("-","_")
for source,name in copies.items():
    if not source.is_file():raise FileNotFoundError(source)
    shutil.copyfile(source,OUT/name)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
input_names=[
 "design/veyr-wardrobe-3d/rigged/V124.glb",
 "design/veyr-wardrobe-3d/src/v124.py",
 "design/veyr-wardrobe/plates/V124.md",
 "design/veyr-wardrobe/images/skeld-watch/V124.png",
 "design/veyr-wardrobe-3d/production/poses/V124.json",
 "design/veyr-wardrobe-3d/production/poses/V124.png",
 "design/veyr-wardrobe-3d/materials/profiles.json",
 "design/veyr-wardrobe-3d/response/live/wardrobe_live_layer.gd",
]
inputs={n:{"bytes":(ROOT/n).stat().st_size,"sha256":sha(ROOT/n)} for n in input_names}
(OUT/"V124_source_proof.json").write_text(json.dumps({
 "id":"V124","source_head":"ab1c10284d62625e7b0269adbfca33ebc8e1c482",
 "inputs":inputs,"tools":{"blender":"4.3.2","godot":"4.8.stable.official.6b1d9928d"},
 "preservation":"All inputs were read only. No GLB, blend, LOD, material, portrait, production status, registry, shared helper, client, Git branch, commit or remote was changed."
},indent=2)+"\n")
ladder=[]
for degrees,tag in [(0.18,""),(0.30,"amp030-"),(1.0,"amp100-"),(3.0,"amp300-"),(5.0,"amp500-"),(7.5,"amp750-"),(10.0,"amp1000-")]:
    if degrees==0.18:
        paths=[WORK/"audit-gust.json",WORK/"audit-reverse.json"]
    else:
        paths=[WORK/f"{tag}audit-gust.json",WORK/f"{tag}audit-reverse.json"]
    rows=[json.loads(p.read_text()) for p in paths]
    ladder.append({"limit_degrees":degrees,"peak_mm":max(max(v["peak_mm"] for v in r["moving_sections"].values()) for r in rows),
                   "guard_backoffs":sum(r["backoffs"] for r in rows),
                   "introduced_named_pair_poses":sum(sum(v["introduced"] for v in r["pairs"].values()) for r in rows)})
over=json.loads((WORK/"final-audit-overdrive.json").read_text())
(OUT/"V124_amplitude_ladder.json").write_text(json.dumps({
 "id":"V124","accepted_limit_degrees":5.0,"selection":"Largest tested normal amplitude with zero guard backoffs and zero introduced named-pair contacts in gust and reverse.",
 "tests":ladder,"negative_control":{"limit_degrees":25.0,"peak_mm":max(v["peak_mm"] for v in over["moving_sections"].values()),"changed_intersecting_triangle_pair_poses":sum(v["changed_triangle_pairs"] for v in over["pairs"].values()),"audit_expected_exit":1}
},indent=2)+"\n")
life=json.loads((OUT/"V124_lifecycle.json").read_text())
(OUT/"V124_rejected_candidates.json").write_text(json.dumps({
 "id":"V124","forced_guard_cases":life["forced_guard_cases"],"forced_guard_rejections":life["forced_guard_rejections"],
 "amplitude_rejections":{"7.5_deg_reverse_backoffs":3,"10_deg_reverse_backoffs":9},
 "negative_control":"25 degree unguarded overdrive; audit intentionally exits 1 after recording 705 changed intersecting attachment triangle-pair poses."
},indent=2)+"\n")
(OUT/"V124_commands.txt").write_text("""# Working tree HEAD ab1c10284d62625e7b0269adbfca33ebc8e1c482
godot --headless --path . --script design/veyr-wardrobe-3d/response/live/V124_weather_stress.gd -- design/veyr-wardrobe-3d/rigged/V124.glb /tmp/V124-fit/final-SCENARIO SCENARIO
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P design/veyr-wardrobe-3d/response/live/V124_audit_weather.py -- /tmp/V124-fit/final-SCENARIO.json /tmp/V124-fit/final-audit-SCENARIO.json
# overdrive is required to exit 1 after writing its JSON report
godot --headless --path . --script design/veyr-wardrobe-3d/response/live/V124_test_lifecycle.gd -- design/veyr-wardrobe-3d/rigged/V124.glb /tmp/V124-fit/final-lifecycle.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P design/veyr-wardrobe-3d/response/live/V124_measure_action.py -- /tmp/V124-fit/final-gust.json design/veyr-wardrobe-3d/production/poses/V124.json /tmp/V124-fit/final-action.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P design/veyr-wardrobe-3d/response/live/V124_visual.py -- /tmp/V124-fit/final-gust.json /tmp/V124-fit/final-visual
python3 design/veyr-wardrobe-3d/response/live/V124_make_comparison.py /tmp/V124-fit/final-visual design/veyr-wardrobe/images/skeld-watch/V124.png /tmp/V124-fit/final-comparison
python3 design/veyr-wardrobe-3d/response/live/V124_verify.py
python3 design/veyr-wardrobe-3d/response/live/V124_build_manifest.py
""")
print("packaged",len(copies),"artifacts")

