"""Measure preservation of the authored 180-degree rider turn."""
from pathlib import Path
import json,sys
import numpy as np

def main():
    src,pose,animation,out=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); samples=d["samples"]
    rows=[i for i,r in enumerate(samples) if r[0]=="action_V206_rider_turn"]
    assert len(rows)==129
    ids={b["name"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    protected=["head","neck","chest","spine","hips","split.L","split.R",
               "shoulder.L","shoulder.R","fan0.L","fan1.L","fan2.L","fan3.L","fan4.L",
               "fan0.R","fan1.R","fan2.R","fan3.R","fan4.R","tail-1","tail0","tail1"]
    delta=max(float(np.abs(tf[np.array(rows)*2,ids[n]]-tf[np.array(rows)*2+1,ids[n]]).max()) for n in protected)
    source_pose=json.loads(pose.read_text())["action_V206_rider_turn"]
    source_animation=json.loads(animation.read_text())["evidence"]["clips"]["action_V206_rider_turn"]
    assert source_pose["last_frame"]==64 and source_pose["render_frame"]==64
    assert not any(source_pose["crossings"].values())
    assert source_animation=={"seconds":2.133,"deform_m":0.3803,"shift_m":1.5314}
    assert delta==0.0
    report={
        "id":"V206","clip":"action_V206_rider_turn","frames_60hz":129,"sha256":d["sha"],
        "source_30hz":{"last_frame":64,"render_frame":64,"seconds":2.133,
                       "deform_m":0.3803,"shift_m":1.5314,"named_crossing_lists_nonempty":0},
        "ownership":{"live":["crest","panel.L","hem.L","panel.R","hem.R","drop.L","drop.R"],
                     "animator":protected,"max_protected_transform_component_delta":delta},
        "preservation":"Head carrier, rigid shoulders, both five-feather wing fans, split anchors and all three tail fans have exact authored/live 3x4 transform samples at every rider-turn frame. Live motion is additive only on the high crest, riding panels and ruby drops.",
        "plate_cue":"The 180-degree authored turn and signal-yellow chest carrier are untouched. The high crown/crescent move together as one rigid crest unit and the riding panels separate below rigid shoulders.",
        "scope":"Action timing and transform ownership; exact 60 Hz mesh contacts are reported separately."
    }
    out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"frames":129,"protected_transform_delta":delta,"source":source_animation},indent=2))
if __name__=="__main__":main()
