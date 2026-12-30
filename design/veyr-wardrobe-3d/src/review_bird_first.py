"""First collection Birdfolk. Named collision pairs and measurements on the exported clips."""
from pathlib import Path
import sys
from math import *
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_bird_first import Bird
from bird_first import IDS,UNIT,BILL,LOWER,TOES,FANS,TAIL
from bird_first_cuts import SNOW,QUILT,POCKET,POPPY,APRON,ARCH,BUTTON,WRAP,MANTLE,SASH,CLASP
from review_bird_alarm import inspect as evaluate

TESTS={code:[('Left '+toe,'Right '+toe) for toe in TOES]+[(wing,tail) for wing in FANS for tail in TAIL]+
       [(part,LOWER) for part in FANS+TAIL] for code in IDS[1:]}
for k,garment in enumerate((QUILT,POPPY,ARCH,WRAP),1):
    pairs=TESTS[IDS[k]]
    pairs.extend((part,garment) for part in FANS+TAIL)
    pairs.extend([('Left '+garment,'Right '+garment),(garment,LOWER)])
    if k!=4:pairs.append((BILL,'Standing collar'))
TESTS['611']+=[(SNOW,BILL),(SNOW,'Standing collar'),(SNOW,'coverts'),(SNOW,QUILT),
                ('Left '+POCKET,'Right '+POCKET),('wool gaiter','hallux')]
TESTS['611']+=[(part,SNOW) for part in FANS+TAIL]+[(part,POCKET) for part in FANS]
TESTS['621']+=[('scout buttons','toe'),('scout buttons','hallux'),('Gilt rosette',BILL)]
TESTS['631']+=[(part,APRON) for part in FANS+TAIL]+[(part,BUTTON) for part in FANS]
TESTS['631']+=[(APRON,LOWER),('Left '+BUTTON,'Right '+BUTTON)]
TESTS['641']+=[(part,MANTLE) for part in TAIL+FANS+[SASH,BILL,'Crown feathers']]+[
       ('Left '+part,'Crown feathers') for part in FANS]+[(part,SASH) for part in FANS+TAIL]+[(SASH,LOWER)]


def measure(plate,unit,frame,work,cloud,rest,tris,tree,position,movement,sample):
    def attachment(key,bone):
        transform=movement(bone)
        return 1000*max((transform@p-q).length for p,q in zip(rest[key],cloud[key]))
    if plate=='611':
        sample('rope_drift_mm',attachment(SNOW,'chest'))
        if work:
            heights=[p.z for name in TAIL for p in cloud[name]]
            sample('rope_above_tail_mm',1000*(min(p.z for p in cloud[SNOW])-max(heights)))
    if not work:return
    left=[p for part in FANS for p in cloud['Left '+part]]
    right=[p for part in FANS for p in cloud['Right '+part]]
    sample('span_mm',1000*(max(p.x for p in left)-min(p.x for p in right)))
    tail=[p for name in TAIL for p in cloud[name]]
    sample('tail_width_mm',1000*(max(p.x for p in tail)-min(p.x for p in tail)))
    if plate=='621':
        sample('seat_height_mm',position('hips').z*1000)
        sample('coat_to_tail_mm',1000*min(tree(POPPY).find_nearest(p)[-1] for p in tail))
        sample('wing_to_tail_mm',1000*min(tree(key).find_nearest(p)[-1] for key in FANS for p in tail))
    if plate=='631':
        for side in ('Left','Right'):
            sample('button_offset_mm',attachment(side+' '+BUTTON,'hips'))
        center=[q for p,q in zip(rest[APRON],cloud[APRON]) if abs(p.x)<5*unit and 341*unit<p.z<345*unit]
        lip=min(center,key=lambda v:v.y)
        lining=[q for p,q in zip(rest[APRON],cloud[APRON]) if abs(p.x)<5*unit and 345*unit<p.z<350*unit]
        support=min(lining,key=lambda v:v.y)
        to_gather=movement('gather').inverted()
        sample('lip_gap_mm',1000*((to_gather@support).y-(to_gather@lip).y))
    if plate=='641':
        anchor=position('shoulder.L')
        far=max(left,key=lambda p:p.x)
        slope=degrees(atan2(far.z-anchor.z,far.x-anchor.x))
        sample('left_tip_deg',slope)
        if frame==32:sample('at_signal_deg',slope)
        crest=cloud['Crown feathers']
        # A horizontal margin in front view separates the flight outline
        # and the crown even when the longest trailing plumes hang below it.
        sample('front_crest_gap_mm',1000*(min(p.x for p in left)-max(p.x for p in crest)))
        if frame==32:
            sample('signal_gap_mm',1000*(min(p.x for p in left)-max(p.x for p in crest)))
        sample('wrap_to_tail_mm',1000*min(tree(WRAP).find_nearest(p)[-1] for p in tail))


def check(plate,work,fit,errors):
    if plate=='611' and max(fit['rope_drift_mm'])>.1:errors.append('snow line mount')
    if work and plate=='631':
        if max(fit['button_offset_mm'])>.1:errors.append('buttons')
        if max(fit['lip_gap_mm'])-min(fit['lip_gap_mm'])<60:errors.append('pocket mouth')
    if work and plate=='641' and min(fit['signal_gap_mm'])<0:errors.append('silhouette')
    if work and plate=='641' and abs(fit['at_signal_deg'][0])>5:errors.append('wing slope')


def inspect(code):
    return evaluate(code,Bird,TESTS,measure,check,30 if code=='611' else 38 if code=='621' else 32)


if __name__=='__main__':
    bad={}
    for code in sys.argv[sys.argv.index('--')+1:]:
        if not code.startswith('-'):
            failures=inspect(code)
            if failures:bad[code]=failures
    if bad:raise ValueError(bad)
