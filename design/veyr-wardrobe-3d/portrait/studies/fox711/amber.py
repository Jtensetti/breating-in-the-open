"""Fit the stylized amber gaze to either winter coat without changing a shader contract."""
import numpy as np
from coat import foreground
from build import normalize
U=1.81/910
def eyes(hi):
    coords=[];palette=[];faces=[]
    factor=2 if hi else 1
    for side in (-1,1):
        def add(x,z,tint,d):
            # Anatomical plane for the oblique orbit, with the brow sloping away.
            dx=abs(x)-20.5
            roof=-float(foreground(x,z)) if z>829 else 46.4-.48*dx-.012*dx*dx-.15*(z-821.)
            coords.append([x,z,roof+d]);palette.append(tint)
            return len(coords)-1
        def tri(a,b,c):
            faces.append((a,b,c) if side>0 else (a,c,b))
        def disk(n,fn,rings):
            mid=fn(0,0,rings[0][1])
            prev=None
            for r,col in rings:
                loop=[fn(r*np.cos(a),r*np.sin(a),col) for a in np.arange(n)*np.pi*2/n]
                for i in range(n):
                    if prev is None:tri(mid,loop[i-1],loop[i])
                    else:
                        tri(prev[i-1],loop[i-1],loop[i]);tri(prev[i-1],loop[i],prev[i])
                prev=loop
        def sclera(u,v,col):
            x=side*(20.5+13.84*u)
            z=821.05+1.23*u+5.69*v-.1*u*u+.35*side+min(0,.78*side-.46)*max(v,0)
            val=np.array(col)*(1-.52*max(v,0))
            return add(x,z,val,1.95+2.4*(1-u*u-v*v))
        # Two concentric colour stops make a narrow lid and eye rim.
        disk(24*factor,sclera,[(.62,[.89,.8,.67]),(.98,[.76,.61,.49]),(1.005,[.019,.005,.004]),(1.145,[.037,.006,.003])])
        def pupil(u,v,col,offset=0):
            x=side*(19.3+7.25*u)+2.73
            t=(abs(x)-20.5)/13.84
            center=821.05+1.23*t-.1*t*t+.35*side
            dz=(5.44*v+.15+min(0,.78*side-.46)*max(v,0))*np.sqrt(1-t*t)
            z=center+dz
            val=np.array(col)*(1-.55*max(v,0))
            return add(x,z,val,2.68+2.4*(1-t*t-(dz/5.69)**2)+offset)
        def iris(u,v,k):
            base=np.array([.78,.395,.065])*(.85-.40*v+.064*np.sin(23*np.arctan2(v,u)))
            tint=base if k==1 else ([.032,.009,.005] if k==2 else [.003,.002,.004])
            return pupil(u,v,tint)
        disk(20*factor,iris,[(.73,0),(.75,1),(.89,1),(1,2)])
        for cx,cy,r in [(-.26*side,.30,.15),(.27*side,-.28,.073)]:
            disk(7*factor,lambda u,v,col:pupil(cx+r*u,cy+r*v,[1.,1.,.98],.47),[(1,0)])
        last=None
        for t in np.linspace(0,1,9*factor):
            ax=8.6+24.5*t
            z=833.1+3.7*side*(1-t)+3.6*np.sin(3.43*t)-2.*t
            w=.08+np.sin(np.pi*t)**.64*(2.14-1.10*t)
            belt=[add(side*ax,z+k*w,[.069,.013,.007],2.3-.94*k*k)for k in [-1,0,1]]
            if last:
                for i in [0,1]:
                    tri(last[i],belt[i],belt[i+1]);tri(last[i],belt[i+1],last[i+1])
            last=belt
    p=np.asarray(coords)*U;triangles=np.array(faces)
    xyz=p[triangles]
    normal=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    if normal[:,2].min()<1.e-13:raise ValueError(('eye geometry fold',np.min(normal[:,2]),np.where(normal[:,2]<=0)))
    n=normalize(np.stack((.32*np.sign(p[:,0])+.035*(p[:,0]/U-np.sign(p[:,0])*20.5),.05*(p[:,1]/U-821),np.ones(len(p))),1))
    return dict(POSITION=p,NORMAL=n,COLOR_0=np.array(palette),TEXCOORD_0=p[:,:2],
        JOINTS_0=np.broadcast_to([18,0,0,0],(len(p),4)),WEIGHTS_0=np.broadcast_to([1.,0.,0.,0.],(len(p),4))),triangles

