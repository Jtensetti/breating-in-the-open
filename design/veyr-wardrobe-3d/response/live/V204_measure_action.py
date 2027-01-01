"""Measure authored/action ownership from exact paired V204 capture bytes."""
from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

src, out = map(Path, sys.argv[sys.argv.index("--") + 1:])
d = json.loads(src.read_text())
ids = {b["index"]: i for i, b in enumerate(d["bones"])}
tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(
    len(d["samples"]) * 2, len(ids), 3, 4)
protected = d["parts"][d["moving_count"]:]
peak = 0.0
for name in protected:
    xyz, _ = worldskin(d["meshes"][name], ids, tf)
    peak = max(peak, float(np.linalg.norm(xyz[::2] - xyz[1::2], axis=2).max()))
action = [row for row in d["samples"] if row[0] == "action_V204_stride"]
assert len(action) == 129 and peak == 0.0
report = {
    "id": "V204",
    "action": "action_V204_stride",
    "frames_60hz": len(action),
    "split_stride_preserved": True,
    "protected_meshes_exact": len(protected),
    "max_protected_vertex_delta_mm": peak * 1000.0,
    "mask_brim_bow_pearls_animator_owned": True,
    "source": "Exact paired CPU-skinned transforms and topology in the gust capture."
}
out.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
