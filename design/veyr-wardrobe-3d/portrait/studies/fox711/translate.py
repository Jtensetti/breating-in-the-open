"""Fit the studio head and colour design to both tested 711 GLBs."""
from pathlib import Path
import numpy as np,json,sys
from coat import foreground,unit,ramp,groomfield
from build import normalize,pad,pack,glb_read,writer
from close711 import extract,tris,compact,thin
from amber import eyes
from wintercoat import plant,combine
def region(verts,normal,rgb,indices):
    xyz=verts[:,[0,2,1]]*[1,1,-1]*unit
    n=normal[:,[0,2,1]]*[1,1,-1]
    uv=np.column_stack([np.arctan2(verts[:,0],-verts[:,1])/(2*np.pi)+.5,(verts[:,2]-711)/265])
    w=ramp(verts[:,2],740,778)
    attrs=dict(POSITION=xyz,NORMAL=n,TEXCOORD_0=uv,COLOR_0=rgb,
        JOINTS_0=np.broadcast_to([18,17,0,0],(len(w),4)),
        WEIGHTS_0=np.column_stack((w,1-w,np.zeros((len(w),2)))))
    return attrs,indices
def nose(f):
    m,n=6*f,12*f
    a,h=np.meshgrid(np.linspace(0,np.pi*2,n,endpoint=False),np.linspace(-1.51,1.51,m+1))
    x=9.35*np.sin(a)*np.cos(h)*(1+.39*np.sin(h)); z=798.9+6.6*np.sin(h)
    dent=np.exp(-((abs(x)-5.2)/2.3)**2-((z-798.5-.48*(abs(x)-5))/1.18)**2)*np.clip(np.cos(a)*1.5,0,1)
    y=-87-6.55*np.cos(a)*np.cos(h)+2.5*dent
    indices=[]
    for j in range(m):
        for i in range(n):
            l=j*n+i;r=j*n+(i+1)%n
            indices.extend([[l,r,r+n],[l,r+n,l+n]])
    for i in range(1,n-1):indices.extend([[0,i+1,i],[m*n,m*n+i,m*n+i+1]])
    pp=np.stack((x,y,z),-1).reshape(-1,3)
    nn=normalize((pp-[0,-87,798.9])/[1.35,1,1])
    rgb=np.array([.032,.015,.013])*(1-dent.reshape(-1,1)*.86)
    return region(pp,nn,rgb,np.array(indices))
def smile(side,f):
    t=np.linspace(0,1,22*f)
    x=side*27*t
    z=789.3-3*np.sin(np.pi*t*.95)+(6.6+side*1.75)*t**3
    r=.12+(.39+.22*np.sin(t*np.pi))*(1-ramp(t,.78,1))
    x,z=np.tile(x,(2,1)),np.stack([z-r,z+r])
    y=foreground(x,z)-1.44
    pts=np.stack([x,y,z],-1).reshape(-1,3)
    a=np.arange(len(t)-1);b=a+len(t)
    tr=np.concatenate([np.stack([a,a+1,b],1),np.stack([a+1,b+1,b],1)])
    normal=np.tile([0,-1.,0],(len(pts),1));rgb=np.tile([.021,.003,.005],(len(pts),1))
    return region(pts,normal,rgb,tr if side==1 else tr[:,::-1])
def main(folder,coat,root,tier):
    hi=tier=='high'
    f=3 if hi else 1
    d,b,sha=glb_read(folder/'711.glb')
    meta=json.loads((folder/'portrait.json').read_text())['models'][0]
    assert meta['sha256']==sha and meta['code']=='711' and 'winter-711' in meta['coat']
    assert hi==(meta['portrait_triangles']>18000)
    assert [d['nodes'][i]['name'] for i in d['skins'][0]['joints'][17:19]]==['neck','head']
    data=np.load(root/'shell'/(tier+'.npz'))
    buf=bytearray(pad(b))
    def put(name,arr,ii):
        pr,_,_=extract(d,b,name)
        writer(d,buf,pr,arr,ii)
        return pr
    p=put('Gaze',*eyes(hi))
    d['materials'][p['material']]['pbrMetallicRoughness']['roughnessFactor']=.53
    positions=data['pos'].copy()
    a,bx,cz=positions.T
    positions[:,0]*=1+.101*ramp(abs(a),22,44)*np.exp(-((cz-801)/16)**2)
    skin=region(positions,data['norm'],data['col']*[.87,.76,.69],data['idx'])
    put('Mask and ruff',*combine([skin,nose(f),smile(1,f),smile(-1,f)]))
    base,cache,stamp=glb_read(coat/'711.glb')
    assert stamp=='368550ff3578b7ae8c4b8aabfe8746e7f1fd7d966850b417a95500def1b80566'
    _,arr,tri=extract(base,cache,'Portrait fibres')
    ears=compact(arr,tri[18443*4:(18443+2950)*4])
    tail=compact(arr,tri[(18443+2950)*4:])
    rng=np.random.default_rng(7111883)
    hs=plant(*skin,'head',24900,rng)
    aa=hs[0]
    pts=aa['POSITION'].reshape(-1,6,3)
    roots=pts[:,:2,:].mean(1)
    xyz=roots[:,[0,2,1]]*[1,-1,1]/unit
    rgb,le,_,_=groomfield(xyz)
    x,y,z=xyz.T
    valid=(z>766)&~((y<-46)&(z<813))&~((abs(abs(x)-20)<16.5)&(abs(z-822)<12)&(y<-23))
    valid&=~((z<792)&(y>-32)&(abs(x)<36))
    keep=np.where(valid)[0][:17300]
    aa['COLOR_0']=np.clip(np.repeat(rgb,6,0)*np.tile([.8,.8,1,1,1.12,1.12],len(pts))[:,None],0,1)
    # Sweep the silhouette outward and down in the direction of the cheek ruff.
    use=ramp(abs(x),29,49)*np.exp(-((z-801)/13)**2)
    q=pts[:,:2].mean(1)
    pts[:]=q[:,None,:]+(pts-q[:,None,:])*(1+.29*use[:,None,None])
    pts[:,:,0]+=(np.sign(x)*use*.012)[:,None]*[0,0,.62,.62,1,1]
    aa['TEXCOORD_1'][:,0]=np.repeat(np.minimum(1,np.linalg.norm(pts[:,2:]-pts[:,:-2],axis=2).min(1)/.01),6)
    mask=compact(aa,hs[1].reshape(-1,4,3)[keep].reshape(-1,3))
    if hi:
        basecards=combine([mask,ears,tail])
        counts=[len(keep),2950,3250]
    else:
        _,old,oldidx=extract(d,b,'Portrait fibres')
        free=18000-tris(d)+len(oldidx)
        count=free//4
        assert count>350
        aa,ii=combine([mask,ears])
        cards,newidx,earcount=thin(aa,count,len(keep))
        basecards=(cards,newidx);counts=[count-earcount,earcount,0]
    put('Portrait fibres',*basecards)
    record=d['asset']['extras']['veyrPortrait']
    record.update(portrait_triangles=tris(d),cards=sum(counts),groom_sections={k:v for k,v in zip(['Mask and ruff','Tufted ears','Winter brush'],counts) if v},coat='brushed-711-'+tier,geometry_parent=sha)
    out=root/tier
    out.mkdir(exist_ok=True,parents=True)
    file=out/'711.glb'
    entry=record.copy();entry['sha256']=pack(d,buf,file);entry['bytes']=file.stat().st_size
    (out/'portrait.json').write_text(json.dumps({'schema':1,'models':[entry]},indent=2)+'\n')
    print(entry)
if __name__=='__main__':main(*map(Path,sys.argv[1:4]),sys.argv[4])
