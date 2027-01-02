"""Measure animated V421 GLB surfaces after Blender re-import."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_ground import measure
import json

seals=['House seal '+str(i) for i in range(1,6)]
review.CLEAR['V421']=[
    ('West fall',k) for k in ('sole','Right hand','Right arm','gathers')
]+[('Hood','Porcelain'),('Collar','Porcelain'),('Sash','arm'),('hand','Cross wrap'),
   ('Left sole','Right sole'),('Right gathers','Left gathers'),('hand','gathers'),
   ('Right hand','Left hand'),('arm','Brocade'),('Cross wrap','gathers')
]+[(n,k) for n in seals for k in ('Cross wrap','Brocade','hand')]+list(zip(seals,seals[1:]))
review.inspect('V421',sheet='--measure' not in sys.argv,action_fraction=.29)
print('GROUND',json.dumps(measure('V421')))

