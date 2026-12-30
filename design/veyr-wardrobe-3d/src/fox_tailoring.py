"""Fitted and gathered sleeve patterns for the four Salt Hoof variations."""
from fox_men import *


def tailoring(body, sleeve, cuff, girth, reach, swell, dye=None, pleat=.05):
    """Reshape the 19 rings of each full sleeve without separating the shoulder."""
    rows=tunic(body,body,girth,reach)
    points,faces,cols,_=form._parts['Shoulders and continuous sleeves']
    offset=len(points)-2*19*16
    assert offset==294 and len(swell)==19
    for side in range(2):
        s=2*side-1
        for i,k in enumerate(swell):
            base=offset+(side*19+i)*16
            ctr=sum((Vector(p) for p in points[base:base+16]),Vector())/16
            for j in range(16):
                x,y,z=points[base+j]
                scale=k*(1+pleat*sin(5*tau*j/16+.28*i+s)*min(1,i*.35,max(0,(14-i)*.3)))
                # Leave room for the seam on the inside of a gathered sleeve.
                shift=max(0,(k-1)*25)*.66
                points[base+j]=(ctr.x+s*shift+(x-ctr.x)*scale,ctr.y+(y-ctr.y)*scale,z)
    for n,f in enumerate(faces):
        if max(f)<offset or len(f)!=4:
            continue
        i=((max(f)-offset)//16)%19
        j=(f[3]-offset)%16
        s=1 if max(f)>=offset+19*16 else -1
        col=cuff if i>=13 else sleeve
        cols[n]=dye(i,j,s,col) if dye else col
    def seam(s,i,j,bias=2):
        a=j*tau/16
        x,y,z=points[offset+(int(s>0)*19+i)*16+j%16]
        return x+s*bias*sin(a), y-bias*cos(a),z
    return rows,seam


def foil(path, radius, col):
    """Small raised piping, economical enough to follow the seam."""
    stripe(path,radius,col,4)


def bosses(at,col,scale=1):
    """Leaf pairs with a curling centre stem, sewn to a two-axis surface."""
    foil([at(.22*sin(i),i/7) for i in range(8)],1.26*scale,col)
    for j in range(4):
        s=1-2*(j%2)
        h=.02+j*.178
        foil([at(0,h),at(s*.53,h+.15),at(s,h+.21),at(s*.86,h+.29)],
             [1.1,2.4*scale,1.3,.25],col)


def chain(at,col,n=14):
    foil([at(-1+2*j/n) for j in range(n+1)],1.9,col)


def ribbon(path,col,trim):
    """Alternating colour along the selvage of a strap."""
    rows=[[fn(x) for x in (-1,-.77,.77,1)] for fn in path]
    patch(rows,lambda i,j:col if j==1 else trim)


def concho(p,metal,r=14):
    x,y,z=p
    ball(p,(r,4,r),metal,10,4)
    stripe([(x+r*.86*sin(tau*j/10),y-2,z+r*.86*cos(tau*j/10)) for j in range(10)],
           1.7,metal,4,True)
    foil([(x+r*.6*sin(tau*j/8),y-4,z+r*.6*cos(tau*j/8)) for j in (0,3,6,1,4,7,2,5,0)],1.14,HONEY)
