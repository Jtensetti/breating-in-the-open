"""The Alarm over Haldren. High mounted bars, rear Y and level rigid hip cases."""
from bird_first import *

BEACON='Cyan rescue lights'
ARMOUR='Braking guards'
RED='c83027'
CRIMSON='932125'
AQUA='35edff'
ALLOY='ceac8e'
CARBON='28242c'
CASE='rescue case'
POS=V((96,-19,466))


def lights(parts):
    """Emit the same cyan on the shoulder strips and Y without a scene light."""
    import bpy
    lamp=bpy.data.materials.new(BEACON)
    lamp.use_nodes=True
    shader=lamp.node_tree.nodes.get('Principled BSDF')
    dye=lamp.node_tree.nodes.new('ShaderNodeVertexColor')
    dye.layer_name='Dye'
    lamp.node_tree.links.new(dye.outputs['Color'],shader.inputs['Base Color'])
    shader.inputs['Emission Color'].default_value=(.025,.85,1,1)
    shader.inputs['Emission Strength'].default_value=1
    for o in parts:
        if o.name.endswith(BEACON):o.data.materials[0]=lamp


def build():
    k=0
    rows=start(k)
    # The emergency cases sit on the outside of the thighs. Increase space
    # between the flight vanes and cases without moving the wing roots.
    for s,side in SIDES:
        for name in FANS+['coverts']:
            vs=form._parts[side+' '+name][0]
            for i,(x,y,z) in enumerate(vs):
                vs[i]=(x+s*min(24,max(0,(618-z/UNIT[k])*.23))*UNIT[k],y,z)
    section('Tail socket')
    shape([(513,20,19,0,55),(522,32,26,0,54),(535,34,26,0,53),
           (544,26,17,0,54),(550,17,13,0,51)],lambda i,j:IVORY if i<2 else CARBON,12)
    section('Crown feathers')
    for j in (-1,0,1):
        feather((j*7,-17,861),(j*23,133,877-14*abs(j)),13,IVORY,CHAR,(1,0,0),(j*6,7,37))
        feather((j*7,-47,837),(j*13,-11,873),10,SCARLET,RUBY,(1,0,0),(0,-11,5))
    alloy=form.mat('Pale titanium',ALLOY,.71,.29)
    lavender=form.mat('Violet film','b383bb',.61,.3)
    blue=form.mat('Blue film','68b2d8',.61,.3)
    slate=form.mat('Slate','64535a',.6,.33)
    section('Flared collar')
    for s,side in SIDES:
        def collar(t,u):
            a=s*(pi*u+(.35+.1*t)*(1-u))
            return V(((36+18*t)*sin(a),-(52+7*t-8*u)*cos(a),695+17*u+54*t))
        sheet(collar,6,12,lambda i,j:alloy if i in (0,1,5) else [slate,alloy,blue,lavender][j%4])
        for t in (0,1):cord(lambda u:collar(t,u),12,2.4,slate)
        cord(lambda t:collar(t,0),6,2.3,slate)
    section('Webbing')
    for s,side in SIDES:
        def breast(t,q):
            a=.21+.38*t+.23*sin(pi*t)+q*.32
            return spot(rows,s*a,602+t*97,7)
        sheet(breast,9,4,lambda i,j:CARBON if j in (1,2) else '574848')
        path=[spot(rows,s*(.42+.2*t),549+62*t,6) for t in (0,.3,.6,1)]
        pipe(path,3,CRIMSON,4)
        section(BEACON)
        sheet(lambda t,q:spot(rows,s*(.86+.17*q),649+41*t,10),5,3,AQUA)
        section('Webbing')
        p=spot(rows,s*.79,634,11)
        b.buckle(p,16,19,2,s*.79,slate)
        for i in range(3):
            a=s*(pi-.083-.05*i)
            pipe([spot(rows,a,588,4),spot(rows,a,633,4)],3,CARBON,4)
        def strap(t,q,h=0):
            return spot(rows,s*(pi-t*.92-q*.2),628+74*t,6+h)
        sheet(strap,10,5,CARBON)
        section(BEACON)
        sheet(lambda t,q:strap(t,.11+.78*q,2),10,4,AQUA)
        section('Webbing')
    shape([(597,68,62,0,-4),(604,71,65,0,-7),(613,72,65,0,-8)],'382a2d',24,cap=False)
    b.buckle((0,-75,607),22,17,2.4,0,alloy)
    pipe([on(rows,0,h,4) for h in range(546,603,7)],2.4,alloy,5)
    section(BEACON)
    sheet(lambda t,q:spot(rows,pi+(q-.5)*.24,574+60*t,8),8,3,AQUA)
    for s,side in SIDES:
        section(side+' '+ARMOUR)
        def guard(t,q,h=0):
            a=pi*(.15+.84*t)
            x=107-32*cos(a)
            y=(q-.5)*75
            z=682+37*sin(a)-50*t**4-11*(q*2-1)**2
            return V((s*x,y,z+h))
        sheet(guard,12,8,lambda i,j:alloy if i in (0,11) or j in (0,7) else
              [slate,blue,lavender,alloy,blue,lavender,alloy,slate][j])
        for q in (0,1):cord(lambda t:guard(t,q),12,2.8,slate)
        for t in (.05,.93):
            for q in (0,1):orb(guard(t,q),5,alloy,7,4)
        section(side+' '+BEACON)
        sheet(lambda t,q:guard(t,.08+.09*q,1.8),12,2,AQUA)
        sheet(lambda t,q:guard(t,.83+.09*q,1.8),12,2,AQUA)
    section('Case harness')
    shape([(528,77,64),(535,77,64),(548,73,61),(554,72,60)],
          lambda i,j:'665356' if i!=1 else INK,24,cap=False)
    for s,side in SIDES:
        for t in (-1,1):
            p=[(s*27,t*56,548),(s*58,t*50,522),(s*88,t*32,503),(s*107,t*17,496)]
            b.band(p,16,4,CARBON)
            b.buckle(p[1],15,19,2,s*.64,slate)
        section(side+' '+CASE)
        x=s*POS.x
        orb((x,-17,462),(36,48,69),INK,13,9,(.1,-s*.2,0))
        orb((x+s*4,-23,465),(35,46,63),RED,14,9,(.12,-s*.2,0))
        def seam(t,u):
            a=t*3.42-.56
            return V((x+s*(36*sin(a)+7),-23-46*cos(a),487-23*t+u))
        pipe([seam(t/12,0) for t in range(13)],3,CRIMSON,5)
        pipe([(x+s*17,-63,484),(x+s*21,-64,457),(x+s*17,-59,428)],5,slate,5)
        pipe([(x+s*17,-68,481),(x+s*21,-69,457),(x+s*17,-65,436)],2,AQUA,5)
        for p in (seam(.36,0),seam(.55,0)):orb(p,4,alloy,6,3)
        section(side+' shin shell')
        x=s*66
        shape([(134,16,18,x,9),(146,19,22,x,11),(162,20,22,x,12),(207,26,27,x,5),
               (246,29,30,x,0),(257,28,30,x,-3)],
              lambda i,j:alloy if i in (0,4) or j in (2,9) else CARBON,12)
        def iridescent(t,q):
            y=(q-.5)*1.25
            return V((x+s*(26+5*t)*sin(y),9-t*14-(24+8*t)*cos(y),147+105*t))
        sheet(iridescent,7,6,lambda i,j:alloy if j in (0,5) or i in (0,6) else
              [lavender,blue,alloy,lavender,blue,slate][(i+j)%6])
        orb((s*85,12,158),(8,13,12),slate,8,5)
        section('Case harness')
