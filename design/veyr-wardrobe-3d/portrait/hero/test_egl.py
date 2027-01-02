"""Offscreen GLES 3 probe for Veyr's shader equations. Uses neither the Godot renderer nor a display."""
from pathlib import Path
import ctypes as C
import argparse, io, json, hashlib, re, struct
import numpy as np
from PIL import Image

W=96
U,I,P,F,S=C.c_uint,C.c_int,C.c_void_p,C.c_float,C.c_char_p
EGL=C.CDLL('libEGL.so.1')
GL=C.CDLL('libGLESv2.so.2')
def proc(lib,name,result,*args):
    f=getattr(lib,name)
    f.restype=result
    f.argtypes=args
    return f
def egl(name,result,*args): return proc(EGL,'egl'+name,result,*args)
def gl(name,result,*args): return proc(GL,'gl'+name,result,*args)
def attrs(*pairs):
    return (I*(len(pairs)+1))(*pairs,0x3038)
def check(test,label):
    if not test: raise RuntimeError(label)
def init():
    # EGL_PLATFORM_SURFACELESS_MESA, PBUFFER, RGBA8, GLES3
    d=egl('GetPlatformDisplay',P,U,P,P)(0x31DD,None,None)
    check(d and egl('Initialize',U,P,P,P)(d,None,None),'surfaceless EGL unavailable')
    conf=P();count=I()
    choice=attrs(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3022,8,0x3021,8)
    check(egl('ChooseConfig',U,P,P,P,I,P)(d,choice,C.byref(conf),1,C.byref(count)) and count.value,'no GLES3 pbuffer')
    surf=egl('CreatePbufferSurface',P,P,P,P)(d,conf,attrs(0x3057,W,0x3056,W))
    ctx=egl('CreateContext',P,P,P,P,P)(d,conf,None,attrs(0x3098,3))
    check(ctx and surf and egl('MakeCurrent',U,P,P,P,P)(d,surf,surf,ctx),'EGL context failed')
    gl('Disable',None,U)(0x0BD0)
    return [gl('GetString',S,U)(k).decode() for k in (0x1F01,0x1F02)]
def compile_glsl(vertex,fragment):
    program=gl('CreateProgram',U)()
    for kind,src in [(0x8B31,vertex),(0x8B30,fragment)]:
        sh=gl('CreateShader',U,U)(kind)
        gl('ShaderSource',None,U,I,P,P)(sh,1,C.byref(S(src.encode())),None)
        gl('CompileShader',None,U)(sh)
        ok=I();gl('GetShaderiv',None,U,U,P)(sh,0x8B81,C.byref(ok))
        if not ok.value:
            log=C.create_string_buffer(8192);gl('GetShaderInfoLog',None,U,I,P,P)(sh,8192,None,log)
            raise RuntimeError(log.value.decode())
        gl('AttachShader',None,U,U)(program,sh)
    gl('LinkProgram',None,U)(program)
    ok=I();gl('GetProgramiv',None,U,U,P)(program,0x8B82,C.byref(ok))
    if not ok.value:
        log=C.create_string_buffer(8192);gl('GetProgramInfoLog',None,U,I,P,P)(program,8192,None,log)
        raise RuntimeError(log.value.decode())
    gl('UseProgram',None,U)(program)
    return program

def load_shader(file):
    # Keep shader function bodies intact. Replace declarations, supply Godot builtins and expose outputs.
    src=file.read_text()
    uniforms=''.join('uniform '+v+';\n' for v in re.findall(r'^(?:instance )?uniform (\w+ \w+)',src,re.M))
    body=src[min(src.index('void '),src.find('float delta(') if 'float delta(' in src else len(src)):]
    vert,frag=body.split('void fragment()')
    header='#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;\n'+uniforms
    vary=re.findall(r'^varying (flat )?(\w+ \w+);',src,re.M)
    v=header+''.join(a+'out '+b+';\n' for a,b in vary)+"""
    uniform vec4 fixture_dye;
    out vec2 texcoord;
    vec2 UV, UV2;
    vec4 COLOR;
    vec3 NORMAL, VERTEX;
    """+vert+"""
    void main() {
        vec2 st=vec2(gl_VertexID&1, gl_VertexID>>1);
        UV=st; UV2=vec2(0.65,0.0); texcoord=st; COLOR=fixture_dye;
        NORMAL=vec3(0.,1.,0.); VERTEX=vec3(st*2.-1.,0.);
        """+('vertex();' if 'void vertex()' in vert else '')+"""
        gl_Position=vec4(VERTEX,1.);
    }"""
    f=header+''.join(a+'in '+b+';\n' for a,b in vary)+"""
    uniform vec4 fixture_dye;
    uniform int output_plane;
    in vec2 texcoord;
    out vec4 result;
    vec3 ALBEDO, NORMAL_MAP;
    float ROUGHNESS,METALLIC,ALPHA,NORMAL_MAP_DEPTH,ALPHA_SCISSOR_THRESHOLD;
    vec4 COLOR;
    vec2 UV;
    void fragment() """+frag+"""
    void main() {
        UV=texcoord; COLOR=fixture_dye;
        ALPHA=1.; ALPHA_SCISSOR_THRESHOLD=0.; NORMAL_MAP_DEPTH=0.;NORMAL_MAP=vec3(0.5,0.5,1.);
        fragment();
        if(ALPHA<ALPHA_SCISSOR_THRESHOLD) discard;
        result=output_plane==0 ? vec4(ALBEDO,1.) : output_plane==1 ? vec4(ROUGHNESS,METALLIC,NORMAL_MAP_DEPTH,1.) : vec4(NORMAL_MAP,1.);
    }"""
    return compile_glsl(v,f)

def setu(prog,name,*values):
    loc=gl('GetUniformLocation',I,U,S)(prog,name.encode())
    check(loc!=-1,'inactive uniform '+name)
    if type(values[0]) is int and len(values)==1: gl('Uniform1i',None,I,I)(loc,*values)
    else:gl('Uniform%df'%len(values),None,I,*[F]*len(values))(loc,*values)
def bind(prog,name,texture,unit=0,srgb=False):
    pixels=np.ascontiguousarray(texture,dtype=np.uint8)
    gl('ActiveTexture',None,U)(0x84C0+unit)
    ident=U()
    gl('GetIntegerv',None,U,P)(0x8069,C.byref(ident))
    if not ident.value: gl('GenTextures',None,I,P)(1,C.byref(ident))
    gl('BindTexture',None,U,U)(0xDE1,ident)
    gl('TexImage2D',None,U,I,I,I,I,I,U,U,P)(0xDE1,0,0x8C43 if srgb else 0x8058,pixels.shape[1],pixels.shape[0],0,0x1908,0x1401,pixels.ctypes.data)
    gl('GenerateMipmap',None,U)(0xDE1)
    gl('TexParameteri',None,U,U,I)(0xDE1,0x2801,0x2703)
    setu(prog,name,unit)
def draw(prog,plane=0):
    setu(prog,'output_plane',plane)
    gl('ClearColor',None,F,F,F,F)(0,0,0,0);gl('Clear',None,U)(0x4000)
    gl('DrawArrays',None,U,I,I)(5,0,4)
    pixels=np.empty((W,W,4),np.uint8)
    gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,W,W,0x1908,0x1401,pixels.ctypes.data)
    check(gl('GetError',U)()==0,'GLES error')
    return pixels

def reaction(p): return [p[k] for k in ('absorbency','water_film','frost_affinity','char_affinity')]
def switch(prog):gl('UseProgram',None,U)(prog)
def srgb(code):
    x=np.array(list(bytes.fromhex(code)))/255.
    return np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
def run(root,portrait):
    renderer,version=init()
    mats=root/'materials'
    profiles=json.loads((mats/'profiles.json').read_text())['profiles']
    masks=json.loads((mats/'optional/palettes.json').read_text())
    shaders=[mats/'wardrobe_material.gdshader',mats/'optional/masked.gdshader',root/'portrait/portrait_fibres.gdshader']
    base,mixed,hair=map(load_shader,shaders)
    textures={k.stem:Image.open(k).convert('RGBA') for k in sorted((mats/'maps').glob('*.png'))}
    check(set(textures)=={p['map'] for p in profiles.values()},'unused or missing data map')
    hashes={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in shaders+[mats/'profiles.json',mats/'optional/palettes.json',*sorted((mats/'maps').glob('*.png'))]}
    def config(p,repeats,tier):
        switch(base)
        bind(base,'microstructure',textures[p['map']])
        for arg,key in [('base_roughness','roughness'),('base_metallic','metallic'),('relief','normal_strength'),('dye_variation','dye_variation'),('corrosion_affinity','corrosion_affinity')]:
            setu(base,arg,float(p[key]))
        setu(base,'tile_repeats',float(max(1,repeats)))
        setu(base,'reaction_a',*reaction(p));setu(base,'detail_tier',tier)
    dry=(0,0,0,0,0,0)
    wet=(1,0,0,0,0,0)
    frost=(.6,.8,.71,0,.4,0)
    wear=(0,0,0,1,.6,1)
    def draw_planes(id,dye,state):
        setu(id,'fixture_dye',*dye,1.)
        setu(id,'veyr_weather',*state[:4])
        setu(id,'veyr_wear',*state[4:])
        return np.stack([draw(id,i) for i in range(3)])
    # Compare fragment albedo with independently calculated normalized inputs on no-map tier.
    dye=(.64,.40,.25)
    max_error=0.; cases=0
    for name,p in profiles.items():
        for tier in [0,1,2]:
            config(p,1,tier)
            ref=draw_planes(base,dye,dry)
            check((ref[:,:,:,3]==255).all(),name+' coverage')
            for state in (dry,wet,frost,wear):
                res=draw_planes(base,dye,state)
                if state==wet:check(np.all(res[0,:,:,:3]<=ref[0,:,:,:3]),name+' wet lightening')
                if tier==2:
                    water,ice,snow,char,dirt,corrosion=state
                    a,w,f,c=reaction(p)
                    cor=corrosion*p['corrosion_affinity']
                    r=np.array(dye)*(1-.36*water*a-.10*water*w)
                    for color,fac in [((.13,.092,.059),dirt*.42*max(a,f)),((.12,.045,.016),cor*.75),((.026,.018,.013),char*c*.85),((.68,.79,.87),max(.65*ice,.85*snow)*f)]:
                        r=(1-fac)*r+fac*np.array(color)
                    e=float(abs(r*255.-res[0,:,:,:3]).max())
                    max_error=max(max_error,e);check(e<=1.,name+' CPU comparison')
                cases+=1
            check(np.array_equal(ref,draw_planes(base,dye,dry)),name+' dry restoration')
    # Compare each hand-verified main and accent dye to the single-profile equivalent.
    mask_total=0;slots=0;err=0
    for entry in masks.values():
        for spec in entry['slots'].values():
            slots+=1
            for key in ('main','accent'):
                p=profiles[spec[key]];tiles=spec[key+'_tiles']
                colors=spec['test_linear'] if key=='accent' else [srgb(x) for x in spec['main_srgb']]
                config(p,tiles,0 if tiles else 2)
                references=[(col,state,draw_planes(base,col,state)) for col in colors for state in (dry,frost)]
                switch(mixed)
                for unit,k in enumerate(('main','accent')):
                    profile=profiles[spec[k]]
                    bind(mixed,k+'_map',textures[profile['map']],unit)
                    setu(mixed,k+'_surface',*[profile[v] for v in ('roughness','metallic','normal_strength','dye_variation')])
                    setu(mixed,k+'_reaction',*reaction(profile))
                setu(mixed,'repeats_corrosion',spec['main_tiles'],profiles[spec['main']]['corrosion_affinity'],spec['accent_tiles'],profiles[spec['accent']]['corrosion_affinity'])
                setu(mixed,'dye_a',*spec['test_linear'][0]);setu(mixed,'dye_b',*spec['test_linear'][-1])
                for col,state,ref in references:
                    trial=draw_planes(mixed,col,state)
                    e=int(abs(trial.astype(int)-ref).max())
                    check(e<=1,'mask mismatch '+str((spec,key,col,state,e)))
                    err=max(err,e)
                    mask_total+=1
    # Test alpha coverage, wet/dry response and tip displacement using the embedded texture.
    raw=portrait.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+size])
    mat=next(m for m in doc['materials'] if m.get('name')=='Combed fibres')
    index=mat['pbrMetallicRoughness']['baseColorTexture']['index']
    view=doc['bufferViews'][doc['images'][doc['textures'][index]['source']]['bufferView']]
    start=28+size+view.get('byteOffset',0)
    data=raw[start:start+view['byteLength']]
    switch(hair)
    bind(hair,'fibre_atlas',Image.open(io.BytesIO(data)).convert('RGBA'),0,True)
    setu(hair,'fixture_dye',*dye,1.)
    setu(hair,'response',*reaction(profiles['fur_fox']))
    setu(hair,'alpha_cutoff',float(mat['alphaCutoff']))
    setu(hair,'dry_roughness',float(mat['pbrMetallicRoughness']['roughnessFactor']))
    setu(hair,'dirt',0.0);setu(hair,'per_card_scale',1);setu(hair,'fallback_scale',0.0)
    setu(hair,'wind_offset_world',0.,0.,0.);setu(hair,'veyr_weather',*dry[:4])
    a=draw(hair)
    setu(hair,'veyr_weather',*wet[:4])
    b=draw(hair)
    check(0<a[:,:,3].sum()<W*W*255,'missing cutouts')
    check(np.array_equal(a[:,:,3],b[:,:,3]) and b[:,:,:3].sum()<a[:,:,:3].sum(),'fibre response')
    # A large normalized fixture offset deliberately amplifies the probe displacement.
    setu(hair,'wind_offset_world',.25,0.,0.)
    c=draw(hair)
    check(not np.array_equal(b,c),'immobile fibre fixture')
    return dict(scope='GLES 3 software pbuffer, 96x96 RGBA8 synthetic swatches. Unmodified shader function bodies, custom GLSL declarations and builtins. Does not test Godot translation, renderer, animation, lighting, actual mesh UVs, draw-call isolation or hardware performance.',
                renderer=renderer,version=version,shader_programs=3,profiles=len(profiles),maps=len(textures),tiers=3,
                profile_cases=cases,far_albedo_max_error_8bit=max_error,mask_slots=slots,mask_cases=mask_total,
                mask_max_error_8bit=err,fibre_covered_pixels=int(np.count_nonzero(a[:,:,3])),
                atlas_sha256=hashlib.sha256(data).hexdigest(),input_sha256=hashes,passed=True)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('wardrobe',type=Path)
    cli.add_argument('fox_glb',type=Path)
    options=cli.parse_args()
    print(json.dumps(run(options.wardrobe,options.fox_glb),indent=2))
