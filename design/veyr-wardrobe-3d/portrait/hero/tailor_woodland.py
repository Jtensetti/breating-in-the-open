"""Dense companion cuts. Reuse wardrobe tools in a scratch directory with independent GLB outputs."""
from pathlib import Path
import importlib,sys,shutil
import bpy
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0]).resolve()
out=Path(args[1]).resolve()
if out.is_relative_to(root) or root.is_relative_to(out): raise ValueError('Use a separate scratch output')
out.mkdir(exist_ok=True,parents=True)
src=out/'src'
if not src.exists():shutil.copytree(root/'src',src,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
for name in ('production','blend'):
    if not (out/name).exists():(out/name).symlink_to(root/name,target_is_directory=True)
sys.path.insert(0,str(src))
def adjust(name,pairs):
    p=src/(name+'.py')
    source=(root/'src'/p.name).read_text()
    for before,after in pairs:
        if source.count(before)!=1:raise ValueError((p,before,source.count(before)))
        source=source.replace(before,after)
    p.write_text(source)
    return importlib.import_module(name)
def willow(code):
    """Increase native radial sampling of the sculpt, lash line and threads before rig binding."""
    import horn_women as face
    import bear_men as primitives
    import bear_dress
    import form, fox_men
    import finish_willow_women as women,finish_willow_men as men
    from math import cos,sin,pi
    def shape(rows,dye,n=16,power=1,warp=None,cap=True):
        return primitives.shape(rows,dye,n*3,power,warp,cap)
    def orb(p,r,dye,n=10,m=6,rot=None):
        return primitives.orb(p,r,dye,n*3,m*3,rot)
    def pipe(points,r,dye,n=5,closed=False):
        return primitives.pipe(points,r,dye,n*3,closed)
    def sheet(f,m,n,dye):
        return bear_dress.sheet(f,m*3,n*3,dye)
    face.orb=orb;face.shape=shape;face.pipe=pipe;face.sheet=sheet
    def ribbon(path,r,color,sides=5,loop=False):
        return fox_men.stripe(path,r,color,sides*3,loop)
    def bead(p,r,col,n=16,m=10,rot=None):
        return form.ball(p,r,col,n*3,m*3,rot)
    for sleeve in (men,women):
        sleeve.stripe=ribbon
        sleeve.ball=bead
    # Stay in the named eye section so the original head binding owns the new relief.
    def portrait(k):
        native_portrait(k)
        active=form._current
        form.section('Brows and mouth')
        for s in (-1,1):
            def eye(dx,depth,z):
                return s*(18+.92*dx+.39*depth),-46+.39*dx-.92*depth,829+z+.1*dx
            # Lower lid, tapered at both corners. Draw a distinct iris ring on each pattern.
            pts=[eye(-9+18*t,1.35+1.26*sin(pi*t),-.45-3.78*sin(pi*t)) for t in (j/18 for j in range(19))]
            primitives.pipe(pts,[.12+.34*sin(pi*j/18) for j in range(19)],'764232',8)
            tones=['a16937','567363','93622e','707570']
            for j in range(19):
                a=(j+.26*s)*2*pi/19
                if sin(a)>.58:continue
                pts=[]
                for f in (.76,.835,.92):
                    depth=3+2*(1-f*f)**.5+.13
                    pts.append(eye(f*5*cos(a),depth,4.2*f*sin(a)))
                primitives.pipe(pts,[.041,.124,.036],tones[int(code[1])-1],6)
        form.section(active)
    native_portrait=face.portrait
    face.portrait=portrait
    try:return (men.WillowMan if code.endswith('2') else women.Willow)(code)
    finally:face.portrait=native_portrait

def guardian_cut(parts,code):
    # The original end rings for smiles, catchlights and foliage close at zero radius.
    # Weld the end caps before generating a dense UV layout. Keep the pigmented corners.
    import bmesh
    for part in parts:
        if not any(w in part.name.lower() for w in ('eyes','mouth','smile','seasonal leaves','expression','mycelium','portrait')):continue
        bm=bmesh.new()
        bm.from_mesh(part.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00000025)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        flat=[f for f in bm.faces if f.calc_area()<1.e-13]
        if flat:bmesh.ops.delete(bm,geom=flat,context='FACES')
        bm.to_mesh(part.data)
        bm.free()
        part.data.update()

def load(code):
    if code.startswith("1"):return willow(code)
    if code.startswith('9'):
        import finish_guardians
        finish_guardians.tailor=guardian_cut # Keep original facial ornaments and entire loops.
        return finish_guardians.Wildwood(code)
    if code.startswith('5') and code.endswith('3'):
        module=adjust('finish_forge_children',[('        surface.prepare=trim','        surface.prepare=pack'),('        crag_child.stripe=curls','        crag_child.stripe=stripe'),('        crag_child.ball=bead','        crag_child.ball=ball')])
        return module.Guardian(code)
    if code.startswith('5'):
        name='finish_forge_women' if code.endswith('1') else 'finish_forge_men'
        # Use the original upper-body pattern functions, retaining all subsequent fitting.
        change=[('        assert count<=18000','        assert 18000<count<=300000')]
        if name.endswith('women'):
            change.append(('    if code==\'541\':trim_pilot(g)\n    else:trim_pattern(code,g)','    # Dense drawing'))
        else:
            change.append(('    scope.update(grid=grid,b=ball,l=line,shape=shape,link=lambda *a,**kw:None,skinmesh=skinmesh)','    # Dense drawing'))
        module=adjust(name,change)
        return module.Forge(code)
    raise ValueError(code)
for code in args[2:]:
    print('DENSE BEGIN',code,flush=True)
    actor=load(code)
    if code.startswith('1') or code in ('531','541','543','931'):actor.animate()
    actor.save()
    print('DENSE COMPLETE',code,flush=True)
