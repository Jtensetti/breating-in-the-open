from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_ground import measure
review.CLEAR['V412']=[('Left crescent hand','Right crescent hand'),('Left mourning boot','Right mourning boot'),
 ('Oval mask with two tactile crests','folded lapel'),('Midnight cascade','mourning boot'),('Train','mourning boot')]
for s in ('Left','Right'):
 for a,b in [('crescent hand','layered sleeve'),('crescent hand','folded lapel'),('crescent hand','half stole'),('crescent hand','lily lining'),('crescent hand','outer fall'),('mourning boot','half stole'),('mourning boot','outer fall'),('mourning boot','lily lining')]:
  review.CLEAR['V412'].append((s+' '+a,s+' '+b))
review.inspect('V412',sheet='--measure' not in sys.argv,action_fraction=.5,spacing=1.74)
print('GROUND',measure('V412'))

