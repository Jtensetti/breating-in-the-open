"""V108 cold-store Bearfolk. Recut the authored atlas mesh, preserving exact source textures, rig, attachments and clip bytes.
Independent belt case, knee, tail, collar and head cuts plus connected articulated suit surfaces. Blender 5.3.1.
"""
from pathlib import Path
import sys,hashlib,json,math,collections,subprocess,tempfile
import numpy as np
import bpy,bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
import finish_v108 as a
from copy_lod_clips import read,write,copy_clips
from lod_112 import normalize,reduce,components
NEAR=ROOT/'rigged/V108.glb';EXPECTED='ade488ddd6d578c43c29f7fbf481e3341d60975fcc2ff0b4614b25e532f83eea'
SOURCE_EXPECTED='f31b197f9831f95b00d511ba09d510980b7f7f61'
PARTS=sorted(set(['head','collar','bellows.L','bellows.R','torso','leg.L','leg.R','cap','boot.L','boot.R','paw.L','paw.R','sleeve_upper.R','sleeve_upper.L','belt','seat','strap.L','strap.R','knee.L','knee.R','cape','muzzle','front_flap','sleeve_fore.L','sleeve_fore.R','gaiter.L','gaiter.R','case_rear.R','ear.L','ear.R','tail','case_front','case_side.L','case_side.R','case_rear.L','cuff.L','cuff.R','jaw','neck_seal','pocket.L','pocket.R','flap.L','flap.R','shin_patch']))
LABELS={p:i+1 for i,p in enumerate(PARTS)}
# The sewn seat joins both insulated trouser shells, and the inflated upper sleeve,
# black compressing elbow, fore sleeve and cuff form a common articulated surface.
# Group cuts preserve these continuous seams. Smaller objects have individual budgets.
def group(n):
 if n in ('seat','leg.L','leg.R','gaiter.L','gaiter.R'):return 'trousers'
 if n.startswith(('sleeve_upper','bellows','sleeve_fore','cuff')):return 'arm'+n[-2:]
 return n
MID={'head':260,'collar':250,'arm.L':550,'arm.R':550,'torso':340,'trousers':820,'cap':165,'boot.L':210,'boot.R':210,'paw.L':100,'paw.R':100,'belt':125,'strap.L':40,'strap.R':40,'knee.L':100,'knee.R':100,'cape':108,'muzzle':128,'front_flap':82,'case_rear.R':85,'ear.L':68,'ear.R':68,'tail':58,'case_front':88,'case_side.L':46,'case_side.R':46,'case_rear.L':46,'jaw':56,'neck_seal':24,'pocket.L':20,'pocket.R':20,'flap.L':18,'flap.R':18,'shin_patch':15}
FAR={'head':39,'collar':30,'arm.L':93,'arm.R':93,'torso':54,'trousers':124,'cap':20,'boot.L':42,'boot.R':42,'paw.L':26,'paw.R':26,'belt':24,'strap.L':0,'strap.R':0,'knee.L':18,'knee.R':18,'cape':12,'muzzle':24,'front_flap':10,'case_rear.R':16,'ear.L':12,'ear.R':12,'tail':14,'case_front':16,'case_side.L':12,'case_side.R':12,'case_rear.L':12,'jaw':10,'neck_seal':6,'pocket.L':6,'pocket.R':6,'flap.L':6,'flap.R':6,'shin_patch':0}

def author():
 assert hashlib.sha1(b'blob '+str(Path(a.__file__).stat().st_size).encode()+b'\0'+Path(a.__file__).read_bytes()).hexdigest()==SOURCE_EXPECTED
 a.skeleton();a.build_suit();a.build_arms();a.build_head();a.build_hardware();a.build_boots();a.build_tail()
 assert sorted(set(a.PART))==PARTS

def author_mesh(fi,name):
 fi=list(fi);ids=sorted({i for j in fi for i in a.FACES[j]});where={v:i for i,v in enumerate(ids)}
 me=bpy.data.meshes.new(name);me.from_pydata([tuple(a.VERTS[i]*a.U)for i in ids],[],[[where[i]for i in a.FACES[j]]for j in fi]);me.update()
 uv=me.uv_layers.new(name='Atlas');uv.data.foreach_set('uv',[c for j in fi for uv in a.FACE_UV[j] for c in uv]);
 uv=me.uv_layers.new(name='WindFur');uv.data.foreach_set('uv',[c for j in fi for i in a.FACES[j] for c in (a.MASK[i][0],1-a.MASK[i][1])]);
 label=me.attributes.new('section','INT','FACE');label.data.foreach_set('value',[LABELS[a.PART[j]] for j in fi]);me.polygons.foreach_set('use_smooth',[a.SMOOTH[j]for j in fi]);
 ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob)
 names=sorted({k for i in ids for k in a.WEIGHTS[i]});vg={k:ob.vertex_groups.new(name=k)for k in names}
 for i,v in enumerate(ids):
  for k,w in a.WEIGHTS[v].items():vg[k].add([i],w,'REPLACE')
 return ob

def check_source_geometry(ob):
 me=bpy.data.meshes.new('source-check');me.from_pydata([tuple(v*a.U) for v in a.VERTS],[],a.FACES);me.update();me.calc_loop_triangles()
 assert len(me.loop_triangles)==len(ob.data.loop_triangles)==15411
 # Match each imported triangle to exact source centroid, all three corners and atlas UVs.
 kd=KDTree(len(me.loop_triangles));
 for t in me.loop_triangles:kd.insert(sum((me.vertices[i].co for i in t.vertices),Vector())/3,t.index)
 kd.balance(); labels=[];max_error=0.;miss=0
 for t in ob.data.loop_triangles:
  points=[ob.data.vertices[i].co for i in t.vertices];center=sum(points,Vector())/3
  hits=kd.find_range(center,.000015);best=(9,None)
  for _,j,d in hits:
   s=me.loop_triangles[j];q=[me.vertices[i].co for i in s.vertices];dist=max(min((p-v).length for v in q)for p in points)
   if dist<best[0]:best=(dist,j)
  assert best[1] is not None and best[0]<.000015,(t.index,best)
  labels.append(LABELS[a.PART[me.loop_triangles[best[1]].polygon_index]]);max_error=max(max_error,best[0])
 # A few coincident decorative faces can share geometry. Preserve authored classification at part level.
 print('SOURCE geometry correspondence',len(labels),'maximum vertex error m',max_error,flush=True)
 return labels

def far_authored_helpers():
 # Rebuild closed hard case blocks instead of allowing decimation to leave floating triangles.
 # One hard perimeter, one contrasting metal latch face; every case retains its own original centre/angle.
 start=len(a.FACES);before=len(a.VERTS)
 def slab(name,c,q,w,d,h,cell):
  rings=[[Vector(c)+q@Vector((x,y,z))for x,z in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]for y in (d/2,-d/2)]
  a.loft(name,rings,cell,'hips',smooth=False)
  if name.startswith('case'):
   # Flat steel clasp lies on the front face within the actual case footprint.
   ww,hh=w*.18,h*.31;co=[Vector(c)+q@Vector((x,-d/2-1,z+h*.02))for x,z in [(-ww/2,-hh/2),(ww/2,-hh/2),(ww/2,hh/2),(-ww/2,hh/2)]]
   a.add(name,co,[(0,1,2,3)],[[(0,0),(1,0),(1,1),(0,1)]],'steel','hips',False,out=q@Vector((0,-1,0)))
 for name,t,w,h,d,z in [('case_front',0,108,65,42,512),('case_side.L',.9,54,58,33,511),('case_side.R',-.9,54,58,33,511),('case_rear.L',2.35,70,67,36,501),('case_rear.R',-2.35,70,67,36,501)]:
  aa,bb=a.BELT;c=Vector(((aa+d/2+8)*math.sin(t),1-(bb+d/2+8)*math.cos(t),z));slab(name,c,a.rz(math.degrees(t)),w,d,h,'orange')
 # The padded belt's continuous webbing and rear buckle, never independent floating tabs.
 aa,bb=a.BELT;n=8
 a.loft('belt',[a.ring((0,1,z),aa,bb,n)for z in (507,548)],'web','hips',caps=(False,False))
 slab('belt',Vector((0,1+bb+6,526)),a.rz(180),38,8,48,'steel')
 # Continuous hollow pressure collar, with front/rear tilt fixed by the exact authored profile.
 def around(r,h,t):return a.COLLAR_C+a.COLLAR_Q@Vector((r*math.sin(t),-r*math.cos(t),h))
 n=8;rows=[(83,-20),(104,-16),(104,10),(83,14)]
 a.loft('collar',[[around(r,h,math.tau*i/n)for i in range(n)]for r,h in rows],lambda j,i:'steel' if j in (1,2) else 'tin','chest',closed=True)
 # Low-spoke winter boot retains the sole plane and authored foot/toe/shin blend.
 for s,x in a.SFX.items():
  q,c=a.rz(s*6),Vector((s*112,0,0));n=6
  def weight(p):
   t=a.ss(-52,-76,p.y)*(1-a.ss(60,80,p.z));shaft=a.ss(47,68,p.z)
   return {'foot'+x:(1-t)*(1-shaft),'toe'+x:t*(1-shaft),'shin'+x:shaft}
  rows=[(0,51,88,-30),(25,57,94,-30),(55,50,82,-23),(114,39,43,3)]
  a.loft('boot'+x,[[c+q@p for p in a.ring((0,cy,z),aa,bb,n,e=.7)]for z,aa,bb,cy in rows],lambda j,i:'sole' if j==0 else 'tan' if j==1 else 'web',weight)
 return start

def geometry(d,source):
 # No topology changes to the exact approved close source. Reconstruct per-cut edit meshes from the verified authored face identity.
 caps=MID if d==40 else FAR;parts=[];by=collections.defaultdict(list)
 far_replace={'belt','collar','boot.L','boot.R','case_front','case_side.L','case_side.R','case_rear.L','case_rear.R'}
 src_end=len(a.FACES)
 if d==120:far_authored_helpers()
 for i,p in enumerate(a.PART):
  if d==120 and i<src_end and group(p) in far_replace:continue
  by[group(p)].append(i)
 for name,fi in sorted(by.items()):
  cap=caps[name]
  if not cap:continue
  ob=author_mesh(fi,name)
  # Remove fine fur tufts/fastener islands at distance but retain each actual ear and taper. No blind whole-body collapse.
  if not (d==120 and name in far_replace) and name.startswith(('paw','head','cap','tail','ear','boot','knee','strap','case','collar','belt','cape')):
   components(ob,limit=.006 if d==40 else .018,largest_only=False)
  # Decimation on shared connected suit surfaces retains their seams. Atlas cells remain close to the source face UV regions.
  if not (d==120 and name in far_replace):reduce(ob,cap)
  if name=='arm.R':
   # Inside of the deliberately deep cross-belt reach: reserve space along the front of the two padded cuffs near the bellows.
   # This localized relief is fitted to the actual right upper/fore sleeve overlap samples (frames 43–67).
   for v in ob.data.vertices:
    x,y,z=v.co/a.U;region=max(a.ss(580,620,z)*(1-a.ss(645,676,z)),a.ss(496,527,z)*(1-a.ss(550,582,z)))
    relief=a.ss(-18,-54,y)*region*(7.5 if d==40 else 11)
    v.co.y+=a.U*relief
  if d==40 and name.startswith('boot'):
   for v in ob.data.vertices:v.co.z+=.00045
  normalize(ob);ob.data.update();ob.data.calc_loop_triangles();parts.append(ob)
  print('PART',d,name,len(ob.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True)
 assert total<=(5000 if d==40 else 900),total
 return parts

def write_cut(d,parts,source):
 g,b=read(NEAR);buf=bytearray(b);joints={g['nodes'][i]['name']:j for j,i in enumerate(g['skins'][0]['joints'])}
 p=[];norm=[];uv0=[];uv1=[];weights=[];bone=[];labels=[];idx=[];unique={};dropped=0;bad_uv=0
 for ob in parts:
  me=ob.data;uv=me.uv_layers['Atlas'].data;windfur=me.uv_layers['WindFur'].data;lab=me.attributes['section'].data
  me.calc_loop_triangles();gn=[joints[v.name]for v in ob.vertex_groups];cn=me.corner_normals
  for tri in me.loop_triangles:
   vs=[me.vertices[i].co for i in tri.vertices];
   if (vs[1]-vs[0]).cross(vs[2]-vs[0]).length<1e-10:dropped+=1;continue
   tex=[tuple(uv[i].uv)for i in tri.loops];det=(tex[1][0]-tex[0][0])*(tex[2][1]-tex[0][1])-(tex[1][1]-tex[0][1])*(tex[2][0]-tex[0][0])
   if abs(det)<1e-11:
    # Collapse can flatten a UV triangle. Reproject only the failed triangle into its existing atlas cell, not a generic replacement material.
    bad_uv+=1;cx,cy=np.mean(tex,axis=0);cellx=min(3,max(0,int(cx*4)));celly=min(3,max(0,int(cy*4)));cx=min((cellx+1)*.25-.008,max(cellx*.25+.008,cx));cy=min((celly+1)*.25-.008,max(celly*.25+.008,cy));tex=[(cx-.003,cy-.003),(cx+.003,cy-.003),(cx,cy+.003)]
   for loop,i,uvv in zip(tri.loops,tri.vertices,tex):
    v=me.vertices[i];x,y,z=v.co;nx,ny,nz=cn[loop].vector;u,w=windfur[loop].uv
    wts=sorted(((gn[q.group],q.weight)for q in v.groups if q.weight>1e-8),key=lambda q:q[1],reverse=True)[:4];s=sum(q[1]for q in wts);assert s>0
    js=tuple(q[0]for q in wts)+(0,)*(4-len(wts));ws=tuple(q[1]/s for q in wts)+(0.,)*(4-len(wts));uvv=(min(1,max(0,uvv[0])),min(1,max(0,1-uvv[1])))
    data=((x,z,-y),(nx,nz,-ny),uvv,(min(1,max(0,u)),min(1,max(0,1-w))),js,ws,lab[tri.polygon_index].value)
    if data not in unique:
     unique[data]=len(p);p.append(data[0]);norm.append(data[1]);uv0.append(data[2]);uv1.append(data[3]);bone.append(js);weights.append(ws);labels.append(data[-1])
    idx.append(unique[data])
 def accessor(data,fmt,typ,component,target=None,bounds=False):
  arr=np.asarray(data,dtype=fmt);buf.extend(b'\0'*((-len(buf))%4));v={'buffer':0,'byteOffset':len(buf),'byteLength':arr.nbytes}
  if target:v['target']=target
  vi=len(g['bufferViews']);g['bufferViews'].append(v);buf.extend(arr.tobytes());out={'bufferView':vi,'componentType':component,'count':len(arr),'type':typ}
  if bounds:out.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
  ai=len(g['accessors']);g['accessors'].append(out);return ai
 attrs={k:accessor(arr,kind,typ,ctype,34962,bounds=k=='POSITION')for k,arr,kind,typ,ctype in [('POSITION',p,'<f4','VEC3',5126),('NORMAL',norm,'<f4','VEC3',5126),('TEXCOORD_0',uv0,'<f4','VEC2',5126),('TEXCOORD_1',uv1,'<f4','VEC2',5126),('JOINTS_0',bone,'<u2','VEC4',5123),('WEIGHTS_0',weights,'<f4','VEC4',5126),('_SECTION',labels,'<f4','SCALAR',5126)]}
 g['meshes'][0]['primitives']=[{'attributes':attrs,'indices':accessor(idx,'<u2','SCALAR',5123,34963),'material':0}]
 # Mip-like atlas-only resizing in numeric channel space with a renormalized tangent normal.
 # 512^2 at 40 m and 256^2 at 120 m for every map; original close bytes untouched.
 for img in g['images']:
  old=g['bufferViews'][img['bufferView']];off=old.get('byteOffset',0);raw=b[off:off+old['byteLength']];sz=512 if d==40 else 256
  script="""import io,sys,numpy as np
from PIL import Image
im=Image.open(io.BytesIO(sys.stdin.buffer.read())).convert('RGB');im=im.resize((int(sys.argv[1]),)*2,Image.Resampling.BOX)
if sys.argv[2]=='V108_normal':
 a=np.asarray(im,dtype=np.float32)/127.5-1.;a/=np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8);im=Image.fromarray(np.uint8(np.clip((a+1)*127.5+.5,0,255)))
im.save(sys.stdout.buffer,format='PNG',optimize=True)
"""
  raw2=subprocess.run(['python3','-c',script,str(sz),img['name']],input=raw,stdout=subprocess.PIPE,check=True).stdout
  buf.extend(b'\0'*((-len(buf))%4));img['bufferView']=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(raw2)});buf.extend(raw2)
  print('ATLAS',d,img['name'],sz,len(raw),len(raw2),flush=True)
 g['meshes'][0]['name']=f'V108 distance {d}m';node=next(n for n in g['nodes']if 'mesh'in n);node['name']=g['meshes'][0]['name'];node['extras']={'source_sections':json.dumps({v:k for k,v in LABELS.items()}),'authoring':'exact named atlas source sections, cut by distinct joint-bearing groups'}
 out=ROOT/'lod'/f'{d}m'/'V108.glb';out.parent.mkdir(parents=True,exist_ok=True);write(out,g,bytes(buf));copy_clips(NEAR,out)
 print('PACK',d,len(p),len(idx)//3,'reprojected UV triangles',bad_uv,'geometry degenerate dropped',dropped,flush=True)
 for ob in parts:bpy.data.objects.remove(ob,do_unlink=True)

if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;author();bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'];source,=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.find_armature()==rig];check_source_geometry(source)
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):write_cut(d,geometry(d,source),source)
