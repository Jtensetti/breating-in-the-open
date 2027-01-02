"""Apertures for the twenty-six rigid Shadowfolk masks, in bind-space millimetres."""
import numpy as np
from build import arr, writer

# The first series has its sockets split differently by profession. S and V
# reuse these shells, except for individual lantern lenses and the sight strip.
FIELDS = {'411':'Inlaid lenses', '412':'Azure sockets',
          '421':'Ivory mask with open eye slits', '422':'Ivory mask',
          '431':'Pearl mask with raised brow', '432':'Blue pin lights',
          '441':'Inset eyes', '442':'Inlaid lenses', 'V112':'Azure sockets',
          'V304':'Ivory mask', 'V312':'Blue pin lights', 'V321':'Blue pin lights',
          'V412':'Inlaid lenses'}

# Horizontal anchor, height, aperture half width and half height, cant,
# horizontal excursion and lid asymmetry. The transit and watch masks keep
# a narrow opening. Children keep their round, brighter obsidian inlays.
FIT = {
    '411': (30.8,1513,7.6,6.1,.24,4.0,.07),
    '412': (31.7,1766,6.7,7.4,.15,3.8,.03),
    '413': (32,1081,6.6,6.0,.06,3.4,.03),
    '421': (35.4,1636,6.0,5.4,.31,3.4,.05),
    '422': (47,1642,8.0,5.6,.24,4.2,-.07),
    '423': (30.7,1116,6.7,6.4,.07,3.4,-.05),
    '431': (35.7,1583,7.7,6.8,.12,3.9,.05),
    '432': (42.5,1756,5.7,5.4,.02,3.6,.11),
    '433': (28.2,1089,6.7,6.0,.11,3.1,-.03),
    '441': (32.7,1680,7.4,7.7,.11,3.7,.02),
    '442': (33.0,1763,6.8,6.8,.04,3.4,.06),
    '443': (32.4,1147,6.8,6.5,.04,3.5,.09),
    'S304':(30,1567,6.6,6.0,.00,3.3,.05),
    'S404':(31,1596,6.5,5.1,.18,3.7,-.08),
    'V104':(30.6,1582,7.2,6.6,.00,3.2,.03),
    'V112':(28.7,1725,6.3,6.8,.12,3.6,.05),
    'V121':(29.3,1750,8.1,7.4,.00,4.3,.04),
    'V204':(31.3,1604,6.9,6.8,.05,3.0,.06),
    'V212':(37.0,1697,7.7,4.8,.22,4.0,-.08),
    'V221':(34.1,1703,7.1,5.8,.02,3.2,.04),
    'V304':(32.4,1451,6.7,6.0,.16,3.6,.09),
    'V312':(42.4,1757,7.4,7.0,.09,3.7,.04),
    'V321':(38.4,1757,7.7,6.6,.06,3.8,-.04),
    'V404':(30.0,1565,6.7,5.0,.20,3.8,.08),
    'V412':(30.4,1764,6.1,5.7,-.04,3.1,-.08),
    'V421':(41.0,1726,8.6,6.0,.11,4.1,.05),
}

def sockets(code):
    if code in FIELDS:
        return {FIELDS[code]:(-1,1)}
    part = 'obsidian eye' if code in ('413','423','433','443') else 'lens'
    return {'Left '+part:(1,), 'Right '+part:(-1,)}

def field(d,b,code):
    name = 'Sight strip' if code=='V121' else None
    target = {name:(-1,1)} if name else sockets(code)
    result = {}
    for n in d['nodes']:
        if n.get('name') not in target:continue
        p = d['meshes'][n['mesh']]['primitives'][0]
        x = arr(d,b,p['attributes']['POSITION']).astype('f8')*1000
        c = arr(d,b,p['attributes']['COLOR_0'])
        f = arr(d,b,p['indices']).reshape(-1,3)
        dark = c[:,:3].max(1)<.021
        tris = x[f[dark[f].all(1)]]
        for s in target[n['name']]:
            result[s] = tris
    return result

def project(tris, point):
    # Intersect a front ray with the dark shell. Stay clear of rims,
    # markings and the V204 crown ornament.
    a,b,c = tris.transpose(1,0,2)
    u,v = b-a,c-a
    cross = np.cross(u,v)
    w = cross[:,2]
    dx,dy = (point-a[:,:2]).T
    with np.errstate(divide='ignore',invalid='ignore'):
        l = (dx*v[:,1]-dy*v[:,0])/w
        m = (dy*u[:,0]-dx*u[:,1])/w
    keep = (l>=-1e-5)&(m>=-1e-5)&(l+m<=1.00001)&(abs(w)>1e-7)
    if not np.any(keep):raise ValueError('Outside the aperture '+str(point))
    return float((a[keep,2]+u[keep,2]*l[keep]+v[keep,2]*m[keep]).max())

def inlay(code, pi, a):
    """Select whole pigment islands only. Preserve porcelain and cut metal."""
    x = a['POSITION']*1000
    c = a['COLOR_0'][:,:3]
    if code == '422':
        return np.zeros(len(x), bool)  # Only this mask had no inset lights.
    if code == 'V304':
        # The glints and inlays are separate material slots on this shell.
        if pi==1:return np.ones(len(x), bool)
        return (c[:,0]>.98)&(abs(c[:,1]-.87137)<.0002)&(abs(c[:,2]-.67244)<.0002)
    if code == 'V121':
        # Fixed indicators outside the operator's two moving lamps.
        return abs(x[:,0])<42
    cyan = (c[:,2]>.1)&(c[:,2]>c[:,0]*1.8)&(c[:,1]>c[:,0]*1.6)
    glint = c.min(1)>.68
    if code in ('421','431','441'):return cyan
    if code in ('V104','V204'):
        return ((c[:,0]>.035)&(c[:,0]<.07))|glint
    return cyan|glint

def lens(code, sign, tris, pi):
    """Build matching iris, shared fixation, occluded blink and glint topology."""
    x,y,a,h,tilt,travel,asym = FIT[code]
    h *= 1+sign*asym
    warm = code in ('V104','V204','422')
    # The darkest lanterns carry a red-brown reflected edge. Frosted outer
    # rings pick up more light toward the lower edge beneath the upper lid.
    tint = np.array([.50,.156,.070] if warm else [.045,.65,.84])
    if code=='422':tint *= .52
    if code=='432':tint *= .79
    pupil = np.array([.006,.010,.020])
    slope = tilt*sign
    vertices, faces, normals, colors, uv = [], [], [], [], []
    def add(u,v,rgb,highlight=0.):
        positions = []
        for shut,dx in ((0,0),(1,0),(0,travel),(0,-travel)):
            xpos = sign*x+u*a+dx
            # Close high to low against a sloping lower lid. A thin seam
            # remains below the socket surface to avoid zero-area triangles.
            ypos = y + slope*(u*a+.48*dx) + h*(v*(1-.955*shut)-.25*shut)
            z = project(tris,(xpos,ypos))
            dome = 0.62 + 2.1*max(0.,1-u*u-v*v)
            z += -1.35 if shut else (dome+highlight)
            positions.append((xpos,ypos,z))
        vertices.append(positions)
        normals.append([.36*sign+.32*u,.03+.36*v,1.])
        colors.append(rgb)
        uv.append([.5+.13*u,.5-.13*v])
        return len(vertices)-1
    n = 8 if code=='431' else 13 if code=='V304' else 15
    # The pearl brow has a stricter remaining triangle allowance.
    radii = (.36,.61,1.) if code=='431' else (.36,.48,.74,1.)
    if code!='V304' or pi==1:
        pole = add(0,.01,pupil)
        previous = None
        for radius in radii:
            ring = []
            for t in (np.arange(n)+.14)*(2*np.pi/n):
                u,v = radius*np.cos(t),radius*np.sin(t)
                arc = max(0.,v-.28)
                v -= .33*arc
                shade = .91-.47*np.sin(t)
                bright = tint*shade
                if radius<.4:color = pupil
                elif radius>.9:color = tint*.12
                else:color = np.minimum(1,bright*1.14)
                ring.append(add(u,v,color))
            for k in range(n):
                if previous is None:
                    faces.append((pole,ring[k-1],ring[k]))
                else:
                    faces.extend([(previous[k-1],ring[k-1],ring[k]),
                                  (previous[k-1],ring[k],previous[k])])
            previous=ring
    if code!='V304' or pi==0:
        # Highlights share the same world-space light across the two eyes.
        shines=[(-.275,.294,.206,.187,[1,.95,.81])]
        if code!='431':shines.append((.33,-.46,.096,.072,[.83,.56,.30] if warm else [.33,.80,1.]))
        for cx,cy,sx,sy,rgb in shines:
            pole = add(cx,cy,rgb,.48)
            ring = [add(cx+sx*np.cos(t),cy+sy*np.sin(t),rgb,.47) for t in np.arange(8)*np.pi/4]
            for k in range(8):faces.append((pole,ring[k-1],ring[k]))
    pos = np.asarray(vertices,'f4')*.001
    norms = np.asarray(normals,'f4')
    norms /= np.linalg.norm(norms,axis=1,keepdims=True)
    return dict(POSITION=pos[:,0], NORMAL=norms, TEXCOORD_0=np.asarray(uv,'f4'),
                COLOR_0=np.asarray(colors,'f4')), np.asarray(faces), pos[:,1:]-pos[:,:1]

def apply(d,b,code):
    from expression import shapes,timing
    t,blink,gaze,_ = timing(d,b,code)
    values = np.stack((blink,gaze.clip(0),(-gaze).clip(0)),1)
    names = sockets(code)
    planes = field(d,b,code)
    if set(planes)!={-1,1}:raise ValueError('Missing socket '+code)
    tracks = 0
    for i,node in enumerate(d['nodes']):
        name = node.get('name')
        if name not in names:continue
        targets = []
        for pi,p in enumerate(d['meshes'][node['mesh']]['primitives']):
            data = {k:arr(d,b,v).copy() for k,v in p['attributes'].items()}
            tri = arr(d,b,p['indices']).reshape(-1,3).copy()
            remove = inlay(code,pi,data)
            if code!='422' and not remove.any():raise ValueError('No inlay '+code)
            if np.any(remove[tri].all(1)!=remove[tri].any(1)):
                raise ValueError('Connected mask pigment '+code)
            # Retain exact positions and all attributes on the surrounding rim.
            kept = ~remove
            faces = (kept.cumsum()-1)[tri[kept[tri].all(1)]]
            attrs = {k:v[kept] for k,v in data.items()}
            delta = np.zeros((int(kept.sum()),3,3),'f4')
            if not (np.all(data['WEIGHTS_0'][:,0]==1) and len(np.unique(data['JOINTS_0'][:,0]))==1):
                raise ValueError('Expected rigid mask '+code)
            for s in names[name]:
                add,idx,offsets = lens(code,s,planes[s],pi)
                for k in ('JOINTS_0','WEIGHTS_0'):
                    add[k] = np.repeat(data[k][:1],len(offsets),axis=0)
                faces = np.vstack([faces,idx+len(delta)])
                delta = np.concatenate([delta,offsets])
                attrs = {k:np.vstack([v,add[k]]) for k,v in attrs.items()}
            writer(d,b,p,attrs,faces)
            targets.append(dict(Blink=delta[:,0], LookLeft=delta[:,1], LookRight=delta[:,2]))
        shapes(d,b,i,targets,values,t)
        tracks += 1
    if tracks!=len(names):raise ValueError('Eye mesh count '+code)
    return dict(face='mask',tracks=tracks,blink=True,fixation=True)
