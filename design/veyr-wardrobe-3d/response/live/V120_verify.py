#!/usr/bin/env python3
"""Aggregate exact-source fail-closed verifier for isolated V120 evidence."""
from __future__ import annotations
import hashlib,json,subprocess,sys
from pathlib import Path
HEAD="4f632245ca5c8b34b76c283f2a8523125fcec7a1"; GLB="f16d746e7d05b8d2ca303214a6fd0ed6b411eabe491ab8c2d2a2eac007384287"; CONCEPT="c654f38b733be9c7f55677e601af58b874c1898acf2b34941b5157fd5aa2b7ee"
def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    if len(sys.argv)!=4: raise SystemExit("usage: V120_verify.py REPO_ROOT EVIDENCE_DIR OUTPUT_JSON")
    root,evidence,output=map(lambda value:Path(value).resolve(),sys.argv[1:]); failures=[]; checks=0
    def check(value,message):
        nonlocal checks; checks+=1
        if not value: failures.append(message)
    check(subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()==HEAD,"repository HEAD mismatch")
    glb=root/"design/veyr-wardrobe-3d/rigged/V120.glb"; concept=root/"design/veyr-wardrobe/images/skeld-watch/V120.png"
    check(sha256(glb)==GLB,"exact rigged GLB hash mismatch"); check(sha256(concept)==CONCEPT,"exact concept hash mismatch")
    ownership=json.loads((evidence/"V120_ownership.json").read_text()); action=json.loads((evidence/"V120_action.json").read_text()); lifecycle=json.loads((evidence/"V120_lifecycle.json").read_text()); visual=json.loads((evidence/"V120_visual.json").read_text()); review=json.loads((evidence/"V120_visual_review.json").read_text())
    check(ownership["source_head"]==HEAD and ownership["glb_sha256"]==GLB and ownership["concept_sha256"]==CONCEPT,"ownership binding mismatch")
    check(ownership["passed"] and not ownership["failures"],"ownership audit failed"); check(ownership["joint_count"]==47 and ownership["geometry_influencing_joint_count"]==35,"ownership counts changed")
    check(ownership["safe_unkeyed_geometry_joints"]==[] and len(ownership["zero_weight_joints"])==12,"ownership fail-closed inventory changed")
    check(all(len(row["keyed_clips"])==5 for row in ownership["joints"]),"a skin joint is not keyed in all five clips")
    point0=next(row for row in ownership["focus_point_joints"] if row["name"]=="point0.L")
    check(point0["weighted_vertex_influences"]==299 and point0["weighted_meshes"]==["Left point 0"] and len(point0["keyed_clips"])==5,"point0.L ownership changed")
    check(ownership["decision"]=="no live ownership accepted","ownership must fail closed")
    check(action["source_head"]==HEAD and action["glb_sha256"]==GLB,"action binding mismatch")
    check(action["clip"]=="action_V120_crosswind" and action["sample_rate_hz"]==60 and action["sample_count"]==103,"action sampling changed")
    check(action["named_section_count"]==41 and action["triangle_count"]==16950,"action geometry scope changed")
    check(action["moving_vs_all_pair_count"]==225 and action["pair_pose_bvh_checks"]==23175 and action["critical_pair_pose_checks"]==2678,"BVH check scope changed")
    check(action["critical_intersection_frame_total"]==0 and action["inner_flank_closure"]["maintained"],"critical contact or inner flank closure failed")
    check(action["sequential_outer_point_lift"] and [action["point_centroid_peak_lifts"][name]["frame"] for name in action["expected_sequential_order"]]==[18.5,21.0,25.0,25.5,29.5,33.0],"sequential point peaks changed")
    check(action["passed"] and not action["failures"] and action["live_owned_bones"]==0,"authored action audit failed or claimed live ownership")
    check(lifecycle["sha256"]==GLB and lifecycle["failures"]==0 and lifecycle["checks"]==106570,"Godot checks changed or failed")
    check(lifecycle["environmental_samples"]==1500 and lifecycle["crossfade_samples"]==1500,"Godot lifecycle sample counts changed")
    check(lifecycle["unsafe_control_animator_owned_point0_L_write_detected"] and lifecycle["live_owned_bones"]==0 and lifecycle["max_animator_owned_pose_mutation_m"]==0.0,"Godot collision guard/no-op failed")
    check(visual["glb_sha256"]==GLB and visual["same_source"] and visual["identical_authored_failclosed_pixels"] and not visual["live_pose"],"visual source or fail-closed label mismatch")
    check(not review["live_pose"] and len(review["review"])==3,"visual review label/findings changed")
    for name in ("V120_concept_comparison.jpg","V120_authored_motion_montage.jpg","rest-front.jpg","rest-quarter.jpg","rest-rear.jpg","crosswind-front-authored.jpg","crosswind-front-failclosed.jpg","crosswind-quarter.jpg","crosswind-points-close.jpg"):
        path=evidence/name; check(path.is_file() and 0<path.stat().st_size<1_000_000,f"missing, empty, or oversized visual: {name}")
    for name,token in (("V120_validate_rig.log","1 passed, 0 failed"),("V120_rig_smoke.log","Checked 1 files. Failures: 0")):
        check(token in (evidence/name).read_text(),f"required tool log did not pass: {name}")
    result={"id":"V120","source_head":HEAD,"glb_sha256":GLB,"concept_sha256":CONCEPT,"checks":checks,"failures":failures,"passed":not failures,"decision":"no live ownership accepted","count_advanced":False,"scope":"Reproducible exact-source negative ownership result; not live-response, hardware, continuous-collision, distance, portrait, registry, crowd, source-repair, or global acceptance."}
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2)); return 0 if not failures else 1
if __name__=="__main__": raise SystemExit(main())
