"""Measure V109's decisive action reads on actual 60 Hz action frames.

This is discrete CPU-skinned evidence. The cable is the analytic cylindrical
support reconstructed from the checked V109 cable close-up/work-check, never
the flat y=0 floor. It is not a continuous-collision or hardware-render test.
"""
from pathlib import Path
import json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def homogeneous(mats):
    out=np.tile(np.eye(4,dtype=np.float64),(len(mats),1,1))
    out[:,:3,:]=mats
    return out

def nearest_surface_distances(vertices,faces,queries):
    result=np.empty((len(vertices),len(queries[0])),dtype=np.float64)
    for frame,(surface,points) in enumerate(zip(vertices,queries)):
        bvh=tree(surface,faces)
        result[frame]=[bvh.find_nearest(tuple(point))[3] for point in points]
    return result

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    data=json.loads(src.read_text());samples=data["samples"]
    rows=[i for i,row in enumerate(samples) if row[0]=="action_V109_cable_step"]
    assert len(rows)==129 and rows==list(range(rows[0],rows[0]+129))
    bone_rows={b["index"]:i for i,b in enumerate(data["bones"])}
    bone_names={b["name"]:i for i,b in enumerate(data["bones"])}
    transforms=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(bone_rows),3,4)
    authored=transforms[np.asarray(rows)*2]
    candidate=transforms[np.asarray(rows)*2+1]
    def geometry(name,poses):return worldskin(data["meshes"][name],bone_rows,poses)
    tattoo,tattoo_faces=geometry("Reed tattoos",authored)
    skin,skin_faces=geometry("Jacket body",authored)
    harness,_=geometry("Harness",authored)
    tattoo_live,_=geometry("Reed tattoos",candidate)
    skin_live,_=geometry("Jacket body",candidate)
    harness_live,_=geometry("Harness",candidate)
    tattoo_skin=nearest_surface_distances(skin,skin_faces,tattoo)
    tattoo_median=np.median(tattoo_skin,axis=1)
    # A stable initial tattoo-to-skin vertex pairing supplements the surface
    # distance with a tangentially sensitive, topology-repeatable metric.
    from scipy.spatial import cKDTree
    initial_distance,initial_index=cKDTree(skin[0]).query(tattoo[0])
    fixed_pair=np.linalg.norm(tattoo-skin[:,initial_index],axis=2)
    harness_initial,harness_index=cKDTree(tattoo[0]).query(harness[0])
    harness_pair=np.linalg.norm(harness-tattoo[:,harness_index],axis=2)
    chest=homogeneous(authored[:,bone_names["chest"]])
    harness_bone=homogeneous(authored[:,bone_names["harness"]])
    relative=np.linalg.inv(chest)@harness_bone
    rotation=relative[:,:3,:3]@relative[0,:3,:3].T
    harness_angles=np.degrees(np.arccos(np.clip((np.trace(rotation,axis1=1,axis2=2)-1.0)*0.5,-1.0,1.0)))
    harness_translation=np.linalg.norm(relative[:,:3,3]-relative[0,:3,3],axis=1)
    claws={};shoes={};claws_live={}
    for side in ["Left","Right"]:
        claws[side]=geometry(side+" claws",authored)[0]
        claws_live[side]=geometry(side+" claws",candidate)[0]
        shoes[side]=geometry(side+" shoe",authored)[0]
    # The checked cable evidence fixes a +X axis 12.06 mm above the planted
    # hook low point at z=0.220 m. Radius is solved from the recorded 0.34 mm
    # hook gap on frame zero. This is a cable cylinder, not y=0 floor contact.
    planted_hook_low=float(min(claws["Left"][0,:,1].min(),claws["Right"][0,:,1].min()))
    axis_y=planted_hook_low+0.01206;axis_z=0.220
    radial0=np.sqrt((claws["Left"][0,:,1]-axis_y)**2+(claws["Left"][0,:,2]-axis_z)**2)
    radius=float(radial0.min()-0.00034)
    support_gaps=[];support_side=[];other_gaps=[];transfer_side=[];transfer=0
    all_gaps={"Left":[],"Right":[]}
    for frame in range(129):
        sole_y=[float(shoes[side][frame,:,1].min()) for side in ["Left","Right"]]
        chosen=int(np.argmin(sole_y))
        if sole_y[0]>sole_y[1]+0.001:transfer=1
        elif sole_y[1]>sole_y[0]+0.001:transfer=0
        transfer_side.append(transfer)
        support_side.append(["Left","Right"][chosen])
        gaps=[]
        for side in ["Left","Right"]:
            points=claws[side][frame]
            radial=np.sqrt((points[:,1]-axis_y)**2+(points[:,2]-axis_z)**2)
            gaps.append(float((radial-radius).min()))
            all_gaps[side].append(gaps[-1])
        support_gaps.append(gaps[chosen]);other_gaps.append(gaps[1-chosen])
    support_gaps=np.asarray(support_gaps);other_gaps=np.asarray(other_gaps)
    all_gaps={side:np.asarray(values) for side,values in all_gaps.items()}
    inactive_penetration={}
    for side_index,side in enumerate(["Left","Right"]):
        frames=[i for i,gap in enumerate(all_gaps[side]) if gap<0 and support_side[i]!=side]
        ranges=[]
        for frame in frames:
            if not ranges or frame>ranges[-1][1]+1:ranges.append([frame,frame])
            else:ranges[-1][1]=frame
        inactive_penetration[side]={"frames":frames,"frame_ranges":ranges,"count":len(frames),
            "maximum_depth_m":float(max([-all_gaps[side][i] for i in frames],default=0.0))}
    inactive_total=sum(row["count"] for row in inactive_penetration.values())
    hips_x=authored[:,bone_names["hips"],0,3]
    protected={
        "tattoo_max_live_delta_m":float(np.linalg.norm(tattoo_live-tattoo,axis=2).max()),
        "skin_max_live_delta_m":float(np.linalg.norm(skin_live-skin,axis=2).max()),
        "harness_max_live_delta_m":float(np.linalg.norm(harness_live-harness,axis=2).max()),
        "left_claw_max_live_delta_m":float(np.linalg.norm(claws_live["Left"]-claws["Left"],axis=2).max()),
        "right_claw_max_live_delta_m":float(np.linalg.norm(claws_live["Right"]-claws["Right"],axis=2).max())}
    report={
        "id":"V109","sha256":data["sha"],"clip":"action_V109_cable_step","hz":60,"frames":129,
        "scope":"Discrete CPU-skinned authored/live pairs; no continuous collision, cloth, or hardware-render claim.",
        "tattoo_skin":{
            "live_response_induced_drift_m":protected["tattoo_max_live_delta_m"],
            "nearest_surface_median_range_m":[float(tattoo_median.min()),float(tattoo_median.max())],
            "nearest_surface_median_span_m":float(tattoo_median.max()-tattoo_median.min()),
            "fixed_vertex_pair_max_change_m":float(np.abs(fixed_pair-initial_distance).max()),
            "fixed_vertex_pair_median_change_max_m":float(np.abs(np.median(fixed_pair,axis=1)-np.median(initial_distance)).max()),
            "interpretation":"The live layer does not own tattoo or skin. Median tattoo-to-skin attachment remains stable while the authored harness moves tangentially."},
        "harness_relation":{
            "relative_chest_rotation_range_deg":[float(harness_angles.min()),float(harness_angles.max())],
            "relative_chest_translation_max_m":float(harness_translation.max()),
            "fixed_harness_to_tattoo_pair_median_range_m":[float(np.median(harness_pair,axis=1).min()),float(np.median(harness_pair,axis=1).max())],
            "fixed_harness_to_tattoo_pair_max_change_m":float(np.abs(harness_pair-harness_initial).max()),
            "interpretation":"The authored harness relation changes across the tattooed torso; the response layer adds no harness transform."},
        "cable_support":{
            "geometry":"analytic cylinder with +X axis",
            "axis_y_m":axis_y,"axis_z_m":axis_z,"radius_m":radius,"flat_floor_used":False,
            "support_selection":"lower shoe sole selects the load-bearing claw for each discrete frame",
            "support_gap_range_m":[float(support_gaps.min()),float(support_gaps.max())],
            "support_contact_frames_0_2_to_0_5_mm":int(((support_gaps>=0.0002)&(support_gaps<=0.0005)).sum()),
            "support_penetration_frames":int((support_gaps<0).sum()),
            "support_side_counts":{"Left":support_side.count("Left"),"Right":support_side.count("Right")},
            "raw_minimum_side_switches":sum(a!=b for a,b in zip(support_side,support_side[1:])),
            "load_transfer_events_1mm_deadband":sum(a!=b for a,b in zip(transfer_side,transfer_side[1:])),
            "non_support_gap_range_m":[float(other_gaps.min()),float(other_gaps.max())],
            "inactive_claw_penetration":inactive_penetration,
            "inactive_penetration_frame_side_events":inactive_total,
            "global_zero_claw_penetration_claim":False,
            "source_pose_work_check_wire_crossings_range":[0,0],
            "independent_volume_check_note":"The source work-check's zero wire-crossing range is narrower than this vertex-to-cylinder volume test and does not disprove the inactive-claw penetration measured here.",
            "source_action_defect":"The animator-owned inactive claw enters the analytic cable volume during four release/acquisition windows. The live layer neither owns nor changes either claw.",
            "root_sideways_travel_m":float(hips_x.max()-hips_x.min()),
            "interpretation":"Every sampled sideways-step frame retains a 0.2-0.5 mm load-bearing claw gap to the cable cylinder. Separately, the inactive claw has a preserved source-action penetration defect; therefore this report does not claim global zero claw/cable penetration."},
        "protected_live_deltas":protected,
        "checks":{
            "tattoo_and_skin_not_live_owned":protected["tattoo_max_live_delta_m"]==0.0 and protected["skin_max_live_delta_m"]==0.0,
            "harness_not_live_owned":protected["harness_max_live_delta_m"]==0.0,
            "claws_not_live_owned":protected["left_claw_max_live_delta_m"]==0.0 and protected["right_claw_max_live_delta_m"]==0.0,
            "tattoo_skin_median_stable_below_0_2_mm":float(tattoo_median.max()-tattoo_median.min())<0.0002,
            "authored_harness_relation_changes":float(harness_angles.max())>1.0,
            "all_frames_have_cable_support_contact":int(((support_gaps>=0.0002)&(support_gaps<=0.0005)).sum())==129,
            "no_support_claw_penetration":int((support_gaps<0).sum())==0,
            "inactive_source_penetration_detected_and_not_live_owned":inactive_total>0 and protected["left_claw_max_live_delta_m"]==0.0 and protected["right_claw_max_live_delta_m"]==0.0,
            "cable_is_not_flat_floor":axis_y!=0.0 and axis_z!=0.0}}
    assert all(report["checks"].values()),report["checks"]
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))

if __name__=="__main__":main()
