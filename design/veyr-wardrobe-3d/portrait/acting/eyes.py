"""Authored eye groups on the 30 unmasked faces omitted from the first study.

The mesh names, reference pigments and ordered paint layers belong to these
specific exports. Source hashes are checked by the builder before this pass.
Coordinates are in bind space. No vertices, materials or joints are added.
"""
import numpy as np
from build import arr

GROUPS = {
    'young': ('113 133', 'Smile and eyes', 'edd2ab', .055, .50),
    'scale': ('211 212 221 222 231 232 241 242 V110', 'Smile and eyes', '301712', .015, .57),
    'wing': ('321 541 941', 'Portrait', 'f9d8b7', .077, .38),
    'pollen': ('332 342', 'Eyes and pollen dots', '775439', .068, .48),
    'avian': ('641 V406', 'Brow and gaze', '1f1923', .03, .44),
    'vixen': ('721', 'Slanted gold eyes', 'f2b856', .25, .48),
    'cub': ('723', 'Chestnut eyes', 'fff2dc', .143, .48),
    'branch': ('921', 'Eyes and cheek markings', '954f18', .05, .50),
    'elf': ('V109 V124 V209 V224 V309 V324 V409 V424', 'expression', 'ecd8b4', .074, .50),
    'honey': ('V303', 'Portrait', 'fff0cc', .061, .52),
}
FAMILIES = {k:g for g,v in GROUPS.items() for k in v[0].split()}
CODES = frozenset(FAMILIES)


def require(ok, reason):
    if not ok:
        raise ValueError('Eye landmark mismatch on '+reason)


def pigment_runs(colours):
    rgb = np.rint(255*np.clip(1.055*np.maximum(colours[:,:3], 0)**(1/2.4)-.055, 0, 1)).astype('u1')
    split = np.flatnonzero((rgb[1:] != rgb[:-1]).any(1))+1
    return [(bytes(rgb[ids[0]]).hex(), ids) for ids in np.split(np.arange(len(rgb)), split)]


def zones(code, side, runs, v):
    group = FAMILIES[code]
    _,_,base,_,_ = GROUPS[group]
    # The cub's catchlight shares the white of its sclera.
    roots = [i for i,(tag,z) in enumerate(runs)
             if tag==base and np.min(side*v[z,0])>.005 and np.ptp(v[z,0])>.01]
    require(len(roots)==1, code+' aperture')
    j = roots[0]
    # Each list gives offsets from the named pigment. T is the tracked iris
    # assembly, G its specular marks, S the border, I the exposed inner lens,
    # L a separate lid sweep and F a separate lash. All other paint stays put.
    if group == 'scale':
        # The outer scaled cushion and the dotted crown remain stationary.
        regions = dict(T=[-1,0], G=[1,2], I=[-2,3], S=[-3], L=[5,6])
    elif group == 'young':
        regions = dict(T=[1,2], G=[3], I=[0], L=[4])
    elif group == 'wing':
        if code=='541':
            # The two lids share welded, alternating ink and skin corners.
            end = next(q for q in range(j+4,len(runs)) if runs[q][0]=='311b1b')
            regions = dict(T=[1,2,3], I=[0], L=range(4,end-j))
        else:
            regions = dict(T=[1,2,3], G=[4], I=[0], L=[5,6])
    elif group in ('pollen','branch'):
        regions = dict(T=[0,1,2], G=[3], I=[-1], L=[4,5], F=[7])
    elif group == 'avian':
        regions = dict(T=[1,2], G=[3], S=[0])
    elif group in ('vixen','cub'):
        regions = dict(T=[1,2,3], G=[4,5], S=[-1], I=[0], L=[6,8])
        if group=='vixen':
            regions = dict(T=[1,2], G=[3,4], S=[-1], I=[0], L=[5,7], F=[8])
    elif group == 'honey':
        regions = dict(T=[2,3], G=[4], I=[0], L=[1])
    else:
        regions = dict(T=[1,2], G=[3], I=[0], L=[4])
    result = {key:np.concatenate([runs[j+r][1] for r in offsets]) for key,offsets in regions.items()}
    if group=='elf':
        # Some elves use the same pigment for the brow and the upper lid.
        z = result['L']
        size = (49,47) if code.endswith('24') else (50,52)
        result['L'] = z[:size[int(side<0)]]
    if group=='cub':
        # The lower lid of the right eye shares a run with the left socket.
        z = result['L']
        result['L'] = z[v[z,0]*side>.003]
    return result


def animate(code, side, region, v, blink, look):
    group = FAMILIES[code]
    _,_,_,slant,yaw = GROUPS[group]
    core = v[region['T']]
    centre = (core.max(0)+core.min(0))/2
    radius = np.ptp(core,axis=0)*.5
    require(.012<side*centre[0]<.13 and .6<centre[1]<2 and .025<centre[2]<.16
            and .003<radius[1]<.032, code+' centre')
    if group=='scale':
        centre[1] += .001
    # Both eyes look in the same direction. Follow the local surface tangent
    # so the nearer eye cannot float off the face during an outward glance.
    angle = yaw*side
    tangent = np.array([np.cos(angle),0.,-np.sin(angle)])
    normal = np.array([np.sin(angle),0.,np.cos(angle)])
    travel = np.clip((.245 if group in ('cub','vixen') else .33)*radius[0],.00145,.0040)
    for part,ids in region.items():
        local = v[ids] - centre
        u = local @ tangent * side
        arc = np.minimum((u/(2.05*radius[0]))**2,1.25)
        seam = slant*u + radius[1]*(.205*arc-.31)
        # Recede the glint and iris behind the lid. Retain the ink along
        # the closed seam, including a little thickness at the outer corner.
        height, depth = {
            'T':(.024,-.50), 'G':(.019,-.95), 'I':(.035,-.32),
            'S':(.076,.03), 'L':(.135,.145), 'F':(.315,.03)
        }[part]
        if group in ('young','wing','elf','branch','pollen','honey'):
            if part=='L':
                # An upper stroke needs a lower endpoint than two strokes
                # meeting in the middle. Compress both lids monotonically,
                # retaining the outer ink thickness at the closed seam.
                if group in ('young','elf','honey'):
                    seam = seam-.35*radius[1]
                    height = .40
                else:
                    height = .48
                    seam -= np.clip((local[:,1]-slant*u)/radius[1],-1.05,1.12)*radius[1]*.865
                    depth += .12
            elif part in ('G','I','T'):
                depth -= max(.68,.007/radius[1])
            elif part=='F':
                height = .38
        if group=='scale' and part=='L':
            height = .36
        # On protruding eyes the pupil sits close to the backplate. Excess
        # recession makes the entire iris disappear early in a partial blink.
        if group in ('avian','scale') and part in ('G','T','I'):
            height,depth = .005,(-.26 if part=='G' else -.11)
        if group=='avian' and part=='S':
            height = .069
        blink[ids] = normal*(radius[1]*depth)
        blink[ids,1] = (1-height)*(seam-local[:,1])
        if part in ('T','G'):
            look[ids] = tangent*travel*(.88 if part=='G' else 1.)
        if part=='L':
            look[ids,1] = -.035*side*travel
    return centre


def apply(d,b,code):
    from expression import shapes,timing
    spec = GROUPS[FAMILIES[code]]
    t,blink,gaze,_ = timing(d,b,code)
    keys = np.stack((blink,gaze.clip(0),(-gaze).clip(0)),1)
    names = ('Left expression','Right expression') if spec[1]=='expression' else (spec[1],)
    centres = {}
    tracks = 0
    for i,node in enumerate(d['nodes']):
        name = node.get('name')
        if name not in names or 'mesh' not in node:
            continue
        mesh = d['meshes'][node['mesh']]
        deltas = []
        for p in mesh['primitives']:
            a = p['attributes']
            v = arr(d,b,a['POSITION']).copy()
            delta,look = np.zeros_like(v),np.zeros_like(v)
            runs = pigment_runs(arr(d,b,a['COLOR_0'])) if 'COLOR_0' in a else []
            if any(col==spec[2] for col,ids in runs):
                triangles = arr(d,b,p['indices']).reshape(-1,3)
                for side in ((1,) if name=='Left expression' else (-1,) if name=='Right expression' else (-1,1)):
                    require(side not in centres, code+' repeated')
                    region = zones(code,side,runs,v)
                    all_ids = np.concatenate(list(region.values()))
                    require(np.min(side*v[all_ids,0])>.003,code+' midline')
                    count = np.isin(triangles,all_ids).sum(1)
                    require(not ((count>0)&(count<3)).any(), code+' lid seam')
                    centres[side] = animate(code,side,region,v,delta,look)
                require(np.linalg.norm(delta,axis=1).max()<.045,code+' displacement')
            deltas.append({'Blink':delta,'LookLeft':look,'LookRight':-look})
        require(any(np.any(z['LookLeft']) for z in deltas),code+' empty')
        shapes(d,b,i,deltas,keys,t)
        tracks += 1
    require(len(centres)==2 and len(names)==tracks,code+' incomplete')
    require(np.max(np.abs(centres[-1]*[-1,1,1]-centres[1]))<.005,code+' bilateral')
    return dict(face='paired',tracks=tracks,blink=True,fixation=True)
