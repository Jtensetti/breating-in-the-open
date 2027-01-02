"""Reopen the four harbour exports and check the authored poses at 30 Hz."""
from pathlib import Path
import bpy,sys,json
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_quay_children import CLEAR
from build import setup as stage
from check_bear_actions import Frame
review.CLEAR.update(CLEAR)
review.CLEAR['243']+=[('Ferry bag','divided coat'),('Ferry bag','gathers')]
review.CLEAR['233']+=[('divided apron','leggings')]
review.CLEAR['233']+=[('Middle toggle','Middle loop'),('gripping hand','Middle toggle'),
                      ('gripping hand','Middle loop'),('gripping hand','Upper toggle'),
                      ('gripping hand','Lower toggle')]

# Compact the studio spacing for the much shorter harbour children.
from mathutils import Matrix

class ChildStudio:
    Rotation=staticmethod(Matrix.Rotation)
    @staticmethod
    def Translation(offset):
        return Matrix.Translation((offset[0]*.50,offset[1],offset[2]))

review.Matrix=ChildStudio

def setup(*args):
    stage(2288,498,5.25,.45,.04,16)
    bpy.context.scene.cycles.samples=6
    bpy.context.scene.cycles.max_bounces=2

def measure(code):
    """Measure the exported work clip against its own moving landmarks."""
    from mathutils import Vector as V
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    rows=[]
    for i in range(round(action.frame_range[1])+1):
        f=Frame(rig,objects,i)
        def centre(name):
            vs=f.vertices(name)
            return V([(min(v[k] for v in vs)+max(v[k] for v in vs))/2 for k in range(3)])
        def gap(a,b):
            tree=f.tree(b)
            return min(tree.find_nearest(v)[3] for v in f.vertices(a))
        row={'hip':f.bone('hips').z}
        if code=='213':
            row['cape to tail']=gap('Spiral tail','Mustard snow cape')
            row['rear point']=min(v.z for v in f.vertices('Mustard snow cape') if v.y>.065)-row['hip']
            for side,d in [('Left','.L'),('Right','.R')]:
                patch=centre(side+' round knee guard')
                row[side+' lateral offset']=abs(patch.x-f.bone('shin'+d).x)
        elif code=='223':
            for key,side in [('High','Left'),('Low','Right')]:
                row[key+' to fingers']=gap(key+' brass button',side+' gripping hand')
            row['tail to shirt']=gap('Spiral tail','Split linen shirt')
        elif code=='233':
            loop=f.tree('Middle loop')
            row['through eye']=centre('Middle toggle').x-centre('Middle loop').x
            row['fingers to toggle']=gap('Middle toggle','Right gripping hand')
            row['peg contacts']=len(loop.overlap(f.tree('Middle toggle')))
            row['curl to bow']=gap('Curl','Cream apron bow')
            ends=[v.x for v in f.vertices('Cream apron bow') if v.z<row['hip']-.031]
            row['left tie']=max(ends)
            row['right tie']=min(ends)
        else:
            row['bag to coil']=gap('Port spiral','Ferry bag')
            for side in ['Left','Right']:
                sole=f.vertices(side+' ferry boot')
                row[side+' lowest']=min(v.z for v in sole)
                row[side+' landing']=centre(side+' ferry boot').y
        rows.append(row)
    report={'frames':len(rows),'ranges_mm':{}}
    for key in rows[0]:
        vals=[row[key] for row in rows]
        if key=='peg contacts':
            report['peg_contact_frames']=sum(bool(v) for v in vals)
            continue
        report['ranges_mm'][key]=[round(func(vals)*1000,3) for func in (min,max)]
    if code=='243':
        report['landing_mm']={k:round(v*1000,3) for k,v in rows[-1].items() if k.endswith(('lowest','landing'))}
    print('FIT',code,report,flush=True)
    path=SRC.parent/'production'/'poses'/(code+'.json')
    pose=json.loads(path.read_text())
    pose[action.name]['work_check']=report
    path.write_text(json.dumps(pose,indent=2)+'\n')


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review.setup=setup
    for code in args:
        if code.startswith('--'):continue
        if '--work' not in args:review.inspect(code,'--measure' not in args,action_fraction={'223':.36,'243':.31}.get(code,.5))
        measure(code)
