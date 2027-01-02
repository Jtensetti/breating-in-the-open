"""Flight garments and work clearance at rest."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_wing_cuts import contacts,run,LOWER,UPPER
TESTS={
    'V111':contacts([UPPER,LOWER,'Left chart pouch','Vented stock','Topknot','hand'],
                    [('Left chart pouch','hand'),('Topknot','Vented stock')]),
    'V211':contacts([UPPER,LOWER,'Vest bindings','Replacement seat','hand'],
                    [('hand','Replacement seat'),('Vest bindings','Replacement seat')]),
    'V311':contacts([UPPER,LOWER,'Right hop bag','Sepals','hops','hand'],
                    [('Right hop bag','hand'),('Sepals','hand'),('Nape clasp','Harvest knot')]),
    'V411':contacts([UPPER,LOWER,'Chains','Brocade','Court wrap','hand','Bars'],
                    [('hand','Court wrap'),('Chains','Court wrap'),('Wave','Chains')])
}
if __name__=='__main__':run(TESTS,'THORN')
