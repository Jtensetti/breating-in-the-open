"""Recover authored facial detail from rigid regions of the matching unrigged artwork."""
import re
import numpy as np

def restore(node,at,idx,master,master_nodes,arr):
    # Reject anything requiring reprojection, softened weights, or cross-material extrapolation.
    name=node['name']
    if not re.search(r'eye|iris|nose|gaze|pupil|brow|face|mouth|lip|snout|head|whisker|beak|muzzle|jaw|teeth|moustache|lash|chin|cornea|earring|spectacl|lens|locket|medallion|brooch|monocle|pendant|filigree|mask|goggle|eyewear|portrait|ear hoops|smile|expression|cheek|visage|beard|tusk',name,re.I):return
    if set(at)!={'POSITION','NORMAL','TEXCOORD_0','COLOR_0','JOINTS_0','WEIGHTS_0'}:return
    orig=master_nodes.get(name)
    if not orig or set(orig)-{'name','translation','mesh','extras'}:return
    joints=np.unique(at['JOINTS_0'][at['WEIGHTS_0']>0])
    if len(joints)!=1:return
    m,b,digest=master
    pp=m['meshes'][orig['mesh']]['primitives']
    count=sum(m['accessors'][p['indices']]['count'] for p in pp)//3
    if not len(idx)*1.1<count<=14500:return
    positions=[];colors=[];normals=[];tri=[];v=0
    for p in pp:
        if p.get('mode',4)!=4 or 'targets'in p or 'material' not in p:return
        mat=m['materials'][p['material']]
        pbr=mat.get('pbrMetallicRoughness',{})
        if 'baseColorTexture'in pbr or mat.get('alphaMode','OPAQUE')!='OPAQUE' or 'baseColorFactor' not in pbr:return
        col=pbr['baseColorFactor']
        if col[3]<.999 or 'NORMAL' not in p['attributes']:return
        pos=arr(m,b,p['attributes']['POSITION'])+np.asarray(orig.get('translation',[0,0,0]),'f4')
        positions.append(pos);colors.append(np.tile(np.array(col[:3],'f4'),(len(pos),1)))
        normals.append(arr(m,b,p['attributes']['NORMAL']))
        tri.append(arr(m,b,p['indices']).reshape(-1,3).astype('i4')+v);v+=len(pos)
    P=np.concatenate(positions); normal=np.concatenate(normals);idx=np.concatenate(tri)
    if np.min(np.linalg.norm(normal,axis=1))<.998:return
    if max(abs(f(P,axis=0)-f(at['POSITION'],axis=0)).max() for f in (np.min,np.max))>.006:return
    a,b,c=P[idx].transpose((1,0,2))
    if (np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-12).any():return
    # Eye/ornament highlights are geometric. Generate continuous planar coordinates if needed.
    axis=np.argsort(np.ptp(P,axis=0))[-2:]
    uv=P[:,axis];uv=(uv-uv.min(0))/np.maximum(np.ptp(uv,axis=0),.001)
    return dict(POSITION=P,NORMAL=normal,COLOR_0=np.concatenate(colors),TEXCOORD_0=uv,
                WEIGHTS_0=np.tile(np.array([1.,0.,0.,0.],'f4'),(v,1)),
                JOINTS_0=np.tile(np.array([joints[0],0,0,0],'u1'),(v,1))),idx
