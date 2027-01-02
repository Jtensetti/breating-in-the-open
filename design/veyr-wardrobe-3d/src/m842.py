"""842 · Lyrhaven lock keeper. The ochre shoulder cloth leaves the lever hand free."""
from math import sin, cos, pi
from form import section
import bear_men as b


def build():
    b.scale(2.206,900)
    fur,shade,light = 'f0ddc0','aa8465','fff1d8'
    navy,blue,deep = '34394e','454963','22293e'
    ochre, ivory, braid = 'ba7221','ffdeb0','d9a14f'
    b.portrait(fur,light,shade,'947668','ae835e','272427',1,1.18,49,1,beard=17)
    b.legs('caa470','373137','564329','33303a',171,96,'302726',strapped=True)
    section('Crossover jacket')
    jacket = [(493,113,94),(529,112,103),(562,111,102),(576,118,108),(591,125,108),
              (608,120,110),(640,127,116),(664,135,118),(710,140,110),
              (741,131,95),(764,111,88),(779,87,72)]
    b.shape(jacket,navy,24)
    section('Overlap and welt')
    rows = []
    for z,x,w in [(557,-42,31),(590,-17,30),(628,12,32),(669,46,34),
                  (716,72,35),(746,87,31),(771,81,18)]:
        rows.append([b.on(jacket,x+w*k/4,z,6+3*sin(1.7*k)) for k in range(-4,5)])
    b.panel(rows,lambda i,j: deep if j==0 else blue if j in (1,5,6) else navy,10)
    b.pipe([r[0] for r in rows],1.6,braid)
    section('Pale rear brush')
    b.orb((0,91,386),(22,32,31),fur,12,7)
    for s,side in b.SIDES:
        section(side+'jacket skirts')
        levels = [(304,178,129),(312,177,128),(350,166,121),(392,155,116),
                  (441,141,111),(475,128,104),(500,115,98),(527,110,93)]
        gaps = [(.0,.16),(.0,.16),(.0,.16),(.0,.19),(.0,.09),(.0,.02),(.0,.01),(.0,.01)]
        b.skirt(s,levels,gaps,navy,deep,braid)
        section(side+'open gusset')
        # Ivory triangular insert projects beyond the split on the outside seam.
        def insert(i,u):
            z,w,d = levels[i]
            a = pi/2 + (.44-.083*i)*u
            return s*(w+6)*sin(a),-(d+6)*cos(a),z-6
        coords = [[insert(i,u/4) for u in range(-4,5)] for i in range(6)]
        b.skin([row+[(x-5*s,y,z) for x,y,z in reversed(row)] for row in coords],'d7b78a')
        for k in (0,-1):
            b.pipe([p[k] for p in coords],3,blue)
        for z,w in [(323,172),(362,161)]:
            for v in [-17,17]:
                b.orb((s*(w+6),v,z),(4,9,10),b.brass,8,4)
            b.pipe([(s*(w+9),-17,z),(s*(w+10),17,z)],4,b.brass,6)
        section(side+'rolled sleeve')
        sleeve = [(492,44,47,190,-19),(497,46,48,190,-18),(504,44,49,190,-15),
                  (511,47,48,189,-14),(525,45,46,186,-12),(541,48,48,184,-9),
                  (564,46,50,180,-6),(581,49,53,177,0),(602,47,54,170,1),
                  (633,51,59,157,2),(674,54,60,145,3),(711,52,61,126,0),
                  (741,45,51,105,1),(755,28,30,96,0)]
        def fold(i,a,x,y,z):
            q = sin(6*a+i)*[0,0,1,1,1,4,3,3,2,2,2,0,0,0][i]
            return x+q*sin(a),y-q*cos(a),z+q+s*9*sin(a)
        b.shape([(z,w,d,s*x,y) for z,w,d,x,y in sleeve],
                lambda i,j: braid if i in (0,2) else 'dfc496' if 8<=i<=11 and abs(j-7.5-s*4)<=2 else navy,16,warp=fold)
        section(side+'forearm')
        b.shape([(455,31,34,s*194,-31),(468,36,36,s*194,-29),(491,37,36,s*193,-23),
                 (512,34,35,s*190,-17),(537,36,35,s*186,-8)],fur,14)
        section(side+'paw')
        b.paw(s,194,-31,465,fur,'49362e',1.08)
    b.sash(['a6783c','dcaa61','b77b35','e6bd77','86522a','b15127'],56,543,124,118,166,58,'b6803e',112,.51)
    section('Right shoulder mantle')
    # A continuous drape over the right sleeve from the pair of clasps
    # to the left side of the back. The open left flank faces the lever.
    lower = [(-50,-118,609),(-94,-98,614),(-143,-75,617),(-181,-65,606),
             (-211,-45,591),(-227,-21,582),(-231,14,587),(-214,45,607),
             (-188,70,615),(-149,84,630),(-109,106,628),(-65,125,636),
             (-17,128,647),(24,123,660),(59,116,663),(78,98,666)]
    upper = [(-46,-108,756),(-61,-87,770),(-72,-71,772),(-84,-58,781),
             (-93,-45,788),(-95,-21,790),(-97,10,793),(-88,38,790),
             (-83,57,788),(-73,69,786),(-65,81,784),(-35,94,784),
             (-14,98,783),(22,95,783),(51,83,783),(74,62,783)]
    def fold_at(i,t):
        x,y,z = [a*(1-t)+v*t for a,v in zip(lower[i],upper[i])]
        u = sin(t*pi)
        q = u*(11+5*sin(2.4*i))
        return (x-(q+18*u)*max(0,1-abs(i-5)/5)-18*max(0,1-abs(i-5.5)/4)*(1-t**4),
                y+(q+17*u+7*(1-t))*max(0,1-abs(i-5)/7)*max(-1,min(1,(i-5.5)*.49)),
                z+u*(8+20*max(0,1-abs(i-5)/5)))
    rows = [[fold_at(i,t) for i in range(16)] for t in (0,.025,.13,.29,.49,.65,.82,.94,1)]
    b.skin([row+[(x*.972,y*.972,z-2) for x,y,z in reversed(row)] for row in rows],ochre)
    b.pipe(rows[0],2.1,ivory)
    b.pipe(rows[2],1.6,ivory,5)
    for i in range(1,15):
        def leaf(j,t):
            x,y,z=fold_at(j,t)
            return x*1.017,y*1.017,z
        b.pipe([leaf(i,.13),leaf(i,.19),leaf(i+1,.27)],[1,5,.3],ivory,5)
    section('Mantle toggles')
    for z in [686,734]:
        for x in (-65,-33):
            b.orb((x,-115 if z==686 else -108,z),(9,6,11),b.brass,9,6)
        b.pipe([(-65,-118 if z==686 else -110,z),(-50,-120 if z==686 else -112,z),(-33,-118 if z==686 else -110,z)],4,b.brass,7)
