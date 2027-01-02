"""Selected-pair and landmark checks on four exported Hornfolk studies."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from math import degrees, atan2

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_actions import Frame

review.CLEAR.update({
    '511':[('rolled horn','Brass ring harness'),('rolled horn','arm'),
           ('belt cases','thigh bellows pocket'),('belt cases','Broad torso'),
           ('belt cases','Ochre work blouse'),('belt cases','knee shell'),
           ('Pin punch and two driver handles','Broad torso'),
           ('Pin punch and two driver handles','Ochre work blouse'),
           ('workshop hand','thigh bellows pocket'),('workshop hand','belt cases'),
           ('workshop hand','knee shell'),('workshop hand','voluminous trouser leg'),
           ('Left knee shell','Right knee shell'),('Left laced boot','Right laced boot'),
           ('side kit','thigh bellows pocket'),('rear kit','thigh bellows pocket'),
           ('side kit','Broad torso'),('rear kit','Broad torso')],
    '521':[('ridged horn','Fleece collar'),('ridged horn','broad sleeve'),
           ('temple plait','Golden swing clasps'),('temple plait','Brown belt and mountain buckle'),
           ('Rear plait and silver clasp','Gold sunset and embroidered peaks'),
           ('Left ochre facing and fleece','Right ochre facing and fleece'),
           ('Left long coat panel','Right ochre facing and fleece'),
           ('Right long coat panel','Left ochre facing and fleece'),
           ('long coat panel','riding boot'),('ochre facing and fleece','riding boot'),
           ('hand','Golden swing clasps'),('hand','temple plait'),
           ('hand','long coat panel'),('Woven petticoat','long coat panel'),
           ('Woven petticoat','ochre facing and fleece'),('Left riding boot','Right riding boot')],
    '531':[('annulated horn','gathered upper sleeve'),('annulated horn','hand'),
           ('annulated horn','arm'),('Individual kerchief fringes','Apron strings and bow'),
           ('Flowered kerchief','Apron strings and bow'),('Individual kerchief fringes','arm'),
           ('Individual kerchief fringes','Claret bodice'),
           ('hand','Gathered charcoal skirt'),('hand','Pinstriped amber apron'),
           ('Gathered charcoal skirt','leg'),('Gathered charcoal skirt','leather clog'),
           ('Pinstriped amber apron','leg'),('Left leather clog','Right leather clog')],
    '541':[('ridged horn','Pilot clasp'),('ridged horn','Double shoulder mantle'),
           ('ridged horn','Crossover bodice'),('ridged horn','arm'),
           ('Fringed sash ends','leg'),('Fringed sash ends','sandal'),
           ('Stepped skirt','leg'),('Stepped skirt','sandal'),
           ('Overlapping hip pleats','leg'),('hand','Stepped skirt'),
           ('hand','Fringed sash ends'),('Left sandal','Right sandal')]
})


studio=review.setup
SHOES={'511':'laced boot','521':'riding boot','531':'leather clog','541':'sandal'}


def landmarks(code,f):
    """Metres, except the marked bearing angles. Right is negative X at rest."""
    def center(name):
        pts=f.vertices(name)
        return sum(pts,V())/len(pts)
    def gap(name,other):
        tree=f.tree(other)
        return min(tree.find_nearest(v)[3] for v in f.vertices(name))
    def yaw(name):
        axis=center('Left '+name)-center('Right '+name)
        return degrees(atan2(axis.y,axis.x))
    if code=='511':
        left=f.vertices('Left belt cases')
        low=min(left,key=lambda v:v.z)
        pocket=center('Left thigh bellows pocket')
        return dict(hip_height=f.bone('hips').z,knee_height=f.bone('shin.R').z,
                    lowest_case_above_pocket_center=low.z-pocket.z,
                    case_forward_of_pocket=pocket.y-low.y,
                    case_gap=min(gap(side+' belt cases','thigh bellows pocket') for side in ('Left','Right')),
                    belt_to_torso=min(gap(side+' belt cases','Broad torso') for side in ('Left','Right')),
                    right_grip_height=f.bone('GripR').z)
    if code=='521':
        # The edge offsets are measured on both strips at a fixed height below the buckle.
        def edge(side):
            return [v for v in f.vertices(side+' ochre facing and fleece') if .54<v.z<.80]
        left=min(edge('Left'),key=lambda v:v.x)
        right=max(edge('Right'),key=lambda v:v.x)
        return dict(fleece_overlap=right.x-left.x,edge_depth=left.y-right.y,
                    left_braid_gap=gap('Left temple plait','Golden swing clasps'),
                    right_braid_gap=gap('Right temple plait','Golden swing clasps'),
                    plait_above_rays=min(v.z for v in f.vertices('Rear plait and silver clasp'))-
                     max(v.z for v in f.vertices('Gold sunset and embroidered peaks')))
    if code=='531':
        scarf=center('Scarf crown')
        fringe=center('Individual kerchief fringes')
        return dict(bearing_deg=yaw('annulated horn'),
                    lower_hand_above_head=min(f.bone('hand.L').z,f.bone('hand.R').z)-f.bone('head').z,
                    crown_to_head=(scarf-f.bone('head')).length,fringe_to_crown=(fringe-scarf).length,
                    fringe_above_bow=min(v.z for v in f.vertices('Individual kerchief fringes'))-
                     max(v.z for v in f.vertices('Apron strings and bow')))
    knot=[v for v in f.vertices('Fringed sash ends') if v.z-f.bone('hips').z>.144]
    return dict(horn_yaw_deg=yaw('ridged horn'),right_knee=f.bone('shin.R').z,
                sole_clearance=min(v.z for v in f.vertices('Right sandal')),
                clasp_gap=gap('Right ridged horn','Pilot clasp'),
                knot_to_hips=(sum(knot,V())/len(knot)-f.bone('hips')).length)


def probe(code):
    path=SRC.parent/'production'/'poses'/(code+'.json')
    data=json.loads(path.read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    for name,item in data.items():
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        work=name.startswith('action_')
        beside=work and code=='511'
        if beside:
            fixture=winch(0)
            targets=['Right workshop hand','Right arm','Right belt cases',
                     'Right thigh bellows pocket','Right knee shell']
            for part in targets:item['crossings'][part+' / Winch']=[]
        soles=[]
        shoulders=[]
        sandal_extent=[]
        floor=[]
        panels=[]
        rows=[]
        for tick in range(item['last_frame']+1):
            f=Frame(rig,objects,tick)
            soles.append(min(p.z for side in ('Left ','Right ') for p in f.vertices(side+SHOES[code])))
            if code=='521':
                # Include every deformed vertex, even if a sole already touches the floor.
                lows={part:min(v.z for v in f.vertices(part)) for part in f.mesh}
                floor.append(min((z,part,tick) for part,z in lows.items()))
                panels.append(min(z for part,z in lows.items() if part.endswith(' long coat panel')))
            if code=='531':
                shoulders.append(min(len(f.tree(side+' arm').overlap(f.tree('Neck and upper torso')))
                                     for side in ('Left','Right')))
            if code=='541':
                sandal_extent.append(max(v.z-f.bone('foot.'+side[0]).z for side in ('Left','Right')
                                         for v in f.vertices(side+' sandal')))
            if work:rows.append(landmarks(code,f))
            if beside:
                for part in targets:
                    hits=fixture.overlap(f.tree(part))
                    if hits:item['crossings'][part+' / Winch'].append([tick,len(hits)])
        if floor:
            z,part,frame=min(floor)
            item['ground_check']=dict(frames=len(floor),min_mm=round(z*1000,3),
                                      part=part,frame=frame,min_coat_mm=round(min(panels)*1000,3))
            assert z>=-.00001 and min(panels)>0, (code,name,item['ground_check'])
        if shoulders:item['min_shoulder_contacts']=min(shoulders)
        if sandal_extent:item['max_sandal_above_foot_m']=round(max(sandal_extent),6)
        item['lowest_sole_m']=[round(fn(soles),5) for fn in (min,max)]
        if work:
            ranges={key:[round(fn(r[key] for r in rows),6) for fn in (min,max)] for key in rows[0]}
            count=len(rows)
            samples={str(i):{k:round(v,5) for k,v in rows[i].items()} for i in range(0,count,8)}
            item['work_check']=dict(work_frame_count=count,ranges=ranges,samples=samples)
            print('MEASURE',code,json.dumps(ranges),flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')


def winch(x):
    """Add an unskinned clearance fixture only in the eighth render panel."""
    pieces=[]
    def drum(dx,y,z,r,depth,colour):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=depth,
            location=(x+dx,y,z),rotation=(1.57079633,0,0))
        mat=bpy.data.materials.new('Winch review fixture')
        mat.use_nodes=True
        mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=colour
        mat.diffuse_color=colour
        bpy.context.object.data.materials.append(mat)
        pieces.append(bpy.context.object)
    dark=(.07,.062,.054,1)
    wood=(.27,.14,.08,1)
    drum(-.528,-.525,.525,.136,.263,wood)
    for y in (-.658,-.393):drum(-.528,y,.525,.16,.023,dark)
    drum(-.528,-.67,.525,.039,.096,wood)
    drum(-.528,-.414,.525,.036,.172,dark)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x-.528,-.56,.248))
    obj=bpy.context.object
    obj.dimensions=(.136,.186,.496)
    obj.data.materials.append(bpy.data.materials['Winch review fixture'])
    pieces.append(obj)
    bpy.context.view_layer.update()
    vertices,faces=[],[]
    for piece in pieces:
        old=len(vertices)
        vertices.extend(piece.matrix_world@v.co for v in piece.data.vertices)
        faces.extend(tuple(old+i for i in t.vertices) for t in piece.data.loop_triangles)
    return BVHTree.FromPolygons(vertices,faces,all_triangles=True)


def inspect(code,sheet=True):
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        cells=7
        if code=='511':
            objects=list(scene.objects)
            n=len(objects)//7
            assert len(objects)==n*7 and n
            for obj in objects[4*n:5*n]:
                copy=obj.copy()
                scene.collection.objects.link(copy)
                copy.location.x+=3.65
            for obj in objects:obj.location.x-=.73
            winch(5.11)
            cells=8
        top=2.31 if code=='531' else 2.13
        studio(336*cells,round(336*top/1.46),1.46*cells,top/2-.022,.04,16)
        scene.cycles.samples=4
        scene.cycles.max_bounces=2
    review.setup=setup
    try:
        fraction={'511':.50,'521':.56,'531':.5,'541':.5}[code]
        review.inspect(code,sheet,action_fraction=fraction)
    finally:
        review.setup=studio
    probe(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code,'--measure' not in args)
