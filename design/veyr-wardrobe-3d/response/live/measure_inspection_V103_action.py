"""Measure V103's plate-specific overhead inspection from the matched 60 Hz
Godot capture: head turn, bun clearance, and all four wing paths."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

CLIP='action_V103_overhead_inspect'
WINGS=['Left fore wing','Right fore wing','Left hind wing','Right hind wing']
COLLARS=['Upper storm collar','Middle storm collar','Lower storm collar']

def affine(m):
    out=np.eye(4); out[:3,:]=m; return out

def relative_rotation(parent,child):
    return np.linalg.inv(affine(parent))@affine(child)

def rotation_angle(a,b):
    r=a[:3,:3].T@b[:3,:3]
    return float(np.degrees(np.arccos(np.clip((np.trace(r)-1)*.5,-1,1))))

def main():
    source,target=map(Path,sys.argv[1:3])
    d=json.loads(source.read_text()); samples=d['samples']
    ids={b['index']:i for i,b in enumerate(d['bones'])}; names={b['name']:i for i,b in enumerate(d['bones'])}
    transforms=np.fromfile(source.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
    selected=[i for i,row in enumerate(samples) if row[0]==CLIP]
    assert len(selected)==129 and [samples[i][1] for i in selected]==list(range(129))
    paired=np.ravel([[i*2,i*2+1] for i in selected])
    needed=WINGS+COLLARS+['Rope bun','Left wing socket','Right wing socket','Shoulders and continuous sleeves']
    geometry={n:worldskin(d['meshes'][n],ids,transforms[paired])[0] for n in needed}
    bun=geometry['Rope bun']; collar_clearance={}
    for collar in COLLARS:
        other=geometry[collar]
        authored=[]; live=[]
        for frame in range(len(selected)):
            authored.append(float(cKDTree(other[frame*2]).query(bun[frame*2])[0].min()))
            live.append(float(cKDTree(other[frame*2+1]).query(bun[frame*2+1])[0].min()))
        collar_clearance[collar]={'authored_minimum_vertex_gap_mm':min(authored)*1000,'live_minimum_vertex_gap_mm':min(live)*1000,'live_minimum_frame':int(np.argmin(live))}
    # Head turn relative to neck, excluding whole-body motion.
    local=[]
    for i in selected:
        local.append(relative_rotation(transforms[i*2,names['neck']],transforms[i*2,names['head']]))
    head_angles=[rotation_angle(local[0],x) for x in local]
    head={'peak_relative_turn_degrees':max(head_angles),'peak_frame':int(np.argmax(head_angles)),'terminal_relative_turn_degrees':head_angles[-1]}
    carrier=geometry['Shoulders and continuous sleeves'][1::2].mean(1)
    wing_report={}; root_tracks={}
    for wing in WINGS:
        xyz=geometry[wing]
        authored=xyz[::2]; live=xyz[1::2]
        track=live.mean(1)-carrier
        root=('fore' if 'fore' in wing else 'hind')+'_root'+('.L' if wing.startswith('Left') else '.R')
        local_root=[]
        for i in selected:
            local_root.append(relative_rotation(transforms[i*2,names['chest']],transforms[i*2,names[root]]))
        root_angles=np.array([rotation_angle(local_root[0],x) for x in local_root])
        root_tracks[wing]=root_angles
        socket=('Left' if wing.startswith('Left') else 'Right')+' wing socket'
        gaps=[]
        for frame in range(len(selected)):
            gaps.append(float(cKDTree(geometry[socket][frame*2+1]).query(live[frame])[0].min()))
        wing_report[wing]={
            'root_bone':root,'root_rotation_excursion_degrees':float(root_angles.max()),
            'relative_centroid_path_length_mm':float(np.linalg.norm(np.diff(track,axis=0),axis=1).sum()*1000),
            'maximum_authored_to_live_vertex_displacement_mm':float(np.linalg.norm(authored-live,axis=2).max()*1000),
            'minimum_sampled_vertex_gap_to_authored_socket_mm':min(gaps)*1000,
            'socket_relation':'Authored root/opening attachment; triangle contact exists in every authored frame and is compared as a baseline relation, not treated as free-space clearance.'}
    independence={}
    for i,a in enumerate(WINGS):
        for b in WINGS[i+1:]:
            independence[a+' / '+b]=float(np.max(np.abs(root_tracks[a]-root_tracks[b])))
    full_audit=json.loads(target.with_name('gust.json').read_text())
    opening_pairs={}
    for wing in WINGS:
        socket=('Left' if wing.startswith('Left') else 'Right')+' wing socket'
        opening_pairs[wing]=full_audit['pairs'][wing+' / '+socket]
    report={'id':'V103','source_sha256':d['sha'],'clip':CLIP,'frames':len(selected),'sample_rate_hz':60,
        'head_turn_toward_overhead_beam_proxy':head,
        'rope_bun_to_three_collar_edges':collar_clearance,
        'four_independent_wing_paths':wing_report,
        'pairwise_root_excursion_difference_degrees':independence,
        'wing_opening_full_bvh_baseline_relations':opening_pairs,
        'accepted':head['peak_relative_turn_degrees']>5 and all(v['live_minimum_vertex_gap_mm']>0.5 for v in collar_clearance.values()) and all(v['root_rotation_excursion_degrees']>0.1 for v in wing_report.values()) and all(v>0.01 for v in independence.values()) and all(v['introduced']==0 for v in opening_pairs.values()),
        'limits':['The beam direction is not encoded in the GLB; relative head rotation is the measurable proxy for the plate instruction.','Wing sockets intentionally intersect/contain their wing roots in every authored frame. Acceptance therefore requires no newly introduced contact state, while changed triangle membership inside that authored attachment is reported.','Vertex gaps and BVH contacts are discrete 60 Hz samples, not continuous collision proof.','No force, aerodynamic, GPU, hardware-performance, crowd, global-system, or game-client claim is made.']}
    if not report['accepted']: raise AssertionError(report)
    target.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'head':head,'collars':collar_clearance,'wings':wing_report,'independence':independence},indent=2))

if __name__=='__main__': main()
