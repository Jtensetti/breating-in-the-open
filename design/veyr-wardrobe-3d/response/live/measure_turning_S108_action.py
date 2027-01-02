"""Measure S108 snow-turn guide-light coherence and shortened stride."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
from audit_hair_stress import worldskin
EXPECTED="b2ef14d2d88323b1a02150f7dbce3017808f0508bf7bd52ddfb7dd921af990d7"
def framed(v,s,idx,fn):
 j=int(fn(v)); row=s[int(idx[j])]
 return {"value_mm":round(float(v[j]),6),"frame":int(row[1]),"state":int(row[2])}
def main():
 src,dst=map(Path,sys.argv[1:]);d=json.loads(src.read_text())
 assert d["id"]=="S108" and d["sha"]==EXPECTED and d["hz"]==60
 ids={b["index"]:i for i,b in enumerate(d["bones"])}
 tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)
 action=np.array([i for i,r in enumerate(d["samples"]) if r[0]=="action_S108_snow"]);assert len(action)==129
 names=["Amber strips","Cyan guidance","Left dress panel","Right dress panel","Left hem plate","Right hem plate","Left boot","Right boot"]
 geo={n:worldskin(d["meshes"][n],ids,tf)[0] for n in names};auth=action*2;live=auth+1
 amber=geo["Amber strips"];shell=np.concatenate([geo[n] for n in names[2:6]],axis=1)
 gap=lambda frames:np.array([cKDTree(shell[f]).query(amber[f])[0].min()*1000 for f in frames])
 ag,lg=gap(auth),gap(live);align=np.abs(lg-ag)
 cyan=np.linalg.norm(geo["Cyan guidance"][live]-geo["Cyan guidance"][auth],axis=2).max(1)*1000
 ad=np.linalg.norm(amber[live]-amber[auth],axis=2).max(1)*1000
 centres={n:geo[n][auth].mean(1) for n in names[-2:]}
 paths={n:np.linalg.norm(v[1:]-v[:-1],axis=1).sum()*1000 for n,v in centres.items()}
 stance=np.linalg.norm(centres[names[-2]]-centres[names[-1]],axis=1)*1000
 mats={}
 for n in names[:2]:
  mats[n]=[{k:m.get(k) for k in ("emission_enabled","emission","emission_energy")} for m in [s.get("material",{}) for s in d["meshes"][n]["surfaces"]]]
 result={"id":"S108","sha256":d["sha"],"clip":"action_S108_snow","hz":60,"frames":len(action),
  "guide_light_meshes":{"amber_vertex_count":int(amber.shape[1]),"cyan_vertex_count":int(geo["Cyan guidance"].shape[1]),"materials":mats},
  "shell_alignment":{"minimum_authored_amber_to_shell_gap":framed(ag,d["samples"],action,np.argmin),"minimum_live_amber_to_shell_gap":framed(lg,d["samples"],action,np.argmin),"maximum_live_change_in_nearest_gap":framed(align,d["samples"],action,np.argmax),"maximum_amber_live_displacement":framed(ad,d["samples"],action,np.argmax),"maximum_animator_owned_cyan_displacement":framed(cyan,d["samples"],action,np.argmax)},
  "short_stride_proxy":{"left_boot_centroid_path_mm":round(float(paths[names[-2]]),6),"right_boot_centroid_path_mm":round(float(paths[names[-1]]),6),"stance_width_range_mm":round(float(np.ptp(stance)),6)},
  "limits":["Nearest-vertex shell alignment is a discrete proxy, not a seam or continuous-collision proof.","Boot-centroid paths do not prove foot planting or gameplay displacement.","Imported emissive fields do not establish GPU brightness, bloom or all-exposure visibility."]}
 assert cyan.max()==0.0 and ad.max()==0.0 and align.max()<0.001
 dst.write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result,indent=2))
if __name__=="__main__":main()
