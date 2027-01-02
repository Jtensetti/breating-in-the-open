"""S102. The Charge Master wears the high pack from the two profiles."""
from knyt_interim import *
GOLD='ffbb0a'
LIGHTNING='ffe153'
SHADE='bc6112'
BARK='3f2a28'
ICE='6ee7ef'
ROWS=[(412,109,91),(429,119,99),(451,112,96),(493,103,91),(536,115,107),
      (579,121,118),(606,115,109),(631,101,93),(650,70,68)]


def lights(parts):
    lamp=next(o for o in parts if o.name=='Power strip').data.materials[0].copy()
    lamp.name='Turquoise charge'
    shader=lamp.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Emission Color'].default_value=(.02,.92,1,1)
    shader.inputs['Emission Strength'].default_value=1
    for o in parts:
        if o.name in ('Power strip','Pack charge'):o.data.materials[0]=lamp


def build():
    stage(1)
    section('Jacket body')
    shape(ROWS,lambda i,j: SHADE if i==0 else GOLD if j%8 else 'f5a00a',28,.93)
    section('High collar')
    shape([(621,68,67),(643,101,97),(675,131,115),(686,128,112),
           (677,114,94),(646,81,73),(632,63,63)],lambda i,j:SHADE if i>=4 else GOLD,
          24,warp=lambda i,a,x,y,z:(x,y,z-52*max(0,cos(a))**2))
    section('Zip')
    for s,side in SIDES:
        pipe([on(ROWS,s*(6+max(0,495-z)*.12),z,4) for z,*_ in ROWS],5,BARK,5)
        pipe([on(ROWS,s*3,z,9) for z,*_ in ROWS],1.9,b.brass,5)
        section(side+' sleeve')
        shape([(404,29,34,s*176,-16),(416,35,37,s*176,-16),(426,32,36,s*170,-14),
               (441,49,54,s*165,-12),(463,56,62,s*162,-7),(506,49,56,s*153,-2),
               (527,38,43,s*143,0),(541,42,45,s*139),(575,49,53,s*132),
               (612,48,51,s*110),(633,38,43,s*96),(643,27,34,s*84)],
              lambda i,j:SHADE if i in (0,1) else LIGHTNING if j%6==0 else GOLD,16,warp=m.wave)
        section(side+' sleeve inset')
        for z,x,y in [(588,133,-53),(486,165,-61)]:
            for j,c in enumerate(('dfa688','b2e2ec','f5cfb2','c69dce')):
                xx=s*(x+j*8-14)
                band([(xx-s*6,y+3,z+19),(xx,y-2,z),(xx+s*7,y,z-17)],9,3,c)
        section('Goggle frames')
        angle=Euler((0,0,s*.56)).to_matrix()
        def point(a,r,d):
            return V((s*56*.99,-88,772))+angle@V((r*cos(a),d,r*sin(a)))
        for r,d,wid,c in [(39,-20,9,BARK),(36,-29,5,b.brass),(31,-32,3,'ee7917')]:
            pipe([point(tau*j/24,r,d) for j in range(24)],wid,c,6,True)
        for a in range(6):orb(point(tau*a/6,43,-31),4,b.iron,5,3)
        band([(s*91,-91,772),(s*109,-44,790),(s*102,2,790),(s*81,68,775),(s*15,101,759)],
             18,9,BARK,(s,0,.2))
        section('Webbing')
        path=[(s*19,-113,541),(s*63,-116,576),(s*85,-94,615),(s*95,-61,651),
              (s*96,0,668),(s*93,66,663),(s*77,103,644),(s*41,117,612),(0,121,581)]
        pipe(path,18,BARK,8)
        b.buckle((s*61,-134,570),34,32,4,s*.21,b.iron)
        band([(s*17,-109,544),(s*74,-91,495),(s*98,-60,450)],15,5,BARK)
        section('Power strip')
        pipe([(s*75,-118,599),(s*88,-93,642),(s*98,-52,674),(s*96,0,683),
              (s*93,70,678),(s*80,110,655),(s*41,134,620),(0,139,583)],8,ICE,7)
        section(side+' shoe clasp')
        b.buckle((s*74,-62,55),48,19,4,s*.04)
        section('Zip')
    section('Goggle frames')
    pipe([(-27,-134,775),(0,-144,782),(27,-134,775)],7,b.brass,7)
    section('Power strip')
    pipe([(0,139,583),(0,142,535)],9,ICE,8)
    section('Battery')
    shape([(496,43,32,0,138),(501,59,39,0,138),(519,64,43,0,138),
           (579,64,43,0,138),(602,55,34,0,138),(606,46,28,0,138)],
          lambda i,j: b.iron if i in (0,1,3) else 'f2d5b7',16,.45)
    shape([(508,35,6,0,182),(512,42,8,0,182),(546,43,9,0,182),(550,38,6,0,182)],
          BARK,12,.45)
    for s,side in SIDES:
        for z in (516,582):orb((s*45,181,z),(6,4,6),b.iron,6,3)
        section('Pack charge')
        pipe([(s*64,137,532),(s*64,137,568)],6,ICE,6)
    pipe([(-28,193,529),(25,193,529)],7,ICE,7)
