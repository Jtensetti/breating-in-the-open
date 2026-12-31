"""Audit combined V406 material candidate's actual posed torso and lower surfaces."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit_mixed_tailoring as a
a.OUT=Path(__file__).resolve().parents[1]/'production/refinement/V406-combined-material'
a.SPECS={'V406':{'Joined chest and wing roots':None,'Joined legs and scaled ankles':None}}
a.NEIGHBORS['V406']=('Golden bodice scrolls','Left coverts','Right coverts','Right copper silk','Sea blue train','Left anklet','Right anklet','Right sunburst pin','Tail fan 0')
if __name__=='__main__':a.main()
