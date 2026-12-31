from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_mixed_tailoring as r
r.SPECS={'V406':{'Joined legs and scaled ankles':None}}
r.OUT=Path(__file__).resolve().parents[1]/'production/refinement/V406-combined-material'
if __name__=='__main__':r.main()
