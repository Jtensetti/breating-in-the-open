"""Soft grip changes for free distal hand surfaces. Keep tools and wing fans rigid."""
import numpy as np
import re

def prepare(rig,writer):
    changes={}
    if 'fan0.L' in rig.rest:return changes
    for side,sign in [('L',1),('R',-1)]:
        label='hand.'+side
        free=rig.primary==label
        if not np.any(free):continue
        origin=rig.rest[label][:3,3]
        mask=free.copy()
        for mi in np.unique(rig.mesh_ids[free]):
            mesh=rig.d['meshes'][mi]
            if re.search(r'weapon|lantern|sleeve|strap|cuff|staff|glass|basket|sword|flask|wand|case|bottle|handle|book|basket|torch|ribbon|rope|wheel|paddle|fan |bracelet|cloth|shield|coin|knife|spear|ring mail|gourd|seal|single leaf|tassel|silk|chime|chain|belt|pouch|barrel|plate|fork|map|frame|scabbard|vial|ladle|rod|tongs',mesh['name'],re.I):
                mask[rig.mesh_ids==mi]=False
            if 'targets'in mesh['primitives'][0]:
                mask[rig.mesh_ids==mi]=False
        if mask.sum()<38:continue
        tip=rig.rest[label][:3,1]
        height=rig.rest['hips'][1,3]
        extent=(rig.vertices-origin)@tip
        length=np.percentile(extent[mask],99.7)
        if not .058*height<length<.42*height:continue
        close=np.clip((extent-.53*length)/(.47*length),0.,1.02)
        hand=mask & (close>0)
        if hand.sum()<14:continue
        z=(rig.vertices-origin)[:,2]
        across=np.clip((z-np.median(z[hand]))/(.36*length),-1,1)
        # Displacement and its derivative vanish at the knuckles.
        delta=np.zeros_like(rig.vertices)
        delta[:,0]=-sign*.134*length*close**1.64*(1-.18*across)
        delta[:,1]=.055*length*close**2
        delta[:,2]=-.041*length*across*close**1.3
        delta[~hand]=0
        for mi in np.unique(rig.mesh_ids[hand]):
            if np.max(np.abs(delta[rig.mesh_ids==mi]))<.00015:continue
            changes.setdefault(int(mi),{})[side]=delta
    entries={}
    for mi,controls in changes.items():
        mesh=writer.d['meshes'][mi]
        keys=[a+s for s in controls for a in ('Palm.','Open.')]
        mesh.setdefault('extras',{})['targetNames']=keys
        mesh['weights']=[0.0]*len(keys)
        for j,prim in enumerate(mesh['primitives']):
            prim['targets']=[{'POSITION':writer.add(gain*d[rig.slices[mi,j]],'VEC3',True,True)} for d in controls.values() for gain in (1.,-.34)]
        entries[rig.mesh_nodes[mi]]=list(controls)
    return entries

def animate(entries,p,t,kind):
    values={}
    for side in ['L','R']:
        s=1 if side=='L' else -1
        phase=2*np.pi*t+(.24 if s==1 else 3.47)+p['offset']
        if kind=='greeting':
            # Open through the gesture, close on the return.
            open_hand=np.exp(-((t-.531-.021*s)/.19)**4)
            x=.48+.097*np.sin(phase*2)-.661*open_hand
            if p['gesture'] in ('beckon','wave'):x+=.23*open_hand*np.sin(phase*6)
        elif kind=='turn':x=.38-.20*np.sin(t*np.pi)+.042*np.cos(phase)
        elif kind=='run-loop':x=.70+.148*np.sin(phase-.54)
        elif kind=='walk-loop':x=.29+.158*np.sin(phase-.74)
        else:x=.32+.17*np.sin(phase-.6*p['delay'])
        if p['left' if s==1 else 'right'] in ('grip','tool','wheel','reins','carry','haul'):
            x=.16*x
        values[side]=np.clip(x,-.34,.95)
    return {i:np.column_stack([np.maximum(0,values[s]*gain) for s in sides for gain in (1.,-1/.34)])for i,sides in entries.items()}
