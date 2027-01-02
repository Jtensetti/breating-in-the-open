"""Winter Guest from the Cinderweald. Live leaves above, enamel copies below."""
from horn_garden import *


def build():
    k=3
    portrait(k)
    fir='3d3a1c'
    moss='525328'
    gilt=form.mat('Filigree gold','d9a13f',.78,.31)
    flame=form.mat('Cinder enamel','e56013',.4,.28)
    rows=body(k,fir,fir)
    panel=skirt(k,fir,'655125')
    for s,side in SIDES:
        legs(k,s,side,INK,'724724')
        arm=arms(k,s,side,lambda i,j:WHEAT if i==0 else fir,
                 [1.32,1.21,1.15,1.12,1.09,1.08,1.08,1.14,1.12,1.14,1.12,1.1,1.08,1,1,1])
        section(side+' sleeve filigree')
        path=[on(arm,s*x,z,3) for x,z in [(151,468),(139,503),(128,527),(123,552),(115,572)]]
        pipe(path,1.6,WHEAT)
        for i,p in enumerate(path[:4]):
            for j in (1,-1):
                leaf(p,(p[0]+j*12,p[1]+1,p[2]+18),2.65,WHEAT)
        section(side+' raised ridges')
        # High articulated shoulder fans arc from the front seam to the blade.
        for j in range(3 if s<0 else 1):
            def mantle(t,u):
                a=(u-.5)*pi
                x=(31,62,81)[j]+(74,61,65)[j]*t+14*cos(a)*t
                y=(38+21*t)*sin(a)
                z=(719,704,664)[j]-(14,45,68)[j]*t+14*sin(pi*t)-35*abs(sin(a))**3
                return s*x,y,z
            sheet(mantle,5,12,lambda i,l:moss if i>2 else fir)
            pipe([mantle(1,i/12) for i in range(13)],3.3,WHEAT,5)
            if j==0:
                band([mantle(0,0),on(rows,s*38,644,6),on(rows,s*15,601,5)],10,4,WHEAT)
        section(side+' falling waves')
        for j in range(3 if s<0 else 2):
            def fall(t,u):
                a=s*(.38+.13*j+1.50*u+.13*sin(4*t+u))
                extent=92+j*108+(53 if s<0 else 38)
                z=555-t*(extent+21*cos(7*u+2*j)+24*sin(4*u))
                # Offset tiers consistently by height so their piping clears lower folds.
                f=min(1,(560-z)/110)
                x,y,h=panel(a,z,(10+(2-j)*11)*f)
                return x,y,h
            sheet(fall,5,13,lambda i,l:moss if j%2 else fir)
            pipe([fall(1,i/13) for i in range(14)],3.2,WHEAT,4)
            pipe([fall(i/5,0) for i in range(6)],2,WHEAT,4)
        section('Gold jacket piping')
        facing(rows,s,[(22,552,3),(16,607,4),(43,654,3),(41,680,3),(24,718,3)],2.4,WHEAT)
        facing(rows,s,[(21,554,3),(26,610,4),(41,670,3),(49,698,3),(26,720,3)],2.4,WHEAT,True)
    section('Spine tree')
    def back(x,z):
        if z>=580:return on(rows,x,z,4,True)
        px,py,pz=panel(pi-x/84,z,7)
        return px,py,pz
    pipe([back(0,z) for z in (455,484,516,543,560,580,609,636,664,693,717)],
         [1.4,1.8,2,4.2,5.3,5,4,3.8,3,2,1.2],gilt,6)
    for s,side in SIDES:
        for i in range(4):
            for direct in (-1,1):
                z=(606 if direct>0 else 572)+direct*21*i
                stretch=44-6*i
                branch=[back(s*stretch*u,z+direct*35*u**.73) for u in (0,.26,.56,.8,1)]
                pipe(branch,[2.8,2.4,2,1.6,.6],gilt,5)
                for j in (2,3):
                    x,y,h=branch[j]
                    pipe([(x,y,h),back(x-s*2,h+direct*14)],1.27,gilt,4)
    section('Chest tree')
    pipe([on(rows,0,z,2) for z in (591,631,655,673,694,717)],2.2,WHEAT)
    for s,side in SIDES:
        for z in (649,665,681):
            pipe([on(rows,s*x,z+dz,3) for x,dz in ((0,0),(12,8),(24,17))],1.6,WHEAT)
    section('Jacket hooks')
    for z in (563,586,610):
        p=on(rows,0,z,4)
        pipe([(x,p[1],z) for x in (-12,12)],2.1,gilt)
        for s,side in SIDES:orb((s*12,p[1],z),4,gilt,7,4)
    for j in range(33):
        a=tau*j/33
        section('Enamel %02d'%(j//3))
        # Each copy is a closed setting with two enamel facets on each half.
        start=V(panel(a,141+11*sin(5*a),16))
        point=start+V((sin(a)*10,-cos(a)*10,-29))
        mid=start.lerp(point,.46)
        w=V((cos(a),sin(a),0))*9
        out=(sin(a),-cos(a),.25)
        plate([start,mid+w*.81,point,mid-w],out,2,4,(flame,flame,gilt,flame),gilt)
        pipe([panel(a,157+11*sin(5*a),2),start],1.6,gilt,4)
