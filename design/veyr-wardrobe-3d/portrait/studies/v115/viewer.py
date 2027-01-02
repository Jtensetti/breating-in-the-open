"""Bake V115's idle pose into a standalone, offline WebGL 2 model viewer.

PYTHONPATH=portrait/hero python3 portrait/studies/v115/viewer.py V115.glb V115.html
Textures are copied directly from the GLB. The browser only needs WebGL 2.
"""
import argparse
import base64
import json
from pathlib import Path
import numpy as np
from build import glb_read
from inspect_poses import model


def b64(binary):
    return base64.b64encode(binary).decode('ascii')


def prepare(source):
    doc, data, digest = glb_read(source)
    # Use the same skinning, interpolation and linear vertex colours as the
    # inspection renders. Only the single evaluated pose goes into the page.
    verts, indices, calls, textures = model(source, digest)
    if not np.isfinite(verts).all() or int(indices.max()) >= len(verts):
        raise ValueError('Invalid skinned vertices or triangle indices')
    maps = {}
    for index in textures:
        img = doc['images'][doc['textures'][index]['source']]
        view = doc['bufferViews'][img['bufferView']]
        off = view.get('byteOffset', 0)
        if img['mimeType'] not in ('image/png','image/jpeg','image/webp'):
            raise ValueError('Unsupported texture type')
        maps[index] = 'data:' + img['mimeType'] + ';base64,' + b64(data[off:off+view['byteLength']])
    # Use glTF's explicit opaque semantics even when the PNG has an alpha channel.
    prims = [prim for n in doc['nodes'] if 'mesh' in n
             for prim in doc['meshes'][n['mesh']]['primitives']]
    for prim, (_, _, props, _, _) in zip(prims, calls, strict=True):
        mat = doc['materials'][prim['material']]
        if mat.get('alphaMode','OPAQUE') == 'OPAQUE':
            props[2] = 0
    return dict(sha256=digest, vertices=b64(verts.astype('<f4',copy=False)),
                triangles=b64(indices.astype('<u4',copy=False)), calls=calls, maps=maps)


PAGE = r'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#f5ecde">
<title>The Snowdrift Driver · V115</title>
<style>
*{box-sizing:border-box} :root{color:#36261e;--accent:#9b4324;--gutter:clamp(16px,3vw,48px)}
body{margin:0;font:14px/1.3 system-ui,sans-serif;background:radial-gradient(ellipse at 50% 32%,#fffaf0 0%,#f8efdf 54%,#eddec9 104%);overflow:hidden}
body,main{position:fixed;inset:0}canvas{width:100%;height:100%;display:block;cursor:grab;touch-action:none;position:absolute;inset:0}
canvas:active{cursor:grabbing}canvas:focus-visible,button:focus-visible{outline:2px solid #a34a24;outline-offset:-3px}
#ground{position:absolute;background:radial-gradient(ellipse closest-side,#5e381b48,#8760391f 53%,transparent);pointer-events:none;transform:translate(-50%,-50%)}
header,footer{position:absolute;left:var(--gutter);right:var(--gutter);display:flex;align-items:center;justify-content:space-between;pointer-events:none;user-select:none}
header{top:max(env(safe-area-inset-top),var(--gutter));align-items:flex-start}
.tag{font-weight:680;letter-spacing:.18em;font-size:11px;color:var(--accent);display:flex;gap:12px;align-items:center;text-transform:uppercase}
.tag i{width:26px;height:1px;background:currentColor}h1{font:normal clamp(22px,2.4vw,36px)/1.14 Georgia,serif;letter-spacing:-.04em;margin:8px 0}
#orientation{display:grid;justify-items:center;gap:4px;font:12px/1.2 ui-monospace,monospace;color:#705442;font-variant-numeric:tabular-nums}
svg{display:block;stroke:currentColor;fill:none;stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round}#orientation svg{width:44px;height:44px}
footer{bottom:max(env(safe-area-inset-bottom),clamp(20px,3vw,36px));gap:16px}
nav,.zoom{display:flex;align-items:center;background:#fffcf4f5;box-shadow:0 6px 24px #4c331920,0 1px 3px #4c33191f;border:1px solid #c9ab872e;border-radius:28px;padding:5px;pointer-events:auto}
nav{position:absolute;left:50%;transform:translateX(-50%)}
button{color:#49382d;background:none;border:0;border-radius:24px;padding:0 18px;font:600 14px/1 system-ui,sans-serif;cursor:pointer;height:40px;display:inline-flex;align-items:center;justify-content:center;gap:7px;white-space:nowrap;touch-action:manipulation}
button:hover{background:#eadbc7}button[aria-pressed=true]{color:#fff9ec;background:#432f24}
button svg{width:18px;height:18px}.zoom button{padding:0;width:40px}.separator{height:20px;width:1px;background:#d6bfac;margin:0 6px}
#orbit{color:var(--accent);background:none}#orbit:hover{background:#f4e3ce}#orbit[aria-pressed=false] .pause,#orbit[aria-pressed=true] .play{display:none}
.hint{color:#6e5746;font-size:13px;font-weight:500;display:flex;align-items:center;gap:8px}.hint svg{width:21px;height:21px}
#status{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);text-align:center;max-width:90%;font:21px/1.4 Georgia,serif} [hidden]{display:none!important}
@media(max-width:980px){.hint{display:none}footer{justify-content:flex-end}}
@media(max-width:720px){.zoom{display:none}footer{justify-content:center}nav{position:static;transform:none}button{padding:0 clamp(10px,3.8vw,16px);font-size:13px}
.tag{font-size:10px;gap:8px}h1{margin-top:4px}#orientation svg{width:34px;height:34px}#orientation{font-size:10px}}
@media(max-width:379px){button{padding:0 9px;font-size:12px}.separator{margin:0 2px}}
@media(max-height:520px){header{top:12px}footer{bottom:10px}button{height:34px}h1{font-size:20px}.zoom,.hint{display:none}}
</style></head>
<body><main>
<div id="ground"></div>
<canvas id="scene" tabindex="0" aria-label="The Snowdrift Driver in 3D. Drag to turn, pinch or scroll to zoom, shift-drag to pan. Arrow keys rotate. Number keys 1, 2 and 3 change views. Space toggles orbit."></canvas>
<header>
<div><div class="tag">V115 <i></i> Skeld Watch</div><h1>The Snowdrift Driver</h1></div>
<div id="orientation" aria-hidden="true">
<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="20" stroke-width="1" opacity=".42"/><path d="M24 4v4M44 24h-4M24 44v-4M4 24h4" stroke-width="1.25"/>
<g id="needle" stroke="none"><path fill="#a24320" d="M24 7l4 17h-8Z"/><path fill="#b0937e" d="M24 41l4-17h-8Z"/></g><circle cx="24" cy="24" r="1.5" fill="#fffaee" stroke="none"/></svg>
<span id="bearing"></span></div>
</header>
<footer>
<div class="hint"><svg viewBox="0 0 24 24"><path d="M3 11c0-6 18-6 18 0s-18 6-18 0m3 2-3-3-2 4m16-2 4 2 2-4"/></svg>Drag to rotate</div>
<nav aria-label="Camera">
<button data-view="portrait" title="Portrait (1)" aria-pressed="true">Portrait</button>
<button data-view="full" title="Full body (2)" aria-pressed="false">Full body</button>
<button data-view="tail" title="Tail (3)" aria-pressed="false">Tail</button>
<span class="separator"></span>
<button id="orbit" aria-pressed="false" title="Play or pause orbit (Space)">
<svg viewBox="0 0 20 20" fill="currentColor" style="stroke:none;fill:currentColor"><path class="play" d="M5 3l12 7-12 7z"/><path class="pause" d="M4 3h4v14H4zm8 0h4v14h-4z"/></svg><span>Orbit</span></button>
</nav>
<div class="zoom" role="group" aria-label="Zoom">
<button id="less" aria-label="Zoom out" title="Zoom out (−)"><svg viewBox="0 0 24 24"><path d="M5 12h14"/></svg></button>
<button id="reset" aria-label="Reset camera" title="Reset current view (R)"><svg viewBox="0 0 24 24"><path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5"/></svg></button>
<button id="more" aria-label="Zoom in" title="Zoom in (+)"><svg viewBox="0 0 24 24"><path d="M5 12h14M12 5v14"/></svg></button></div>
</footer>
<div id="status" role="status">Preparing the model…</div>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
'use strict';
const $=id=>document.getElementById(id);
const canvas=$('scene'),statusLine=$('status');
const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:true});
const vertex=`#version 300 es
layout(location=0) in vec3 p;
layout(location=1) in vec3 n;
layout(location=2) in vec4 color;
layout(location=3) in vec2 st;
out vec3 N;
out vec4 dye;
out vec2 uv;
uniform vec3 pivot;
uniform mat3 turn;
uniform vec2 scale, offset;
void main(){
    vec3 xyz=turn*(p-pivot);
    gl_Position=vec4(xyz.xy*scale+offset,-xyz.z*.25,1.);
    N=turn*n;
    dye=color;
    uv=st;
}`;
const fragment=`#version 300 es
precision highp float;
in vec3 N;
in vec4 dye;
in vec2 uv;
uniform vec4 tint, properties;
uniform sampler2D pigment;
out vec4 rgba;
vec3 encode(vec3 x){
    x=clamp(x,0.,1.);
    return mix(12.92*x,1.055*pow(x,vec3(1./2.4))-.055,step(vec3(.0031308),x));
}
void main(){
    vec4 albedo=dye*tint;
    if(properties.w>.5) albedo*=texture(pigment,uv);
    if(albedo.a<properties.z) discard;
    vec3 n=normalize(N);
    if(n.z<0.) n=-n;
    vec3 key=normalize(vec3(-.72,.84,.92));
    vec3 fill=normalize(vec3(.82,.22,.45));
    float ndl=dot(n,key);
    float bands=.24*smoothstep(-.16,.00,ndl)+.33*smoothstep(.22,.37,ndl)+.43*smoothstep(.62,.82,ndl);
    float diffuse=mix(max(0.,ndl),bands,.31);
    vec3 ambient=vec3(.39,.425,.48)*(.97+.21*n.y);
    vec3 lighting=ambient+vec3(.92,.825,.72)*diffuse+vec3(.17,.18,.215)*max(0.,dot(n,fill));
    float metal=properties.x, rough=properties.y;
    float shine=pow(max(0.,dot(n,normalize(key+vec3(0,0,1)))),mix(106.,10.,rough*rough));
    float rim=max(0.,dot(n,normalize(vec3(.8,.6,-.46))));
    vec3 lit=albedo.rgb*lighting*(1.-metal*.12);
    lit+=mix(vec3(.034),albedo.rgb*.5,metal)*shine*(1.22-rough);
    lit+=vec3(.19,.132,.075)*rim*rim*(.25+.75*pow(max(0.,1.-n.z),2.));
    vec3 hot=max(lit-.81,vec3(0.));
    lit=min(lit,vec3(.81))+.19*hot/(hot+.19);
    rgba=vec4(encode(lit),1.);
}`;
function bytes(text){
    const value=atob(text), data=new Uint8Array(value.length);
    for(let i=0;i<value.length;i++) data[i]=value.charCodeAt(i);
    return data;
}
function compile(kind,source){
    const s=gl.createShader(kind);
    gl.shaderSource(s,source);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
    return s;
}
async function start(){
    if(!gl)throw Error('Open this file in a browser with WebGL 2 enabled.');
    const data=JSON.parse($('data').textContent);$('data').remove();
    const program=gl.createProgram();
    gl.attachShader(program,compile(gl.VERTEX_SHADER,vertex));
    gl.attachShader(program,compile(gl.FRAGMENT_SHADER,fragment));gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);gl.enable(gl.DEPTH_TEST);
    const unif={};
    for(const k of ['pivot','turn','scale','offset','properties','tint','pigment']) unif[k]=gl.getUniformLocation(program,k);
    gl.uniform1i(unif.pigment,0);
    for(const [target,key] of [[gl.ARRAY_BUFFER,'vertices'],[gl.ELEMENT_ARRAY_BUFFER,'triangles']]){
        gl.bindBuffer(target,gl.createBuffer());gl.bufferData(target,bytes(data[key]),gl.STATIC_DRAW);
        delete data[key];
    }
    for(const [index,size,offset] of [[0,3,0],[1,3,12],[2,4,24],[3,2,40]]){
        gl.enableVertexAttribArray(index);gl.vertexAttribPointer(index,size,gl.FLOAT,false,48,offset);
    }
    const maps={};
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
    maps.white=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,maps.white);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.SRGB8_ALPHA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([255,255,255,255]));
    await Promise.all(Object.entries(data.maps).map(async ([id,src])=>{
        const img=new Image();img.src=src;await img.decode();
        const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.SRGB8_ALPHA8,gl.RGBA,gl.UNSIGNED_BYTE,img);
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
        maps[id]=t;
    }));
    delete data.maps;
    const views={
        portrait:{center:[.012,1.615,.035],height:.57,width:.43,yaw:19,pitch:4},
        full:{center:[0,.935,0],height:2.05,width:1.08,yaw:10,pitch:4},
        tail:{center:[-.085,.645,-.255],height:.985,width:.765,yaw:-155,pitch:6}
    };
    const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v)),rad=Math.PI/180;
    let mode,yaw,pitch,zoom,sx,sy,playing=false,last=0,frame=0;
    function request(){if(!frame)frame=requestAnimationFrame(draw)}
    function draw(now){
        frame=0;
        if(playing){
            if(last)yaw+=Math.min(80,now-last)*.018;
            last=now;request();
        }
        const w=canvas.clientWidth,h=canvas.clientHeight;
        if(!w||!h)return;
        const ratio=Math.min(2,devicePixelRatio||1,Math.sqrt(6000000/(w*h)));
        const W=Math.round(w*ratio),H=Math.round(h*ratio);
        if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H}
        gl.viewport(0,0,W,H);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
        const view=views[mode],close=mode==='portrait';
        const top=w<721&&h>520?76:close?8:18;
        const bottom=mode==='full'?(h<520?57:92):close?0:55;
        const scale=zoom*Math.min(w/view.width,(h-top-bottom)/view.height);
        const ox=2*sx/w,oy=(bottom-top-2*sy)/h;
        const c=Math.cos(yaw*rad),s=Math.sin(yaw*rad),a=Math.cos(pitch*rad),b=Math.sin(pitch*rad);
        gl.uniformMatrix3fv(unif.turn,false,[c,b*s,-a*s,0,a,b,s,-b*c,a*c]);
        gl.uniform3fv(unif.pivot,view.center);gl.uniform2f(unif.offset,ox,oy);gl.uniform2f(unif.scale,2*scale/w,2*scale/h);
        for(const [start,count,props,tint,texture] of data.calls){
            gl.uniform4fv(unif.properties,props);gl.uniform4fv(unif.tint,tint);
            gl.bindTexture(gl.TEXTURE_2D,maps[texture]||maps.white);
            gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_INT,start);
        }
        const angle=(Math.round(yaw)%360+360)%360;
        $('needle').setAttribute('transform','rotate('+angle+' 24 24)');
        $('bearing').textContent=String(angle).padStart(3,'0')+'°';
        const shadow=$('ground');
        shadow.hidden=mode!=='full'||pitch<0;
        Object.assign(shadow.style,{left:(w*(1+ox)/2+.05*s*scale)+'px',top:(h*(1-oy)/2+scale*(view.center[1]*a+.05*b*c))+'px',
            width:(.81*scale)+'px',height:(scale*(.088+.52*Math.max(0,b)))+'px'});
        statusLine.hidden=true;
    }
    function play(yes){
        playing=yes;last=0;$('orbit').setAttribute('aria-pressed',String(yes));
        $('orbit').querySelector('span').textContent=yes?'Pause':'Orbit';request();
    }
    function view(name){
        mode=name;({yaw,pitch}=views[name]);zoom=1;sx=sy=0;play(false);
        for(const btn of document.querySelectorAll('[data-view]'))btn.setAttribute('aria-pressed',String(btn.dataset.view===mode));
    }
    function magnify(ratio){zoom=clamp(zoom*ratio,.2,6);request()}
    function rotate(dx,dy){yaw+=dx;pitch=clamp(pitch+dy,-65,65);request()}
    for(const btn of document.querySelectorAll('[data-view]'))btn.onclick=()=>view(btn.dataset.view);
    $('orbit').onclick=()=>play(!playing);$('reset').onclick=()=>view(mode);
    $('more').onclick=()=>magnify(1.2);$('less').onclick=()=>magnify(1/1.2);
    const points=new Map();
    function gesture(){
        const [p,q]=[...points.values()];
        if(!q)return {x:p.clientX,y:p.clientY};
        return {x:(p.clientX+q.clientX)/2,y:(p.clientY+q.clientY)/2,dist:Math.hypot(p.clientX-q.clientX,p.clientY-q.clientY)};
    }
    canvas.onpointerdown=e=>{
        canvas.setPointerCapture(e.pointerId);points.set(e.pointerId,e);play(false);
    };
    canvas.onpointermove=e=>{
        if(!points.has(e.pointerId))return;
        const prev=gesture();points.set(e.pointerId,e);const next=gesture();
        const dx=next.x-prev.x,dy=next.y-prev.y;
        if(points.size>1||e.shiftKey||e.buttons===2){
            sx+=dx;sy+=dy;if(prev.dist&&next.dist)magnify(next.dist/prev.dist);request();
        }else rotate(dx*.42,-dy*.33);
    };
    canvas.oncontextmenu=e=>e.preventDefault();
    canvas.onpointercancel=canvas.onlostpointercapture=canvas.onpointerup=e=>points.delete(e.pointerId);
    canvas.addEventListener('wheel',e=>{
        e.preventDefault();magnify(Math.exp(-clamp(e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?innerHeight:1),-230,230)*.0018));
    },{passive:false});
    canvas.ondblclick=()=>view(mode);
    window.addEventListener('keydown',e=>{
        if(e.ctrlKey||e.altKey||e.metaKey)return;
        if(e.code==='Space'&&e.target.tagName==='BUTTON')return;
        const key=e.key.toLowerCase(),keys={'1':()=>view('portrait'),'2':()=>view('full'),'3':()=>view('tail'),
            ' ':()=>play(!playing),r:()=>view(mode),'+':()=>magnify(1.2),'=':()=>magnify(1.2),'-':()=>magnify(1/1.2),
            arrowleft:()=>rotate(-5,0),arrowright:()=>rotate(5,0),arrowup:()=>rotate(0,5),arrowdown:()=>rotate(0,-5)};
        if(Object.hasOwn(keys,key)){e.preventDefault();keys[key]()}
    });
    window.addEventListener('resize',request);
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();play(false);statusLine.hidden=false;statusLine.textContent='Restoring graphics…'});
    canvas.addEventListener('webglcontextrestored',()=>location.reload());
    view('portrait');
}
start().catch(e=>{statusLine.hidden=false;statusLine.textContent=e.message;console.error(e)});
</script></body></html>'''


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('source',type=Path)
    args.add_argument('output',type=Path)
    opts = args.parse_args()
    payload = prepare(opts.source)
    page = PAGE.replace('__DATA__',json.dumps(payload,separators=(',',':'),allow_nan=False))
    opts.output.write_text(page,encoding='utf-8')
    print(opts.output, opts.output.stat().st_size, 'bytes', len(payload['calls']), 'draws', len(payload['maps']), 'maps')
