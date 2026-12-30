"""Eyelid, shared fixation and cheek shapes. All measurements in bind space."""
from math import sin, cos, pi
import hashlib
import numpy as np
from build import arr,acc,writer
from fox import Patch,front,line,linear

def clock(code):
    return int.from_bytes(hashlib.sha256(code.encode()).digest()[:2],'big')/65536.

def shapes(d,b,node_id,targets,values,times):
    node=d['nodes'][node_id]
    m=d['meshes'][node['mesh']]
    assert 'weights' not in m and 'targets' not in m['primitives'][0]
    assert len(targets)==len(m['primitives'])
    names=list(targets[0])
    m['weights']=[0.0]*len(names)
    m.setdefault('extras',{})['targetNames']=names
    for p,delta in zip(m['primitives'],targets):
        assert list(delta)==names
        p['targets']=[{'POSITION':acc(d,b,delta[name],'POSITION')} for name in names]
    assert values.shape==(len(times),len(names))
    for clip in d['animations']:
        # AnimationPlayer retains properties absent from the incoming clip.
        # An action entered during closure must never strand a half-closed lid.
        if clip['name']=='idle-loop':
            keys,frames=times,values
        else:
            end=max(float(arr(d,b,s['input'])[-1,0]) for s in clip['samplers'])
            keys=np.array([0,end],'f4')
            frames=np.zeros((2,len(names)),'f4')
        key=len(clip['samplers'])
        clip['samplers'].append(dict(input=acc(d,b,keys.reshape(-1,1),'time'),
                                    output=acc(d,b,frames.reshape(-1,1),'WEIGHTS'),interpolation='LINEAR'))
        t=d['accessors'][clip['samplers'][-1]['input']]
        for io in ('input','output'):
            ix=clip['samplers'][-1][io]
            d['bufferViews'][d['accessors'][ix]['bufferView']].pop('target',None)
        t['min']=[float(keys[0])]; t['max']=[float(keys[-1])]
        clip['channels'].append(dict(sampler=key,target=dict(node=node_id,path='weights')))


def timing(d,b,code):
    from pose import glance, _profile
    idle=next(a for a in d['animations'] if a['name'].lower().startswith('idle'))
    length=max(float(arr(d,b,s['input'])[-1,0]) for s in idle['samplers'])
    start=.165 if code=='V115' else .095+.175*clock('blink'+code)
    keys=np.array([-.090,-.061,-.026,0,.029,.058,.103,.155])+start*length
    t=np.unique(np.r_[np.linspace(0,length,55),keys].clip(0,length).astype('f4'))
    blink=np.interp(t,keys,[0,.09,.63,1,.97,.56,.11,0])
    phase=t/length
    lead=glance(code,(phase+.048)%1.)
    # Small opposing fixation before settling on the resting target.
    side,offset,_,_=_profile(code)
    tiny=side*np.interp((phase-offset)%1,[0,.19,.23,.287,.36,.91,.94,.975,1],
                        [0,0,-.18,-.21,0,0,-.23,-.18,0])
    gaze=np.clip(lead+tiny,-1,1)*(1-blink)
    smile=.21+.71*(.5-.5*np.cos(phase*2*pi))**2
    for v in [blink,gaze,smile]:v[-1]=v[0]
    return t,blink,gaze,smile

def driver_eye(g,blink=0,look=0,lift=0):
    """Build matching open, blink and glance topology on the actual curved cheek."""
    p=Patch()
    side=.5+.5*g
    def face(x,y,offset):
        swell=max(0.,1-((x-40)/18)**2-((y-1690)/11)**2)
        return np.array([g*x,y,front(x,y)+.92+3.46*swell+offset])
    def span(k):
        x=40+14.8*k
        bow=max(.0001,1-abs(k)**1.9)**.75
        mid=1690.55+1.86*k-.98*bow
        top=mid+(4.51+.65*side+lift*1.09)*bow
        base=mid-6.45*bow
        seam=mid-3.85*bow
        lo=base*(1-blink)+(seam-.20)*blink
        hi=top*(1-blink)+(seam+.20)*blink
        return x,lo,hi
    old=None
    for k in (-.997,-.89,-.75,-.53,-.37,-.21,0,.22,.41,.58,.76,.93,.997):
        x,lo,hi=span(k)
        top=span(k)[2]
        aperture=hi-lo
        ring=[]
        for y,c,z in [
          (lo-2.6,'a4552b',-.36),(lo-1.42,'492218',.41),(lo,'231519',.84),
          (lo+aperture*.03,'c9b396',.99),(lo+aperture*.53,'c7c0ad',1.14),
          (hi-aperture*.04,'87604b',1.16),(hi,'1a1014',1.8),
          (top+2.56,'311618',1.3),(top+4.4,'9d4b28',.22)]:
            ring.append(p.add(face(x,y,z),c=c,n=[.5*g,.08,.91]))
        if old is not None:p.join(old,ring,g>0)
        old=ring
    # The upper lid shades the iris. Reflections share a single light direction.
    def disc(x,y,rx,ry,c,z):
        def vert(xx,yy):
            k=(xx-40)/14.8
            _,lo,hi=span(k)
            gap=hi-lo
            yy=np.clip(yy,lo+.018*gap,hi-.019*gap)
            q=face(xx,yy,z-blink*3.1)
            return p.add(q,c=c,n=[.36*g,.04,.94])
        ctr=vert(x,y)
        ring=[vert(x+rx*cos(phi),y+ry*sin(phi)) for phi in np.arange(19)*(2*pi/19)+.13]
        for j in range(len(ring)):
            p.f.append((ctr,ring[j-1],ring[j]) if g>0 else (ctr,ring[j],ring[j-1]))
    cx=39.6+g*look*3.3
    disc(cx,1690.4,9.98,9.45,'161419',2.24)
    disc(cx,1690.1,8.48,8.5,'486471',2.57)
    disc(cx,1689.2,7.88,7.75,'71949b',2.83)
    disc(cx,1691.1,6.52,6.42,'18212d',3.13)
    disc(cx,1691,5.49,5.8,'12151c',3.51)
    disc(cx-g*3.58,1691.1,1.63,1.40,'fdf1db',4.02)
    disc(cx+g*3.14,1686.7,.74,.66,'acbfc2',4.09)
    line(p,[face(x,y,.76) for x,y in [(51,1694),(55,1694),(60,1694.7),(68,1695)]],[2.5,2.1,1.1,.14],'3d1a13',g)
    line(p,[face(x,y,.32) for x,y in [(28,1690),(25,1687),(22,1684),(20,1681)]],[2.8,2.6,1.45,.14],'511f13',-g)
    for dy,col in [(1.8,'c46f39'),(0,'723119')]:
        arch=[(24,1699),(32,1704),(40,1707),(48,1707.6),(59,1705)]
        line(p,[face(x,y+dy+side*(1.9+lift*2.35)-blink,.55) for x,y in arch],[.17,2.7,3.8,2.2,.11],col,g)
    attrs,tri=p.finish()
    attrs['JOINTS_0'][attrs['WEIGHTS_0']==0]=0
    return attrs,tri

def driver(d,b,t,blink,gaze,smile):
    ids={n.get('name'):i for i,n in enumerate(d['nodes'])}
    for g,name in [(1,'Left amber gaze'),(-1,'Right amber gaze')]:
        index=ids[name]
        prim=d['meshes'][d['nodes'][index]['mesh']]['primitives'][0]
        attrs,tri=driver_eye(g)
        writer(d,b,prim,attrs,tri)
        opened=attrs['POSITION']
        masks={}
        for label,params in [('Blink',dict(blink=1)),('LookLeft',dict(look=1)),('LookRight',dict(look=-1)),('Lift',dict(lift=1))]:
            target,idx=driver_eye(g,**params)
            assert np.array_equal(idx,tri)
            masks[label]=target['POSITION']-opened
        shapes(d,b,index,[masks],np.stack((blink,gaze.clip(0),(-gaze).clip(0),smile*(1-blink)),1),t)
    index=ids['White jaw and tapered muzzle']
    prim=d['meshes'][d['nodes'][index]['mesh']]['primitives'][0]
    # Lift the mouth corners along the existing skin without moving the whiskers.
    v=arr(d,b,prim['attributes']['POSITION']).copy()
    colors=arr(d,b,prim['attributes']['COLOR_0']).copy()
    which=np.linalg.norm(colors[:,:3]-linear('361b1a'),axis=1)<.00001
    assert which.sum()==48
    def lift(xyz,amount):
        result=xyz.copy()
        for i in np.flatnonzero(which):
            x,y,z=xyz[i]*1000
            e=np.clip((abs(x)-12)/35,0,1)
            dy=e*amount*(1.13 if x<0 else .7)
            result[i]+=[0,dy*.001,(front(abs(x),y+dy)-front(abs(x),y))*.001]
        return result
    resting=lift(v,3.2)
    prim['attributes']['POSITION']=acc(d,b,resting,'POSITION')
    shapes(d,b,index,[{'HalfSmile':lift(resting,4.0)-resting}],smile[:,None],t)
    return dict(face='driver',tracks=3,blink=True,fixation=True)

# These authored mesh groups contain separable eye paint. Visors, ornaments,
# shell masks, third eyes and a face drawn into a single skin are never guessed.
PAINTED={'Brows and mouth','Smile and eyes','Eyes and bridge','Eyes and pollen dots',
         'Eyes and cheek markings','Dark amber eyes and freckles','Brown eyes and markings',
         'Hazel eyes and freckles','Amber eyes and painted cheek branches','Crow lines and walnut eyes'}
SEPARATE={'Brow and gaze','Eyes and brows','Bright eyes and brows','Gaze and brows','Gaze',
          'Slanted gold eyes','Almond eyes','Amber eyes','Chestnut eyes','Left amber gaze',
          'Right amber gaze','Left eye','Right eye','Left amber eye','Right amber eye'}

def landmarks(x,c,name,sign):
    """Select complete pigment islands near a bilateral eye, in metres."""
    if name.startswith('Right') and sign==1 or name.startswith('Left') and sign==-1:return
    q=np.flatnonzero((x[:,0]*sign>.003)&(x[:,2]>.02))
    if len(q)<18:return
    grouped=[]
    dyes,inv=np.unique(c[q,:3].round(5),axis=0,return_inverse=True)
    for k,color in enumerate(dyes):
        ind=q[inv.reshape(-1)==k]; lo=x[ind].min(0); hi=x[ind].max(0)
        grouped.append((ind,(lo+hi)*.5,hi-lo,color))
    if name in PAINTED:
        whites=[s for s in grouped if s[3].min()>.39 and .007<s[2][1]<.032
                and s[2][0]>.014 and s[2][0]>1.61*s[2][1]]
        if len(whites)!=1:return
        _,mid,extent,_=whites[0]
        if abs(mid[0])<.014:return
        h=extent[1]
        parts=[s for s in grouped if abs(s[1][1]-mid[1])<.55*h and s[2][1]<1.46*h
               and abs(s[1][0]-mid[0])<.51*extent[0] and s[2][0]<1.52*extent[0]]
        if len(parts)<3 or not any(s[3].max()<.05 for s in parts):return
        pupil=[s for s in parts if s[2][0]<extent[0]*.78]
    else:
        glints=[s for s in grouped if s[3].min()>.5 and max(s[2][0],s[2][1])<.013]
        if len(glints)!=1:return
        _,ref,_,_=glints[0]
        dark=[s for s in grouped if s[3].max()<.06 and .009<s[2][1]<.056 and
              abs(s[1][0]-ref[0])<.016 and abs(s[1][1]-ref[1])<.015]
        if not dark:return
        _,mid,extent,_=min(dark,key=lambda s:abs(s[1][2]-ref[2])+.6*s[2][0])
        h=extent[1]
        parts=[s for s in grouped if abs(s[1][1]-mid[1])<.47*h and s[2][1]<h*1.86
               and abs(s[1][0]-mid[0])<.62*h and s[2][0]<h*2.7 and s[1][2]>mid[2]-.85*h]
        if len(parts)<3:return
        pupil=[s for s in parts if s[2][0]<1.5*h and s[1][2]>mid[2]-.22*h]
    region=np.concatenate([s[0] for s in parts])
    if len(pupil)<1 or len(region)<30 or mid[1]<.45:return
    return region,np.concatenate([s[0] for s in pupil]),mid,h

def apply(d,b,code):
    t,blink,gaze,smile=timing(d,b,code)
    if code=='V115':return driver(d,b,t,blink,gaze,smile)
    selected={};pairs={}
    for i,n in enumerate(d['nodes']):
        name=n.get('name','')
        if name not in PAINTED|SEPARATE or 'mesh' not in n:continue
        m=d['meshes'][n['mesh']]
        if len(m['primitives'])!=1 or 'weights'in m:continue
        prim=m['primitives'][0];a=prim['attributes']
        if 'COLOR_0' not in a:continue
        x=arr(d,b,a['POSITION']).copy();c=arr(d,b,a['COLOR_0']).copy()
        idx=arr(d,b,prim['indices']).reshape(-1,3).copy()
        changes=np.zeros_like(x);tracking=np.zeros_like(x)
        for sign in (-1,1):
            region=landmarks(x,c,name,sign)
            if region is None:continue
            eye,iris,mid,h=region
            # Keep each triangle on one side of the edit so that a painted
            # mask or eyelash cannot drag a cheek or accessory through skin.
            ok=np.isin(idx,eye).sum(1)
            if ((ok>0)&(ok<3)).any():continue
            if sign in pairs:return dict(face='review',tracks=0)
            pairs[sign]=(mid,h)
            seam=mid[1]-.115*h+.06*sign*(x[eye,0]-mid[0])
            changes[eye,1]=.90*(seam-x[eye,1])
            changes[eye,2]=-.00028
            move=min(.0019,.085*h)
            tracking[iris,0]=move
            tracking[iris,2]=-sign*move*.39
            if np.linalg.norm(changes,axis=1).max()>.041:return dict(face='review',tracks=0)
            selected[i]=(changes,tracking)
    if len(pairs)!=2:return dict(face='preserve',tracks=0)
    (a,h),(other,w)=pairs.values()
    if abs(a[1]-other[1])>.009 or abs(a[0]+other[0])>.015 or not .72<h/w<1.38:
        return dict(face='review',tracks=0)
    for i,(delta,track) in selected.items():
        shapes(d,b,i,[dict(Blink=delta,LookLeft=track,LookRight=-track)],
               np.stack((blink,gaze.clip(0),(-gaze).clip(0)),1),t)
    return dict(face='paired',tracks=len(selected),blink=True,fixation=True)
