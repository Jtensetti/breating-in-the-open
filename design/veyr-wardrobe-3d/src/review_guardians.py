"""Evaluate delivered rigs on the original guardian seams and moving supports."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_guardians import TESTS

review.CLEAR.update(TESTS)
review.CLEAR['911']+= [('voluminous trouser leg','Split russet cloak with side points'),('cross stitched kneepad','Split russet cloak with side points'),('laced boot','Split russet cloak with side points'),('Left laced boot','Right laced boot')]
review.CLEAR['921']+= [('Left tall riding boot','Right tall riding boot')]
review.CLEAR['931']+= [('Left ankle boot','Right ankle boot'),('leg','Dark underlayer'),('Front saffron apron','Short upper tier'),('Front saffron apron','Middle tier'),('Rear saffron apron','Short upper tier')]
review.CLEAR['941']+= [('Left sandal','Right sandal'),('sandal','Reed skirt'),('sandal','Saffron lining'),('sandal','Cross grain overskirt')]
if __name__=='__main__':
    for plate in sys.argv[sys.argv.index('--')+1:]:
        if not plate.startswith('-'):review.inspect(plate,'--measure' not in sys.argv)
