"""Exact-topology 60 Hz ascent/action measurements for V111 authored/live pairs."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

def near(a,b):return float(cKDTree(b).query(a)[0].min()*1000)
def phase_gap(A,B):
    out=[]
    for candidate in (0,1):
        x=np.asarray([near(A[2*f+candidate],B[2*f+candidate]) for f in range(A.shape[0]//2)])
        out.append({"minimum_mm":float(x.min()),"minimum_frame_60hz":int(x.argmin()),"maximum_mm":float(x.max())})
    return {"authored":out[0],"live":out[1]}

def main():
    capture,pose_source,output=map(Path,sys.argv[sys.argv.index("--")+1:]);d=json.loads(capture.read_text());source=json.loads(pose_source.read_text());samples=d["samples"]
    action=[i for i,r in enumerate(samples) if r[0]=="action_V111_sample_current"];assert len(action)==129
    ids={b["index"]:i for i,b in enumerate(d["bones"])};names={b["name"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(capture.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4);poses=np.ravel([[i*2,i*2+1] for i in action])
    needed=["Topknot","Left feelers","Right feelers","Altimeter","Combed hair","Crown","Vented stock","Wing sockets","Field jacket","Left chart pouch","Shoulders and continuous sleeves","Left long wing","Left lesser wing","Right long wing","Right lesser wing"]
    geo={n:worldskin(d["meshes"][n],ids,tf[poses])[0] for n in needed}
    moving=["Topknot","Left feelers","Right feelers"];wings=["Left long wing","Left lesser wing","Right long wing","Right lesser wing"]
    clearance={}
    for a,b in [(m,t) for m in moving for t in ["Altimeter","Combed hair","Crown","Vented stock","Wing sockets"]+wings]:clearance[a+" / "+b]=phase_gap(geo[a],geo[b])
    wing_gaps={}
    for w in wings:
        for t in ["Vented stock","Field jacket","Left chart pouch","Shoulders and continuous sleeves"]:wing_gaps[w+" / "+t]=phase_gap(geo[w],geo[t])
    for i,a in enumerate(wings):
        for b in wings[i+1:]:wing_gaps[a+" / "+b]=phase_gap(geo[a],geo[b])
    span=[]
    for candidate in (0,1):
        x=[]
        for f in range(129):
            v=np.concatenate([geo[w][2*f+candidate] for w in wings]);x.append((v[:,0].max()-v[:,0].min())*1000)
        span.append({"minimum_mm":float(np.min(x)),"maximum_mm":float(np.max(x)),"maximum_frame_60hz":int(np.argmax(x))})
    hips=tf[np.asarray(action)*2,names["hips"],:,3];ascent=(hips[:,1]-hips[0,1])*1000
    action_owned=["Altimeter","Vented stock","Wing sockets","Field jacket","Left chart pouch","Shoulders and continuous sleeves"]+wings
    max_owned=max(float(np.linalg.norm(geo[n][::2]-geo[n][1::2],axis=2).max()*1000) for n in action_owned)
    live_delta={n:float(np.linalg.norm(geo[n][::2]-geo[n][1::2],axis=2).max()*1000) for n in moving}
    src=source["action_V111_sample_current"]["work_check"]["ranges"]
    report={"id":"V111","title":"The Air Surveyor","sha256":d["sha"],"clip":"action_V111_sample_current","capture_frames_60hz":129,"source_pose_report_sha256":hashlib.sha256(pose_source.read_bytes()).hexdigest(),"ascent":{"hips_vertical_displacement_range_mm":[float(ascent.min()),float(ascent.max())],"peak_frame_60hz":int(ascent.argmax())},"wing_span":{"captured": {"authored":span[0],"live":span[1]},"source_30hz_range_mm":src["span_mm"]},"live_section_peak_delta_mm":live_delta,"clearance":clearance,"wing_action_clearance":wing_gaps,"ownership":{"live":"crest, feel.L, feel.R only","animator":"all four wing chains/roots, back sockets, collar, instrument, jacket, sleeves, pouch and body action","max_animator_owned_vertex_delta_mm":max_owned},"source_checks":{"pouch_gap_mm":src["pouch_gap_mm"],"collar_gap_mm":src["collar_gap_mm"],"skin_gap_mm":src["skin_gap_mm"],"pouch_depth_mm":src["pouch_depth_mm"]},"scope":"Discrete exact-topology 60 Hz measurement. Wing socket junctions are intentional authored attachments; no force, alpha-order, or continuous collision claim."}
    assert max_owned<0.0001;output.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps({"ascent_mm":report["ascent"],"span_mm":span,"live_delta_mm":live_delta,"animator_owned_delta_mm":max_owned},indent=2))
if __name__=="__main__":main()
