"""Re-import and inspect the four first-collection Knytling women."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from build import setup as studio
from finish_harbour import TAIL


def pairs(a,*b):
    return [(a,p) for p in b]


review.CLEAR.update({
    '211':pairs(TAIL[0],'Canvas line satchel','climbing hand','puttees','open shoe')+
           pairs('climbing hand','Canvas line satchel','Waist belt and pocket','quilted knee','pleated trousers')+
           [('Left open shoe','Right open shoe'),('Left puttees','Right puttees')],
    '221':pairs(TAIL[1],'Teal swallowtail coat','Embroidered poppies','scaled hand','ankle boot')+
           pairs('scaled hand','Embroidered poppies','Round saddle buckle','Deerskin breeches','Teal swallowtail coat')+
           [('Left ankle boot','Right ankle boot'),('Turned straw brim','tailored sleeve')],
    '231':pairs(TAIL[2],'Striped back panel','forearm and digits','shoe','ankle')+
           pairs('forearm and digits','Striped front apron','Laced placket','Claret underskirt','Olive skirt')+
           pairs('shoe','Olive skirt','Striped front apron','Striped back panel')+
           [('Left shoe','Right shoe'),('Left ankle','Right ankle')],
    '241':pairs(TAIL[3],'front and back coat panels','Royal half cape','scaled hand','buckle shoe')+
           pairs('scaled hand','Five looped frogs','Standing court collar and coat','Head and throat','Ferry brooch','Silk waist knot')+
           pairs('Royal half cape','Left scaled hand','buckle shoe')+
           [('Left buckle shoe','Right buckle shoe'),('Left sleeve','Head and throat')]
})


def setup(*args):
    studio(2576,368,10.22,.65,.035,16)
    scene=bpy.context.scene
    scene.cycles.samples=6
    scene.cycles.max_bounces=2


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review.setup=setup
    for code in args:
        if not code.startswith('-'):
            review.inspect(code,'--measure' not in args)
