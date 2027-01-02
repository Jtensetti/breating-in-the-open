"""Generate two decimated meshes from the shared implicit scalp for 711."""
import bpy,numpy as np,sys
from pathlib import Path
src=Path(__file__).parent
sys.path.insert(0,str(src))
import coat
dest=Path(sys.argv[-1])
dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
p,n,q=coat.hull()
me=bpy.data.meshes.new('711 head')
me.from_pydata(p.tolist(),[],q.tolist())
ob=bpy.data.objects.new('Skull',me)
bpy.context.scene.collection.objects.link(ob)
dec=ob.modifiers.new('Reduction','DECIMATE'); dec.use_collapse_triangulate=True
for tier,count in [('high',14300),('low',2670)]:
    dec.ratio=count/(len(q)*2)
    bpy.context.view_layer.update()
    ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.data
    m.calc_loop_triangles()
    pts=np.array([v.co[:] for v in m.vertices])
    idx=np.array([f.vertices[:] for f in m.loop_triangles])
    print(tier,len(pts),len(idx))
    nn=coat.norm(np.stack([coat.shape(*(pts+.35*e).T)-coat.shape(*(pts-.35*e).T) for e in np.eye(3)],1))
    np.savez(dest/(tier+'.npz'),pos=pts,norm=nn,col=coat.groomfield(pts)[0],idx=idx)
