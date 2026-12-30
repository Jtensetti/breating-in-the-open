"""Cloud Orchard evening outfits. Selected pairs for the motion copies."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_wing_cuts import contacts
from wing_cuts import UPPER,LOWER

TESTS={
    'V119':contacts([UPPER,LOWER,'hand','Plait','pouch','thigh harness','Right knee brace'],
                    [('hand','pouch'),('hand','thigh harness'),('Plait','pouch'),('Plait','Wing sockets')]),
    'V219':contacts([UPPER,LOWER,'hand','Brim','Sun fan','Rib fasteners','Teal knot','riding boot'],
                    [('hand','Teal knot'),('hand','riding boot'),('Brim','hand')]),
    'V319':contacts([UPPER,LOWER,'hand','Green pleats','floral point','pale cascade','Blossom crown'],
                    [('Left pale cascade','Right pale cascade'),('hand','pale cascade'),
                     ('hand','floral point'),('hand','Green pleats')]),
    'V419':contacts([UPPER,LOWER,'hand','Coral wrap','Leg spiral','Hip clasp','cuff'],
                    [('hand','Coral wrap'),('hand','Hip clasp'),('Leg spiral','Coral wrap')])
}
