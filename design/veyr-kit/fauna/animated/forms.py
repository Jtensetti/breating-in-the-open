"""Loft and faceted quill surfaces shared by the fauna studies."""
import numpy as np
from math import sin, cos, pi
from skin import linear

def unit(v):
    return v / np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))

def surface(rig,key,p,tri,color,mat='Pigment',smooth=True,blend=None):
    p=np.asarray(p)
    tri=np.asarray(tri)
    a,b,c=p[tri].transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    assert (np.linalg.norm(normals,axis=1)>1.e-12).all()
    col=linear(color) if isinstance(color,str) else np.asarray(color)
    if smooth:
        n=np.zeros_like(p,dtype=float)
        for ids in tri.T: np.add.at(n,ids,normals)
        n=unit(n)
    else:
        p=p[tri.reshape(-1)]
        n=unit(normals).repeat(3,0)
        if np.ndim(col)==2:col=col[tri.reshape(-1)]
        if blend:blend=(blend[0],np.asarray(blend[1])[tri.reshape(-1)])
        tri=np.arange(len(p))
    rig.add(key,p,n,col,tri,mat,blend)

def loft(rig,key,rows,color,sides=12,mat='Pigment',smooth=True,axis=(1,0,0),twist=0,
         blend=None,bevel=.0):
    """Samples are (x,y,z,width,depth). Endpoint disks have real, nonzero radii."""
    center=np.array(rows)[:,:3]
    tangent=unit(np.gradient(center,axis=0))
    u=np.array(axis,dtype=float)
    points=[]
    for i,(_,_,_,rx,ry) in enumerate(rows):
        v=unit(np.cross(tangent[i],u))
        u=np.cross(v,tangent[i])
        for j in range(sides):
            a=2*pi*j/sides+twist
            r=1+bevel*(-1)**j
            points.append(center[i]+r*(u*rx*cos(a)+v*ry*sin(a)))
    t=[]
    for i in range(len(rows)-1):
        for j in range(sides):
            k=i*sides+j
            m=i*sides+(j+1)%sides
            t.extend([(k,m,k+sides),(m,m+sides,k+sides)])
    end=(len(rows)-1)*sides
    for j in range(1,sides-1):
        t.extend([(0,j+1,j),(end,end+j,end+j+1)])
    col=color if isinstance(color,str) else np.repeat([linear(h) for h in color],sides,axis=0)
    if blend:blend=(blend[0],np.repeat(blend[1],sides))
    surface(rig,key,points,t,col,mat,smooth,blend)

def oval(rig,key,at,r,color,sides=12,mat='Pigment',smooth=True):
    x,y,z=at
    rows=[]
    for a in np.linspace(-1.5,1.5,8):
        rows.append((x,y+r[1]*sin(a),z,r[0]*cos(a),r[2]*cos(a)))
    loft(rig,key,rows,color,sides,mat,smooth)

def blade(rig,key,start,tip,out,width,color,ridge=.4):
    a,b,d=map(np.array,(start,tip,out))
    u=unit(np.cross(b-a,d))*width
    m=a+(b-a)*.4
    bump=unit(d)*width*ridge
    # The central fold carries the highlight and the reverse face closes the cut.
    pts=[a,m+u,b,m-u,m+bump,m-bump*.35]
    tri=[(i,(i+1)%4,4) for i in range(4)]+[((i+1)%4,i,5) for i in range(4)]
    if np.dot(np.cross(pts[1]-a,pts[4]-a),d)<0: tri=[(a,c,b) for a,b,c in tri]
    surface(rig,key,pts,tri,linear(color)*np.array([.56,.86,1.12,.91,1.05,.64])[:,None],smooth=False)
