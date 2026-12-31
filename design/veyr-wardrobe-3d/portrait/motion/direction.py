"""Wardrobe and plate cues first, stable microtiming second."""
from hashlib import sha256
import re
import random

# Each choice has a specific gait rhythm, not just a time scale.
# stride / period / lateral weight / hip action / bounce / arm swing / elbow
WEIGHT = {
 'measured':  (.78,1.24,.82,.84,.68,.67, 9),
 'brisk':     (.97,.91,1.02,1.1,1.12,1.20,18),
 'trailing':  (.88,1.11,1.25,1.16,.85,.82,13),
 'bearing':   (.79,1.15,1.14,.91,.94,.70,26),
 'spring':    (.86,.95,1.05,1.12,1.22,1.06,22),
 'stalking':  (.91,1.17,.77,.96,.78,.85,19),
 'skimming':  (.92,1.02,.82,1.06,.87,.93,15),
 'planted':   (.84,1.13,1.17,.85,.92,.89,11),
 'careful':   (.73,1.19,.96,.83,.80,.63,22),
 'swagger':   (.94,1.08,1.24,1.18,1.04,1.12,12),
 'climbing':  (.86,1.01,1.06,1.05,1.13,.99,24),
 'buoyant':   (.89,1.04,1.13,1.12,1.14,1.04,14)}
DIRECT = {
 'climb':('climbing brisk bearing','salute nod offer'),
 'balance':('careful skimming spring','tilt offer startle'),
 'turn':('trailing swagger skimming','sweep hand-heart beckon'),
 'work':('planted bearing brisk','nod offer hand-heart'),
 'lift':('bearing climbing planted','offer nod salute'),
 'watch':('stalking measured planted','tilt salute nod'),
 'lead':('swagger brisk measured','sweep salute beckon'),
 'glide':('skimming buoyant spring','sweep wave tilt'),
 'bow':('measured careful','bow hand-heart'),
 'shelter':('careful bearing stalking','startle tilt nod'),
 'stand':('planted measured trailing','bow salute hand-heart'),
 'peek':('spring stalking buoyant','startle wave tilt'),
 'perch':('skimming stalking careful','tilt startle nod'),
 'easy':('trailing buoyant swagger','wave beckon hand-heart'),
 'listen':('measured stalking skimming','tilt nod bow')}
CAST = {
 'V402':('careful','tilt'), 'V405':('trailing','sweep'), '142':('measured','bow'), '241':('brisk','salute'),
 'V115':('trailing','wave'), 'V108':('bearing','nod'), '641':('skimming','sweep'),
 '212':('spring','tilt'), '111':('climbing','salute'),'V303':('buoyant','sweep'),
 'V419':('measured','bow'),'V319':('skimming','hand-heart'),'V411':('brisk','salute'),
 'V421':('measured','nod'),'331':('spring','offer'),'V403':('trailing','bow')}
def direct(plate,role):
    code=plate['id']
    assert role['people']==plate['people']
    seed=int(sha256(('Veyr.Motion/03/'+code).encode()).hexdigest()[:8],16)
    rng=random.Random(seed)
    choose=lambda s:rng.choice(s.split())
    u=rng.uniform
    p=role.copy();p.update(id=code,seed=seed,faction=plate['faction'])
    style,gesture=map(choose,DIRECT[p['stance']])
    child=p['age_group']=='child'
    text=' '.join((plate['appearance'],plate['motion_check'],p['cue'])).lower()
    train=bool(re.search(r'\b(train|flounces|gown|floor.length|crinoline|petticoat|long skirt|hoop skirt)\b',text))
    cargo=bool(re.search(r'\b(backpack|load|freight|laden|sack|carries|barrel)\b',text))
    if train:style=choose('measured trailing careful')
    if cargo:style=choose('bearing planted')
    if child:
        gesture=choose('wave startle beckon tilt nod')
        if not cargo:style=choose('spring brisk buoyant skimming')
    if p['people']=='Birdfolk':gesture=choose('sweep tilt nod bow')
    if p['stance']=='bow':gesture='bow'
    style,gesture=CAST.get(code,(style,gesture))
    stride,period,sway,roll,bounce,swing,bend=WEIGHT[style]
    e=(p['energy']-5)/5
    heft={'Bearfolk':1.135,'Knytlings':.835,'Birdfolk':1.055,'Elves':1.045,'Foxfolk':.963,'Hornfolk':1.02,'Wingfolk':.947,'Shadowfolk':1.01}[p['people']]
    if child:heft*=.87
    def clamp(v,a,b):return min(b,max(a,v))
    period=clamp(period*heft*(1-.087*e)*u(.958,1.045),.72,1.50)
    p.update(style=style,gesture=gesture,train=train,cargo=cargo,
        walk_s=period,run_s=clamp(period*u(.60,.727),.49,.89),
        idle_s=clamp((3.05-.57*e)*u(.818,1.24),2.35,4.7),
        greeting_s=clamp((5.27-.57*e)*u(.878,1.17),4.3,6.3),
        turn_s=clamp((1.22-.26*e)*u(.82,1.19)*heft,.80,1.85),
        stride=clamp(stride*u(.944,1.056)+.038*e,.70,1.02),
        sway=clamp(sway*u(.89,1.12),.7,1.35),roll=clamp(roll*u(.89,1.14),.75,1.25),
        width=u(.85,1.15),bounce=clamp(bounce*u(.88,1.12),.65,1.25),
        amplitude=u(.77,1.18),delay=u(.80,1.25),swing=swing*u(.88,1.13),
        elbow=bend*u(.77,1.15),asymmetry=u(.055,.218),head_tilt=u(-3.8,3.8),
        scan=u(1.7,6.25),offset=u(-.20,.20),drag=u(.13,.41),eye_lead=u(.08,.27))
    if code=='V405':p.update(walk_s=1.147,stride=.839,amplitude=1.07,turn_s=1.52,swing=.83)
    if code=='142':p.update(walk_s=1.382,stride=.754,amplitude=1.05)
    return {k:round(v,6) if isinstance(v,float) else v for k,v in p.items()}
