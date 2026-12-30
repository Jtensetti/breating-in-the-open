"""Snowdrift Driver. A padded hood, reflective glacier goggles and a bias closure."""
from fox_tailoring import *


def build():
    alloy=mat('Gunmetal','cab38e',.7,.32)
    lime,acid,graphite,slate,pink='cede17','f4ee55','30282a','4d4041','ed315e'
    portrait(49,51,96,734)
    brush(118,180,51,-1)
    breeches(graphite,graphite,71,-5,218,'886248')
    pts,faces,cols,_=form._parts['Joined seat and folded trousers']
    for i,f in enumerate(faces):
        p=sum((Vector(pts[k]) for k in f),Vector())/len(f)
        if len(f)==4 and p.z>252 and ((abs(abs(p.x)-(69+24*sin((p.z-367)*.03)))<14 and abs(p.x)>38)
                                    or (abs(p.x)>92 and 349<p.z<434)):
            cols[i]=pink
    def dye(i,j,s,c):
        if i in (12,13,16,17,18) or (i>9 and j<4):
            return graphite
        if 2<=i<=9 and abs((j-3)-.19*(i-6))<1.6:
            return pink if s==1 and i<=7 else slate
        return c
    body,seam=tailoring(lime,lime,lime,3,156,
        [1.06,1.18,1.36,1.43,1.36,1.48,1.36,1.53,1.49,1.46,1.28,1.17,1,1,1,1,1,1,1],dye)
    section('Ice goggles')
    stripe([(52*sin(j*tau/20),-53*cos(j*tau/20),843+14*cos(j*tau/20)) for j in range(20)],
           7,graphite,6,True)
    rim=[]
    for j in range(19):
        x=j/9-1
        rim.append((x*45,-60+x*x*24,861))
    def glass(t,j):
        x,y,z=rim[j]
        return x,y-3*sin(t*pi),z+(t-.5)*30*(1-.4*(x/45)**4)+10*(1-t)*max(0,1-abs(x/14))
    patch([[glass(i/4,j) for j in range(19)] for i in range(5)],
          lambda i,j:'aeeafe' if j in (3,12) or i==1 and j in (4,13) else ['123453','206598','358bd2','7dd8fa'][i])
    frame=[glass(0,j) for j in range(19)]+[glass(1,j) for j in range(18,-1,-1)]
    stripe(frame,4.0,graphite,6,True)
    stripe([(x,y-4,z) for x,y,z in frame],1.3,alloy,4,True)
    section('Padded hood')
    def hood(a,t):
        # The bulkiest quilting is on the outside of the crown.
        r=54+40*sin(pi*t)
        return r*sin(a),44-(53+28*sin(pi*t))*cos(a),685+109*t-33*cos(a)
    grid([[hood(j*tau/24,t) for j in range(24)] for t in (0,.1,.25,.5,.75,.9,1)],
         lambda i,j:acid if i==4 else lime,cap=False)
    stripe([hood(j*tau/24,1) for j in range(24)],8,'5b4b37',6,True)
    for a in (2.76,3.52):
        foil([hood(a,i/7) for i in range(8)],1.9,'9d9721')
    section('Open storm collar')
    for s,side in SIDES:
        stripe([(s*64,21,752),(s*61,-24,741),(s*46,-56,722),(s*16,-75,672)],
               [18,20,16,8],slate,8)
        stripe([(s*68,21,763),(s*66,-32,751),(s*47,-64,729),(s*13,-79,671)],
               [5,6,5,3],acid,5)
    patch([[ellipse(body,t*z/1400,669+11*j,6) for t in (-1,-.5,0,.5,1)]
           for j,z in enumerate((430,545,697,773,814,876,940,913))],graphite)
    foil([ellipse(body,0,z,9) for z in range(671,751,10)],1.9,alloy)
    section('Bias storm flap')
    angles=[-.37,-.35,-.3,-.17,.08,.42,.76,1.06,1.23]
    patch([[ellipse(body,a+.24*u,560+18*i+10*u,8) for u in (-1,-.82,0,.85,1)]
           for i,a in enumerate(angles)],lambda i,j:slate if j in (1,2) else graphite)
    foil([ellipse(body,a-.24,550+18*i,8) for i,a in enumerate(angles)],2.8,acid)
    pip(ellipse(body,.99,697,11),7,alloy)
    patch([[ellipse(body,pi-.83+1.66*i/9+.34*u,562+15*i,6) for u in (-1,-.4,.4,1)] for i in range(10)],slate)
    section('Cropped split jacket')
    patch([[(83*sin(a),-69*cos(a),z) for a in [(-pi+gap)*(1-j/12) for j in range(25)]]
           for gap,z in ((.32,531),(.22,543),(.075,557),(.05,571))],lambda i,j:acid if i==0 else lime)
    for s,side in SIDES:
        for j in (0,1):
            pip((s*(15+28*j),-70+8*j,553),4,alloy)
        section(side+' knee shield')
        x=s*60
        loft([(233,15,7,x,-54),(246,26,10,x,-59),(280,33,12,x,-62),(308,21,8,x,-58)],
             slate,7,smooth=False)
        foil([(x,-70,241),(x,-76,270),(x,-71,301)],[2,8,2],graphite)
        for k in (-1,1):
            pip((x+k*24,-68,273),3.7,alloy)
        # Webbing passes through the shield. The buckles remain rigid at the side.
        for z,r,d in ((249,46,53),(287,50,56)):
            grid([[(s*(60+(r+h)*sin(a)),-5-(d+h)*cos(a),z+w+3*sin(a))
                   for a in [tau*j/16 for j in range(16)]]
                  for w,h in ((-7,1),(-5,3),(5,3),(7,1))],
                 lambda i,j:slate if i==1 else graphite,cap=False)
            box((s*(r+64),-5,z+3),(5,15,12),alloy,1.3)
        section(side+' boot trim')
        foil([(s*78,-34,86),(s*78,-35,137),(s*75,-36,173),(s*76,-40,216)],3,alloy)
        patch([[(s*(71+(29+1.5*i)*sin(a)),-(32+1.55*i)*cos(a),110+22*i-14*sin(a)) for a in (.37,1,1.6,2.1,2.6,3)]
               for i in range(6)],lambda i,j:pink if i in (2,3) else slate)
        for k in range(3):
            y=-74+k*15
            foil([(s*(71-y*.16)+j,y,30+6*k+8*(1-(j/24)**2)) for j in (-22,0,22)],3,LINEN)
        section(side+' cuff zip')
        foil([seam(s,j,1,4) for j in range(9,16)],2.2,alloy)
        if s<0:
            foil([seam(s,j,3,3) for j in range(3,8)],2.5,alloy)
    for title,p,rot in [('Left chest pocket',(56,-61,607),(.04,.18,.46)),
                        ('Right thigh pocket',(-85,-64,394),(0,.2,-.34))]:
        section(title)
        x,y,z=p
        box(p,(42,22,68),'af8765',4,rot)
        box((x,y-12,z+23),(44,8,17),LINEN,2,rot)
        stripe([(x-6,y-16,z-24),(x+1,y-16,z+16)],3,graphite)
        pip((x,y-19,z+18),3,alloy)
    metres(1.867)
