"""Measure V108's folded-elbow plate action from exact Godot captured geometry."""
from pathlib import Path
import json,math,sys
import numpy as np
from scipy.spatial import ConvexHull,cKDTree
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin
def main():
 src,dst=map(Path,sys.argv[sys.argv.index('--')+1:]);d=json.loads(src.read_text());ids={b['index']:i for i,b in enumerate(d['bones'])};byname={b['name']:ids[b['index']] for b in d['bones']};tf=np.fromfile(src.with_suffix('.f32'),dtype='<f4').reshape(len(d['samples'])*2,len(ids),3,4)
 action=[i for i,r in enumerate(d['samples']) if r[0]=='action_v108_reach'];assert len(action)==129
 def axis(sample,name):
  m=tf[sample,byname[name],:,:3];v=m[:,1];return v/np.linalg.norm(v)
 flex=[]
 for i in action:
  a=axis(2*i,'upper_arm.R');b=axis(2*i,'forearm.R');flex.append(math.degrees(math.acos(np.clip(np.dot(a,b),-1,1))))
 folded=action[int(np.argmax(flex))];relaxed=action[0];poses=np.array([relaxed*2,relaxed*2+1,folded*2,folded*2+1])
 def relative(sample):
  upper=tf[sample,byname['upper_arm.R'],:,:3];fore=tf[sample,byname['forearm.R'],:,:3];return np.linalg.inv(upper)@fore
 relative_delta=float(Rotation.from_matrix(np.linalg.inv(relative(relaxed*2))@relative(folded*2)).magnitude()*180/math.pi)
 names=['sleeve_upper.R','bellows.R','paw.R','case_front','case_side.L','case_side.R','case_rear.L','case_rear.R','torso','collar'];geo={n:worldskin(d['meshes'][n],ids,tf[poses])[0] for n in names}
 def hull(v):return float(ConvexHull(v).volume)
 volumes=[hull(v) for v in geo['sleeve_upper.R']];ratios=[volumes[2]/volumes[0],volumes[3]/volumes[1]]
 def nearest(a,b):return float(cKDTree(b).query(a)[0].min()*1000)
 clear={}
 for obstacle in ['torso','collar']:
  clear[obstacle]={'relaxed_authored_mm':nearest(geo['sleeve_upper.R'][0],geo[obstacle][0]),'relaxed_live_mm':nearest(geo['sleeve_upper.R'][1],geo[obstacle][1]),'folded_authored_mm':nearest(geo['sleeve_upper.R'][2],geo[obstacle][2]),'folded_live_mm':nearest(geo['sleeve_upper.R'][3],geo[obstacle][3])}
 cases=[n for n in names if n.startswith('case_')]
 def nearest_case(pose):
  rows=[(nearest(geo['paw.R'][pose],geo[n][pose]),n) for n in cases];return min(rows)
 reach=[]
 for pose,label in [(0,'relaxed_authored'),(1,'relaxed_live'),(2,'folded_authored'),(3,'folded_live')]:
  gap,name=nearest_case(pose);reach.append({'state':label,'nearest_case':name,'sampled_paw_case_gap_mm':gap,'paw_centroid_mm':(geo['paw.R'][pose].mean(0)*1000).tolist()})
 report={'id':'V108','source_sha256':d['sha'],'clip':'action_v108_reach','capture_frames':len(action),'relaxed_capture_frame':d['samples'][relaxed][1],'folded_capture_frame':d['samples'][folded][1],'folded_source_time_seconds':d['samples'][folded][1]*3.2/128,'elbow_flex_degrees':{'relaxed_axis_angle':flex[0],'folded_axis_angle':max(flex),'relative_forearm_rotation_from_relaxed':relative_delta,'live_owned_bones_excluded':['upper_arm.R','elbow.R','forearm.R','hand.R']},'upper_sleeve_convex_hull_volume_m3':{'relaxed_authored':volumes[0],'relaxed_live':volumes[1],'folded_authored':volumes[2],'folded_live':volumes[3],'folded_to_relaxed_ratio_authored':ratios[0],'folded_to_relaxed_ratio_live':ratios[1],'maximum_authored_live_delta_m3':max(abs(volumes[0]-volumes[1]),abs(volumes[2]-volumes[3]))},'upper_sleeve_sampled_vertex_clearance_mm':clear,'paw_case_reach':reach,'bellows_authored_live_max_vertex_delta_mm':float(max(np.linalg.norm(geo['bellows.R'][0]-geo['bellows.R'][1],axis=1).max(),np.linalg.norm(geo['bellows.R'][2]-geo['bellows.R'][3],axis=1).max())*1000),'case_authored_live_max_vertex_delta_mm':float(max(np.linalg.norm(geo[n][0]-geo[n][1],axis=1).max() for n in cases)*1000),'interpretation':'The black bellows compress through authored arm animation while the inflated upper sleeve retains most of its convex-hull volume. Live response owns only the rear storm flap; therefore sleeve, bellows, paw and all cases must be bit-identical between authored/live at matched poses. Clearances are sampled vertex distances, not continuous surface distances.'}
 dst.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2));assert report['bellows_authored_live_max_vertex_delta_mm']<1e-4 and report['case_authored_live_max_vertex_delta_mm']<1e-4 and report['upper_sleeve_convex_hull_volume_m3']['maximum_authored_live_delta_m3']<1e-10
if __name__=='__main__':main()
