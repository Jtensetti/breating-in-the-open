"""Neutral fastening, sightline and rigid import probes for Dry Nave plates."""
from pathlib import Path
import sys,bpy,json
from mathutils import Matrix,Vector
from math import radians
sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_travellers as fit

sides=['Left','Right']

def probe(part,pivot):
    cloud=[part.matrix_world@v.co for v in part.data.vertices]
    pivot=Vector(pivot)
    rows=[]
    for a in range(-15,16,5):
        rot=Matrix.Rotation(radians(a),3,'X')
        moved=[rot@(v-pivot)+pivot for v in cloud]
        axes=list(zip(*[(v.x,v.z,-v.y) for v in moved]))
        rows.append([round(f(axis)*1000) for f in (min,max) for axis in axes])
    return dict(section=part.name,pivot_m=[round(x,7) for x in (pivot.x,pivot.z,-pivot.y)],bounds_mm=rows)

def centre(part):
    return sum((part.matrix_world@Vector(p) for p in part.bound_box),Vector())/8

def inspect(code):
    result=fit.inspect(code)
    ob={o.name:o for o in bpy.data.objects[code].children}
    failures=[]
    for group in ('clearance','attachment'):
        for r in result[group]:
            if bool(r['intersecting_triangle_pairs'])!=(group=='attachment'):failures.append(r)
    surfaces={}
    for name,obj in ob.items():
        values=sorted(round(1000*m.diffuse_color[3]) for m in obj.data.materials if m.diffuse_color[3]<.999)
        if values:surfaces[name]=values
    result['alpha_milli']=surfaces
    if code=='V104' and not surfaces:failures.append('No translucent rain shell')
    # Lens centre rays measure visibility against garments and accessories.
    # Neither the underlying opaque head nor the mask itself is an occluder in this test.
    probes=[]
    if code=='V104':
        pivot=Vector((0,0,784))*1.76/910
        probes.append(probe(ob['Porcelain'],pivot))
        cloth=fit.mesh_tree([o for name,o in ob.items() if name not in (
            'Night crown','Freckles','Face lining','Porcelain','Brow ridges','Right lens','Left lens',
            'Cheek flashes','Nape','Left small ear','Right small ear')],Matrix.Identity(4))
        # Translate just the front rim, attenuating the lift at the nape and base.
        collar=ob['Smoke collar']
        vertices=[collar.matrix_world@v.co for v in collar.data.vertices]
        from mathutils.bvhtree import BVHTree
        lifted=[]
        for point in vertices:
            weight=max(0,min(1,-point.y/.13))*max(0,min(1,(point.z-1.34)/.10))
            lifted.append(point+Vector((0,0,.045*weight)))
        rim=BVHTree.FromPolygons(lifted,[tuple(t.vertices) for t in collar.data.loop_triangles],all_triangles=True)
        result['max_rim_rise_mm']=round(max(p.z-v.z for p,v in zip(lifted,vertices))*1000,2)
        tests=[]
        for rise in (0,5,10,20):
            other=fit.mesh_tree([collar],Matrix.Translation(Vector((0,0,rise*.001))))
            for pitch in range(0,36,5):
                mat=Matrix.Translation(pivot)@Matrix.Rotation(radians(pitch),4,'X')@Matrix.Translation(-pivot)
                moved=fit.mesh_tree([ob[n] for n in ('Porcelain','Headset','Face lining','Night crown')],mat)
                hits=len(moved.overlap(other))
                tests.append([rise,pitch,hits])
                if hits:failures.append(tests[-1])
        result['collar_contacts']=tests
        sight=[]
        for pitch in range(0,31,5):
            for yaw in (-20,0,20):
                rot=Matrix.Rotation(radians(yaw),3,'Z')@Matrix.Rotation(radians(pitch),3,'X')
                hits=[]
                for side in sides:
                    origin=pivot+rot@(centre(ob[side+' lens'])-pivot)
                    ray=rot@Vector((0,-1,0))
                    hit=cloth.ray_cast(origin,ray,1)[0] is not None
                    hits.append(int(hit or rim.ray_cast(origin,ray,1)[0] is not None))
                sight.append([pitch,yaw,*hits])
                if any(hits):failures.append(sight[-1])
        result['lens_obstruction']=sight
        # Shoot a small rear grid from the hem to the waist. Check both the rain layer
        # and the dress are present along these rays in the standing silhouette.
        cloak=fit.mesh_tree([ob[s+' smoke shell'] for s in sides],Matrix.Identity(4))
        dress=fit.mesh_tree([ob['Cerise dress']],Matrix.Identity(4))
        trace=[]
        for x in (-90,-45,45,90):
            for z in range(900,1101,50):
                start=Vector((x/1000,.6,z/1000))
                ray=Vector((0,-1,0))
                a,b=[tree.ray_cast(start,ray,1)[3] for tree in (cloak,dress)]
                depth=round((b-a)*1000,2) if a is not None and b is not None else None
                if depth is None or depth<=0:failures.append((x,z,depth))
                trace.append([x,z,depth])
        result['rear_shell_to_dress_mm']=trace
        probes.extend(probe(ob[n],centre(ob[n])) for n in sorted(surfaces))
    if code=='V204':
        for name in ('Great brim','Velvet bow','Right scarlet boot','Left scarlet boot'):
            probes.append(probe(ob[name],centre(ob[name])))
    if code=='V404':
        for name,pin in [('Top lock','Upper pin'),('Middle lock','Middle pin'),('Lower lock','Lower pin')]:
            probes.append(probe(ob[name],centre(ob[pin])))
        layers=[fit.mesh_tree([ob[n]],Matrix.Identity(4)) for n in ('Top lock','Middle lock','Lower lock')]
        result['overlapping_trim_pairs']=[len(a.overlap(b)) for a,b in zip(layers,layers[1:])]
    if code=='V112':
        if len(surfaces)!=6:failures.append('Expected six transparent sections')
        probes.extend(probe(ob[n],centre(ob[n])) for n in sorted(surfaces))
        probes.extend(probe(ob[s+' front skirt'],centre(ob[s+' front skirt'])) for s in sides)
    if code=='V212':
        pivot=Vector((0,0,792))*1.86/910
        pieces=[ob[name] for name in ('Left turquoise drops','Right turquoise drops','Porcelain')]
        probes.extend(probe(o,pivot) for o in pieces)
        stop=fit.mesh_tree([o for name,o in ob.items() if name.endswith(('Raised collar','shoulder','Crimson doublet'))],Matrix.Identity(4))
        rows=[]
        for yaw in range(-75,76,5):
            mat=Matrix.Translation(pivot)@Matrix.Rotation(radians(yaw),4,'Z')@Matrix.Translation(-pivot)
            hits=len(fit.mesh_tree(pieces,mat).overlap(stop))
            rows.append([yaw,hits])
            if hits:failures.append(rows[-1])
        result['bead_turn']=rows
    if code=='V312':
        for s in sides:
            probes.append(probe(ob[s+' checked tail'],centre(ob['Woven belt'])))
            probes.append(probe(ob[s+' kneeband'],centre(ob[s+' kneeband'])))
    if code=='V412':
        for s in sides:
            pivot=centre(ob[s+' layered sleeve'])
            for name in ('layered sleeve','lily lining','lilies','outer fall'):
                probes.append(probe(ob[s+' '+name],pivot))

    if code=='V121':
        for name in ('Left forearm','Left palm','Left digits'):
            probes.append(probe(ob[name],centre(ob['Elbow pivot'])))
        probes.append(probe(ob['Sight strip'],Vector((0,0,782))*1.91/910))
    if code=='V221':
        pivot=Vector((0,0,792))*1.86/910
        probes.extend([probe(ob['Porcelain'],pivot),probe(ob['Wound roll'],centre(ob['Wound roll']))])
        hood=fit.mesh_tree([o for n,o in ob.items() if n.endswith(
            ('Market hood','Canvas peak','Ridge pins','Inner folds','Neck wrap'))],Matrix.Identity(4))
        face=[o for n,o in ob.items() if n.endswith(
            ('Night crown','Freckles','small ear','Face lining','Porcelain','Brow ridges','lens'))]
        turns=[]
        for angle in range(-75,76,5):
            mat=Matrix.Translation(pivot)@Matrix.Rotation(radians(angle),4,'Z')@Matrix.Translation(-pivot)
            hits=len(hood.overlap(fit.mesh_tree(face,mat)))
            turns.append([angle,hits])
            if hits:failures.append(turns[-1])
        result['hood_turn']=turns
    if code=='V321':
        for s in sides:
            for n in ('front apron','rear apron'):
                probes.append(probe(ob[s+' '+n],centre(ob['Double sash'])))
    if code=='V421':
        if sorted(n for n in ob if n.startswith('House seal'))!=seals:failures.append('Seal count')
        wrap=fit.mesh_tree([ob['Cross wrap'],ob['Brocade']],Matrix.Identity(4))
        rows=[]
        for n in seals:
            item=ob[n]
            pivot=max([item.matrix_world@v.co for v in item.data.vertices],key=lambda p:p.z)
            probes.append(probe(item,pivot))
            # Sweep one link at a time toward and away from the stationary wrap.
            others=fit.mesh_tree([ob[m] for m in seals if m!=n],Matrix.Identity(4))
            for a in range(-15,16,5):
                mat=Matrix.Translation(pivot)@Matrix.Rotation(radians(a),4,'X')@Matrix.Translation(-pivot)
                moved=fit.mesh_tree([item],mat)
                hits=len(moved.overlap(others))
                rows.append([n,a,hits,len(moved.overlap(wrap))])
                if hits or rows[-1][-1]:failures.append(rows[-1])
        result['seal_sweep']=rows
    result['probes']=probes
    if failures:print('HITS',code,failures,flush=True)
    print('COURT '+json.dumps(result),flush=True)
    return not failures and len(probes)>0

fit.CLEAR.update({
    'V104':[('smoke shell',p) for p in ['long glove','Cerise dress','silver boot']]
           +[('Smoke collar',p) for p in ['Headset','lens','Porcelain']],
    'V404':[(a,b) for a in ('Right hand','Left hand','Right fluted sleeve','Left fluted sleeve',
             'Right leg','Left leg','Right toll waves') for b in ('Top lock','Middle lock','Lower lock')]
            +[('Pierced porcelain mask','Sculpted collar'),('Right toll waves','Left leg'),
              ('Right hand','Split peplum'),('Left hand','Split peplum')],
})
fit.CONTACT.update({
    'V104':[('Headset','Night crown'),('Porcelain','Cheek flashes'),('Smoke collar','Smoke folded hood'),
            ('Smoke collar','Cerise dress'),('Storm overlap','smoke shell')]
           +[(s+' lens','Porcelain') for s in sides]+[(s+' smoke yoke',s+' smoke shell') for s in sides]
           +[(s+' silver boot','Joined seat and folded trousers') for s in sides],
    'V404':[('Pierced porcelain mask','Forehead ruby'),('Sculpted collar','Dress body'),
            ('Sculpted collar','Throat fastening'),('Right toll waves','Right leg'),('Split peplum','Dress body'),
            ('Split peplum','Top lock'),('Upper pin','Top lock'),('Middle pin','Middle lock'),('Lower pin','Lower lock')]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('gold cuff','hand'),('gold cuff','fluted sleeve'),('arch shoe','leg')]],
})
fit.CLEAR['V204']=[
    ('Great brim','Porcelain'),('Great brim','lens'),('Porcelain','Lacquer crown'),
    ('pearl drops','Porcelain'),('pearl drops','small ear'),('vented skirt','boot buckle'),
    ('vented skirt','scarlet boot'),('vented skirt','hand'),('pearl drops','puff')]
fit.CONTACT['V204']=(
    [('Great brim','Lacquer crown'),('Great brim','Crown brocade'),('Great brim','Gold underbrim'),
     ('Velvet bow','Folded stock'),('Porcelain','Face lining')]
    +[(s+' pearl drops','Great brim') for s in sides]+[(s+' boot buckle',s+' scarlet boot') for s in sides]
    +[('Solar embroidery',s+' vented skirt') for s in sides]+[(s+' hand',s+' gauntlet') for s in sides])

fit.CLEAR.update({
    'V112':[('wash boot',p) for p in ['front skirt','Rear skirt','side gusset','front zip','back zip']]
           +[('turquoise pockets',p) for p in ['gauntlet','upper arm']]
           +[('Carved mask','Rolled hood'),('Right swab bag','gauntlet')],
    'V212':[('turquoise drops','Raised collar'),('turquoise drops','shoulder'),('Porcelain','Raised collar'),
            ('Right saddle skirt','Left saddle skirt'),('saddle skirt','trail boot'),
            ('saddle skirt','breeches'),('saddle skirt','hand')],
    'V312':[('Gathered hood',a) for a in ('Ivory mask','Horn mask seat','Wild rose cheeks','Blue pin lights')]
           +[(s+' checked tail',s+' '+a) for s in sides for a in ('leggings','kneeband','balloon sleeve','crescent hand','cuff')]
           +[(s+' pointed lapel',s+' leggings') for s in sides],
    'V412':[('Oval mask with two tactile crests',k) for k in ('Inner indigo','folded lapel')]
           +[('crescent hand',k) for k in ('layered sleeve','lilies','lily lining','half stole','outer fall','Black sash')]
           +[('bare arm',k) for k in ('lily lining','outer fall','Black sash')]+[('half stole','mourning boot')]
})
fit.CONTACT.update({
    'V112':[('Carved mask','Red sweep'),('Carved mask','Azure sockets'),('Rolled hood','Hood point'),
            ('Right swab bag','Right turquoise pockets')]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('front skirt','front zip'),('front zip','side gusset'),
             ('back zip','side gusset'),('wash boot','trouser'),('turquoise pockets','turquoise waistcoat'),
             ('turquoise shoulder','turquoise waistcoat')]]+[(s+' back zip','Rear skirt') for s in sides],
    'V212':[('Crimson doublet','Gold tree'),('Crimson doublet','Diagonal closure'),('Crimson doublet','Raised collar')]
           +[(s+' turquoise drops','Fur brim') for s in sides]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('saddle skirt','gold scrolls'),
             ('trail boot','leg wraps'),('hand','fitted sleeve')]],
    'V312':[('Gathered hood','Burgundy waistcoat'),('Left checked tail','Right checked tail'),
            ('Ivory mask','Wild rose cheeks'),('Woven belt','Burgundy waistcoat')]
           +[('Woven belt',s+' checked tail') for s in sides]+[(s+' '+a,s+' '+b) for s in sides
             for a,b in [('kneeband','leggings'),('soft shoe','leggings'),('balloon sleeve','cuff'),('cuff','crescent hand')]],
    'V412':[('Oval mask with two tactile crests',k) for k in ('Dark mask seat','Inlaid lenses')]
           +[('Black sash',k) for k in ('Inner indigo','Midnight cascade','Train')]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('lily lining','lilies'),('outer fall','lily lining'),
             ('layered sleeve','lily lining'),('crescent hand','bare arm')]]
})

seals=['House seal '+str(i) for i in range(1,6)]
fit.CLEAR.update({
    'V121':[('Cowl',p) for p in ['Sight strip','lens','Ivory shell']]
           +[('Lead coil',p) for p in ['Elbow pivot','forearm','upper pocket','digits']]
           +[('Left digits','Left upper pocket'),('Left palm','Left upper pocket')],
    'V221':[('Wound roll',w) for w in ('Market hood','Waistband','Breeches','full sleeve','hand','Gathered shirt')]
           +[('Porcelain',w) for w in ('Market hood','Canvas peak','Ridge pins','Inner folds','Neck wrap')],
    'V321':[('Lowered hood','Ivory mask'),('Right charcoal gathers','Left charcoal gathers')]
           +[(s+' '+a,s+' '+b) for s in sides for a in ('front apron','rear apron')
             for b in ('gathered linen','crescent hand','charcoal gathers','forearm')]
           +[(s+' rolled cuff',s+' gathered linen') for s in sides],
    'V421':[('West fall',p) for p in ('shoe','Right hand','Right arm','gathers')]
           +[('Sash','arm'),('Hood','Porcelain'),('hand','Cross wrap')]
           +[(n,'Cross wrap') for n in seals]+list(zip(seals,seals[1:]))
})
fit.CONTACT.update({
    'V121':[('Ivory shell','Visor gasket'),('Sight strip','Ivory shell'),('Cowl','Rib knit'),
            ('Lead coil','Rib knit'),('Elbow pivot','Left forearm'),('Elbow pivot','Left shoulder')]
           +[(s+' lens','Sight strip') for s in sides]
           +[(s+' culotte',s+' '+p) for p in ['upper pocket','lower pocket','stocking'] for s in sides]
           +[(s+' palm',s+' digits') for s in sides],
    'V221':[('Market hood','Canvas peak'),('Ridge pins','Canvas peak'),('Market hood','Inner folds'),
            ('Inner folds','Neck wrap'),('Tool flower','Wound roll')]
           +[(s+' '+k,v) for s in sides for k,v in [('harness','Wound roll'),('harness','Waistband'),
              ('harness',s+' brace'),('wound end','Wound roll'),('hand',s+' full sleeve'),
              ('turned cuff',s+' riding boot'),('trouser spray','Breeches')]],
    'V321':[('Lowered hood','Plum back'),('Tan bow','Double sash')]
           +[('Double sash',s+' '+a) for s in sides for a in ('front apron','rear apron')]
           +[(s+' '+a,s+' '+b) for s in sides for a,b in [('work sleeve','rolled cuff'),
             ('rolled cuff','forearm'),('forearm','crescent hand'),('bare ankle','maple clog')]],
    'V421':[('Hood','West fall'),('West fall','Right sleeve'),('Porcelain','Gold repairs'),('Sash','Cross wrap')]
           +[(n,'Sash') for n in seals]+[(s+' hand',s+' arm') for s in sides]
})

if __name__=='__main__':
    if not all([inspect(code) for code in sys.argv[sys.argv.index('--')+1:]]):
        raise ValueError('Check court clearance')

