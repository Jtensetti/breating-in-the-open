"""Cold Store bear. Preserve its atlas and close actual lids over the globe."""
from math import cos, sin, radians
import numpy as np
from build import arr, writer
from expression import shapes,timing

def apply(d,b,code):
    if code!='V108' or d['meshes'][0]['name']!='V108_body':
        raise ValueError('Expected the Cold Store atlas')
    node,= [i for i,n in enumerate(d['nodes']) if 'mesh' in n]
    p=d['meshes'][0]['primitives'][0]
    a={k:arr(d,b,v).copy() for k,v in p['attributes'].items()}
    faces=arr(d,b,p['indices']).reshape(-1,3).astype(int).tolist()
    t,blink,gaze,_=timing(d,b,code)
    x=a['POSITION']
    eye_regions=[]
    # Weld the exported UV seams only for finding separate islands.
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _,inv=np.unique(x.round(6),axis=0,return_inverse=True)
    links=inv[faces]
    groups=connected_components(coo_matrix((np.ones(links.size),
        (links.ravel(),np.roll(links,1,1).ravel())),shape=(inv.max()+1,)*2),
        directed=False)[1][inv]
    def pick(at):
        seed=np.argmin(np.linalg.norm(x-np.array(at)/1000,axis=1))
        take=np.where(groups==groups[seed])[0]
        if len(take) not in range(50,74):raise ValueError('Atlas eye landmarks changed')
        return take
    extra={k:[] for k in a}
    close=[]; count=0
    for side in (-1,1):
        globe=pick([side*61,1994,164])
        brow=pick([side*65,2017,163])
        cheek=pick([side*66,1972,161])
        if len(set(np.r_[globe,brow,cheek]))!=sum(map(len,(globe,brow,cheek))):
            raise ValueError('Overlapping orbital regions')
        center=np.array([.06084*side,1.99368,.14976])
        axis=(x[brow]-x[brow].mean(0))
        r=radians(side*(20 if side>0 else 17))
        rot=np.array([[cos(r),-sin(r),0],[sin(r),cos(r),0],[0,0,1]])
        x[brow]=axis@rot.T+[.064*side,2.012+.0018*side,.146]
        a['NORMAL'][brow]=a['NORMAL'][brow]@rot.T
        x[cheek,1]+=.0034
        eye_regions.append((globe,brow,cheek,center,side))
        # Two curved eyelids. A dark narrow waterline rides on the free edge.
        for top in [-1,1]:
            for j,u in enumerate(np.linspace(-1,1,19)):
                arch=np.sqrt(max(0.,1-u*u))
                seam=-.0040+.0034*u*u+side*.00075*u
                reach=(.0147+.00065*side if top>0 else .0074)*arch
                lip=seam+top*reach
                stop=seam-.00012*top
                depth=.0012+.0165*arch
                normal=np.array([u*.72,.45*top,.65+.34*arch])
                normal/=np.linalg.norm(normal)
                for k,v in enumerate([0,.076,.24,.63,1.]):
                    tail=.024*top-.0011
                    h=lip*(1-v)+v*tail
                    z=depth+.001*np.sin(v*np.pi)-(.015+.005*arch)*v**2
                    point=center+np.array([.0197*u,h,z])
                    close.append([0,(stop-lip)*(1-v),.00065*arch*(1-v)])
                    for key,vals in a.items():
                        val=vals[brow[0]].copy()
                        if key=='POSITION':val=point
                        elif key=='NORMAL':val=normal
                        elif key=='TEXCOORD_0':val=[.373+.064*u,.614-top*v*.067]
                        elif key=='COLOR_0':val=np.full(3,[.055,.23,.69,.88,.91][k])
                        extra[key].append(val)
                    loc=len(x)+count
                    if j and k:
                        pair=[[loc-6,loc-1,loc],[loc-6,loc,loc-5]]
                        faces.extend(pair if top>0 else [t[::-1] for t in pair])
                    count+=1
    for k in a:a[k]=np.vstack([a[k],np.asarray(extra[k],dtype=a[k].dtype)])
    writer(d,b,p,a,np.array(faces))
    closed=np.zeros_like(a['POSITION']); closed[len(x):]=close
    left=np.zeros_like(closed);right=np.zeros_like(closed);lift=np.zeros_like(closed)
    for globe,brow,cheek,center,side in eye_regions:
        closed[brow,1]=-.0019
        closed[cheek,1]=.0011
        lift[brow,1]=.0046 if side>0 else .0020
        for sign,dst in [(1,left),(-1,right)]:
            # Turn iris and catchlight together about the original eye centre.
            a0=radians(sign*15.0)
            ry=np.array([[cos(a0),0,sin(a0)],[0,1,0],[-sin(a0),0,cos(a0)]])
            dst[globe]=(x[globe]-center)@(ry-np.eye(3)).T
    values=np.stack([blink,gaze.clip(0),(-gaze).clip(0),(.09+.79*np.abs(gaze))*(1-blink)],axis=1)
    shapes(d,b,node,[dict(Blink=closed,LookLeft=left,LookRight=right,Lift=lift)],values,t)
    return dict(face='harbour',tracks=1,blink=True,fixation=True,lid_triangles=count//5//19*18*4*2)
