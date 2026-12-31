"""Measure named inter-section triangle contacts on every exported integer frame."""
import bpy,sys,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
root,out=map(Path,sys.argv[sys.argv.index('--')+1:])
sys.path.insert(0,str(root/'src'))
from check_lod_421 import load
parts=['Swept crest','Bill','Brow and gaze']
examined=[(part,other) for part in parts for other in ['Shield collar','Left coverts','Right coverts','Throat and head']]+[('Bill','Brow and gaze'),('Swept crest','Brow and gaze')]
def sample(path):
 scene,rig,meshes=load(path)
 keep=set(sum((list(p) for p in examined),[]))
 selected={o.name:o for o in meshes if o.name in keep}
 assert set(selected)==keep
 triangles={k:[tuple(t.vertices) for t in o.data.loop_triangles] for k,o in selected.items()}
 totals={' vs '.join(pair):[] for pair in examined}
 clips={}
 for action in bpy.data.actions:
  rig.animation_data.action=action
  rig.animation_data.action_slot=action.slots[0]
  start,stop=map(round,action.frame_range)
  clips[action.name]=[start,stop]
  for frame in range(start,stop+1):
   scene.frame_set(frame)
   graph=bpy.context.evaluated_depsgraph_get()
   tree={}
   for k,o in selected.items():
    ev=o.evaluated_get(graph);world=ev.matrix_world
    tree[k]=BVHTree.FromPolygons([world@v.co for v in ev.data.vertices],triangles[k],all_triangles=True)
   for a,b in examined:
    totals[a+' vs '+b].append(len(tree[a].overlap(tree[b])))
 return {'clips_inclusive':clips,'frames':sum(b-a+1 for a,b in clips.values()),'samples':{k:{'frames_in_contact':sum(bool(i) for i in v),'min_face_pairs':min(v),'max_face_pairs':max(v)} for k,v in totals.items()}}
measure={'scope':'Reimported Blender mesh triangle intersections by named sections at 30 fps. Head intersections are intentional attachments. No self-intersection or subframe checks.','source':sample(root/'rigged/V314.glb'),'candidate':sample(out/'V314.glb')}
(out/'contacts.json').write_text(json.dumps(measure,indent=2)+'\n')
