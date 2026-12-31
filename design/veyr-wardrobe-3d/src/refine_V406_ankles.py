"""Complete the existing V406 torso candidate with original scale/pants boundaries.
No accepted source or previously published candidate is overwritten."""
from pathlib import Path
import json,sys,tempfile
import refine_mixed_tailoring as split
from refine_nape_342 import digest
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'production/refinement/V406-combined-material'
SOURCE=ROOT/'production/refinement/V406-wing-material/V406.glb'
LEG='Joined legs and scaled ankles'
UP='Joined chest and wing roots'
SPECS={'V406':{LEG:split.split({'ac8769':214,'b58764':960,'987254':924},('trouser yoke textile','linen'),('scaled tarsus','scale'),'ac8769','b58764 987254','bird_women.lower(3): pants dye on the upper yoke, alternating scale/shade on all k=3 leg rows; anklets remain separate; no change to ankle silhouette.')}}
def main():
 proof=json.loads((SOURCE.parent/'partition.json').read_text())
 assert digest(SOURCE.read_bytes())==proof['candidate_sha256'] and digest((ROOT/'rigged/V406.glb').read_bytes())==proof['source_sha256']
 OUT.mkdir(exist_ok=True);(OUT/'candidates').mkdir(exist_ok=True);(OUT/'evidence').mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'rigged').mkdir();(p/'rigged/V406.glb').symlink_to(SOURCE)
  split.ROOT=p;split.OUT=OUT;split.SPECS=SPECS
  split.run('V406',proof['candidate_sha256'])
 o=OUT/'evidence/V406-partition.json';r=json.loads(o.read_text());r['intermediate_sha256']=r['source_sha256'];r['source_sha256']=proof['source_sha256'];r['preserved_torso_partition']=proof['candidate_sha256'];o.write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
