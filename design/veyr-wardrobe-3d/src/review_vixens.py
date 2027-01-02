"""Verify the exported Foxfolk clips at frame intervals and render the pose sheets.

    blender -t 1 -b --factory-startup --python-exit-code 1 -P src/review_vixens.py -- 711 721 731 741 --every-frame --fast
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export
from check_foxfolk import CASES, HAT


def inspect(code,sheet=True):
    pairs=list(CASES[code])
    if code=='711':
        pairs.extend([('Winter brush','laced boot'),('dark paw','bellows pocket')])
    if code=='721':
        pairs.extend([('cupped fox ear',name) for name in HAT])
        pairs.append(('Red brush with ivory tip','four buckle gaiter'))
    if code=='731':
        pairs.extend([('Open cherry fold','dark forearm and paw'),('White-tipped tail','leg'),
                      ('Left dark forearm and paw','Right dark forearm and paw'),
                      ('Fringed sash knot','dark forearm and paw'),('Fox head','dark forearm and paw'),
                      ('White-tipped tail','Marigold hem')])
    if code=='741':
        pairs.extend([('White-tipped brush','deck boot'),('Left dark forearm and paw','Woven sash ends')])
    review_export.CLEAR[code]=pairs
    original=review_export.setup
    def framing(width,height,span,z,tilt,samples):
        # The balancing tracker's outstretched paw exceeded the standard framing.
        return original(width,height,10.76 if code=='711' else span,z,tilt,samples)
    review_export.setup=framing
    try:
        review_export.inspect(code,sheet)
    finally:
        review_export.setup=original


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code,'--measure' not in args)
