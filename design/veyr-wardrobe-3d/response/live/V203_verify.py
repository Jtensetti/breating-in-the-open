"""Fail-closed verifier for the compact V203 response evidence."""
from pathlib import Path
import hashlib,json,sys
root=Path(__file__).resolve().parent; ev=root/"V203-evidence"
def load(name):return json.loads((ev/name).read_text())
clean=load("V203-audit-control8.json"); c12=load("V203-audit-control12.json"); c24=load("V203-audit-overdrive.json"); action=load("V203-action.json"); review=load("V203-visual-review.json")
introduced=lambda d:sum(v["introduced"] for v in d["pairs"].values())
assert clean["sha256"]==c12["sha256"]==c24["sha256"]=="0f2fc7af48306280296225c859f2d543ce2d8d0a7159258de98f8487facb7986"
assert introduced(clean)==0 and introduced(c12)==8 and introduced(c24)==67
assert clean["poses"]==c12["poses"]==c24["poses"]==809 and clean["section_pairs"]==71
assert min(v["peak_mm"] for v in clean["moving_sections"].values())>35
assert action["ownership"]["max_protected_transform_component_delta"]==0
assert min(action["vertical_clearance_mm"].values())>160 and review["decision"]=="partial"
for name in ["V203-authored-live.png","V203-concept-comparison.jpg"]:assert (ev/name).stat().st_size>10000
print(json.dumps({"id":"V203","decision":"partial","clean_calibration_contacts":0,"negative_12_contacts":8,"negative_24_contacts":67,"action_protected_delta":0.0},indent=2))
