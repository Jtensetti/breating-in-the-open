"""Measure S106's authored braking spread, level cases and tail clearance."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin
SHA="01f3c4bad652654507ec13b8903eeb46d5fce18a81f94beb58a5bf30fb00ccb3"

def framed(values,samples,indices,fn):
 i=int(fn(values));return {"frame":int(samples[int(indices[i])][1]),"value_mm":float(values[i])}
def nearest(a,b):
 return np.array([cKDTree(y).query(x)[0].min()*1000 for x,y in zip(a,b)])
def main():
 src,dst=map(Path,sys.argv[1:]);d=json.loads(src.read_text());assert d["id"]=="S106" and d["sha"]==SHA
 ids={b["index"]:i for i,b in enumerate(d["bones"])}
 tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)
 action=np.asarray([i for i,row in enumerate(d["samples"]) if row[0]=="action_S106_braking_stroke"])
 authored=action*2;live=authored+1
 left_names=[f"Left fan {i}" for i in range(5)]+["Left coverts"]
 right_names=[f"Right fan {i}" for i in range(5)]+["Right coverts"]
 names=["Left rescue case","Right rescue case","Tail fan 0","Tail fan 1","Tail fan -1","Crown feathers"]+left_names+right_names
 geo={n:worldskin(d["meshes"][n],ids,tf)[0] for n in names}
 left=np.concatenate([geo[n][authored] for n in left_names],axis=1)
 right=np.concatenate([geo[n][authored] for n in right_names],axis=1)
 wings=np.concatenate([left,right],axis=1)
 span=(wings[:,:,0].max(1)-wings[:,:,0].min(1))*1000
 left_case=geo["Left rescue case"][authored];right_case=geo["Right rescue case"][authored]
 level=np.abs(left_case.mean(1)[:,1]-right_case.mean(1)[:,1])*1000
 tail=np.concatenate([geo[n][authored] for n in ["Tail fan 0","Tail fan 1","Tail fan -1"]],axis=1)
 left_gap=nearest(left_case,tail);right_gap=nearest(right_case,tail)
 nonowned=left_names+right_names+["Left rescue case","Right rescue case","Tail fan 0","Tail fan 1","Tail fan -1"]
 deltas={n:float(np.linalg.norm(geo[n][live]-geo[n][authored],axis=2).max()*1000) for n in nonowned}
 crest=float(np.linalg.norm(geo["Crown feathers"][live]-geo["Crown feathers"][authored],axis=2).max()*1000)
 glow={}
 for n in ["Cyan rescue lights","Left Cyan rescue lights","Right Cyan rescue lights"]:
  mats=[s["material"] for s in d["meshes"][n]["surfaces"]]
  glow[n]={"emission_enabled":all(bool(m.get("emission_enabled")) for m in mats),"emission_rgb":[m.get("emission") for m in mats]}
 result={
  "id":"S106","source_sha256":d["sha"],"clip":"action_S106_braking_stroke","frames":len(action),"sample_rate_hz":60,
  "authored_braking":{"minimum_wing_span":framed(span,d["samples"],action,np.argmin),"maximum_wing_span":framed(span,d["samples"],action,np.argmax),"wing_span_excursion_mm":float(np.ptp(span))},
  "level_cases":{"maximum_left_right_centroid_height_difference":framed(level,d["samples"],action,np.argmax),"minimum_left_case_to_tail_fan_gap":framed(left_gap,d["samples"],action,np.argmin),"minimum_right_case_to_tail_fan_gap":framed(right_gap,d["samples"],action,np.argmin)},
  "ownership":{"animator_owned_meshes":nonowned,"maximum_authored_to_live_displacement_mm":deltas,"all_exact":all(v==0.0 for v in deltas.values()),"crest_live_peak_mm":crest},
  "rescue_light_materials":glow,
  "limits":["Wing span, case-level difference and nearest-vertex gaps are discrete geometric proxies, not aerodynamic force or continuous collision.","The named cyan sections retain imported emissive material data; this does not establish GPU brightness, bloom or visibility under every camera and exposure.","All wing, tail and case joints remain animator-owned; only the crest receives bounded additive response."]}
 assert result["authored_braking"]["wing_span_excursion_mm"]>100
 assert result["level_cases"]["maximum_left_right_centroid_height_difference"]["value_mm"]<2
 assert min(left_gap.min(),right_gap.min())>0
 assert result["ownership"]["all_exact"] and crest>0.1
 assert all(v["emission_enabled"] for v in glow.values())
 dst.write_text(json.dumps(result,indent=2)+"\n")
if __name__=="__main__":main()
