"""Two cambered, independently rooted wing pairs for the Cloud Orchard adults."""
from math import sin,cos,tau,pi
from form import ball,section,curve,mat
from fox_men import stripe,grid,SIDES

def wings(code,x,y,z,scale):
    length,reach,width,depth,short,edge,vein,tint={
        "V119":(424,72,31,116,.83,"874527","944b23","f9b051"),
        "V219":(247,102,36,96,1.51,"a16a2c","b17826","faba68"),
        "V319":(419,65,41,151,.91,"ac5933","ad5c25","ffbd66"),
        "V419":(376,47,28,149,.90,"95452c","ae5d33","febe74"),
        "V111":(426,51,32,115,.51,"7c3e21","985524","eebd83"),
        "V211":(449,71,38,122,.86,"985822","ad631f","faba5b"),
        "V311":(389,42,30,135,.78,"874c23","974218","eeb04b"),
        "V411":(385,67,35,162,.88,"b18849","92471f","ffbc53"),
        'V103':(408,48,37,110,.90,'743020','8c3d20','f6b471'),
        'V403':(415,29,25,147,.88,'8f5428','bf712d','ffc368'),
        'V203':(396,63,38,124,.84,'c68932','995319','ffba54')
    }[code]
    clear=mat('Orchard film',tint,.04,.32,.19)
    amber=mat('Reinforced margin','ef982d',.13,.37,.38)
    copper=mat('Copper branching vein',vein,.28,.38)
    def p(a,b,c):return x+scale*a,y+scale*b,z+scale*c
    for s,side in SIDES:
        def at(a,b,c):
            X,Y,Z=p(a,b,c)
            return s*X,Y,Z
        section(side+' wing socket')
        ball(at(0,0,0),tuple(q*scale for q in (14,12,29)),edge,16,10)
        stripe([at(14*sin(tau*i/32),6,29*cos(tau*i/32)) for i in range(32)],scale*2.7,edge,7,True)
        for j in (0,1):
            section(side+' wing socket')
            yy=24+(54 if code=='V219' else 32)*j
            zz=11-21*j
            xx=6-11*j
            curve([at(xx,3,zz),at(xx,yy-9,zz+4),at(xx,yy+1,zz)],[scale*v for v in (8,7,5)],edge,9)
            section(side+(' hind wing' if j else ' fore wing'))
            def leaf(u,t):
                w=width*(.72 if j else 1)*sin(pi*t)**.66*(.55+.97*t)+2.4-1.6*t
                d=(depth+(45 if j and code=='V219' else 0))*t+24*sin(pi*t)
                return at(xx+reach*(.32 if j else 1)*t+u*w,
                          yy+d+8*(1-u*u)*sin(pi*t)-u*w*.16,
                          zz-length*(short if j else 1)*t-9*u*sin(pi*t))
            grid([[leaf(a/6-1,i/36) for a in range(13)] for i in range(37)],
                 lambda i,k:amber if k in (0,11) else clear,closed=False,cap=False)
            rails=[-1,-.46,.08,.54,1]
            for u in rails:
                stripe([leaf(u,i/36) for i in range(37)],scale*(1.15 if abs(u)==1 else .82),copper,5)
            for i in range(3,34,3):
                for k,(a,b) in enumerate(zip(rails,rails[1:])):
                    stripe([leaf(a+(b-a)*r/4,(i+(r if k%2 else 4-r)*.49)/36) for r in range(5)],
                           scale*.53,copper,5)
