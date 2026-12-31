"""Re-use the imported-pose and BVH equality tests with individual equipment
pairs from 631 (apron), 632 (foundry), 641 (signal), 642 (singing)."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit_birdfolk_material as base
base.CHECKS={
'631':(['Green bodice','Red embroidered waistcoat','Standing collar','Left apron button','Right apron button'],['Gathered pear pocket','Left apron arch','Right apron arch','Hip tie 0','Hip tie 1']),
'632':(['Foundry leather','Left side laces','Right side laces','Storm collar','Bound waist'],['Foundry leather','Left coat hem','Right coat hem','Left leg wraps','Right leg wraps','Left calf buckle','Right calf buckle']),
'641':(['Midnight lapels','Right signal mantle','Compass clasp','Sea green cinch'],['Left split wrap','Right split wrap','Knotted sash ends','Sea green cinch']),
'642':(['Crossed silk lapels','Five gold clasps','Reversible blue vine','Singing mandible'],['Left coat hem','Right coat hem','Reversible blue vine','Sash ribbons']),
}
if __name__=='__main__':base.main()
