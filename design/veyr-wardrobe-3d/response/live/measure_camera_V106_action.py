"""Measure V106's plate-specific thermal scan from matched 60 Hz Godot
captures. Camera optics are measured from rigid imported geometry, not labels."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

CLIP='action_V106_thermal_scan'
CAMERA='Thermal camera'; BILL='Bill'; RIM='Beak rim'; COLLAR='Plum storm collar'; EYES='Brow and gaze'

def affine(m):
    out=np.eye(4); out[:3,:]=m; return out

def angle_degrees(a,b):
    return float(np.degrees(np.arccos(np.clip(abs(np.dot(a,b)),-1,1))))

def rim_forward(points):
    _,vec=np.linalg.eigh(np.cov((points-points.mean(0)).T))
    axis=vec[:,0]; return axis/np.linalg.norm(axis)

def rotation_angle(a,b):
    r=a[:3,:3].T@b[:3,:3]
    return float(np.degrees(np.arccos(np.clip((np.trace(r)-1)*.5,-1,1))))

def minimum_gap(a,b): return float(cKDTree(b).query(a)[0].min())

def main():
    source,target=map(Path,sys.argv[1:3])
    d=json.loads(source.read_text()); samples=d['samples']
    ids={b['index']:i for i,b in enumerate(d['bones'])}; names={b['name']:i for i,b in enumerate(d['bones'])}
    transforms=np.fromfile(source.with_suffix('.f32'),dtype='<f4').reshape(len(samples)*2,len(ids),3,4)
    selected=[i for i,row in enumerate(samples) if row[0]==CLIP]
    assert len(selected)==129 and [samples[i][1] for i in selected]==list(range(129))
    paired=np.ravel([[i*2,i*2+1] for i in selected])
    needed=[CAMERA,BILL,RIM,COLLAR,EYES]
    geometry={n:worldskin(d['meshes'][n],ids,transforms[paired])[0] for n in needed}
    alignment=[]; eye_axis=[]; gaps={BILL:[],RIM:[],COLLAR:[],EYES:[]}; camera_axis_live_drift=[]
    for frame in range(129):
        ca=geometry[CAMERA][2*frame]; cl=geometry[CAMERA][2*frame+1]
        bill=geometry[BILL][2*frame]
        camera_tf=transforms[2*selected[frame],names['camera']]
        camera_live_tf=transforms[2*selected[frame]+1,names['camera']]
        axis=camera_tf[:3,1]/np.linalg.norm(camera_tf[:3,1])
        live_axis=camera_live_tf[:3,1]/np.linalg.norm(camera_live_tf[:3,1])
        bill_axis=rim_forward(geometry[RIM][2*frame])
        alignment.append(angle_degrees(axis,bill_axis))
        camera_axis_live_drift.append(float(np.degrees(2*np.arcsin(min(1.0,np.linalg.norm(axis-live_axis)*.5)))))
        brow=geometry[EYES][2*frame]
        origin=camera_tf[:,3]
        eye_axis.append(float(np.linalg.norm(np.cross(brow-origin,axis),axis=1).min()))
        for section in gaps: gaps[section].append(minimum_gap(ca,geometry[section][2*frame]))
    local=[]
    for i in selected:
        local.append(np.linalg.inv(affine(transforms[i*2,names['neck']]))@affine(transforms[i*2,names['head']]))
    head_angles=[rotation_angle(local[0],x) for x in local]
    unchanged={}
    for section in [CAMERA,BILL,RIM,COLLAR,EYES]:
        xyz=geometry[section]
        unchanged[section]=float(np.linalg.norm(xyz[::2]-xyz[1::2],axis=2).max()*1000)
    report={
      'id':'V106','source_sha256':d['sha'],'clip':CLIP,'frames':129,'sample_rate_hz':60,
      'camera_axis_method':'Positive local Y axis of the dedicated imported camera bone. The pinned source builds the barrel on BORE and the camera bone is aligned to that barrel; the live layer does not own this bone.',
      'bill_axis_method':'Least-variance principal axis of the imported Beak rim vertices, used as the upper-bill forward/normal proxy; sign-independent angle.',
      'left_eye_proxy_method':'Minimum line distance from camera-bone optical axis to any imported Brow and gaze vertex; the camera-side minimum is the left-eye proxy.',
      'camera_axis_to_bill':{'minimum_degrees':min(alignment),'maximum_degrees':max(alignment),'range_degrees':max(alignment)-min(alignment)},
      'left_eye_proxy_to_camera_axis':{'minimum_mm':min(eye_axis)*1000,'maximum_mm':max(eye_axis)*1000},
      'head_relative_to_neck':{'peak_scan_rotation_degrees':max(head_angles),'peak_frame':int(np.argmax(head_angles)),'terminal_degrees':head_angles[-1]},
      'sampled_minimum_vertex_gaps_mm':{k:min(v)*1000 for k,v in gaps.items()},
      'camera_live_axis_max_drift_degrees':max(camera_axis_live_drift),
      'authored_to_live_max_vertex_displacement_mm':unchanged,
      'camera_response_owned':False,
      'accepted':max(camera_axis_live_drift)<1e-5 and unchanged[CAMERA]<.001 and unchanged[BILL]<.001 and unchanged[COLLAR]<.001 and max(head_angles)>1.0 and min(gaps[BILL])>0 and min(gaps[COLLAR])>0,
      'limits':['The dedicated camera-bone axis is the imported optical-axis proxy; this is not physical lens calibration.','The Brow and gaze mesh contains both eyes; minimum distance selects camera-side topology as the left-eye proxy.','Vertex gaps and BVH contacts are discrete 60 Hz samples, not continuous collision proof.','No camera gameplay, field-of-view, GPU, hardware-performance, crowd, global-system or client claim is made.']}
    if not report['accepted']: raise AssertionError(report)
    target.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__': main()
