"""Rebuild individual variation cuts from the approved rig and its contact register.
Compile wardrobe_reduce.cpp as a shared library, then run this file with its path and IDs.
Retained corners carry original skin weights, with local fitting offsets for layered cloth.
"""
import numpy as np
from pathlib import Path
import sys,ctypes,json,hashlib,copy,re
from copy_lod_clips import read,write,copy_clips
ROOT=Path(__file__).resolve().parents[1]
# Preserve plate-specific contours through a higher shape error cost.
DETAILS={
114:'fan|coat corner|bill|sight',115:'brush|hood|jacket',116:'thigh|plate|boot',117:'antler|bracer|fork',118:'point|boot|zip',119:'wing|plait|pouch',120:'layer|poncho|point',122:'tube|lock|coat',123:'tank|tail|glove',124:'sleeve|pocket',125:'spring|sleeve|horn',
201:'point|pocket|brim',202:'spiral|tail|arch',203:'feeler|cap|streamer',204:'boot|front|brim',205:'horn|plume|rope',206:'crescent|panel|wing',207:'brush|jacket|hat',208:'boot|skirt|cap',209:'curl|coin|ear|brim',210:'bell|tail|hat',211:'seat|wing|vest',212:'panel|mask|collar',213:'brace|seat|horn',214:'pennant|brim|fan',215:'waistcoat|brush|sleeve',216:'moon|horse|hat',217:'antler|crown|brow',218:'panel|lining|hat',219:'fan|wing',220:'knee|boot|horn',221:'hood|roll|mask',222:'skirt|plait|antler',223:'fan|tail|fish',224:'ear|pouch|hair',225:'plume|seat|horn',
301:'plait|berry|apron',302:'band|ruff|hand',303:'band|wing|lattice',304:'hood|scallop|band',305:'pocket|fold|horn',306:'skirt|talon|rim',307:'paw|coat|brush',308:'flower|ribbon|skirt',309:'shoe|shin|ear',310:'button|disc|apron',311:'pouch|wing',312:'hood|mask|tail',313:'loop|seat|horn',314:'hem|tail|wing',315:'pendant|cuff|brush',316:'fan|skirt|insert',317:'fold|buckle|antler',318:'tie|skirt|sandal',319:'panel|pleat|wing',320:'slit|leg|skirt',321:'hood|apron|shirt',322:'rib|rim|cage',323:'tail|skirt|blade',324:'apron|jacket|ear',325:'strip|spoon|horn',
401:'sleeve|fan|train',402:'collar|tassel|tail',403:'sleeve|wing|lace',404:'tier|leg|fold',405:'flounce|heel|horn',406:'wing|pin|tail',407:'sole|collar|brush',408:'sleeve|paw|cape',409:'knee|mantle|thigh',410:'wrap|fringe|tail',411:'wing|chain|wrap',412:'lily|fold|hand',413:'fan|fold|horn',414:'medal|fringe|pendant',415:'purse|panel|brush',416:'mantle|shoe|cape',417:'leaf|antler|weight',418:'braid|brim|ear',419:'spiral|leg|wrap',420:'fold|boot|horn',421:'seal|pendant|panel',422:'leaf|curl|antler',423:'platform|hoop|tail',424:'waist|panel|ear',425:'fur|glove|horn'}
# Increased local fidelity after contact review. Keys are source section substrings.
FIT={('V125', 120): {'Left\\ inner\\ arm$': 6, 'Left\\ sleeve$': 6},
 ('V212', 120): {'breeches$': 6, 'saddle\\ skirt$': 6},
 ('V217', 120): {'Open\\ green\\ crown$': 6, 'antler$': 6},
 ('V302', 40): {'Rainbow\\ apron$': 18, 'leg$': 18},
 ('V303', 40): {'Gathered\\ petticoat$': 18, 'Skirt\\ crossing\\ bands$': 18},
 ('V303', 120): {'Embroidered\\ apron$': 6,
                 'Gathered\\ petticoat$': 6,
                 'Skirt\\ crossing\\ bands$': 6,
                 'Skirt\\ upright\\ bands$': 6},
 ('V304', 40): {'Head\\ and\\ ears$': 18, 'Raised\\ hood\\ and\\ vine\\ stitch$': 18},
 ('V304', 120): {'Head\\ and\\ ears$': 6, 'Raised\\ hood\\ and\\ vine\\ stitch$': 6},
 ('V307', 40): {'Memory\\ apron$': 18, 'indigo\\ riding\\ skirt$': 18},
 ('V307', 120): {'Joined\\ seat\\ and\\ folded\\ trousers$': 6,
                 'Memory\\ apron$': 6,
                 'indigo\\ riding\\ skirt$': 6,
                 'linen\\ underdress$': 6},
 ('V308', 120): {'Fitted\\ jacket$': 6, 'wedding\\ ribbon$': 6},
 ('V316', 120): {'Dark\\ pleated\\ skirt$': 6, 'Diagonal\\ bird\\ apron$': 6, 'Left\\ green\\ fan$': 6},
 ('V318', 120): {'Rose\\ wrap$': 6, 'leg$': 6},
 ('V319', 120): {'Green\\ pleats$': 6, 'pale\\ cascade$': 6},
 ('V323', 40): {'Grasping\\ tail$': 18, 'Round\\ trim$': 18},
 ('V323', 120): {'Grasping\\ tail$': 6, 'Round\\ trim$': 6},
 ('V325', 40): {'Spoon\\ cloth\\ 08$': 18, 'leg$': 18},
 ('V325', 120): {'Spoon\\ cloth\\ 05$': 6, 'Spoon\\ cloth\\ 08$': 6, 'Spoon\\ cloth\\ 12$': 6, 'leg$': 6},
 ('V408', 120): {'paw$': 6, 'weighted\\ sleeve$': 6},
 ('V410', 120): {'Coat\\ braid$': 6, 'Grasping\\ tail$': 6, 'Jacket\\ body$': 6},
 ('V413', 120): {'Ivory\\ edging$': 6, 'Ivory\\ folds$': 6, 'Torso$': 6, 'arm$': 6},
 ('V415', 120): {'Joined\\ seat\\ and\\ folded\\ trousers$': 6, 'brocade\\ skirt$': 6},
 ('V419', 120): {'Coral\\ wrap$': 6, 'Joined\\ seat\\ and\\ folded\\ trousers$': 6}}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source(path):
 g,b=read(path)
 def acc(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']]
  typ=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
  w={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]
  data=np.ndarray((a['count'],w),typ,b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',w*typ.itemsize),typ.itemsize))
  return data.astype('f')/np.iinfo(typ).max if a.get('normalized') else data
 parts=[];names=[];fs=[];offset=0
 for n in g['nodes']:
  if 'mesh' not in n:continue
  assert n['skin']==0 and not set(n)&{'matrix','translation','rotation','scale'}
  names.append(n['name'])
  for pr in g['meshes'][n['mesh']]['primitives']:
   x={k:acc(i) for k,i in pr['attributes'].items()}
   p=x['POSITION'];col=x.get('COLOR_0',np.ones_like(p))
   parts.append(np.column_stack([p,x['NORMAL'],x['TEXCOORD_0'],col[:,:3],x['JOINTS_0'],x['WEIGHTS_0'],np.full(len(p),len(names)),np.full(len(p),pr['material'])]))
   fs.append(acc(pr['indices']).astype('i').reshape(-1,3)+offset);offset+=len(p)
 return g,b,names,np.vstack(parts),np.vstack(fs)
def adjust_weave(k,d,names,out):
 import numpy as np
 # V323's rear piping needs an open centre. V303's twenty uprights and
 # six courses need matching rings so decimated chords cannot pierce the lining.
 if d!=120 or k not in ('V303','V323'):return out
 section=lambda name:names.index(name)+1
 keep=out[:,0,19]
 faces=[]
 def quad(a,b,c,e):
  faces.extend(((a,b,c),(a,c,e)))
 if k=='V323':
  trim=section('Round trim')
  def rim(i,j):
   a=i*np.pi/6; r=(.0305,.043)[j]
   x=r*np.sin(a);y=r*np.cos(a)
   return [x,.60858+y,-.119+.275*y,0,.26516,-.964204,i/12,j,
           *((1,.799,.485) if not j else (.604,.067,.031)),1,0,0,0,1,0,0,0,trim,0]
  for i in range(12):
   quad(rim(i,0),rim(i,1),rim(i+1,1),rim(i+1,0))
  # Carry the blade through to the boot sole with a cruciform bracket.
  for side,sign,joint in [('Left',1,54),('Right',-1,59)]:
   tag=section(side+' blade')
   def bracket(j,h,axis):
    x=sign*.0896+(.012*j if axis else 0)
    z=.051+(0 if axis else .037*j)
    return [x,.005+.043*h,z,int(not axis),0,-int(axis),.5*(1+j),h,.3763,.3231,.2159,joint,0,0,0,1,0,0,0,tag,1]
   for axis in (0,1):
    quad(bracket(-1,0,axis),bracket(-1,1,axis),bracket(1,1,axis),bracket(1,0,axis))
  out=out[keep!=trim]
 else:
  lining,warp,weft=map(section,('Gathered petticoat','Skirt upright bands','Skirt crossing bands'))
  # Close-rig axes measured at the hem, lower and upper gores and waist.
  levels=[.343,.571,.790,.953,1.076]
  def basket(a,h,part):
   offset={lining:-.014,warp:.033,weft:.017}[part]
   rx=np.interp(h,levels,[.352,.306,.264,.216,.120])+offset
   rz=np.interp(h,levels,[.287,.241,.205,.168,.104])+offset
   cz=np.interp(h,levels,[-.028,-.025,-.018,-.012,0.])
   t=a*np.pi/10;s=np.sin(t);c=np.cos(t)
   x=rx*s;z=cz+rz*c
   # Two neighbouring gore chains and their hems, as in finish_v303.py.
   u=np.arctan2(x,z)*4/np.pi%8;i=int(np.floor(u))%8;v=u%1
   def ease(q):
    q=min(1.,max(0.,q));return q*q*(3-2*q)
   f=ease((1.051-h)/.135);l=ease((.847-h)/.195)
   w=[(1,1-f)]
   for j,q in ((i,1-v),((i+1)%8,v)):
    w.extend(((2+2*j,q*f*(1-l)),(3+2*j,q*f*l)))
   w=sorted(w,key=lambda p:-p[1])[:4]
   dye={lining:(.048,.015,.009),warp:(.342,.036,.010),weft:(.468,.065,.018)}[part]
   norm=np.array([s/rx,.26/rz,c/rz]);norm/=np.linalg.norm(norm)
   return [x,h,z,*norm,(a+.25)/20.5,h-.2,*dye,*[p[0] for p in w],*[p[1] for p in w],part,0]
  def panel(a,b,h,j,part):
   quad(basket(a,h,part),basket(b,h,part),basket(b,j,part),basket(a,j,part))
  for i in range(20):
   for h,j in zip(levels,levels[1:]):
    panel(i,i+1,h,j,lining)
    panel(i-.24,i+.24,h,j,warp)
   for h in np.linspace(.411,.994,6):
    panel(i,i+1,h-.025,h+.025,weft)
  out=out[~np.isin(keep,[lining,warp,weft])]
  out[out[:,:,19]==section('Embroidered apron'),2]+=.012
  for shoe in ("Left shoe","Right shoe"):
   sel=(out[:,:,19]==section(shoe))
   y=out[:,:,1]
   y[sel]-=.0106*np.clip((.09-y[sel])/.07,0.,1.)
 result=np.concatenate((out,np.array(faces)))
 assert len(result)<=900
 return result

def tailor(k,d,names,out):
 # All coordinates in metres (glTF, Y up, Z anterior). Skin weights stay
 # attached to their own source vertices. These offsets fit nested shells.
 def part(name):
  return np.isin(out[:,0,19],[i+1 for i,n in enumerate(names) if n in (name,'Left '+name,'Right '+name)])
 def move(name,fn):
  sel=part(name);assert sel.any(),(k,name)
  block=out[sel,:,:3];x,y,z=block.transpose(2,0,1)
  out[sel,:,:3]=np.stack(fn(x,y,z),axis=-1)
 if k in ('V114','V206','V214','V306','V314','V406','V414'):
  # Restore pad contact if the outermost talon detail was subpixel.
  for side in ('Left','Right'):
   sel=part(side+' toe')
   y=out[sel,:,1]
   if y.min()>.0001:out[sel,:,1]=y-y.min()*np.clip((y.max()-y)/(y.max()-y.min()+1e-8),0,1)
 if (k,d)==('V302',40):
  move('Rainbow apron',lambda x,y,z:(x,y,z+.009))
 if d!=120:return
 if k=='V125':
  axis=lambda y:.292-.245*(y-.919)
  move('Left inner arm',lambda x,y,z:(axis(y)+.74*(x-axis(y)),1.16+.94*(y-1.16),z*.7))
 elif k=='V212':
  move('breeches',lambda x,y,z:(.86*x+np.sign(x)*.013,y,z*.76))
 elif k=='V304':
  move('Head and ears',lambda x,y,z:(.88*x,1.43+.9*(y-1.43),.88*z))
 elif k=='V307':
  move('Memory apron',lambda x,y,z:(1.07*x-.009,y,1.08*z+.012))
 elif k=='V308':
  move('wedding ribbon',lambda x,y,z:(x,y,z-.042*np.clip((1.91-y)/.32,0,1)))
 elif k=='V316':
  move('Diagonal bird apron',lambda x,y,z:(x,y,z+.067))
 elif k=='V317':
  move('turned fold',lambda x,y,z:(x+np.sign(x)*.022,y,z))
 elif k=='V319':
  move('pale cascade',lambda x,y,z:(x+.027*np.sign(x),y,z*1.04))
 elif k=='V325':
  for n in ('Spoon cloth 05','Spoon cloth 08','Spoon cloth 12'):
   move(n,lambda x,y,z:(1.05*x,y,1.07*z))
 elif k=='V408':
  move('brocade panels',lambda x,y,z:(x*1.05,y,z*1.075))
 elif k=='V410':
  for n in ('Jacket body','Coat braid'):
   move(n,lambda x,y,z:(x,y+.042*np.clip((.09-abs(x))/.06,0,1)*np.clip((-z-.05)/.05,0,1)*np.clip((.69-y)/.13,0,1),z))
 elif k=='V413':
  move('Torso',lambda x,y,z:(.89*x,y,.87*z))
  move('Ivory edging',lambda x,y,z:(x*.93,y,z))

def fit_membrane_uv(k, d, names, out):
    if d != 120 or k not in ('V119', 'V303', 'V311', 'V319', 'V411', 'V419'):
        return
    # The long scallops taper toward a point. Spread the two boundary corners
    # over the collapsed pattern cells, without splitting an interior seam.
    # Grid coordinates are the source's four by eighteen UV subdivisions.
    if k in ('V119', 'V311', 'V319', 'V411'):
        charts = {'long wing': {(0,5): (0,0), (4,11): (4,18), (1,3): (1,1.5)}}
    elif k == 'V303':
        charts = {'lesser wing': {(0,3): (0,0), (0,11): (0,8), (4,4): (4,18)},
                  'long wing': {(0,3): (0,0), (4,12): (4,18)}}
    else:
        charts = {'lesser wing': {(0,11): (0,0), (4,12): (4,18), (2,8): (2,6.8), (4,5): (4,8)},
                  'long wing': {(0,5): (0,0), (4,11): (4,18)}}
    grid = np.array([4., 18.])
    for side, sign in [('Left', -1.), ('Right', 1.)]:
        for tag, controls in charts.items():
            section = names.index(side + ' ' + tag) + 1
            keep = out[:, 0, 19] == section
            assert np.all(out[keep, :, 19] == section)
            uv = out[keep, :, 6:8]
            cell = np.rint(uv * grid)
            assert np.allclose(uv * grid, cell, atol=1e-5)
            for start, end in controls.items():
                where = (cell == start).all(axis=2)
                assert where.any(), (k, side, tag, start)
                uv[where] = end / grid
            u, v = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
            orient = sign * (u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])
            assert orient.min() > 1e-5 and abs(orient.sum() - 2.) < 1e-5, (k,side,tag,orient)
            out[keep, :, 6:8] = uv

def build(k,lib):
 path=ROOT/'rigged'/(k+'.glb')
 rec=json.loads((ROOT/'production/rigs'/(k+'.json')).read_text())
 assert sha(path)==rec['sha256']['rigged/'+path.name]
 poses=json.loads((ROOT/'production/poses'/(k+'.json')).read_text())
 pairs=set(t for row in poses.values() for pair in row['crossings'] for t in pair.split(' / '))
 g,b,names,x,faces=source(path)
 # Weld split UV and colour corners within a named section, never across clothes.
 code=int(k[1:]);focus=DETAILS[code]
 weld=np.column_stack([x[:,19],np.rint(x[:,:3]*1e6)])
 _,idx,inv=np.unique(weld,axis=0,return_index=True,return_inverse=True)
 data=x[idx];sec=data[:,19].astype('i');xyz=np.ascontiguousarray(data[:,:3])
 skin=np.zeros((len(data),len(g['skins'][0]['joints'])))
 np.add.at(skin,(np.arange(len(data))[:,None],data[:,11:15].astype(int)),data[:,15:19])
 assert np.allclose(skin.sum(axis=1),1)
 for d,cap in [(40,5000),(120,900)]:
  def weight(n):
   hit=n in pairs or re.sub('^(Left|Right) ','',n) in pairs
   w=(1.15 if hit else 1.)*(1.8 if re.search(focus,n,re.I) else 1.)
   for key,mult in FIT.get((k,d),{}).items():
    if re.search(key,n,re.I):w*=mult
   if d==120 and k in ('V114','V314','V414','V406','V306','V214'):
    if re.search('crest|throat and head|tarsus|scaled ankles|bill|gaze|coverts',n,re.I):w*=6.
    if re.search('tail fan|toe$|pennant',n,re.I):w*=3.
   if k=='V422' and n=='Copper curls':w*=23 if d==40 else 1
   if k=='V306' and n=='Golden crest':w*=12 if d==40 else 15
   if k=='V123' and d==120 and (n.endswith(' eye') or n=='Goggles'):w*=36
   if k=='V314' and d==120 and re.search('fan|checked lining|crest',n,re.I):w*=5.
   return w
  importance=np.array([0]+[weight(n) for n in names])[sec]
  tris=np.ascontiguousarray(inv.reshape(-1)[faces],dtype='i')
  ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
  n=lib.reduce_wardrobe(len(data),len(tris),ptr(xyz),ptr(tris),ptr(sec),ptr(importance),ptr(skin),skin.shape[1],cap)
  keep=tris[:,0]>=0;assert n==keep.sum() and n<=cap,(k,d,n)
  corners=tris[keep];orig=x[faces[keep]];out=data[corners].copy()
  # Keep original dye and material per triangle corner, including hard colour seams.
  out[:,:,8:11]=orig[:,:,8:11];out[:,:,20]=orig[:,:,20]
  # Retain exact UVs at unchanged corners. A collapsed UV island can degenerate.
  unchanged=inv.reshape(-1)[faces[keep]]==corners
  out[:,:,6:8][unchanged]=orig[:,:,6:8][unchanged]
  uv=out[:,:,6:8];u=uv[:,1]-uv[:,0];v=uv[:,2]-uv[:,0]
  bad=np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])<1e-9
  uv[bad]=orig[:,:,6:8][bad]
  u=uv[:,1]-uv[:,0];v=uv[:,2]-uv[:,0]
  bad=np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])<1e-9
  uv[bad]=[[.01,.01],[.99,.01],[.01,.99]]
  assert uv.min()>-1e-5 and uv.max()<1.00001
  # The normal on a sharp seam must come from its own side.
  out[:,:,3:6][unchanged]=orig[:,:,3:6][unchanged]
  assert len(np.unique(out[:,:,19]))==len(names)
  tailor(k,d,names,out)
  out=adjust_weave(k,d,names,out)
  fit_membrane_uv(k,d,names,out)
  n=len(out)
  a=copy.deepcopy(g);buf=bytearray(b)
  def add(z,typ='f',role=''):
   z=np.ascontiguousarray(z,dtype=typ);buf.extend(bytes((-len(buf))%4))
   view={'buffer':0,'byteOffset':len(buf),'byteLength':z.nbytes,'target':34963 if role=='indices' else 34962}
   buf.extend(z.tobytes());a['bufferViews'].append(view)
   ar={'bufferView':len(a['bufferViews'])-1,'componentType':{'f':5126,'B':5121,'H':5123}[typ],'count':len(z),'type':'SCALAR' if z.ndim==1 else 'VEC'+str(z.shape[1])}
   if role=='POSITION':ar.update(min=z.min(axis=0).tolist(),max=z.max(axis=0).tolist())
   a['accessors'].append(ar);return len(a['accessors'])-1
  prim=[]
  for mat in sorted(np.unique(out[:,0,20]).astype(int)):
   z=out[out[:,0,20]==mat].reshape(-1,21)
   z,ix=np.unique(z.astype('f'),axis=0,return_inverse=True)
   attr={'POSITION':add(z[:,:3],role='POSITION'),'NORMAL':add(z[:,3:6]),'TEXCOORD_0':add(z[:,6:8]),'COLOR_0':add(z[:,8:11]),'JOINTS_0':add(z[:,11:15],'B'),'WEIGHTS_0':add(z[:,15:19]),'_SECTION':add(z[:,19])}
   prim.append(dict(attributes=attr,indices=add(ix.ravel(),'H','indices'),material=int(mat)))
  label=f'{k} distance {d}m'
  a['meshes']=[{'name':label,'primitives':prim}]
  nodes=a['nodes'];meshids=[i for i,t in enumerate(nodes) if 'mesh'in t]
  nodes[meshids[0]]=dict(name=label,mesh=0,skin=0,extras={'source_sections':json.dumps(dict(enumerate(names,1)))})
  omit=set(meshids[1:]);remap={j:i for i,j in enumerate(j for j in range(len(nodes)) if j not in omit)}
  a['nodes']=[t for i,t in enumerate(nodes) if i not in omit]
  for t in a['nodes']:
   if 'children' in t:t['children']=[remap[i] for i in t['children'] if i not in omit]
  for sc in a['scenes']:sc['nodes']=[remap[i] for i in sc['nodes'] if i not in omit]
  for sk in a['skins']:
   sk['joints']=[remap[i] for i in sk['joints']]
   if 'skeleton' in sk:sk['skeleton']=remap[sk['skeleton']]
  for an in a['animations']:
   for c in an['channels']:c['target']['node']=remap[c['target']['node']]
  dest=ROOT/'lod'/f'{d}m'/path.name
  write(dest,a,buf);copy_clips(path,dest)
  print(k,d,n,len(names),len(prim),len(z),flush=True)
if __name__=='__main__':
 lib=ctypes.CDLL(sys.argv[1])
 for k in sys.argv[2:]:build(k,lib)
