"""Motion checks on exported Bearfolk. Run with Blender in background mode.

Distances in metres. The hammer envelope is a test proxy. No environmental
object is added to the wardrobe or exported by this script.
"""
from pathlib import Path
import json
import math
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
CLOTH = {
    '812': [('map case','Waxed cape and rain points')],
    '822': [('trousers','quilted saddle skirt'),('trousers','Split undercoat'),
            ('welted boot','quilted saddle skirt')],
    '832': [('trousers','Hammer apron'),('trousers','apron return'),('trousers','apron closure')],
    '842': [('trousers','jacket skirts'),('trousers','open gusset'),('paw','open gusset')]
}


class Frame:
    def __init__(self, rig, objects, number):
        bpy.context.scene.frame_set(number)
        self.rig = rig
        graph = bpy.context.evaluated_depsgraph_get()
        self.mesh = {obj.name: obj.evaluated_get(graph) for obj in objects}
        self.trees = {}

    def bone(self, name):
        return self.rig.matrix_world @ self.rig.pose.bones[name].head

    def axis(self, name):
        end = self.rig.matrix_world @ self.rig.pose.bones[name].tail
        return (end-self.bone(name)).normalized()

    def vertices(self, part):
        obj = self.mesh[part]
        return [obj.matrix_world @ v.co for v in obj.data.vertices]

    def tree(self, part):
        if part not in self.trees:
            tris, points = [], []
            names = [part] if part in self.mesh else ['Left '+part, 'Right '+part]
            for name in names:
                n = len(points)
                points.extend(self.vertices(name))
                tris.extend(tuple(n+i for i in t.vertices) for t in self.mesh[name].data.loop_triangles)
            self.trees[part] = BVHTree.FromPolygons(points, tris, all_triangles=True)
        return self.trees[part]


def runoff_paths(garment):
    # Follow the same fabric samples as the guide moves. Each of the two
    # shoulders feeds the centre point in front and its own point in back.
    verts = [garment.matrix_world @ v.co for v in garment.data.vertices]
    unit = 2.168/900
    rows = [(715,146,101),(675,149,116),(622,141,121),(575,128,117),
            (535,120,110),(512,121,107),(481,133,117),(454,145,128),(445,146,128)]
    for sign in (-1,1):
        for rear in (False,True):
            path = []
            for i,(z,w,d) in enumerate(rows):
                j = max(2 if rear else 0, 4-i)
                a = math.tau*j/32
                x,y = sign*w*math.sin(a), (1 if rear else -1)*d*math.cos(a)
                if i>=6:
                    z -= (68 if rear else 104)*(.27 if i==6 else 1)
                target = Vector((x,y,z))*unit
                idx = min(range(len(verts)), key=lambda k:(verts[k]-target).length)
                if (verts[idx]-target).length > .016:
                    raise ValueError('Runoff landmark missing')
                path.append(idx)
            yield path


def probe(code, frame, paths):
    if code == '812':
        cloth = frame.vertices('Waxed cape and rain points')
        cases = frame.tree('map case')
        drops = [(cloth[i].z-cloth[j].z) for row in paths for i,j in zip(row,row[1:])]
        tips = [cloth[row[-1]] for row in paths]
        hits = [cases.ray_cast(p,Vector((0,0,-1)),p.z)[0] is not None for p in tips]
        return dict(smallest_downhill_step_m=min(drops), drip_hits=sum(hits))
    if code == '822':
        fleece = frame.tree('Rolled fleece collar')
        ears = fleece.overlap(frame.tree('round ear'))
        cord = fleece.overlap(frame.tree('Cap cord and tassel'))
        across = frame.bone('ear.L')-frame.bone('ear.R')
        return dict(yaw_degrees=math.degrees(math.atan2(across.y,across.x)),
                    ear_hits=len(ears), tassel_hits=len(cord))
    if code == '832':
        # The socket axis points down the handle from the grasp to the head.
        p = frame.bone('GripR') + .29*frame.axis('GripR')
        gap = frame.tree('Left paw').find_nearest(p)[3]-.075
        dx = [v.x-frame.bone('hips').x for v in frame.vertices('Hammer apron')]
        laces = []
        for side in ('Left ', 'Right '):
            sleeve = frame.tree(side+'forge sleeve')
            laces.extend(sleeve.find_nearest(v)[3] for v in frame.vertices(side+'lacing'))
        return dict(hammer_head_height_m=p.z, off_hand_clearance_m=gap,
                    apron_centre_offset_m=abs(max(dx)+min(dx))/2, max_lace_distance_m=max(laces))
    sleeve = frame.tree('Left rolled sleeve')
    ends = ['Belt knot','Long sash fall','Short sash fall']
    elbow = frame.bone('forearm.L')
    hand = frame.bone('GripL')
    top = max(p.z for p in frame.vertices('Nape and cheek ruff'))
    return dict(grip_height_m=hand.z, above_head_m=hand.z-top,
                relative_to_hip_m=hand.z-frame.bone('hips').z,
                elbow_to_belt_ends_m=min(frame.tree(n).find_nearest(elbow)[3] for n in ends),
                sleeve_hits=sum(len(frame.tree(n).overlap(sleeve)) for n in ends))


def inspect(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig = next(o for o in scene.objects if o.type=='ARMATURE')
    objects = [o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    paths = list(runoff_paths(bpy.data.objects['Waxed cape and rain points'])) if code=='812' else []
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    stats, counts, clips = [], {}, {}
    actions = [a for a in bpy.data.actions if a.name.startswith('action_')]
    if len(actions)!=1:
        raise ValueError('Expected one work clip')
    work = actions[0]
    for action in [work]+[bpy.data.actions[n] for n in ('idle-loop','walk-loop','run-loop','turn')]:
        rig.animation_data.action = action
        if hasattr(action,'slots') and len(action.slots):
            rig.animation_data.action_slot = action.slots[0]
        n = round(action.frame_range[1])+1
        clips[action.name] = n
        for t in range(n):
            frame = Frame(rig,objects,t)
            for x,y in CLOTH[code]:
                crossings = frame.tree(x).overlap(frame.tree(y))
                key = x+' / '+y
                counts[key] = counts.get(key,0)+len(crossings)
            if action==work:
                stats.append(probe(code,frame,paths))
    result = dict(plate=code, frames=clips, crossings=counts,
                  work_ranges={k:[round(fn(row[k] for row in stats),5) for fn in (min,max)] for k in stats[0]})
    if code=='842':
        result['grip_minus_hip_at_frame_48_m'] = round(stats[48]['relative_to_hip_m'],5)
    print('MOTION '+json.dumps(result), flush=True)
    return result


if __name__=='__main__':
    ids = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(CLOTH)
    results = [inspect(code) for code in ids]
    for row in results:
        values = row['work_ranges']
        if any(row['crossings'].values()) or any(pair[1] for key,pair in values.items() if key.endswith('_hits')):
            raise ValueError('Contact on '+row['plate'])
        if row['plate']=='812' and values['smallest_downhill_step_m'][0]<=0:
            raise ValueError('Upward runoff segment')
        if row['plate']=='832' and values['off_hand_clearance_m'][0]<=0:
            raise ValueError('Hammer proxy hits off hand')
        if row['plate']=='842' and not (values['above_head_m'][1]>0 and abs(row['grip_minus_hip_at_frame_48_m'])<.1):
            raise ValueError('Check left arm sweep')
    if set(ids)==set(CLOTH):
        (ROOT/'production'/'bear-actions.json').write_text(json.dumps(results,indent=2)+'\n')
