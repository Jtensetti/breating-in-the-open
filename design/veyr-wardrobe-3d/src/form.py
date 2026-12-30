"""Shared metre-scale modelling tools for the Veyr wardrobe study. Blender 4.3."""
from math import *
from mathutils import Vector, Euler
from collections import defaultdict
import bpy
import bmesh
import random

_parts={}
_colours={}
_current='Body'


def reset():
    _parts.clear()
    _colours.clear()
    section('Body')
    random.seed(221)


def section(name):
    global _current
    _current=name


def mat(name,color,metal=0.,rough=.62,alpha=1.):
    key='@'+name
    values=(color,metal,rough,alpha)
    if key in _colours and _colours[key]!=values:
        key += '.'+str(color)
    _colours[key]=values
    return key


def _linear(x):
    return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4


def _material(k):
    value,metal,rough,alpha=_colours.get(k,(k,0.,.62,1.))
    s=value.lstrip('#')
    if len(s)==3: s=''.join(c*2 for c in s)
    rgb=tuple(_linear(int(s[i:i+2],16)/255) for i in [0,2,4])
    m=bpy.data.materials.new(k[1:] if k.startswith('@') else 'Pigment '+s.upper())
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=rgb+(1.,)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    p.inputs['Alpha'].default_value=alpha
    m.diffuse_color=rgb+(alpha,)
    m.metallic=metal
    m.roughness=rough
    if alpha<1:
        m.surface_render_method='BLENDED'
    return m


def mesh(verts,faces,col,smooth=True):
    vs,fs,ms,ss=_parts.setdefault(_current,([],[],[],[]))
    off=len(vs)
    vs.extend(tuple(v) for v in verts)
    for i,face in enumerate(faces):
        if len(face)<3:continue
        fs.append(tuple(x+off for x in face))
        ms.append(col[i] if isinstance(col,list) else col)
        ss.append(bool(smooth and len(face)<6))


def _place(points,p,rot):
    A=Euler(rot).to_matrix() if rot is not None else None
    centre=Vector(p)
    return [centre+(A@Vector(v) if A else Vector(v)) for v in points]


def _skin(m,n,loop=False,cap=True):
    f=[]
    for i in range(m if loop else m-1):
        a,b=i*n,((i+1)%m)*n
        for j in range(n):
            h=(j+1)%n
            f.append((a+j,a+h,b+h,b+j))
    if cap and not loop:
        f.extend([tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))])
    return f


def ball(p,r,col,n=16,m=10,rot=None):
    rx,ry,rz=r if hasattr(r,'__iter__') else (r,r,r)
    vs=[]
    for i in range(1,m):
        t=pi*i/m
        for j in range(n):
            a=tau*j/n
            vs.append((rx*sin(t)*sin(a),-ry*sin(t)*cos(a),-rz*cos(t)))
    f=_skin(m-1,n,cap=False)
    bot=len(vs)
    vs.extend([(0,0,-rz),(0,0,rz)])
    for j in range(n):
        k=(j+1)%n
        f.extend([(bot,k,j),(bot+1,bot-n+j,bot-n+k)])
    mesh(_place(vs,p,rot),f,col)


def box(p,size,col,bevel=0,rot=None):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:
        v.co=Vector(tuple(v.co[i]*size[i] for i in range(3)))
    if bevel>0:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(bevel,.48*min(size)),segments=2,profile=.5,affect='EDGES')
    bm.verts.index_update()
    mesh(_place([v.co for v in bm.verts],p,rot),[tuple(v.index for v in f.verts) for f in bm.faces],col,False)
    bm.free()


def loft(rows,col,n=32,folds=0,amp=0.,phase=0.,cap=True,smooth=True):
    vs=[]
    for row in rows:
        z,rx,ry=row[:3]
        cx,cy=row[3:5] if len(row)>4 else (0,0)
        power=row[5] if len(row)>5 else amp
        for j in range(n):
            a=tau*j/n
            q=1+power*sin(folds*a+phase)
            vs.append((cx+rx*q*sin(a),cy-ry*q*cos(a),z))
    mesh(vs,_skin(len(rows),n,cap=cap),col,smooth)


def tube(points,r,col,n=10,closed=False,cap=True,smooth=True):
    pts=[]; radii=[]
    for i,p in enumerate(points):
        v=Vector(p)
        if not pts or (v-pts[-1]).length>1e-7:
            pts.append(v)
            radii.append(max(.000025,r[i] if hasattr(r,'__len__') else r))
    if closed and len(pts)>1 and (pts[-1]-pts[0]).length<1e-7:
        pts.pop(); radii.pop()
    m=len(pts)
    if m<2:return
    axes=[]
    for i,p in enumerate(pts):
        d=pts[(i+1)%m] if i<m-1 or closed else p
        a=pts[i-1] if i>0 or closed else p
        tangent=(d-p).normalized()+(p-a).normalized()
        if tangent.length<1e-5:tangent=d-p
        axes.append(tangent.normalized())
    u=axes[0].orthogonal().normalized()
    if abs(axes[0].z)<.85:u=axes[0].cross(Vector((0,0,1))).normalized()
    frames=[u]
    for i in range(1,m):
        u=axes[i-1].rotation_difference(axes[i])@u
        frames.append(u)
    twist=0.
    if closed:
        last=axes[-1].rotation_difference(axes[0])@u
        twist=atan2(axes[0].dot(last.cross(frames[0])),last.dot(frames[0]))/m
    vs=[]
    for i,p in enumerate(pts):
        u=frames[i];v=axes[i].cross(u)
        for j in range(n):
            a=tau*j/n+twist*i
            vs.append(p+radii[i]*(u*cos(a)+v*sin(a)))
    mesh(vs,_skin(m,n,closed,cap),col,smooth)


def curve(points,r,col,n=8,steps=4,closed=False):
    a=[Vector(p) for p in points]
    if len(a)<2:return
    radii=r if hasattr(r,'__len__') else [r]*len(a)
    out=[];widths=[]
    def index(i):return i%len(a) if closed else max(0,min(i,len(a)-1))
    for i in range(len(a) if closed else len(a)-1):
        p,q,s,t=[a[index(i+j)] for j in (-1,0,1,2)]
        for j in range(steps):
            f=j/steps
            out.append(.5*(2*q+(-p+s)*f+(2*p-5*q+4*s-t)*f*f+(-p+3*q-3*s+t)*f**3))
            widths.append(radii[i]*(1-f)+radii[index(i+1)]*f)
    if not closed:out.append(a[-1]);widths.append(radii[-1])
    tube(out,widths,col,n,closed=closed)


def link(a,b,r1,r2,col,n=16):
    tube([a,b],[r1,r2],col,n)


def ring(p,rx,ry,r,col,n=36):
    tube([(p[0]+rx*sin(tau*i/n),p[1]-ry*cos(tau*i/n),p[2]) for i in range(n)],r,col,8,True)


def ellipse(p,rx,ry,r,col,n=36):
    tube([(p[0]+rx*cos(tau*i/n),p[1],p[2]+ry*sin(tau*i/n)) for i in range(n)],r,col,8,True)


def finish(collection):
    mats={}; objects=[]
    for part,(vs,fs,cols,smooth) in _parts.items():
        data=bpy.data.meshes.new(part)
        data.from_pydata(vs,[],fs)
        data.update()
        idx={}
        for poly,k,f in zip(data.polygons,cols,smooth):
            if k not in mats:mats[k]=_material(k)
            if k not in idx:
                idx[k]=len(idx);data.materials.append(mats[k])
            poly.material_index=idx[k]
            poly.use_smooth=f
        data.validate(verbose=False)
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data);bm.free()
        data.update()
        obj=bpy.data.objects.new(part,data)
        collection.objects.link(obj)
        objects.append(obj)
    return objects

