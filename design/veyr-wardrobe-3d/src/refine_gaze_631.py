"""Conform the Pear Picker brow plumage to the head rather than project like a visor.
Exact approved input only. Preserve topology, skin, UVs and animation; isolated GLB candidate.
"""
from pathlib import Path
import argparse,sys,hashlib,struct,json
import numpy as np
from refine_nape_342 import decode,array,digest
EXPECTED='ca17af322bfa66174ca89d5ba71f846ebab60e43ba268fddbda24ec6d504de7e'

def read_scalar(doc,buf,i):
    a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
    assert a['type']=='SCALAR' and a['componentType'] in (5123,5125)
    return np.frombuffer(buf,dtype={5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0))

def islands(P,T):
    # Connect UV/normal splits at physically identical vertices. Each brow island is one source part.
    _,inv=np.unique(np.rint(P*1e6).astype(int),axis=0,return_inverse=True)
    parent=list(range(inv.max()+1))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for t in inv[T]:
        for i in t[1:]:parent[root(i)]=root(t[0])
    labels=np.array([root(i) for i in inv])
    return [labels==k for k in sorted(set(labels))]

def linear(rgb):
    rgb=np.array(rgb)/255.
    return np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)

def build(source,out,report):
    raw=source.read_bytes();assert digest(raw)==EXPECTED
    assert source.resolve()!=out.resolve() and not out.exists()
    doc,buf=decode(raw)
    node,=[n for n in doc['nodes'] if n['name']=='Brow and gaze']
    pr,=doc['meshes'][node['mesh']]['primitives']
    pa,na,ca=(pr['attributes'][k] for k in ('POSITION','NORMAL','COLOR_0'))
    P,N,C=[array(doc,buf,i) for i in (pa,na,ca)]
    initial=P.copy();old_cols=C.copy();T=read_scalar(doc,buf,pr['indices']).reshape(-1,3)
    records=[]
    for mask in islands(P,T):
        a=P[mask].copy();c=C[mask].mean(0);side=1 if a[:,0].mean()>0 else -1
        x=a[:,0]*side
        # The three long black feathers on each side originally extend up to 121mm
        # laterally; anchor their inner root and reduce the visor silhouette.
        if x.max()>.090:
            base=np.array([side*x.min(),a[:,1].min(),a[:,2].max()])
            scale=np.array([.59,.78,1.0]);label='black brow feather'
            P[mask]=base+(a-base)*scale
            # Warm charcoal rather than saturated flat black; tips kept darker.
            u=np.clip((x-x.min())/(x.max()-x.min()),0,1)
            C[mask]=(1-u[:,None])*linear([52,41,33])+u[:,None]*linear([28,25,24])
        # Brow pipe is an ochre tube. Make it a dark low upper eyelid ridge.
        elif x.min()<.020 and x.max()>.080:
            base=np.array([0,1.620,0]);scale=np.array([.95,.60,.99]);label='upper orbital ridge'
            P[mask]=base+(a-base)*scale
            C[mask]=linear([53,39,29])
        else:continue
        n=N[mask]/scale;N[mask]=n/np.linalg.norm(n,axis=1)[:,None]
        records.append({'kind':label,'side':side,'split_vertices':int(mask.sum()),'peak_displacement_mm':float(np.linalg.norm(P[mask]-a,axis=1).max()*1000)})
    assert len(records)==8 and sum(r['kind']=='black brow feather' for r in records)==6
    doc['accessors'][pa]['min']=P.min(0).tolist();doc['accessors'][pa]['max']=P.max(0).tolist()
    jp=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();jp+=b' '*((-len(jp))%4);assert len(buf)%4==0
    payload=struct.pack('<4sII',b'glTF',2,28+len(jp)+len(buf))+struct.pack('<I4s',len(jp),b'JSON')+jp+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(payload)
    rec={'source_sha256':EXPECTED,'candidate_sha256':digest(payload),'islands':records,
         'changed_positions':int(np.sum(np.linalg.norm(P-initial,axis=1)>1e-7)),
         'changed_colors':int(np.sum(np.linalg.norm(C-old_cols,axis=1)>1e-7)),
         'source_brow_span_mm':float(np.ptp(initial[:,0])*1000),'candidate_brow_span_mm':float(np.ptp(P[:,0])*1000),
         'changes_only':'Brow and gaze POSITION, NORMAL, COLOR_0; bounds. All index, UV, skin, animation and other section buffer bytes retained.'}
    report.write_text(json.dumps(rec,indent=2)+'\n');print(rec)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('source',type=Path);a.add_argument('out',type=Path);a.add_argument('report',type=Path);x=a.parse_args();build(x.source,x.out,x.report)
