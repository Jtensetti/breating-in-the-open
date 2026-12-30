"""812 · Spruce forest guide. Waxed cape with a runoff point between each pocket pair."""
from math import cos, sin, tau
from form import section
import bear_men as b


def build():
    b.scale(2.168,900)
    fur, light, shadow, hide = '924e2b','ac6c36','512c1c','653322'
    olive, dark, lining, flax = '514733','383324','332c23','d5a862'
    web, edge, button = 'ce8421','93511b','e9c48c'
    b.portrait(fur,light,shadow,'ceb08a','62301c','2f2525',1.04,1.08,54,1,beard=8)
    b.legs('4b3b34','4c3025','785031','75532f',185,88,'322722')
    section('Short brush')
    b.orb((0,100,413),(26,38,32),fur,12,8)
    for s,side in b.SIDES:
        section(side+'map case')
        def pouch(z,w,h,d):
            return (z,w,h,s*(96+d*.63),-47-d*.76)
        b.shape([pouch(277,42,19,46),pouch(284,47,24,46),pouch(380,46,22,44),
                 pouch(390,40,17,42),pouch(425,37,11,18)],'8e4126',12,.46,
                lambda i,a,x,y,z: (s*(125+(s*x-125)*.76)-s*(y+80)*.65,
                                  -80+(s*x-125)*.65+(y+80)*.76,z))
        b.shape([pouch(350,43,14,57),pouch(355,46,16,57),pouch(384,48,18,53),
                 pouch(392,45,19,45)],'a1512d',12,.5,
                lambda i,a,x,y,z: (s*(129+(s*x-129)*.76)-s*(y+87)*.65,
                                  -87+(s*x-129)*.65+(y+87)*.76,z))
        b.orb((s*143,-103,362),(8,5,9),button,9,5,(0,0,s*.71))
    section('Waxed cape and rain points')
    body = [(445,146,128),(454,145,128),(481,133,117),(512,121,107),(535,120,110),
            (575,128,117),(622,141,121),(675,149,116),(715,146,101),(744,126,91),
            (760,97,82),(767,76,71)]
    def cut(i,a,x,y,z):
        q = 1 if i<=1 else .27 if i==2 else 0
        # A long central point in front and two shorter points to either side of the tail.
        drop = (104*(1-abs(sin(a)))**2 if y<0 else 69*max(0,1-abs(abs(sin(a))-.38)/.18)-15*max(0,1-abs(sin(a))/.32))
        return x,y,z-q*drop + q*4*sin(7*a)
    b.shape(body,lambda i,j: dark if i==0 else olive,32,warp=cut,cap=False)
    b.pipe([cut(0,a,146*sin(a),-128*cos(a),445) for a in [tau*i/32 for i in range(32)]],
           1.8,flax,4,True)
    section('Double storm hood')
    def hood(i,a,x,y,z):
        return x,y,z-max(0,cos(a))**3*(z-709)-max(0,-cos(a))**4*max(0,790-z)*.6
    b.shape([(731,105,107),(753,101,118),(765,99,110),(782,104,112),
             (797,108,109),(802,102,105),(796,96,98),(757,87,91),(730,80,89)],
            lambda i,j:lining if i>5 else dark if i in (0,4) else '46422b',28,warp=hood,cap=False)
    section('Load belt and V straps')
    b.shape([(506,126,116),(509,127,117),(532,127,117),(535,126,116)],
            lambda i,j: web if i==1 else edge,24,cap=False)
    b.buckle((0,-123,521),42,39,5)
    for rear in (False,True):
        sg = 1 if rear else -1
        b.band([(0,sg*120,535),(0,sg*122,576),(0,sg*126,626)],31,6,web)
        b.buckle((0,sg*133,626),32,29,3,dye=edge)
        for s,side in b.SIDES:
            points = [b.on(body,s*x,z,6,rear) for x,z in [(0,624),(27,650),(53,680),
                                                            (73,709),(92,733)]]
            points += [(s*106,sg*69,744),(s*118,sg*42,749),(s*121,0,751)]
            b.band(points,30,7,web)
            b.buckle((s*76,sg*101,711),37,24,4,s*.51*(-sg))
    section('Cross stitches and belt loops')
    for sg in (-1,1):
        for j in (-1,1):
            b.pipe([(-12*j,sg*136,614),(12*j,sg*136,638)],1.9,edge)
            b.buckle((78*j,sg*94,520),18,33,2.1,-.66*j*sg,dye=edge)
    def thread(angle,lift):
        x,y,z = cut(0,angle,149*sin(angle),-131*cos(angle),445)
        return x,y,z+lift
    for k in range(64):
        a=k*tau/64
        b.pipe([thread(a,3 if k%2 else 11),thread(a+tau/64,11 if k%2 else 3)],1.1,flax,4)
    section('Hemp rope coil')
    for j in range(3):
        b.pipe([(56+12*sin(a)+4*j+14*cos(a),-125+j*7+cos(a)*13,
                 657+33*cos(a)+2*j) for a in [tau*i/16 for i in range(16)]],4.7,
               ('b17a44','dbab68','c0945c')[j],6,True)
    for z in [680,686,692]:
        b.pipe([(55,-116,z+4),(61,-128,z+4),(79,-125,z-4),(88,-107,z-6)],4,'bb8652',6)
    for s,side in b.SIDES:
        section(side+'forearm')
        b.shape([(452,31,31,s*206,-24),(460,34,32,s*205,-22),(483,39,39,s*202,-22),
                 (523,42,40,s*179,-9),(557,42,43,s*168,0),(574,44,44,s*161,1),
                 (594,43,40,s*154,2),(632,39,44,s*143,2),(698,35,38,s*126,0)],fur,14)
        section(side+'paw')
        b.paw(s,206,-24,462,fur,'31221d')
        section(side+'layered sleeve')
        for layer,z0 in enumerate([517,605]):
            x=179 if not layer else 157
            def bell(i,a,px,py,pz):
                return px,py,pz+(1 if i<2 else .25 if i==2 else 0)*(16*s*sin(a)+9*cos(a*3))
            b.shape([(z0,53,74,s*x,0),(z0+5,55,74,s*x,0),(z0+43,54,68,s*(x-9),2),
                     (z0+87,50,68,s*(x-25),0),(z0+123,39,54,s*(x-42),0),
                     (z0+138,20,28,s*(x-50),0)],lambda i,j: flax if i==0 else olive,16,warp=bell,cap=False)
        section(side+'gusset and buttons')
        for sg in (-1,1):
            b.band([(s*143,sg*53,512),(s*147,sg*67,552),(s*140,sg*70,588),
                    (s*132,sg*67,622)],24,6,'b28960')
            for x,z in [(146,540),(142,573)]:
                b.orb((s*x,sg*74,z),(8,5,9),button,8,5)
