"""Inspect the exported motion of the Dry Nave children."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_actions import Frame
from build import setup as studio, look, render

from finish_nave_children import UNITS, HOOD
from mathutils.bvhtree import BVHTree
from mathutils import Matrix

review.CLEAR.update({
    '413':[('Right boot and bindings','Left boot and bindings'),('Shell mask','Shoulder wrap'),
           ('Shell mask','Sun pin'),('Shell mask',HOOD),('Shell mask','mitten'),
           ('Chest satchel','mitten'),('Chest lock','mitten'),('Rear satchel','mitten'),
           ('Rear lock','mitten'),('Rear satchel','blue sleeve'),('Left mitten','Right mitten'),
           ('knee repair','snow gaiter'),('Blue snow coat','knee repair'),('Snow coat border','mitten')],
    '423':[('Right riding boot','Left riding boot'),('Shell mask','Riding cowl'),
           ('Shell mask','First horn button'),('Shell mask',HOOD),('Shell mask','fingers'),
           ('Left fingers','First horn button'),('Left fingers','Second horn button'),('Left fingers',HOOD),
           ('Left fingers','Riding cowl'),('Left fingers','Swept placket'),('Left fingers','Right fingers'),
           ('riding skirt','fingers'),('riding skirt','riding boot'),('riding skirt','breeches'),
           ('galloping foal','fingers'),('cuff braid','First horn button')],
    '433':[('Right ash clog','Left ash clog'),('Shell mask','Folded kerchief'),('Shell mask',HOOD),
           ('Shell mask','open hand'),('Left open hand','Right open hand'),('open hand','Apron knot'),
           ('open hand','Folded sash'),('open hand','Front apron'),('open hand','Rear apron'),
           ('Front apron','baker breeches'),('Rear apron','baker breeches'),('Front apron','ash clog'),
           ('Flour scatter','open hand'),('Flour scatter','baker breeches')],
    '443':[('Right tall boot','Left tall boot'),('Shell mask','Canal collar'),('Shell mask',HOOD),
           ('Shell mask','River pin'),('Shell mask','Horn toggles'),('Shell mask','fingers'),
           ('Oiled half cape','Canal collar'),('Oiled half cape',HOOD),('Pale branch','Horn toggles'),('Pale branch','Pier knot'),('Pale branch',HOOD),
           ('Pier knot','fingers'),('Left fingers','Right fingers'),('lapped panel','fingers'),
           ('lapped panel','tucked breeches'),('lapped panel','tall boot'),('Pale branch','fingers')],
})

# Centre and half-extents in each plate's units, including a sledge beam,
# the low backrest, a wooden step and a rail level with the child's resting elbow.
PROPS={
    '413':[((0,233,112),(258,137,112)),((0,373,275),(258,11,65))],
    '433':[((0,-249,63.5),(227,126,63.5))],
    '443':[((0,-377,548),(340,17,17))]
}
TICKS={'413':58,'423':39,'433':23,'443':34}


def box(definition,unit):
    c,r=definition
    vertices=[(V(c)+V((i*r[0],j*r[1],k*r[2])))*unit for i in (-1,1) for j in (-1,1) for k in (-1,1)]
    return BVHTree.FromPolygons(vertices,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])


def setup(*args):
    from form import _material
    studio(2415,373,10.22,.697,.04,16)
    scene=bpy.context.scene
    scene.cycles.samples=3
    scene.cycles.max_bounces=2
    for c,r in PROPS.get(CURRENT,[]):
        for i,degrees in ((4,0),(5,90),(6,180)):
            tr=Matrix.Translation(((i-3)*1.46,0,0))@Matrix.Rotation(math.radians(degrees),4,'Z')
            bpy.ops.mesh.primitive_cube_add(size=1,location=tr@(V(c)*UNITS[CURRENT]))
            block=bpy.context.object
            block.rotation_euler.z=math.radians(degrees)
            block.scale=V(r)*(2*UNITS[CURRENT])
            block.data.materials.append(_material('8f8683'))

def folded_view(code,rig,objects):
    """Show the same contact moment from three sides with the hood down."""
    scene=bpy.context.scene
    scene.frame_set(TICKS[code])
    graph=bpy.context.evaluated_depsgraph_get()
    meshes=[]
    for ob in objects:
        obj=ob.evaluated_get(graph)
        meshes.append((bpy.data.meshes.new_from_object(obj,depsgraph=graph),obj.matrix_world.copy()))
    for o in list(scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    for i,angle in enumerate([0,-40,95,180]):
        tr=Matrix.Translation(((i-1.5)*.91,0,0))@Matrix.Rotation(math.radians(angle),4,'Z')
        for data,world in meshes:
            copy=bpy.data.objects.new('Lowered',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=tr@world
    studio(1512,605,3.64,.69,.04,16)
    scene.cycles.samples=3
    scene.cycles.max_bounces=2
    render(SRC.parent/'production'/'poses'/(code+'-lowered.png'))


def measure(code,sheet=True):

    # Re-open the binary independently so the contact report covers the
    # actual exported skin and the same frame interval used by the renderer.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    path=SRC.parent/'production'/'poses'/(code+'.json')
    pose=json.loads(path.read_text())
    series=[]
    data={}
    unit=UNITS[code]
    hood=next(o for o in objects if o.name==HOOD)
    keys=hood.data.shape_keys.key_blocks
    assert keys['Lowered'] and keys['Clearance']
    seats=[box(pair,unit) for pair in PROPS.get(code,[])]
    if code=='433':
        # Recess the top by half a pattern unit to omit floor contacts.
        stop=box(((0,-249,63.25),(227,126,63.25)),unit)
    soles={'413':'boot and bindings','423':'riding boot','433':'ash clog','443':'tall boot'}
    if code=='423':
        hand=next(o for o in objects if o.name=='Left fingers')
        thumb=hand.vertex_groups['pinch'].index
        digit=hand.vertex_groups['finger'].index
        groups={idx:[v.index for v in hand.data.vertices if any(g.group==idx and g.weight>.65 for g in v.groups)]
                for idx in (thumb,digit)}
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        # The straps wrap around the cloth. Test the outermost layer seen
        # along each ray so contact on the hidden inner faces is allowed.
        band=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            if code in ('433','443'):
                body=frame.rig.pose.bones['hips']
                basis=(body.matrix@body.bone.matrix_local.inverted()).to_3x3()
                hip=frame.bone('hips')
                strap=frame.tree('Cross wound sash' if code=='443' else 'Folded sash')
                panel=frame.tree('lapped panel' if code=='443' else 'Rear apron')
                for i in (range(72) if code=='443' else range(27,46)):
                    a=math.tau*i/72
                    dr=basis@V((math.sin(a),-math.cos(a),0))
                    for dz in (73,79,85):
                        origin=hip+dr*(unit*166)+V((0,0,dz*unit))
                        seam=strap.ray_cast(origin,-dr,unit*116)[3]
                        fabric=panel.ray_cast(origin,-dr,unit*116)[3]
                        if seam is not None and fabric is not None:band.append(fabric-seam)
            feet=[min(v.z for v in frame.vertices(side+' '+soles[code])) for side in ('Left','Right')]
            floors.append(min(feet))
            if not name.startswith('action_'):continue
            def gap(a,tree):
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            hip=frame.bone('hips')
            row=dict(hip_z_m=hip.z)
            if code=='413':
                up=frame.axis('chest')
                row.update(lean_deg=math.degrees(math.atan2(up.y,up.z)),
                           bag_backrest_gap_m=min(gap(n,seats[1]) for n in ('Rear satchel','Rear lock')),
                           coat_seat_gap_m=gap('Blue snow coat',seats[0]),
                           seat_gap_m=gap('Joined seat and gathered legs',seats[0]),
                           seat_crossings=sum(len(ob.overlap(frame.tree(n))) for ob in seats for n in
                               ('Rear satchel','Rear lock','Chest satchel','Blue snow coat','Joined seat and gathered legs')))
            if code=='433':
                row.update(left_sole_m=feet[0],right_sole_m=feet[1],
                           left_knee_m=frame.bone('shin.L').z,right_knee_m=frame.bone('shin.R').z,
                           apron_gap_m=gap('Front apron',frame.tree('baker breeches')),
                           apron_step_gap_m=gap('Front apron',seats[0]),
                           apron_step_crossings=len(seats[0].overlap(frame.tree('Front apron'))),
                           foot_penetrations=len(stop.overlap(frame.tree('ash clog'))))
            if code in ('423','443'):
                for level,label in ((0,'raised'),(1,'lowered')):
                    keys['Lowered'].value=level
                    frame=Frame(rig,objects,tick)
                    row[label+'_mask_gap_m']=gap('Shell mask',frame.tree(HOOD))
                    row[label+'_mask_crossings']=len(frame.tree('Shell mask').overlap(frame.tree(HOOD)))
                    if code=='423':
                        button=frame.tree('First horn button')
                        row[label+'_pinch_gap_m']=gap('Left fingers',button)
                        digits=frame.vertices('Left fingers')
                        for key,idx in [('thumb',thumb),('finger',digit)]:
                            row[label+'_'+key+'_gap_m']=min(button.find_nearest(digits[i])[3] for i in groups[idx])
                        row[label+'_hand_crossings']=len(frame.tree('Left fingers').overlap(frame.tree(HOOD)))
                    else:
                        row[label+'_rail_gap_m']=min(v.z for v in frame.vertices('Pale branch'))-565*unit
                        row[label+'_branch_crossings']=len(frame.tree('Pale branch').overlap(frame.tree(HOOD)))
                keys['Lowered'].value=0
            series.append(row)
        if band:clip['sash']={'rays':len(band),'min_radial_m':round(min(band),6),'bleed':sum(g<0 for g in band)}
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    if code in ('423','443'):
        data['key_names']=[k.name for k in keys]
        if code=='423':
            data['hold_max_gap_m']=max(round(r[k],6) for r in series[36:40]
                                for k in ('lowered_thumb_gap_m','lowered_finger_gap_m'))
        if code=='443':data['rail_height_m']=round(565*unit,6)
    if code=='433':
        data['step_height_m']=round(127*unit,6)
        data['last_sole_heights_m']=[round(series[-1][face+'_sole_m'],6) for face in ('left','right')]
    def bounds(rows,key):
        samples=[row[key] for row in rows if row[key]!=None]
        return [round(f(samples),6) for f in (min,max)] if samples else None
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')


    if sheet and code in ('423','443'):
        keys['Lowered'].value=1
        folded_view(code,rig,objects)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review.setup=setup
    for code in args:
        if code.startswith('-'):continue
        CURRENT=code
        review.inspect(code,'--measure' not in args,action_fraction=TICKS[code]/64)
        measure(code,'--measure' not in args)
