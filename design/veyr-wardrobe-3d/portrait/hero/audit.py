"""Audit optional Veyr portraits against the immutable five-clip rigged sources.

Uses only the GLB reader and typed accessor view from build.py. Every comparison
is performed on the packed output. Geometry checks are in bind space.
"""
from pathlib import Path
import argparse
from collections import Counter
import json
import hashlib
import struct
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from patterns import PATTERNS
from build import arr, glb_read


def demand(condition, message):
    if not condition:
        raise ValueError(message)


def omit(d, *fields):
    return {k:v for k,v in d.items() if k not in fields}


def open_model(path):
    d,b,sha = glb_read(path)
    with path.open('rb') as f:
        ident,version,size,js,kind = struct.unpack('<4sIIII', f.read(20))
        f.seek(20+js)
        length, chunk = struct.unpack('<I4s', f.read(8))
    demand((ident,version,kind,chunk)==(b'glTF',2,0x4e4f534a,b'BIN\0') and
           size==28+js+length and js%4==0 and length%4==0, 'GLB layout')
    demand(len(d['buffers'])==1 and 0<=length-d['buffers'][0]['byteLength']<=3,'binary length')
    for view in d['bufferViews']:
        start=view.get('byteOffset',0)
        demand(view['buffer']==0 and start>=0 and 0<view['byteLength']<=len(b)-start,'bufferView bounds')
    for i,meta in enumerate(d['accessors']):
        view=d['bufferViews'][meta['bufferView']]
        offset=meta.get('byteOffset',0)
        demand(offset>=0 and meta['count']>0 and 'sparse' not in meta,'accessor layout')
        data=arr(d,b,i)
        stride=data.strides[0]
        width=data.shape[1]*data.itemsize
        demand(stride>=width and offset+(len(data)-1)*stride+width<=view['byteLength'],'accessor bounds')
        demand(np.isfinite(data).all(), f'non-finite accessor {i}')
    return d,b,sha


def cross(points, index):
    tri=points[index].astype('f8')
    return np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])


def dot(a,b):
    return np.einsum('...i,...i->...',a,b)


def tailored_reference(orig,ob,path,sha):
    """Allow float32 export noise in rest transforms but never remap bones."""
    doc,buf,digest=open_model(path)
    demand(sha==digest,'tailored source hash')
    demand(len(orig['skins'])==len(doc['skins']),'tailored skin count')
    for left,right in zip(orig['skins'],doc['skins']):
        names=[orig['nodes'][j]['name'] for j in left['joints']]
        other=[doc['nodes'][j]['name'] for j in right['joints']]
        demand(names==other and left['joints']==right['joints'],'tailored joint names or order')
        a=arr(orig,ob,left['inverseBindMatrices'])
        b=arr(doc,buf,right['inverseBindMatrices'])
        demand(a.shape==b.shape and np.allclose(a,b,rtol=0.,atol=1.e-6),'tailored inverse binds')
    nodes={n['name']:n for n in doc['nodes'] if 'mesh' in n}
    demand(len(nodes)==len(doc['meshes']),'ambiguous tailored geometry names')
    return doc,buf,nodes


def by_material(doc,mesh):
    pieces={doc['materials'][p['material']]['name']:p for p in mesh['primitives']}
    demand(len(pieces)==len(mesh['primitives']),'ambiguous tailored material names')
    return pieces


def one(task):
    src,out,record,masters,tailored_dir=task
    counts=Counter()
    examples={}
    errors=[]
    code=src.stem
    where=code

    def flag(name, mask, fatal=False):
        if not mask.any():
            return
        count=int(mask.sum())
        counts[name]+=count
        if name not in examples:
            examples[name]={'surface':where,'element':int(np.argmax(mask))}
        if fatal and name not in errors:
            errors.append(name)

    try:
        orig,ob,osum=open_model(src)
        dest,db,dsum=open_model(out)
        demand(record['code']==code and record['source_sha256']==osum and record['sha256']==dsum and
               out.stat().st_size==record['bytes'],'manifest identity/hash/bytes')
        demand(dest['asset']['extras']['veyrPortrait']==omit(record,'sha256','bytes'),'embedded manifest')
        counts['source_and_output_hash_pairs']+=1
        restored = record.get('restored', [])
        demand(isinstance(restored,list) and len(restored)==len(set(restored)), 'restored node list')
        restored=set(restored)
        reduced_names={n['mesh']:n['name'] for n in orig['nodes'] if 'mesh' in n}
        demand(restored<=set(reduced_names.values()), 'restored name missing from close rig')
        if record.get('master_sha256'):
            demand(masters is not None, 'Provide --masters pointing to the dense master GLB folder')
            master,mb,msum=open_model(masters/src.name)
            demand(msum==record['master_sha256'],'master source hash')
            counts['master_hashes']+=1
            by_name={n['name']:n for n in master['nodes'] if 'mesh' in n}
            demand(restored<=set(by_name),'restored name missing from master')
        else:
            demand(not restored, 'restored nodes require master SHA256')
        tailored=record.get('tailored',[])
        demand(isinstance(tailored,list) and len(tailored)==len(set(tailored)), 'tailored node list')
        tailored=set(tailored)
        demand(tailored<=set(reduced_names.values()) and not tailored.intersection(restored),
               'unknown or overlapping tailored names')
        if record.get('tailored_sha256'):
            demand(code in PATTERNS and tailored, 'unexpected tailored reference')
            demand(tailored_dir is not None, 'Provide --tailored pointing to the dense rigged GLB folder')
            tailor,tb,tailor_nodes=tailored_reference(orig,ob,tailored_dir/src.name,record['tailored_sha256'])
            demand(tailored<=set(tailor_nodes),'tailored name missing from dense rig')
            counts['tailored_hashes']+=1
        else:
            demand(not tailored,'tailored nodes require tailored SHA256')

        def same_accessor(x,y,role):
            a=orig['accessors'][x]
            b=dest['accessors'][y]
            demand(omit(a,'bufferView','byteOffset')==omit(b,'bufferView','byteOffset') and
                   arr(orig,ob,x).tobytes()==arr(dest,db,y).tobytes(),role)

        demand(orig['scenes']==dest['scenes'] and orig.get('scene')==dest.get('scene'),'scene changed')
        extra=int(record['cards']>0)
        demand(len(dest['nodes'])==len(orig['nodes'])+extra and
               len(dest['meshes'])==len(orig['meshes'])+extra, 'node or mesh count')
        parents=[]
        for i,node in enumerate(orig['nodes']):
            other=dest['nodes'][i]
            if other!=node:
                demand(omit(node,'children')==omit(other,'children') and
                       other['children']==node.get('children',[])+[len(orig['nodes'])], 'original node changed')
                parents.append(i)
        demand(len(parents)==extra, 'additional parent links')
        if extra:
            newnode=dest['nodes'][-1]
            demand(newnode['name']=='Portrait fibres' and newnode['mesh']==len(orig['meshes'])
                   and set(newnode)=={'name','mesh','skin'}, 'appended node')
            demand(any(orig['nodes'][kid].get('skin')==newnode['skin']
                       for kid in orig['nodes'][parents[0]]['children']), 'appended skin parent')
        counts['source_nodes']+=len(orig['nodes'])
        counts['fibre_nodes']+=extra
        demand(len(orig['skins'])==len(dest['skins'])>0,'skin count')
        for s,t in zip(orig['skins'],dest['skins']):
            demand(omit(s,'inverseBindMatrices')==omit(t,'inverseBindMatrices'),'joint order or skin metadata')
            demand(all(0<=j<len(orig['nodes']) for j in s['joints']), 'joint node index')
            same_accessor(s['inverseBindMatrices'],t['inverseBindMatrices'],'inverse bind matrices changed')
            demand(len(arr(orig,ob,s['inverseBindMatrices']))==len(s['joints']),'inverse bind count')
            counts['skins']+=1
            counts['joints']+=len(s['joints'])
        demand(len(orig['animations'])==len(dest['animations'])==5,'five animations required')
        for a,b in zip(orig['animations'],dest['animations']):
            demand(omit(a,'samplers')==omit(b,'samplers'),'animation name or channels changed')
            demand(len(a['samplers'])==len(b['samplers']),'sampler count')
            for left,right in zip(a['samplers'],b['samplers']):
                demand(omit(left,'input','output')==omit(right,'input','output'),'interpolation changed')
                for k in ('input','output'):
                    same_accessor(left[k],right[k],'sampler '+k+' changed')
            counts['clips']+=1
            counts['channels']+=len(a['channels'])
            counts['samplers']+=len(a['samplers'])

        def arrays(g,buf,p):
            demand(p.get('mode',4)==4,'non-triangle primitive')
            ix=arr(g,buf,p['indices']).reshape(-1,3)
            at={k:arr(g,buf,v) for k,v in p['attributes'].items()}
            n=len(at['POSITION'])
            demand(ix.dtype.kind=='u' and ix.max()<n and all(len(a)==n for a in at.values()),'face or attribute bounds')
            demand(set(k for k in at if k.startswith(('JOINTS_', 'WEIGHTS_')))=={'JOINTS_0','WEIGHTS_0'},'unsupported influences')
            return at,ix

        def skin_check(at,limit,offset,source=False):
            joints=at['JOINTS_0'][offset:]
            weights=at['WEIGHTS_0'][offset:]
            demand(joints.dtype.kind=='u' and weights.shape==joints.shape and weights.shape[1]==4,'skin channels')
            prefix='source_' if source else 'added_'
            flag(prefix+'joint_bounds',(joints>=limit).any(1),True)
            flag(prefix+'weight_range',((weights<0)|(weights>1)).any(1),True)
            deviation=np.abs(weights.astype('f8').sum(1)-1.)
            flag(prefix+'nonunit_weights',deviation>1.e-4,True)
            flag(prefix+'nonunit_normals',np.abs(np.linalg.norm(at['NORMAL'][offset:],axis=1)-1.)>1.e-3,not source)
            counts[prefix+'vertices']+=len(joints)

        skins={n['mesh']:len(dest['skins'][n['skin']]['joints']) for n in dest['nodes'] if 'mesh' in n}
        demand(len(skins)==len(dest['meshes']),'mesh/skin one-to-one')
        for m,(old,new) in enumerate(zip(orig['meshes'],dest['meshes'])):
            demand(omit(old,'primitives')==omit(new,'primitives') and
                   len(old['primitives'])==len(new['primitives']), 'mesh metadata/morph weights')
            if reduced_names[m] in tailored:
                node=tailor_nodes[reduced_names[m]]
                original_node=next(n for n in orig['nodes'] if n.get('mesh')==m)
                demand(omit(original_node,'mesh')==omit(node,'mesh'),'tailored mesh skin or transform')
                pieces=by_material(tailor,tailor['meshes'][node['mesh']])
                demand(pieces.keys()==by_material(orig,old).keys(),'tailored material set')
                counts['tailored_nodes']+=1
            for i,(p,q) in enumerate(zip(old['primitives'],new['primitives'])):
                where=old['name']+'/'+str(i)
                source,oi=arrays(orig,ob,p)
                result,ni=arrays(dest,db,q)
                n=len(source['POSITION'])

                demand(omit(p,'indices','attributes','material','targets')==omit(q,'indices','attributes','material','targets'),'primitive metadata')
                demand(len(p.get('targets',[]))==len(q.get('targets',[])),'morph count')
                for left,right in zip(p.get('targets',[]), q.get('targets',[])):
                    demand(left.keys()==right.keys(),'morph semantics')
                    for k,v in left.items():
                        same_accessor(v,right[k],'morph data changed')
                    counts['morph_targets']+=1
                skin_check(source,skins[m],0,True)

                counts['source_surfaces']+=1
                counts['source_triangles']+=len(oi)
                counts['portrait_triangles']+=len(ni)
                ref=cross(source['POSITION'],oi)
                area2=dot(ref,ref)
                flag('source_exact_degenerate',area2==0)
                flag('source_near_degenerate',(area2>0)&(area2<1.e-20))
                flag('source_backfacing_vertex_normals',dot(ref,source['NORMAL'][oi].sum(1))<0)
                if reduced_names[m] in tailored:
                    part=pieces[orig['materials'][p['material']]['name']]
                    demand(not p.get('targets') and not part.get('targets'),'tailored morph targets unsupported')
                    attrs,faces=arrays(tailor,tb,part)
                    demand(attrs.keys()==result.keys(),'tailored attribute set')
                    for k,v in attrs.items():
                        if k!='COLOR_0':
                            demand(v.dtype==result[k].dtype and np.array_equal(v,result[k]),'changed tailored '+k)
                    demand(np.array_equal(ni,faces),'tailored triangle topology or winding')
                    skin_check(result,skins[m],0)
                    face_n=cross(attrs['POSITION'],faces)
                    face2=dot(face_n,face_n)
                    flag('tailored_input_exact_degenerate',face2==0)
                    flag('tailored_input_near_degenerate',(face2>0)&(face2<1.e-20))
                    flag('tailored_input_backfacing_vertex_normals',dot(face_n,attrs['NORMAL'][faces].sum(1))<0)
                    counts['tailored_surfaces']+=1
                    counts['replaced_reduced_vertices']+=n
                    counts['tailored_vertices']+=len(attrs['POSITION'])
                    counts['tailored_triangles']+=len(ni)
                    continue
                if reduced_names[m] in restored:
                    demand(len(old['primitives'])==1 and not p.get('targets'), 'only rigid single surfaces may be restored')
                    node=by_name[reduced_names[m]]
                    demand('matrix' not in node and node.get('rotation',[0,0,0,1])==[0,0,0,1]
                           and node.get('scale',[1,1,1])==[1,1,1], 'unsupported master transform')
                    translation=np.asarray(node.get('translation',[0,0,0]),dtype='f4')
                    original_parts=master['meshes'][node['mesh']]['primitives']
                    points=[]
                    faces=[]
                    offset=0
                    for part in original_parts:
                        demand(part.get('mode',4)==4,'master requires triangles')
                        positions=arr(master,mb,part['attributes']['POSITION'])
                        tris=arr(master,mb,part['indices']).reshape(-1,3)
                        demand(tris.dtype.kind=='u' and tris.max()<len(positions),'master index bound')
                        points.append(positions)
                        faces.append(tris.astype('i8')+offset)
                        offset+=len(positions)
                    dense=np.concatenate(points)
                    expected=np.concatenate(faces)
                    demand(np.array_equal(dense+translation,result['POSITION']), 'restored dense positions')
                    demand(np.array_equal(ni,expected), 'restored triangle topology or winding')
                    def rigid_joint(at):
                        active=at['WEIGHTS_0']>0
                        joints=np.unique(at['JOINTS_0'][active])
                        demand(len(joints)==1 and (active.sum(axis=1)==1).all() and
                               (at['WEIGHTS_0'][active]==1.).all(),'restored source or output is nonrigid')
                        return int(joints[0])
                    demand(rigid_joint(source)==rigid_joint(result),'rigid joint reassigned')
                    skin_check(result,skins[m],0)
                    master_face=cross(dense,expected)
                    translated=cross(result['POSITION'],ni)
                    master2=dot(master_face,master_face)
                    translated2=dot(translated,translated)
                    flag('master_exact_degenerate',master2==0)
                    flag('master_near_degenerate',(master2>0)&(master2<1.e-20))
                    flag('restored_degenerate_after_translation',(master2>0)&(translated2==0),True)
                    flag('restored_inverted_after_translation',(master2>0)&(translated2>0)&(dot(master_face,translated)<=0),True)
                    counts['restored_rigid_surfaces']+=1
                    counts['replaced_reduced_vertices']+=n
                    counts['restored_master_vertices']+=len(dense)
                    counts['restored_master_triangles']+=len(ni)
                    continue
                demand(len(result['POSITION'])>=n,'lost vertices')
                for k,v in source.items():
                    if k!='COLOR_0':
                        demand(result[k][:n].dtype==v.dtype and np.array_equal(v,result[k][:n]),'changed original '+k)
                if len(result['POSITION'])>n:
                    skin_check(result,skins[m],n)
                if len(ni)==len(oi):
                    demand(np.array_equal(oi,ni) and len(result['POSITION'])==n,'original topology changed')
                    continue
                demand(len(ni)==4*len(oi),'unexpected subdivision factor')
                children=ni.reshape(-1,4,3)
                demand(np.array_equal(children[:,[0,1,2],[0,1,2]],oi),'changed original triangle corners')
                ab,bc,ca=children[:,3].T
                demand(np.all(children[:,3]>=n) and np.array_equal(children[:,0,1],ab)
                       and np.array_equal(children[:,0,2],ca) and np.array_equal(children[:,1,0],ab)
                       and np.array_equal(children[:,1,2],bc) and np.array_equal(children[:,2,0],ca)
                       and np.array_equal(children[:,2,1],bc),'subdivision connectivity')
                counts['refined_input_triangles']+=len(oi)
                new_cross=cross(result['POSITION'],ni).reshape(-1,4,3)
                child2=dot(new_cross,new_cross)
                flag('children_of_exact_degenerate_source',np.broadcast_to(area2[:,None]==0,child2.shape))
                flag('new_exact_degenerate',(child2==0)&(area2[:,None]>0),True)
                flag('new_reversed_winding',(dot(ref[:,None],new_cross)<0)&(area2[:,None]>0),True)
                flag('new_edge_on_parent',(dot(ref[:,None],new_cross)==0)&(child2>0)&(area2[:,None]>0),True)
                flag('child_near_degenerate',(child2>0)&(child2<1.e-20)&(area2[:,None]>=1.e-20))
        demand(counts['restored_rigid_surfaces']==len(restored),'restored count')
        demand(counts['tailored_nodes']==len(tailored),'tailored count')
        if extra:
            where="Portrait fibres"
            mesh=dest['meshes'][-1]
            demand(len(mesh['primitives'])==1,'card primitive count')
            p=mesh['primitives'][0]
            mat=dest['materials'][p['material']]
            demand(mat['alphaMode']=='MASK' and mat['doubleSided'],'card material')
            a,faces=arrays(dest,db,p)
            skin_check(a,skins[len(orig['meshes'])],0)
            count=record['cards']
            demand(len(faces)==4*count and len(a['POSITION'])==6*count,'card vertex/face count')
            if sum(record['groom_sections'].values())!=count:
                errors.append('groom section count')
            local=faces.reshape(count,4,3).astype('i8')-6*np.arange(count)[:,None,None]
            demand(np.all(local==np.array([[0,1,2],[2,1,3],[2,3,4],[4,3,5]])),'card connectivity')
            for k in ('JOINTS_0','WEIGHTS_0'):
                values=a[k].reshape(count,6,4)
                demand((values[:,1:]==values[:,:1]).all(),'inconsistent card root skin')
            face_n=cross(a['POSITION'],faces)
            face_size=dot(face_n,face_n)
            flag('card_degenerate_or_tiny',face_size<=1.e-20,True)
            flag('card_inverted',dot(face_n,a['NORMAL'][faces].sum(1))<=0,True)
            uv=a['TEXCOORD_0'][faces].astype('f8')
            u=uv[:,1]-uv[:,0]
            v=uv[:,2]-uv[:,0]
            flag('card_uv_degenerate_or_reversed',u[:,0]*v[:,1]-u[:,1]*v[:,0]<=0,True)
            flag('card_uv_range',((uv<0)|(uv>1)).any((1,2)),True)
            counts['cards']+=count
            counts['portrait_triangles']+=len(faces)
        demand(counts['source_triangles']==record['base_triangles'] and
               counts['portrait_triangles']==record['portrait_triangles'],'triangle manifests')
    except Exception as e:
        errors.append(f'{where}: {type(e).__name__} {e}')
    return {'code':code,'errors':errors,'counts':dict(counts),'examples':examples}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',required=True,type=Path)
    parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--report',required=True,type=Path)
    parser.add_argument('--jobs',default=2,type=int)
    parser.add_argument('--masters',type=Path,help='Dense unrigged .glb directory for explicitly restored rigid surfaces')
    parser.add_argument('--tailored',type=Path,help='Dense rigged .glb directory for explicitly tailored surfaces')
    args=parser.parse_args()
    base=args.root/'rigged'
    manifest=(args.out/'portrait.json').read_bytes()
    records=json.loads(manifest)['models']
    ids={p.stem for p in base.glob('*.glb')}
    demand(len(records)==len(ids)==213 and len(set(x['code'] for x in records))==213 and
           ids=={p.stem for p in args.out.glob('*.glb')}=={x['code'] for x in records},'Expected 213 matching unique input/output IDs')
    tasks=[(base/(r['code']+'.glb'),args.out/(r['code']+'.glb'),r,args.masters,args.tailored) for r in records]
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        results=list(pool.map(one,tasks,chunksize=2))
    demand(manifest==(args.out/'portrait.json').read_bytes(),'Manifest changed during audit')
    total=Counter()
    for r in results:
        total.update(r['counts'])
    for key in ('new_exact_degenerate','new_reversed_winding','new_edge_on_parent','card_degenerate_or_tiny',
                'card_inverted','card_uv_degenerate_or_reversed','restored_degenerate_after_translation',
                'restored_inverted_after_translation'):
        total.setdefault(key,0)
    report={'scope':'Packed GLB comparison in bind space. Original attributes except cavity tint are compared directly for unmodified and subdivided sections. Restored sections use the dense source transformed to rig space and the original rigid joint. Tailored sections match the dense rig by node and original material name, including all attributes except tint and exact triangle indices. Tailored inverse binds allow 1e-6 absolute export noise. Output clips, joints and inverse binds must still exactly match the close rig. Geometric face degeneracy and winding are relative to each input parent. A nonzero cross product shorter than 1e-10 square metres marks a tiny face. Input vertex normals pointing away from face winding are counted separately. No animated collision or visual sign-off.',
            'manifest_sha256':hashlib.sha256(manifest).hexdigest(),'models':len(results),'failed':sum(bool(r['errors']) for r in results),'totals':dict(total),
            'issues':{r['code']:r for r in results if r['examples'] or r['errors']}}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps(omit(report,'issues'),indent=2))
    for r in [v for v in results if v['errors']][:20]:
        print(r['code'],r['errors'],r['examples'])
    return int(report['failed']>0)


if __name__=='__main__':
    raise SystemExit(main())
