"""Re-import the complete motions and check the atlas-critical contact pairs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import review_export as r
r.CLEAR.update({'V103':[('Rope bun','Upper storm collar'),('Rope bun','Middle storm collar'),('Rope bun','Lower storm collar'),('fore wing','hind wing'),('fore wing','Runway tail'),('hind wing','Runway tail'),('Runway tail','Joined seat and folded trousers'),('Runway tail','hand')],
                'V203':[('fore wing','hind wing'),('cap streamer','fore wing'),('cap streamer','hind wing'),('feelers','cap streamer'),('Black plait','fore wing'),('Black plait','hind wing')],
                'V403':[('fore wing','hind wing'),('waterfall','fore wing'),('waterfall','hind wing'),('waterfall','hand'),('Bias train','fore wing'),('Bias train','hind wing'),('Left waterfall','Right waterfall'),('Left waterfall','Joined seat and folded trousers'),('Right waterfall','Joined seat and folded trousers'),('Left waterfall','Apricot pleats'),('Right waterfall','Apricot pleats'),('Bias train','Joined seat and folded trousers')]})
# All four leaf pairs and all free membrane versus body / garment surfaces.
BASE={'V103':['Shoulders and continuous sleeves','Joined seat and folded trousers','Left lapel','Right lapel','Runway tail','Right patch pocket','Upper storm collar','Middle storm collar','Lower storm collar','Rope bun'],
      'V203':['Shoulders and continuous sleeves','Joined seat and folded trousers','Cropped vest','Black plait','cap streamer','feelers'],
      'V403':['Shoulders and continuous sleeves','Joined seat and folded trousers','Apricot cowl','Apricot pleats','Violet hip wrap','Bias train','waterfall','midnight bow','hand']}
for code in BASE:
    names=[f'{side} {wing} wing' for side in ('Left','Right') for wing in ('fore','hind')]
    r.CLEAR[code]+=[(a,b) for i,a in enumerate(names) for b in names[i+1:]]
    r.CLEAR[code]+=[(a,b) for a in names for b in BASE[code]]
for code in sys.argv[sys.argv.index('--')+1:]:
 if code.startswith('V'):r.inspect(code,sheet="--no-sheet" not in sys.argv,action_fraction=.5)
