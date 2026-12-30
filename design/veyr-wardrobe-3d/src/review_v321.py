"""Sample the imported V321 motions at every keyed frame."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_ground import measure
review.CLEAR['V321']=[('Lowered hood','Ivory mask'),('Left maple clog','Right maple clog'),
    ('Right charcoal gathers','Left charcoal gathers'),('Left crescent hand','Right crescent hand'),
    ('Tan bow','gathered linen'),('Tan bow','crescent hand')]
for s in ('Left','Right'):
    for a in ('front apron','rear apron'):
        for b in ('gathered linen','crescent hand','charcoal gathers','forearm','maple clog'):
            review.CLEAR['V321'].append((s+' '+a,s+' '+b))
    review.CLEAR['V321'].extend([(s+' crescent hand',s+' gathered linen'),(s+' forearm',s+' plum front')])
review.inspect('V321',sheet='--measure' not in sys.argv,action_fraction=.5)
print('GROUND',json.dumps(measure('V321')))

