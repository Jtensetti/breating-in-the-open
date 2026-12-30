"""Review the exported first-collection Knytling men, never the setup pose."""
from pathlib import Path
import sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from review_harbour import setup, pairs
from check_travellers import CLEAR as TRAVEL
from check_harbour import CLEAR as QUAY

review.CLEAR.update({
    '212':TRAVEL['212']+pairs('grip','Muzzle and throat','Olive scales','front brace')+
          [('Left splayed foot','Right splayed foot')],
    '222':QUAY['222']+pairs('ankle boot','Bound hem','Knot and weights')+
          [('Left ankle boot','Right ankle boot')],
    '232':QUAY['232']+pairs('grip','gathered trouser leg','Cropped red coat')+
          [('Left tied walking shoe','Right tied walking shoe'),('Right hip knot','gathered trouser leg'),('Front diagonal apron','gathered trouser leg')],
    '242':QUAY['242']+pairs('mottled hand','Muzzle and throat','Folded hood')+
          [('Left dock boot','Right dock boot'),('Speckled coil','Folded hood')]
})

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review.setup=setup
    for code in args:
        if not code.startswith('-'):
            review.inspect(code,'--measure' not in args)
