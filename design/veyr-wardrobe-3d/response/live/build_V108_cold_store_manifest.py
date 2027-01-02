"""Verify V108 evidence and write a root, content-addressed package manifest."""
from pathlib import Path
import hashlib,json,sys
root=Path(sys.argv[1]).resolve();live=root/'design/veyr-wardrobe-3d/response/live';ev=live/'v108-cold-store-evidence';repo=Path(sys.argv[2]).resolve();head='0ece7416080c6f9b654c5b8577f646d82be9e058';source_sha='ade488ddd6d578c43c29f7fbf481e3341d60975fcc2ff0b4614b25e532f83eea'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sources={
 'design/veyr-wardrobe-3d/rigged/V108.glb':'ade488ddd6d578c43c29f7fbf481e3341d60975fcc2ff0b4614b25e532f83eea',
 'design/veyr-wardrobe-3d/src/v108.py':'0aba5b9bff06e29cddb0ec1991f4de1196b9198e5aa33406ea50ee63fd1f133d',
 'design/veyr-wardrobe/images/skeld-watch/V108.png':'4e83f7822a8299366821fc86dd94426c03133b07d39ca33d3d43352402b842db'}
for p,h in sources.items():assert sha(repo/p)==h,(p,sha(repo/p))
audits={}
for scenario in ('gust','reverse','still','unguarded'):
 d=json.loads((ev/f'{scenario}.json').read_text());assert d['poses']==809 and d['all_named_sections']==44 and d['section_pairs']==43 and d['pair_pose_count']==34787 and d['unsafe_base']==0
 introduced=sum(r['introduced'] for r in d['pairs'].values());assert introduced==0
 audits[scenario]={'peak_mm':d['moving_sections']['cape']['peak_mm'],'introduced_pose_pairs':introduced,'pair_pose_count':d['pair_pose_count']}
life=json.loads((ev/'lifecycle.json').read_text());assert life['failures']==0 and life['checks']==24506 and life['stale_hash_rejected'] and life['hitch_rejected'] and life['live_owned_bones']==2 and life['wet_fixed_folded_pose_guard_blocked']
action=json.loads((ev/'action-measurements.json').read_text());assert action['source_sha256']==source_sha and action['bellows_authored_live_max_vertex_delta_mm']==0 and action['case_authored_live_max_vertex_delta_mm']==0 and action['upper_sleeve_convex_hull_volume_m3']['maximum_authored_live_delta_m3']==0
captures={}
for scenario in ('gust','reverse','still','unguarded'):
 captures[scenario]={}
 for ext in ('json','f32'):
  p=root/'work'/scenario/f'V108.{ext}';captures[scenario][ext]={'sha256':sha(p),'bytes':p.stat().st_size}
shared={}
for p in ('design/veyr-wardrobe-3d/response/live/wardrobe_live_layer.gd','design/veyr-wardrobe-3d/response/live/audit_hair_stress.py','design/veyr-wardrobe-3d/src/lod_V108.py','design/veyr-wardrobe-3d/src/finish_v108.py','design/veyr-wardrobe-3d/production/V108-motion.md','design/veyr-wardrobe-3d/rigged/evidence/V108/contacts.json'):
 q=repo/p;shared[p]={'sha256':sha(q),'bytes':q.stat().st_size}
(ev/'source-proof.json').write_text(json.dumps({'source_branch':'design/veyr-kit-1.5.1','source_head':head,'locked_sources':{p:{'sha256':h,'bytes':(repo/p).stat().st_size} for p,h in sources.items()},'shared_infrastructure':shared,'temporary_capture_receipts':captures,'note':'Capture JSON/F32 files are reproducible temporary evidence and are not publication payloads.'},indent=2)+'\n')
files=[]
for p in sorted(live.rglob('*')):
 if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts:continue
 rel=p.relative_to(root).as_posix();assert rel.startswith('design/veyr-wardrobe-3d/response/live/') and ('V108' in rel or 'v108' in rel)
 files.append({'path':rel,'sha256':sha(p),'bytes':p.stat().st_size})
manifest={'schema':1,'package':'V108 cold-store isolated live response','source_branch':'design/veyr-kit-1.5.1','source_head':head,'source_sha256':sources,'scope':{'live_owned_bones':['cape_a','cape_b'],'moving_named_sections':['cape'],'animator_owned':['elbow action','upper sleeves','black bellows','hands','pressure collar','five orange cases','tail','ears','side storm panels']},'verification':{'paired_poses_per_trace':809,'named_sections':44,'moving_vs_all_pairs':43,'pair_pose_checks_per_trace':34787,'audits':audits,'lifecycle':life,'action':action},'temporary_capture_receipts':captures,'files':files,'claims_excluded':['continuous collision','hardware performance','GPU render parity','client integration','source-model modification','global quality gate','release approval']}
(root/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({'manifest':str(root/'manifest.json'),'files':len(files),'source_head':head,'audits':audits},indent=2))
